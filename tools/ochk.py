import sys; sys.path.insert(0,'scripts')
from ostr import *
tot=0
for i in range(len(L)):
    b=ov(i); base=0x80128fd0 if i in(0,1,2,3,4,5) else 0x8018880c
    S=strings(b); 
    w=np.frombuffer(b[:len(b)//4*4],'<u4'); P=set(int(v)-base for v in w if base<=v<base+len(b))
    H={};R={}; shared={}
    for k,v in enumerate(w):
        v=int(v);op=v>>26;rs=v>>21&31;rt=v>>16&31;im=v&0xffff;s=im-65536 if im>32767 else im
        if op==15:H[rt]=(im<<16,k)
        elif op in(9,13) and rs in H: a=(H[rs][0]+s)&0xffffffff; R.setdefault(a-base,[]).append(k*4); shared.setdefault(H[rs][1],set()).add(a-base)
    st={x[0] for x in S}; n=st-R.keys()-P; tot+=sum(x[1] for x in S)
    msh=sum(1 for v in shared.values() if len(v&st)>1)
    print(i,len(b),'n',len(S),'code',len(st&R.keys()),'data',len(st&P),'none',len(n),'multi-lui',msh,hex(S[0][0]) if S else '',hex(S[-1][0]) if S else '', [ (hex(o),s[:10]) for o,l,s in S if o in n][:3])
print(tot)
