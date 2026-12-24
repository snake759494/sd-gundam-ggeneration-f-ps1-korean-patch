# 디스크4 실행파일 역어셈블: dis4.py main|act 0x주소 개수 … (-r 0x주소: 호출/참조 찾기)
import sys,struct
from capstone import *
F={'main':'orig/4/SLPS_029.15','act':'orig/4/f/ACT_MAIN.EXE'}
b=open(F[sys.argv[1]],'rb').read()[2048:]; W=struct.unpack('<%dI'%(len(b)//4),b); md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS32); A=sys.argv[2:]
if A[0]=='-r':
    for t in A[1:]:
        t=int(t,16); j=0x0c000000|(t&0xfffffff)>>2; h=((t+0x8000)>>16); l=t&0xffff; r=[]
        for i,w in enumerate(W):
            if w==j: r.append('jal@%x'%(0x80010000+i*4))
            elif w==t: r.append('ptr@%x'%(0x80010000+i*4))
            elif w>>26 in(9,8,13,35,37,33,36,32,43,41,40) and w&0xffff==l:
                rs=(w>>21)&31
                if any(W[k]>>26==15 and W[k]&0xffff==h and (W[k]>>16)&31==rs for k in range(max(0,i-12),i)): r.append('ref@%x'%(0x80010000+i*4))
        print(hex(t),r)
else:
    for a,n in zip(A[::2],A[1::2]):
        a=int(a,16); r=[]
        for p in range(a,a+4*int(n),4):
            t='?'
            for i in md.disasm(b[p-0x80010000:][:4],p): t='%s %s'%(i.mnemonic,i.op_str.replace('$','').replace('0x',''))
            r.append('%x %s'%(p&0xffffff,t))
        print(' | '.join(r)+'\n')
