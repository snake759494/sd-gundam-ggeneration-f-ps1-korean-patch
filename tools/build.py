# 디스크 1~3 이미지 생성: python -X utf8 scripts/build.py [-n] 1 [2 3]   (-n: build.pkl 재사용)
import sys,os,pickle,struct,shutil,time;sys.path.insert(0,'scripts')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
SRC='../SD Gundam - GGeneration-F (Japan) (Disc %d) (Track %d).bin'
OUT='../SD Gundam - GGeneration-F (Japan) (Disc %d) (Track %d) [KR].bin'
def j_data():
    import bdata; R=bdata.build()
    try:
        import bimg; R.update(bimg.build(R))
    except ImportError: print('그림 없음')
    return R,bdata.REP,bdata.FILES
def j_ui():
    import bui; U=bui.build(); return U,bui.REP
def j_stage(a,b):
    import bstage; from kset import load
    K=load(); rep={'미번역':[],'자리 없음':[],'이동':0,'문자열':0}
    return {n:bstage.build(n,K,rep) for n in range(a,b)},rep
def make():
    from files import F,data
    from ovl import O,L
    with ProcessPoolExecutor(5) as p:
        A=p.submit(j_data);B=p.submit(j_ui);S=[p.submit(j_stage,*x) for x in((8,50),(50,87),(87,122))]
        R,r1,R0=A.result();U,r2=B.result();S=[x.result() for x in S]
    D=bytearray(data())
    for n,b in R.items():
        s,c,_=F[n]; assert len(b)==c*2048,(n,len(b),c*2048); D[s*2048:s*2048+len(b)]=b
    V=bytearray(O); e=bytearray(open('orig/1/SLPS_029.00','rb').read()); e[0x800:]=U.pop(-1)
    for n,(sec,k,b) in R0.items():
        q=0x800+0xc04+4*F[n][2]; assert struct.unpack_from('<I',e,q)[0]==F[n][0]|F[n][1]<<20; struct.pack_into('<I',e,q,sec|k<<20)
        if b: D[sec*2048:sec*2048+len(b)]=b
    for u,r in S: U.update(u); print({k:(v if not isinstance(v,list) else v[:9]) for k,v in r.items()})
    for i,b in U.items():
        s,n=L[i]; assert len(b)==n; V[s*2048:s*2048+n]=b
    from charset import enc   # 쪽 나눔 기호가 달라 추출에서 빠졌던 한 줄(아무로의 스위트 워터 대사)
    a=0x306914; z=a+bytes(V[a:a+200]).index(b'\0'); assert bytes(V[a:a+4])=='スウ'.encode('cp932')
    k=enc('스위트 워터를$n네오지온의 영토로$n승인시켜서$w(16)………$w(2)')+b'\xa1$k'; assert len(k)<=z-a; V[a:z]=k.ljust(z-a,b'\0')
    # 번역할 글자가 없어 원문 그대로인 "………。" 류: 일본식 마침표만 온점으로
    import re; t=enc('.'); assert len(t)==2; x=0
    G=rb'(?:\x81[\x63\x44\x48\x49\x5b\x60]|\$w\(\d+\))'
    for i in range(8,122):
        s,n=L[i]; b=bytes(V[s*2048:s*2048+n]); y=re.sub(rb'((?:'+G+rb')+)\x81\x42(?=(?:\$[kd])+\0)',lambda m:m[1]+t,b); assert len(y)==n; x+=sum(p!=q for p,q in zip(b,y))//2; V[s*2048:s*2048+n]=y
    print('마침표',x)
    print([x for x in r1 if x[0]!='이름 미번역'],r2)
    pickle.dump((bytes(D),bytes(V),bytes(e)),open('build.pkl','wb'))
def patch(d,files):
    """files: {디스크 안 이름: 새 바이트}. 원본과 다른 섹터만 기록"""
    from iso import Disc
    from cdsec import _fast,_E,_F,_B
    src=SRC%(d,1) if d<4 else SRC%(d,1)
    src=src if os.path.exists(src) else src.replace('(Disc 4)','(Disc 4) (Premium Disc)')
    o=src.replace('.bin',' [KR].bin'); L='orig/w%d.pkl'%d; old=set()
    if os.path.exists(o) and os.path.getsize(o)==os.path.getsize(src) and os.path.exists(L): old=pickle.load(open(L,'rb'))
    else:
        if os.path.exists(L): os.remove(L)
        shutil.copyfile(src,o)
    X=Disc(src); f=open(src,'rb'); g=open(o,'r+b'); W={}
    for k,b in files.items():
        l,s=X.files[k]; assert s==len(b),(k,s,len(b)); n=(s+2047)//2048
        q=np.frombuffer(b.ljust(n*2048,b'\0'),np.uint8).reshape(n,2048)
        for p in range(0,n,20000):
            f.seek((l+p)*2352); m=min(20000,n-p); a=np.frombuffer(f.read(m*2352),np.uint8).reshape(m,2352)
            for i in np.nonzero((a[:,24:2072]!=q[p:p+m]).any(1))[0]:
                w=a[i].astype(np.int64); assert not w[18]&0x20; w[24:2072]=q[p+i]; _fast(w,_E,_F,_B); W[l+p+int(i)]=w.astype(np.uint8).tobytes()
    for (dd,l),b in (pickle.load(open('orig/mvk.pkl','rb')) if os.path.exists('orig/mvk.pkl') else {}).items():
        if dd==d: f.seek(l*2352); w=np.frombuffer(f.read(2352),np.uint8).astype(np.int64); assert not w[18]&0x24 and w[24]==0x60; w[24:2072]=np.frombuffer(b,np.uint8); _fast(w,_E,_F,_B); W[l]=w.astype(np.uint8).tobytes()
    pickle.dump(old|set(W),open(L,'wb'))
    for l in sorted(old-set(W)): f.seek(l*2352); g.seek(l*2352); g.write(f.read(2352))
    for l in sorted(W): g.seek(l*2352); g.write(W[l])
    pickle.dump(set(W),open(L,'wb'))
    cue=src.replace(' (Track 1).bin',''); t=open(cue+'.cue').read().replace('(Track 1).bin','(Track 1) [KR].bin'); open(cue+' [KR].cue','w').write(t)
    print('디스크',d,'변경 섹터',len(W))
def disc(d):
    from iso import Disc
    D,V,e=pickle.load(open('build.pkl','rb')); X=Disc(SRC%(d,1)); F={}
    for k in X.files:
        if k.endswith('DATA.BIN'): F[k]=D
        elif k.endswith('OVL.BIN'): F[k]=V
        elif k.startswith('SLPS'): F[k]=e
    patch(d,F)
if __name__=='__main__':
    t=time.time()
    if '-n' not in sys.argv: make(); print('재구성 %.0f초'%(time.time()-t))
    for d in sys.argv[1:]:
        if d.isdigit(): disc(int(d))
    print('%.0f초'%(time.time()-t))
