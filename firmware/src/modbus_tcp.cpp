#include "modbus_tcp.h"
namespace {
uint16_t word(const uint8_t* p) { return (uint16_t(p[0])<<8)|p[1]; }
void put(uint8_t* p, uint16_t v) { p[0]=v>>8; p[1]=v&255; }
bool readExact(WiFiClient& c, uint8_t* out, size_t n, uint32_t started) {
  size_t got=0;
  while(got<n && uint32_t(millis()-started)<350) {
    if(c.available()) { int r=c.read(out+got,n-got); if(r>0) got+=r; }
    else if(!c.connected()) return false;
    else delay(1);
  }
  return got==n;
}
}
bool ModbusTcp::exchange(IPAddress ip,uint16_t port,uint8_t unit,const uint8_t* pdu,size_t n,uint8_t* reply,size_t& len) {
  exception_=0;
  if(n>253 || WiFi.status()!=WL_CONNECTED) return false;
  WiFiClient c;
  if(!c.connect(ip,port,300)) return false;
  uint8_t packet[260]={}; uint16_t tx=++tx_;
  put(packet,tx); put(packet+4,n+1); packet[6]=unit;
  memcpy(packet+7,pdu,n);
  if(c.write(packet,n+7)!=n+7) { c.stop(); return false; }
  uint8_t h[7]; uint32_t start=millis();
  if(!readExact(c,h,7,start)) { c.stop(); return false; }
  uint16_t l=word(h+4);
  if(word(h)!=tx || word(h+2)!=0 || h[6]!=unit || l<2 || l>254) { c.stop(); return false; }
  len=l-1;
  bool ok=readExact(c,reply,len,start); c.stop();
  if(!ok) return false;
  if(reply[0]==(pdu[0]|0x80) && len==2) { exception_=reply[1]; return false; }
  return reply[0]==pdu[0];
}
bool ModbusTcp::readHolding(IPAddress ip,uint16_t port,uint8_t unit,uint16_t start,uint16_t count,uint16_t* out) {
  if(!count || count>125 || uint32_t(start)+count>65536) return false;
  uint8_t p[5]={3}, r[253]; size_t n=0;
  put(p+1,start); put(p+3,count);
  if(!exchange(ip,port,unit,p,5,r,n) || n!=size_t(2+2*count) || r[1]!=2*count) return false;
  for(uint16_t i=0;i<count;i++) out[i]=word(r+2+2*i);
  return true;
}
bool ModbusTcp::writeHolding(IPAddress ip,uint16_t port,uint8_t unit,uint16_t start,uint16_t count,const uint16_t* v) {
  if(!count || count>123 || uint32_t(start)+count>65536) return false;
  uint8_t p[253]={16},r[253]; size_t n=0;
  put(p+1,start); put(p+3,count); p[5]=2*count;
  for(uint16_t i=0;i<count;i++) put(p+6+2*i,v[i]);
  return exchange(ip,port,unit,p,6+2*count,r,n) && n==5 && word(r+1)==start && word(r+3)==count;
}
