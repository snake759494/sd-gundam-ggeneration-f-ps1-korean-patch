# 메모리 덤프 역어셈블: rdis2.py 0x주소 개수 …
import sys,struct
from capstone import *
b=open('orig/ram.bin','rb').read(); md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS32); A=sys.argv[1:]
for a,n in zip(A[::2],A[1::2]):
    a=int(a,16); r=[]
    for p in range(a,a+4*int(n),4):
        t='? %08x'%struct.unpack_from('<I',b,p&0x1fffff)
        for i in md.disasm(b[p&0x1fffff:][:4],p): t='%s %s'%(i.mnemonic,i.op_str.replace('$','').replace('0x',''))
        r.append('%x %s'%(p&0xffffff,t))
    print(' | '.join(r)+'\n')
