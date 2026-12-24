# 최소 MIPS I 조립기(숫자 라벨 Nf/Nb, 지연 슬롯은 직접 씀)
import re,struct
RN={n:i for i,n in enumerate('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split())}
R3=dict(addu=0x21,subu=0x23,**{'and':0x24,'or':0x25,'xor':0x26},slt=0x2a,sltu=0x2b)
SV=dict(sllv=4,srlv=6,srav=7); SH=dict(sll=0,srl=2,sra=3)
IM=dict(addiu=9,slti=10,sltiu=11,andi=12,ori=13,xori=14)
LS=dict(lb=32,lh=33,lwl=34,lw=35,lbu=36,lhu=37,lwr=38,sb=40,sh=41,swl=42,sw=43,swr=46)
def asm(s,a):
    I=[];lab=[]
    for l in s.split('\n'):
        l=l.split('#')[0].strip(); m=re.match(r'(\d):\s*(.*)',l)
        if m: lab.append((m[1],len(I))); l=m[2]
        if l: I.append(l)
    o=[]
    for k,l in enumerate(I):
        q=l.split(None,1); op=q[0]; A=[x.strip() for x in q[1].split(',')] if len(q)>1 else []
        r=lambda x: RN[x.lstrip('$')]
        n=lambda x: int(x,0)
        def tgt(x):
            m=re.fullmatch(r'(\d)([fb])',x)
            if not m: return n(x)
            c=[p for z,p in lab if z==m[1] and (p>k if m[2]=='f' else p<=k)]
            return a+4*(c[0] if m[2]=='f' else c[-1])
        def rel(x): 
            d=(tgt(x)-(a+4*k+4))//4; assert -32768<=d<32768; return d&0xffff
        def imm(x,sg=True):
            v=n(x); assert (-32768<=v<32768) if sg else 0<=v<65536,l; return v&0xffff
        if op=='nop': w=0
        elif op=='move': w=r(A[1])<<21|r(A[0])<<11|0x21
        elif op in R3: w=r(A[1])<<21|r(A[2])<<16|r(A[0])<<11|R3[op]
        elif op in SV: w=r(A[2])<<21|r(A[1])<<16|r(A[0])<<11|SV[op]
        elif op in SH: w=r(A[1])<<16|r(A[0])<<11|n(A[2])<<6|SH[op]
        elif op in IM: w=IM[op]<<26|r(A[1])<<21|r(A[0])<<16|imm(A[2],op in('addiu','slti','sltiu'))
        elif op=='lui': w=15<<26|r(A[0])<<16|imm(A[1],False)
        elif op in LS:
            m=re.fullmatch(r'(.*)\((.*)\)',A[1]); w=LS[op]<<26|r(m[2])<<21|r(A[0])<<16|imm(m[1])
        elif op in('j','jal'): w=(2 if op=='j' else 3)<<26|(tgt(A[0])>>2&0x3ffffff)
        elif op=='jr': w=r(A[0])<<21|8
        elif op in('beq','bne'): w=(4 if op=='beq' else 5)<<26|r(A[0])<<21|r(A[1])<<16|rel(A[2])
        elif op in('beqz','bnez'): w=(4 if op=='beqz' else 5)<<26|r(A[0])<<21|rel(A[1])
        elif op=='b': w=4<<26|rel(A[0])
        elif op in('bltz','bgez'): w=1<<26|r(A[0])<<21|(op=='bgez')<<16|rel(A[1])
        elif op in('blez','bgtz'): w=(6 if op=='blez' else 7)<<26|r(A[0])<<21|rel(A[1])
        elif op=='multu': w=r(A[0])<<21|r(A[1])<<16|0x19
        elif op=='mult': w=r(A[0])<<21|r(A[1])<<16|0x18
        elif op=='mflo': w=r(A[0])<<11|0x12
        elif op=='mfhi': w=r(A[0])<<11|0x10
        else: raise ValueError(l)
        o.append(w)
    # 적재 지연 검사(순차 실행만)
    for k in range(len(o)-1):
        v,x=o[k],o[k+1]
        if v>>26 in(32,33,35,36,37) :
            t=v>>16&31; op=x>>26; rs=x>>21&31; rt=x>>16&31
            use={rs}|({rt} if op in(0,4,5) or op>=40 else set())
            if op in(2,3,15): use=set()
            if x and t in use: print('적재 지연 위반:',I[k],'/',I[k+1])
    return struct.pack('<%dI'%len(o),*o)
