#include <Arduino.h>
#include <WiFi.h>
#include <WebServer.h>
#include <LittleFS.h>
#include <ArduinoJson.h>
#include <math.h>
#include "registers.h"
#include "modbus_tcp.h"
#if __has_include("config.local.h")
#include "config.local.h"
#else
#include "config.example.h"
#endif
WebServer server(80);
ModbusTcp mb;
IPAddress plcIp;
uint16_t regs[Reg::COUNT]={};
uint32_t lastGood=0,lastPoll=0,lastBeat=0,lastWifi=0,beatChanged=0;
uint16_t beat=0, observedPlcBeat=0, pendingId=0;
bool good=false, everGood=false, beatObserved=false, beatMoving=false, uncertain=false;
uint32_t pendingSince=0, latency=0;
const uint32_t POLL=500, FRESH=1800, ACK_TIMEOUT=3000;
const char* headers[]={"X-HMI-Request","Content-Type"};
bool fresh(){ return good && WiFi.status()==WL_CONNECTED && uint32_t(millis()-lastGood)<FRESH; }
bool live(){return fresh() && beatMoving && uint32_t(millis()-beatChanged)<FRESH && regs[Reg::VERSION]==Reg::PROTOCOL_VERSION;}
bool ackSettled(){return (regs[Reg::ID]==0 && regs[Reg::ACK]==0) || (regs[Reg::ID]==regs[Reg::ACK] && regs[Reg::ACK]!=0 && regs[Reg::RESULT]!=0);}
void json(int code, JsonDocument& d){ String body; serializeJson(d,body); server.sendHeader("Cache-Control","no-store"); server.send(code,"application/json",body); }
void error(int code,const char* msg){JsonDocument d;d["error"]=msg;json(code,d);}
bool auth(){ if(server.authenticate(HMI_USER,HMI_PASSWORD)) return true; server.requestAuthentication(); return false; }
void serveFile(const char* path,const char* type){ if(!auth()) return; File f=LittleFS.open(path,"r"); if(!f){error(503,"Ejecute uploadfs");return;} server.streamFile(f,type); f.close(); }
void status(){ if(!auth()) return; JsonDocument d;
 d["connected"]=fresh(); d["plc_live"]=live(); d["commands_enabled"]=bool(HMI_ENABLE_COMMANDS) && live() && regs[Reg::ENABLE]==1 && !uncertain && !pendingId && ackSettled();
 d["uncertain"]=uncertain;d["pending_id"]=pendingId;d["latency_ms"]=latency;
 if(everGood) d["age_ms"]=uint32_t(millis()-lastGood); else d["age_ms"]=nullptr;
 if(everGood){d["running"]=regs[Reg::STATE]==1;d["direction"]=regs[Reg::DIRECTION];d["frequency_hz"]=regs[Reg::FREQUENCY_SETPOINT]/10.0;d["inputs"]=regs[Reg::INPUTS];d["drive_io_binding_enabled"]=regs[Reg::DRIVE_IO_BINDING_ENABLED]==1;d["alarm"]=regs[Reg::ALARM];d["ack_id"]=regs[Reg::ACK];d["result"]=regs[Reg::RESULT];d["remote_enable"]=regs[Reg::ENABLE]==1;d["protocol_version"]=regs[Reg::VERSION];}
 json(200,d);
}
void command(){ if(!auth()) return;
 if(server.header("X-HMI-Request")!="1" || !server.header("Content-Type").startsWith("application/json")){error(415,"Solicitud JSON requerida");return;}
 if(!HMI_ENABLE_COMMANDS){error(403,"Control deshabilitado en firmware");return;}
 if(!live() || regs[Reg::ENABLE]!=1){error(503,"PLC no disponible o permiso local ausente");return;}
 if(uncertain || pendingId || !ackSettled()){error(409,"Comando pendiente o incierto; verificar localmente");return;}
 String body=server.arg("plain"); if(body.length()>256){error(413,"Solicitud demasiado grande");return;}
 JsonDocument d; if(deserializeJson(d,body) || !d.is<JsonObject>() || !d["command"].is<const char*>()){error(400,"JSON invalido");return;}
 String action=d["command"].as<String>(); uint16_t code=0,value=0;
 if(action=="start") code=1; else if(action=="stop") code=2;
 else if(action=="left") code=3; else if(action=="right") code=4;
 else if(action=="setpoint") {
  if(!d["value"].is<float>()){error(422,"Frecuencia requerida en Hz (0..60, paso 0.1)");return;}
  float frequencyHz=d["value"].as<float>();
  float deciHz=frequencyHz*10.0f, roundedDeciHz=roundf(deciHz);
  if(!isfinite(frequencyHz) || frequencyHz<0.0f || frequencyHz>60.0f || fabsf(deciHz-roundedDeciHz)>0.001f){error(422,"Frecuencia requerida en Hz (0..60, paso 0.1)");return;}
  code=7;value=static_cast<uint16_t>(roundedDeciHz);
 }
 else {error(422,"Comando no permitido");return;}
 uint16_t id=regs[Reg::ACK]+1; if(!id) id=1;
 uint16_t v[]={code,id,value}; pendingId=id;pendingSince=millis();
 if(!mb.writeHolding(plcIp,HMI_PLC_PORT,HMI_UNIT_ID,Reg::CODE,3,v)){uncertain=true;good=false;error(502,"Resultado incierto; no reintentar");return;}
 JsonDocument out;out["accepted"]=true;out["id"]=id;out["state"]="pending";json(202,out);
}
void poll(){ uint32_t now=millis(); if(now-lastPoll<POLL) return;lastPoll=now;
 uint32_t started=millis(); good=mb.readHolding(plcIp,HMI_PLC_PORT,HMI_UNIT_ID,0,Reg::COUNT,regs);latency=millis()-started;
 if(!good)return;everGood=true;lastGood=millis();
 if(!beatObserved){observedPlcBeat=regs[Reg::PLC_HEARTBEAT];beatObserved=true;}else if(observedPlcBeat!=regs[Reg::PLC_HEARTBEAT]){observedPlcBeat=regs[Reg::PLC_HEARTBEAT];beatChanged=millis();beatMoving=true;}
 if(pendingId && regs[Reg::ACK]==pendingId && regs[Reg::RESULT]!=0){pendingId=0;uncertain=false;}
 if(!pendingId && !ackSettled()) uncertain=true;
}
void setup(){Serial.begin(115200); if(String(HMI_WIFI_SSID)=="CAMBIAR" || String(HMI_PASSWORD)=="CAMBIAR" || strlen(HMI_PASSWORD)<12 || !plcIp.fromString(HMI_PLC_IP)){Serial.println("Configure config.local.h (clave HMI >=12 caracteres)");while(true) delay(1000);}
 WiFi.mode(WIFI_STA);WiFi.begin(HMI_WIFI_SSID,HMI_WIFI_PASSWORD);WiFi.setAutoReconnect(true);
 if(!LittleFS.begin(false)) Serial.println("LittleFS no montado; ejecute uploadfs");
 server.collectHeaders(headers,2);
 server.on("/",HTTP_GET,[]{serveFile("/index.html","text/html; charset=utf-8");});
 server.on("/style.css",HTTP_GET,[]{serveFile("/style.css","text/css");});server.on("/app.js",HTTP_GET,[]{serveFile("/app.js","application/javascript");});
 server.on("/api/status",HTTP_GET,status);server.on("/api/commands",HTTP_POST,command);server.onNotFound([]{error(404,"Ruta no encontrada");});server.begin();
}
void loop(){
 if(WiFi.status()!=WL_CONNECTED){good=false;if(millis()-lastWifi>5000){lastWifi=millis();WiFi.reconnect();}}
 else {static IPAddress printed; if(printed!=WiFi.localIP()){printed=WiFi.localIP();Serial.println(printed);}
 poll(); if(HMI_ENABLE_COMMANDS && live() && millis()-lastBeat>=1000){lastBeat=millis();++beat;if(!mb.writeHolding(plcIp,HMI_PLC_PORT,HMI_UNIT_ID,Reg::HEARTBEAT,1,&beat))good=false;}}
 if(pendingId && millis()-pendingSince>ACK_TIMEOUT)uncertain=true;
 server.handleClient();delay(2);
}
