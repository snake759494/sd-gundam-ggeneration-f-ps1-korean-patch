# 패치된 EXE 역어셈블(바뀐 곳 <<<): pdis.py 0x주소 개수 …
import sys,io,contextlib;sys.path.insert(0,'scripts')
from ana import E
import engine
with contextlib.redirect_stdout(io.StringIO()): e,end=engine.patch(E)
from capstone import *
md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS32); A=sys.argv[1:]
for a,n in zip(A[::2],A[1::2]):
    a=int(a,16); r=[]
    for p in range(a,a+4*int(n),4):
        o=E[p-0x80010000:][:4]; q=bytes(e[p-0x80010000:][:4]); t='?'
        for i in md.disasm(q,p): t='%s %s'%(i.mnemonic,i.op_str.replace('$','').replace('0x',''))
        r.append('%x %s%s'%(p&0xffffff,t,' <<<' if o!=q else ''))
    print(' | '.join(r)+'\n')
