# 오버레이 역어셈블: dov.py 번호 기준주소 r 문자열오프셋… (참조 찾기) | d 주소 개수
import sys,struct;sys.path.insert(0,'scripts')
from ovl import L,O
import numpy as np
n,B=int(sys.argv[1]),int(sys.argv[2],16); b=O[L[n][0]*2048:][:L[n][1]]; w=np.frombuffer(b[:len(b)//4*4],'<u4').tolist()
if sys.argv[3]=='r':
    for q in sys.argv[4:]:
        a=(B+int(q,16)) if int(q,16)<0x80000000 else int(q,16); r=[hex(B+4*k) for k,v in enumerate(w) if v==a]
        lo=a&0xffff; hi=(a+0x8000)>>16&0xffff
        for k,v in enumerate(w):
            if v&0xffff==lo and v>>26 in(9,32,33,35,36,37,40,41,43) and any(w[j]&0xffff==hi and w[j]>>26==15 for j in range(max(0,k-12),k)): r.append('c'+hex(B+4*k))
        print(q,r[:12])
else:
    from capstone import *
    md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS32); a=int(sys.argv[4],16); o=[]
    for k in range(int(sys.argv[5])):
        for i in md.disasm(b[a-B+4*k:][:4],a+4*k): o.append(('%x %s %s'%(i.address&0xffffff,i.mnemonic,i.op_str)).replace('$','').replace('0x',''))
    for i in range(0,len(o),4): print(' | '.join(o[i:i+4]))
