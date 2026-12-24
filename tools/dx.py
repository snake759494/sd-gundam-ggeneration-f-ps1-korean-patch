# EXE 역어셈블: dx.py 주소 개수 …
import sys,struct;sys.path.insert(0,'scripts')
from capstone import *
from ana import E
md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS32)
def dis(a,n):
    o=[]
    for k in range(n):
        for i in md.disasm(E[a-0x80010000+4*k:][:4],a+4*k): o.append(('%x %s %s'%(i.address&0xffffff,i.mnemonic,i.op_str)).replace('$','').replace('0x',''))
    for i in range(0,len(o),4): print(' | '.join(o[i:i+4]))
A=sys.argv[1:]
for a,n in zip(A[::2],A[1::2]): dis(int(a,16),int(n)); print()
