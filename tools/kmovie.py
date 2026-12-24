# 동영상 자막: kmovie.py → orig/mvk.pkl {(디스크,이미지 섹터): 2048바이트}; -v 이름 초 …: 미리보기
import sys,struct,pickle,os;sys.path.insert(0,'scripts')
import numpy as np, mcodec
from PIL import Image,ImageDraw,ImageFont
from iso import Disc
from mv import SRC,ALL
from mvsub import SUB
import glob
from mvsub4 import SUB4
SRC4=glob.glob('../*(Disc 4) (Premium Disc) (Track 1).bin')[0]
FN='fonts/NanumSquareNeo-cBd.ttf'
class Mov:
    def __init__(s,d,n,path=None,name=None):
        s.n=n; s.band=[]; D=Disc(path or SRC%d); s.l,z=D.files[name or 'MOVIE/%s.STR'%n]; s.D=D; k=(z+2047)//2048; s.fr={}; s.S={}
        for i in range(0,k,1000):
            b=D.raw(s.l+i,min(1000,k-i))
            for j in range(len(b)//2352):
                r=b[j*2352:j*2352+2352]
                if r[18]&4 or r[24:26]!=b'\x60\x01': continue
                h=struct.unpack_from('<HHHHIIHH',r,24); s.fr.setdefault(h[4],{})[h[2]]=i+j; s.w,s.h=h[6],h[7]
        f=sorted(s.fr); s.fps=round(len(f)*150/(max(s.fr[f[-1]].values())-min(s.fr[f[0]].values())+1))
    def frame(s,k):
        L=[s.fr[k][c] for c in sorted(s.fr[k])]; R=[s.D.raw(s.l+i) for i in L]; d=b''.join(r[56:2072] for r in R); q=struct.unpack_from('<H',d,4)[0]; W,H=(s.w+15)//16*16,(s.h+15)//16*16
        co,p=mcodec.dec(d[8:],W*H//256); return L,R,q,co,W,H,p
LAD=((63,63),(44,63),(34,63),(27,45),(21,45),(17,32),(13,32),(10,24),(8,18),(8,13),(6,9),(6,6),(6,4))
def layer(lines,w,h,size=14,bot=6,cx=None,fn=FN):
    """(글자, 외곽선) 알파: 화면 아래에서 bot 픽셀 위까지"""
    K=4; f=ImageFont.truetype(fn,size*K); r=[]
    for st in(0,5):
        im=Image.new('L',(w*K,h*K)); d=ImageDraw.Draw(im)
        for i,t in enumerate(lines):
            y=h-bot-(len(lines)-i)*(size+3); tw=f.getlength(t); assert tw<=(w-8)*K,(t,tw/K); d.text(((cx or w/2)*K-tw/2,y*K),t,font=f,fill=255,stroke_width=st)
        r.append(np.asarray(im.resize((w,h),Image.BOX),float)/255)
    return r
def comp(img,la,al):
    a,o=la; o=(np.maximum(a,o)*al)[...,None]; a=(a*al)[...,None]; return (img*(1-o))*(1-a)+248*a
def emit(L,R,q,co,W,H,img,old):
    r=H//16; ch=(np.abs(img-old).max(2)>1).reshape(r,16,W//16,16).any((1,3)); S=sorted(x*r+y for y,x in zip(*np.nonzero(ch)))
    if not S: return []
    cap=len(L)*2016; co=co.copy(); co[S]=mcodec.fwd(img,q,S); lim=np.zeros(len(co),np.int64)
    for cut,mx in LAD:
        lim[:]=cut; lim[S]=mx; body,n=mcodec.enc(co,lim)
        if body is not None and len(body)+8<=cap: break
    else: raise SystemExit('초과')
    hd=struct.pack('<HHHH',((n+1)//2+31)//32*32,0x3800,q,2); dat=hd+body; tot=(len(dat)+3)//4*4; dat+=bytes(cap-len(dat)); out=[]
    for c,(i,s) in enumerate(zip(L,R)):
        h=bytearray(s[24:56]); struct.pack_into('<I',h,12,tot); h[20:28]=hd; out.append((i,bytes(h)+dat[c*2016:c*2016+2016]))
    return out,cut
def d4(m): return m.h==240
def BAND(m,a): return m.n in('GGG03','GGG04','GGG05') and 8.7<a<12.8 # 원본 특전 문구 자리(검은 여백)
def base(m,k,img):
    if any(a<=k<=b for a,b in m.band): img=img.copy(); img[200:222,:m.w]=0
    return img
def wrap(t,w):
    f=ImageFont.truetype(FN,40); r=['']
    for x in t.split(' '):
        q=(r[-1]+' '+x).strip()
        if f.getlength(q)<=(w-8)*4: r[-1]=q
        else: r.append(x)
    return r
def cues(m,C):
    J={}
    for a,b,*t in C:
        if m.w<200: la=layer(wrap(' '.join(t),m.w),m.w,m.h,10,4)
        else: la=layer(t,m.w,m.h,14 if len(t[0])<40 else 13,18 if d4(m) else 6); m.band=m.band+[(round(a*m.fps)+1,round(b*m.fps)+1)] if BAND(m,a) else m.band
        A,B=round(a*m.fps)+1,round(b*m.fps)+1; e=m.fps/5
        for k in range(A,B+1):
            if k in m.fr: J[k]=(la,min(1,(k-A+1)/e,(B-k+1)/e))
    return J
def movie(x):
    d,n=x; O={}; low=0
    if d==4: m=Mov(4,n,SRC4,'MENU/MOVIE/%s.STR'%n); J=cues(m,SUB4[n])
    else: m=Mov(d,n); J=cues(m,SUB[n])
    for k,(la,al) in J.items():
        L,R,q,co,W,H,p=m.frame(k); assert p>0; old=mcodec.rgb(co,q,W,H); img=old.copy(); img[:m.h,:m.w]=comp(base(m,k,old[:m.h,:m.w]),la,al); r=emit(L,R,q,co,W,H,img,old)
        if r:
            low+=r[1]<21
            for i,b in r[0]: O[d,m.l+i]=b
    print(d,n,'장면',len(J),'배경 줄임',low,'섹터',len(O),flush=True); return O
if __name__=='__main__':
    jobs=[(d,n) for d in ALL for n in SUB if 'MOVIE/%s.STR'%n in Disc(SRC%d).files]
    if '-4' in sys.argv:
        O={}; K=sys.argv[sys.argv.index('-4')+1:]; P='orig/mvk4.pkl'
        if K:
            O=pickle.load(open(P,'rb')); X4=Disc(SRC4)
            for n in K:
                l,z=X4.files['MENU/MOVIE/%s.STR'%n]; O={k:v for k,v in O.items() if not l<=(k[1] if isinstance(k,tuple) else k)<l+(z+2047)//2048}
            O={(4,k):v for k,v in O.items()}
        for n in K or SUB4: O.update(movie((4,n)))
        pickle.dump({s:b for (d,s),b in O.items()},open('orig/mvk4.pkl','wb')); print('합계',len(O))
    elif len(sys.argv)>1:
        n=sys.argv[2]; T=[]
        if n in SUB4: m=Mov(4,n,SRC4,'MENU/MOVIE/%s.STR'%n); J=cues(m,SUB4[n])
        else: m=Mov(next(d for d,x in jobs if x==n),n); J=cues(m,SUB[n])
        for s in sys.argv[3:]:
            k=int(float(s)*m.fps)+1; L,R,q,co,W,H,p=m.frame(k); old=mcodec.rgb(co,q,W,H); img=old.copy()
            if k in J:
                img[:m.h,:m.w]=comp(base(m,k,old[:m.h,:m.w]),*J[k]); r=emit(L,R,q,co,W,H,img,old)
                if r: b=b''.join(x[1][32:] for x in r[0]); img=mcodec.rgb(mcodec.dec(b[8:],W*H//256)[0],q,W,H)
            T.append(img[:m.h].astype(np.uint8))
        Image.fromarray(np.vstack([np.hstack(T[i:i+3]+[T[0]*0]*(3-len(T[i:i+3]))) for i in range(0,len(T),3)])).save('orig/v1.png')
    else:
        O={}
        for j in jobs: O.update(movie(j))
        pickle.dump(O,open('orig/mvk.pkl','wb')); print('합계',len(O))
