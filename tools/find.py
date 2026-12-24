import struct,re
from capstone import *
E=open('orig/1/SLPS_029.00','rb').read()[0x800:]; B=0x80010000
# BIOS 벡터 호출: addiu t2,zero,0xa0/b0/c0 ; jr t2 ; addiu t1,zero,n
for i in range(0,len(E)-12,4):
    a,b,c=struct.unpack_from('<III',E,i)
    if b==0x01400008 and a in(0x240a00a0,0x240a00b0,0x240a00c0) :
        n=c&0xffff
        if a==0x240a00b0 and n in(0x51,0x53): print('Krom2Raw/GetB',hex(B+i),hex(n))
import re
for m in re.finditer(rb'[\x20-\x7e]*(?:font|FONT|Font|KANJI|kanji)[\x20-\x7e]*',E): print(hex(B+m.start()),m.group())
for m in re.finditer(rb'\$[A-Z]{1,3}\(',E): print(hex(B+m.start()),E[m.start():m.start()+40])
