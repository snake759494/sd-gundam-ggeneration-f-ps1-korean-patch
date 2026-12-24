import sys; sys.path.insert(0,'scripts')
from ovl import L,O
import struct,re,numpy as np
BASE1=0x80128fd0
def ov(i): s,n=L[i]; return O[s*2048:s*2048+n]
lead=lambda c:0x81<=c<=0x9f or 0xe0<=c<=0xea
def strings(b):
    """NUL 종료, 4바이트 정렬로 시작하는 SJIS 문자열"""
    r=[];i=4
    while i<len(b):
        j=i;ok=True;k=0;jp=0
        while j<len(b) and b[j]:
            c=b[j]
            if lead(c) and j+1<len(b) and (0x40<=b[j+1]<=0xfc) and b[j+1]!=0x7f: j+=2;jp+=1
            elif 0x20<=c<0x7f or c==10: j+=1
            else: ok=False;break
        if ok and j>i and jp>0 and j<len(b):
            try: s=b[i:j].decode('cp932'); r.append((i,j-i,s)); i=(j+4)&~3; continue
            except UnicodeDecodeError: pass
        i+=4
    return r
if __name__=='__main__':
    i=int(sys.argv[1]); b=ov(i); S=strings(b); print(len(b),len(S),sum(x[1] for x in S))
    base=int(sys.argv[2],16)
    w=np.frombuffer(b[:len(b)//4*4],'<u4'); P={}
    for k,v in enumerate(w):
        if base<=v<base+len(b): P.setdefault(int(v)-base,[]).append(k*4)
    st={x[0] for x in S}
    print('data ptr',len(P),'strings with ptr',len(st&P.keys()))
    # lui/addiu
    H={};R={}
    for k,v in enumerate(w):
        v=int(v);op=v>>26;rs=v>>21&31;rt=v>>16&31;im=v&0xffff;s=im-65536 if im>32767 else im
        if op==15:H[rt]=im<<16
        elif op in(9,13) and rs in H: a=(H[rs]+s)&0xffffffff; R.setdefault(a-base,[]).append(k*4)
    print('code ref',len(st&R.keys()),'none',len(st-R.keys()-P.keys()))
    for o,l,s in S[:12]: print(hex(o),repr(s),P.get(o),R.get(o))
    print([ (hex(o),s) for o,l,s in S if o not in P and o not in R][:20])
    print('문자열 구간',hex(S[0][0]),hex(S[-1][0]))
