# 액션 버전 ORIGINAL MS 해설 6쪽(640x480, 15비트 TIM 네 장)
import sys;sys.path.insert(0,'scripts')
from pak4 import *
import numpy as np
from PIL import Image,ImageDraw,ImageFont
def page(n):
    a=np.zeros((480,640),np.uint16)
    for k,(x,y) in zip('ABCD',((0,0),(320,0),(0,240),(320,240))): a[y:y+240,x:x+320]=np.frombuffer(get(idx('\\MSDAT%d%sF.TIM'%(n,k))),'<u2',76800,20).reshape(240,320)
    return a
def rgb(a): return np.stack([(a>>s&31).astype(np.uint8)*8 for s in(0,5,10)],-1)
TX={1:('그롬린',385,['일년전쟁 말기에','지온군이 계획한','중모빌아머.',' 예정대로라면 당시','존재한 모든 기동','병기를 능가하는','성능이 될 터였으나','계획만으로','끝나고 말았다.']),
2:('돔 그로스바일',385,['일년전쟁 말기에','지온군이 개발한','릭 돔의 바리에이션','기체.',' 개발이 끝나기 전에','종전을 맞이했다.',' 그로스바일이란','독일어로','‘큰 도끼’를 뜻한다.']),
3:('돔 바인니히츠',457,['그로스바일과','같은 시기에','개발된','기체이다.','바인니히츠란','독일어로','‘다리 없음’을','뜻한다.']),
4:('Ez8 하이모빌리티 커스텀',385,['시로 아마다가','애용하는 Ez8을','우주용으로 개수한','기체.',' 화력, 방어력 등에','난점이 있지만','기동력만큼은','매우 높다.']),
5:('Ez8 헤비암드 커스텀',385,['시로 아마다가','애용하는 Ez8을','우주용으로 개수한','기체.',' 기동력, 방어력 등에','난점이 있지만','살라미스급 순양함의','주포를 2문 장비해','화력은 매우 높다.']),
6:('NT 시험용 짐 “저글러”',385,['연방군이 지온군의','사이코뮤 병기를','모방하기 위해','개발한 기체.',' 사이코뮤 기술이','없는 채로 개발했기','때문에 이름뿐인','NT 전용기가 되고 만','기체이다.'])}
F0=lambda s:ImageFont.truetype('fonts/NanumSquareNeo-cBd.ttf',s)
def blur(a,r):
    for ax in(0,1):
        p=np.pad(a,[(r+1,r) if i==ax else (0,0) for i in range(a.ndim)]).cumsum(ax); a=np.take(p,range(2*r+1,p.shape[ax]),ax)-np.take(p,range(0,p.shape[ax]-2*r-1),ax)
    return a
def low(q,ok,r=9):
    w=ok.astype(float); s=q*w[...,None]
    for _ in range(2): s=blur(s,r); w=blur(w,r)
    return s/np.maximum(w,1e-6)[...,None]
def erase(q,noise):
    """밝은 글자와 오른쪽 아래 그늘을 지우고 넓은 명암+판 무늬로 메움"""
    L=q.mean(2); m0=low(q,np.ones(L.shape,bool),20).mean(2); t=L>125; d=np.zeros(t.shape,bool); H,W=t.shape
    for y in range(-3,6):
        for x in range(-3,6): d[max(0,y):H+min(0,y),max(0,x):W+min(0,x)]|=t[max(0,-y):H-max(0,y),max(0,-x):W-max(0,x)]
    b=low(q,~d); n=np.tile(np.concatenate([noise,noise[::-1]]),(H//(2*noise.shape[0])+1,1,1))[:H]; n=np.concatenate([n,n[:,::-1],n],1)[:,:W]
    o=q.copy(); o[d]=(b+n)[d]; return o
def text(q,t,x,y,size,limit,step=0):
    """글자 위쪽 y, 흰 글자 + (2,2) 검은 그늘. 넘치면 가로로만 줄임"""
    f=F0(size*4); w=int(f.getlength(t))+16; im=Image.new('L',(w,size*8)); ImageDraw.Draw(im).text((0,size),t,font=f,fill=255); W=min(limit,round(w/4))
    if w/4>limit+3: print('  줄임',t,round(w/4),limit)
    c=np.asarray(im.resize((W,size*2),Image.BOX),float)/255; s=np.zeros(c.shape); s[2:,2:]=c[:-2,:-2]; s[1:,1:]=np.maximum(s[1:,1:],c[:-1,:-1]); y-=size//4
    R=q[y:y+c.shape[0],x:x+W]; c=c[:R.shape[0],:R.shape[1],None]; s=s[:R.shape[0],:R.shape[1],None]; R[:]=(R*(1-s)+4*s)*(1-c)+246*c
def allms():
    z=rgb(page(4)).astype(float)[318:400,372:630]; noise=z-low(z,np.ones(z.shape[:2],bool)); O={}
    for n,(name,x,body) in TX.items():
        a=page(n); q=rgb(a).astype(float); old=q.copy()
        for x0,y0,x1,y1 in((326,36,636,92),(x-10,118,640,396)): q[y0:y1,x0:x1]=erase(q[y0:y1,x0:x1],noise)
        text(q,name,336,50,30,272)
        for i,t in enumerate(body): text(q,t,x+(8 if t[0]==' ' else 0),130+29*i,24,608-x)
        v=np.clip(np.floor(q/8+np.random.default_rng(n).random(q.shape[:2])[...,None]),0,31).astype(np.uint16); c=np.abs(q-old).max(2)>0
        r=v[...,0]|v[...,1]<<5|v[...,2]<<10; r[r==0]=0x8000; a=np.where(c,r|(a&0x8000),a).astype('<u2')
        for k,(X,Y) in zip('ABCD',((0,0),(320,0),(0,240),(320,240))):
            i=idx('\\MSDAT%d%sF.TIM'%(n,k)); b=bytearray(get(i)); b[20:20+153600]=a[Y:Y+240,X:X+320].tobytes(); O['MSDAT%d%sF.TIM'%(n,k)]=bytes(b)
        O[n]=a
    return O
if __name__=='__main__':
    O=allms(); o=Image.new('RGB',(1100,1440))
    for i in range(6): o.paste(Image.fromarray(rgb(O[i+1])).crop((90,0,640,480)),(550*(i%2),480*(i//2)))
    o.save('orig/w/msko%s.png'%(sys.argv[1] if len(sys.argv)>1 else ''))
