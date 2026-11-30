#!/usr/bin/env python3
"""Lectura de diagnóstico FC03, sin escritura, sin dependencias."""
import argparse, socket, struct, time

def exchange(host,port,pdu,unit=1):
    packet=struct.pack('>HHHB',1,0,len(pdu)+1,unit)+pdu
    with socket.create_connection((host,port),timeout=2) as s:
        s.sendall(packet)
        def readn(n):
            data=b''
            while len(data)<n:
                chunk=s.recv(n-len(data))
                if not chunk: raise IOError('Respuesta incompleta')
                data+=chunk
            return data
        tx,proto,n,u=struct.unpack('>HHHB',readn(7))
        if (tx,proto,u)!=(1,0,unit) or not 2<=n<=254: raise IOError('MBAP inválido')
        r=readn(n-1)
        if r[0]&128: raise IOError(f'Excepción Modbus {r[1]}')
        if r[0]!=pdu[0]: raise IOError('Función incorrecta')
        return r

def read(host,port,start=0,count=20,unit=1):
    r=exchange(host,port,struct.pack('>BHH',3,start,count),unit)
    if len(r)!=2+count*2 or r[1]!=count*2: raise IOError('Longitud incorrecta')
    return struct.unpack('>'+'H'*count,r[2:])

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('host');a.add_argument('--port',type=int,default=502);a.add_argument('--unit',type=int,default=1);x=a.parse_args();t=time.monotonic();r=read(x.host,x.port,unit=x.unit);print(f'FC03: {(time.monotonic()-t)*1000:.1f} ms');print('\n'.join(f'{40001+i} (offset {i}): {v}' for i,v in enumerate(r)))
