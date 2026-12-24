# 액션 버전 조각 그림표: 해석·그리기.  spr4.py 출력.png 파일 표구획 그림구획 폭(바이트) [팔레트구획]
import sys;sys.path.insert(0,'scripts')
from pck_view import *
def parse(b):
    h=struct.unpack_from('<4I',b,0)
    F=[struct.unpack_from('<2H',b,i) for i in range(h[0],h[1],4)]; F=[struct.unpack_from('<2H',b,i) for i in range(16,h[0],4)] if h[0]>16 else F
    R=[struct.unpack_from('<2B4B8h',b,i) for i in range(h[1] if h[0]==16 else h[0],h[2]-21,22)]
    return h,F,R
def parse(b):   # 머리 4칸: 틀 목록, 조각 목록, 동작 목록, 동작 단계
    h=struct.unpack_from('<4I',b,0); F=[struct.unpack_from('<2H',b,i) for i in range(h[0],h[1],4)]
    return h,F,[struct.unpack_from('<2B4B8h',b,i) for i in range(h[1],h[2]-21,22)]
def draw(P,px,pl=None):
    X=[p[6] for p in P]+[p[8] for p in P]; Y=[p[7] for p in P]+[p[11] for p in P]; x0,y0=min(X),min(Y); W,H=max(X)-x0+1,max(Y)-y0+1
    im=np.zeros((min(H,300),min(W,400),3),np.uint8)
    for p in P:
        q,pg,u,v,w,h=p[:6]; w=w or 256; h=h or 256
        s=px[v:v+h,pg*128+u:pg*128+u+w]; dw,dh=abs(p[8]-p[6])+1,abs(p[11]-p[7])+1
        if s.size==0: continue
        s=s[np.arange(dh)*s.shape[0]//dh][:,np.arange(dw)*s.shape[1]//dw]
        c=pl[s] if pl is not None else np.stack([np.minimum(s.astype(int)*60,255).astype(np.uint8)]*3,-1)
        x,y=min(p[6],p[8])-x0,min(p[7],p[11])-y0; t=im[y:y+dh,x:x+dw]; m=s[:t.shape[0],:t.shape[1]]>0; t[m]=c[:t.shape[0],:t.shape[1]][m]
    return im
def sheet(n,a,g,w,pq=None,W=1500):
    h,F,R=parse(sec(n,a)); px=np.frombuffer(sec(g[0],g[1]),np.uint8).reshape(-1,w); pl=pal(sec(g[0],pq)) if pq is not None else None; I=[]
    seen=set()
    for i,(c,s) in enumerate(F):
        P=R[s:s+c]
        if P and str(P) not in seen: seen.add(str(P)); I.append((i,draw(P,px,pl)))
    x=y=m=0; at=[]
    for i,k in I:
        if x+k.shape[1]+24>W: x=0; y+=m+2; m=0
        at.append((x,y)); x+=max(k.shape[1],1)+26; m=max(m,k.shape[0],10)
    im=Image.new('RGB',(W,y+m),(70,0,90)); d=ImageDraw.Draw(im)
    for (i,k),(x,y) in zip(I,at): d.text((x,y),str(i),fill=(255,255,0)); im.paste(Image.fromarray(k),(x+22,y))
    return im
if __name__=='__main__':
    a=sys.argv; im=sheet(a[2],int(a[3]),(a[7] if len(a)>7 else a[2],int(a[4])),int(a[5]),int(a[6]) if len(a)>6 else None); print(im.size); im.save(a[1])
