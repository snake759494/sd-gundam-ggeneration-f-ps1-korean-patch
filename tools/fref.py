# 오버레이 문자열 참조 찾기·역어셈블: fref.py ovl 오프셋… / fref.py ovl @주소 개수
import sys,struct;sys.path.insert(0,'scripts')
from ovl import O,L
from capstone import *
k=int(sys.argv[1]); s,z=L[k]; b=O[s*2048:s*2048+z]; base=0x80128fd0 if k<6 else 0x8018880c
md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS32)
def dis(a,n):
    for q in range(n):
        p=a+4*q
        for i in md.disasm(b[p-base:p-base+4],p): print('%x %s %s'%(p,i.mnemonic,i.op_str.replace('$','').replace('0x','')))
if sys.argv[2][0]=='@': dis(int(sys.argv[2][1:],16),int(sys.argv[3]))
else:
    from refs import refs
    T={int(x,16) for x in sys.argv[2:]}
    for a,r in refs(b,base,T).items(): print(hex(a),hex(base+a),[(x[0],*[hex(base+y) if isinstance(y,int) else y for y in x[1:]]) for x in r])
