# RAM 덤프(orig/ram.bin) 역어셈블: rdis.py 0x주소 개수
import sys,struct
from capstone import *
md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS32); r=open('orig/ram.bin','rb').read(); a=int(sys.argv[1],16)
for k in range(int(sys.argv[2])):
    p=a+4*k; c=r[p&0x1fffff:][:4]
    for i in md.disasm(c,p): print('%x %s %s'%(p,i.mnemonic,i.op_str.replace('$','').replace('0x','')))
