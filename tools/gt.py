# 그림 글자 그리기 공용
import sys;sys.path.insert(0,'scripts')
import numpy as np,tim
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
from tv import load
FD={'L':'NanumSquareNeo-aLt','R':'NanumSquareNeo-bRg','B':'NanumSquareNeo-cBd','E':'NanumSquareNeo-dEb','H':'NanumSquareNeo-eHv','SL':'SeoulHangangL','SM':'SeoulHangangM','SB':'SeoulHangangB','SE':'SeoulHangangEB','G11':'Galmuri11','G9':'Galmuri9'}
import glob
S=8
@lru_cache(None)
def fnt(f,h):
    p=[x for x in glob.glob('fonts/*') if FD[f] in x][0]; F=ImageFont.truetype(p,200); b=F.getbbox('한글')
    return ImageFont.truetype(p,round(200*h*S/(b[3]-b[1])))
def cov(text,f,h,maxw=None,slant=0,stroke=0,track=0,wide=1.0):
    """글자 덮임(0~1) 배열과 획 바깥선 덮임. 높이는 '한글' 기준 h 픽셀. 반환 배열은 글자 틀 여백 3"""
    F=fnt(f,h); b=F.getbbox('한글'); m=4*S; adv=[F.getlength(c)+track*S for c in text]; w=int(sum(adv))+2*m
    H=round((h+8)*S); im=Image.new('L',(w,H),0); d=ImageDraw.Draw(im); st=Image.new('L',(w,H),0); e=ImageDraw.Draw(st); x=m
    for c,a in zip(text,adv):
        d.text((x,m-b[1]),c,font=F,fill=255)
        if stroke: e.text((x,m-b[1]),c,font=F,fill=255,stroke_width=round(stroke*S),stroke_fill=255)
        x+=a
    if slant:
        T=(1,slant,-slant*H/2,0,1,0); im=im.transform(im.size,Image.AFFINE,T,Image.BICUBIC); st=st.transform(im.size,Image.AFFINE,T,Image.BICUBIC)
    bb=(st if stroke else im).getbbox(); im=im.crop((bb[0],0,bb[2],H)); st=st.crop((bb[0],0,bb[2],H)); w=bb[2]-bb[0]
    pw=max(1,round(w*wide/S)); 
    if maxw and pw>maxw: pw=maxw
    q=lambda i:np.asarray(i.resize((pw,H//S),Image.BOX if pw*S==w else Image.LANCZOS),float)/255
    return q(im),q(st),4   # 4 = 글자 윗변까지의 여백 줄
def ramp(b,t,k=0,lo=1):
    P=[tim.rgb(v) for v in tim.pal(b,t,k)]; return np.array([sum(p)/3 for p in P])
def quant(L,R,use):
    """밝기 배열 → 가장 가까운 팔레트 번호(use 안에서)"""
    use=np.array(use); return use[np.abs(L[...,None]-R[use]).argmin(-1)]
def bbox(a,bg=0):
    y,x=np.nonzero(a!=bg); return (int(x.min()),int(y.min()),int(x.max())+1,int(y.max())+1) if len(x) else None
def paste(a,q,cx,top,clip=None):
    h,w=q.shape; x=round(cx-w/2); x=max(0,min(a.shape[1]-w,x)); y=top
    for j in range(h):
        if 0<=y+j<a.shape[0]:
            r=a[y+j,x:x+w]; r[q[j]>0]=q[j][q[j]>0]
