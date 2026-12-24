# 무대 오버레이(8~121) 대사 추출: 코드 참조와 화자
import sys; sys.path.insert(0,'scripts')
from ostr import *
from collections import Counter
SB=0x8018880c
def scan(n):
    """[(문자열 오프셋,길이,문자열,[(lui위치,addiu위치)],화자코드)] 코드순"""
    b=ov(n); S={x[0]:x for x in strings(b)}
    w=np.frombuffer(b[:len(b)//4*4],'<u4').tolist(); H={}; R={}; fn={}; regs={}; spk=None; order=[]
    for k,v in enumerate(w):
        op=v>>26;rs=v>>21&31;rt=v>>16&31;im=v&0xffff;s=im-65536 if im>32767 else im
        # 화자: jal 0x8015d2e4 의 지연슬롯 addiu a1,zero,N
        if v==0x0c000000|(0x8015d2e4>>2&0x3ffffff):
            d=w[k+1]
            if d>>16==0x2405: spk=d&0xffff
            elif regs.get(5) is not None: spk=regs[5]
        if op==15: H[rt]=(im<<16,k)
        elif op==9 and rs==0: regs[rt]=im; H.pop(rt,None)
        elif op==9 and rs in H:
            a=(H[rs][0]+s)-SB
            if a in S:
                if a not in R: order.append(a); f=None
                R.setdefault(a,[]).append((H[rs][1]*4,k*4,spk))
            H.pop(rt,None) if rt!=rs else H.pop(rs)
    # 호출 함수
    out=[]
    for a in order:
        k=R[a][0][1]//4; f=None
        for q in range(k-2,k+6):
            if w[q]>>26==3: f=(w[q]&0x3ffffff)<<2|0x80000000; 
            if f and q>=k-1: break
        out.append((*S[a],R[a],R[a][0][2],f))
    return b,S,out
if __name__=='__main__':
    L=Counter();N=Counter();C=Counter();F=Counter();tot=0;U=set()
    ex={}
    for n in range(8,122):
        b,S,o=scan(n); 
        miss=[x for x in S.values() if x[0] not in {y[0] for y in o} and ('$k' in x[2] or len(x[2])>8)]
        if miss: print(n,'미참조',miss[:5])
        for x in o:
            s=x[2]; F[x[5]]+=1; U.add(s); tot+=1
            for c in re.findall(r'\$[a-z@](?:\(\d+\))?',s): C[c]+=1
            t=re.sub(r'\$[a-mo-z](\(\d+\))?','',s); q=t.split('$n')
            f=hex(x[5] or 0)
            m=max(map(len,q)); L[f,m]+=1; N[f,len(q)]+=1; ex.setdefault((f,m),s); ex.setdefault((f,'n',len(q)),s)
    print(tot,len(U),sum(map(len,U))); print(F); print(C.most_common(60)); print(sorted(L.items())); print(sorted(N.items()))
    for k,v in ex.items():
        if k[1]=='n' and k[2]>3 or k[1]!='n' and k[1]>12: print(k,repr(v))
