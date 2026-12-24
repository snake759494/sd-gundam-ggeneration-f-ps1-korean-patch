# 무대 오버레이(8~121) 문자열 재구성
import sys,struct;sys.path.insert(0,'scripts')
from stage import scan,SB
from ostr import strings,ov
from tx import *
from charset import enc
from kset import load
from ovl import O,L
def slots(b,S):
    R={}
    for a in S:
        e=b.index(b'\0',a); r=e
        while r<len(b) and b[r]==0 and (r==e or r%4): r+=1
        R[a]=(e-a,r-a)
    return R
def hl(v): return (v+0x8000)>>16&0xffff,v&0xffff
def build(n,K,rep):
    b,S,out=scan(n); b=bytearray(b); SL=slots(b,[x[0] for x in out])
    lu={}
    for x in out:
        for r in x[3]: lu.setdefault(r[0],set()).add(x[0])
    new=[]
    for x in out:
        p,t,q=norm(x[2])
        if t not in K and any('ぁ'<=c<='ん' or 'ァ'<=c<='ヶ' or '一'<=c<='龥' for c in t): rep['미번역']+=[(n,hex(x[0]),t[:30])]
        z=(enc(p+denorm(K[t][1])+q) if t in K else x[2].encode('cp932'))+b'\0'; new.append((x[0],z,x[3]))
    free=[];todo={}
    for a,z,R in new:
        fix=any(len(lu[r[0]])>1 for r in R); room=SL[a][1]
        if fix and len(z)<=room or all(len(y)<=SL[c][1] for c,y,_ in new):
            b[a:a+room]=z.ljust(room,b'\0'); f=len(z)+1&~1
            if room>f: free.append([a+f,room-f])
        else: todo.setdefault((z,fix and hl(SB+a)[0]),[]).append((a,R)); free.append([a,room])
    free.sort(); m=[]
    for f in free:
        b[f[0]:f[0]+f[1]]=b'\0'*f[1]
        if m and m[-1][0]+m[-1][1]==f[0]: m[-1][1]+=f[1]
        else: m.append(f)
    for (z,hi),X in sorted(todo.items(),key=lambda x:-len(x[0][0])):
        ln=len(z); c=[f for f in m if f[1]>=ln and (hi is False or hl(SB+f[0])[0]==hi)]
        if not c: rep['자리 없음'].append((n,hex(X[0][0]),ln,hi)); continue
        f=min(c,key=lambda f:f[1]); p=f[0]; b[p:p+ln]=z; k=ln+1&~1; f[0]+=k; f[1]-=k
        h,l=hl(SB+p)
        for a,R in X:
            for r in R: struct.pack_into('<H',b,r[0],h); struct.pack_into('<H',b,r[1],l)
        rep['이동']+=1
    rep['문자열']+=len(out); return bytes(b)
if __name__=='__main__':
    from collections import defaultdict
    K=load(); rep=dict(미번역=[],**{'자리 없음':[],'이동':0,'문자열':0})
    A=range(8,122)
    if len(sys.argv)>1: A=range(int(sys.argv[1]),int(sys.argv[2]))
    for n in A:
        build(n,K,rep)
    print({k:(len(v),v[:12]) if isinstance(v,list) else v for k,v in rep.items()})
