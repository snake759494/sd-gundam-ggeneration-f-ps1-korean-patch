# TIM/PKD 그림 모아보기: sheet.py out.png 이름...
import sys; sys.path.insert(0,'scripts')
from files import *
from PIL import Image,ImageDraw
import numpy as np
def c16(v):
    v=np.asarray(v,dtype=np.uint16); r=(v&31)*255//31; g=(v>>5&31)*255//31; b=(v>>10&31)*255//31
    return np.stack([r,g,b],-1).astype(np.uint8)
def tims(b,name=''):
    """(이름, 오프셋, 바이트) 목록"""
    if b[:3]==b'PKD':
        n=struct.unpack_from('<I',b,4)[0]; r=[]
        for i in range(n):
            o,s=struct.unpack_from('<II',b,8+8*i)
            if s: r+=[(name+'#%d'%i+x[0][len(name)+2+len(str(i))-1:] if 0 else x[0],o+x[1],x[2]) for x in tims(b[o:o+s],name+'#%d'%i)]
        return r
    return [(name,0,b)]
def parse(b):
    """지워진 매직 허용. dict(bpp,clut(배열),img(인덱스 배열), 위치들)"""
    m,f=struct.unpack_from('<II',b,0)
    if m not in(0,0x10) or f not in(0,1,2,3,8,9): return None
    p=8;cl=None;cp=None;ch=None
    if f&8:
        n,x,y,w,h=struct.unpack_from('<IHHHH',b,p)
        if n!=12+w*h*2 or p+n>len(b): return None
        cl=np.frombuffer(b,'<u2',w*h,p+12).reshape(h,w); cp=p+12; ch=(x,y,w,h); p+=n
    n,x,y,w,h=struct.unpack_from('<IHHHH',b,p)
    if w*h==0 or w>1024 or h>512 or p+12+w*h*2>len(b): return None
    d=np.frombuffer(b,np.uint8,w*h*2,p+12); t=f&3
    if t==0: im=np.stack([d&15,d>>4],-1).reshape(h,w*4)
    elif t==1: im=d.reshape(h,w*2)
    elif t==2: im=d.view('<u2').reshape(h,w)
    else: return None
    return dict(t=t,clut=cl,cpos=cp,crect=ch,im=im,ipos=p+12,irect=(x,y,w,h),end=p+12+w*h*2)
def rgb(d,row=0,gray=False):
    if d['t']==2: return c16(d['im'])
    if d['clut'] is None or gray:
        g=(d['im']*(17 if d['t']==0 else 1)).astype(np.uint8); return np.stack([g]*3,-1)
    c=d['clut'].reshape(-1); k=16 if d['t']==0 else 256
    c=c[row*k:row*k+k]; c=np.concatenate([c,np.zeros(max(0,k-len(c)),c.dtype)]); return c16(c)[d['im']]
def sheet(out,names,W=1400,row=0,gray=False,lim=None):
    x=y=hh=0; items=[]
    for n in names:
        sub=None
        if '#' in n: n,sub=n.split('#')
        for nm,o,b in tims(get(n),n.split('/')[-1]):
            if sub is not None and not re.search('#%s$'%sub,nm): continue
            d=parse(b)
            if d is None: print('?',nm,b[:16].hex()); continue
            a=rgb(d,row,gray); h,w=a.shape[:2]
            if w>W: a=a[:,:W]; w=W
            if x+w>W: x=0;y+=hh+14;hh=0
            items.append((x,y,nm,a)); x+=w+4; hh=max(hh,h)
    im=Image.new('RGB',(W,y+hh+14),(60,0,60)); dr=ImageDraw.Draw(im)
    for x,y,nm,a in items: im.paste(Image.fromarray(a),(x,y+12)); dr.text((x,y),nm,fill=(255,255,0))
    im.save(out); print(out,im.size,len(items))
if __name__=='__main__':
    import re,fnmatch
    out=sys.argv[1]; L=[];row=0;g=False;W=1400
    for a in sys.argv[2:]:
        if a.startswith('row='): row=int(a[4:]);continue
        if a=='gray': g=True;continue
        if a.startswith('W='): W=int(a[2:]);continue
        s=a.split('#'); L+=[n+('#'+s[1] if len(s)>1 else '') for n in ORD if fnmatch.fnmatch(n,'DATA/'+s[0])]
    sheet(out,L,W,row,g)
else: import re
