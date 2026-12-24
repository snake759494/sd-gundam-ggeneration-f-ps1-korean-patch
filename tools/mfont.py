# 메뉴 글꼴(12×12, 8×16)과 도감 글꼴(11×11), 글자번호 변환
import sys;sys.path.insert(0,'scripts')
from files import get
from ctab import T,enc as enc10
from charset import C,IX,NALL
import tim,numpy as np
from PIL import Image,ImageDraw,ImageFont
B0=T.index('ぁ')
MI={c:B0+i for i,c in enumerate(C['menu'])}
TI={}
for i,c in enumerate(T[:B0]): TI.setdefault(c,i)
for a,b in {' ':'\u3000','_':'\u3000','.':'．',',':'、','·':'・',"'":'’','"':'’','·':'・','-':'－'}.items(): TI[a]=TI[b]
for c in '?!/~()[]+=%#:':
    f=chr(ord(c)+0xfee0) if c!='~' else '～'
    if f in TI: TI[c]=TI[f]
for i in range(26):
    c=chr(97+i)
    if c not in TI: TI[c]=TI[c.upper()]
def ix(t):
    r=[]
    for c in t:
        if c in MI: r.append(MI[c])
        elif c in TI: r.append(TI[c])
        elif '！'<=c<='～' and chr(ord(c)-0xfee0) in TI: r.append(TI[chr(ord(c)-0xfee0)])
        else: raise KeyError(c)
    return r
G11=ImageFont.truetype('fonts/Galmuri11.ttf',12)
def g11(c):
    im=Image.new('1',(24,24),0); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((6,6),c,font=G11,fill=1)
    a=np.array(im); ys,xs=np.nonzero(a); return a,xs.min(),xs.max(),ys.min(),ys.max()
def cell(c,w=11,h=11):
    a,x0,x1,y0,y1=g11(c); assert x1-x0<w,(c,x1-x0+1)
    gw=x1-x0+1; gh=y1-y0+1; ty=max(0,min(y0-Y0,h-gh)); tx=(w-gw)//2; o=np.zeros((h,w),bool)
    q=a[y0:y0+min(gh,h),x0:x1+1]; o[ty:ty+q.shape[0],tx:tx+gw]=q; return o
Y0=min(g11(c)[3] for c in '가힘홋')
F8=ImageFont.truetype('fonts/NanumSquareNeo-bRg.ttf',64)
def g8(c):
    im=Image.new('L',(100,100),0); ImageDraw.Draw(im).text((10,10),c,font=F8,fill=255); x0,y0,x1,y1=im.getbbox()
    # 세로는 공통 틀, 가로는 7픽셀로 압축
    im=im.crop((x0,16,x1,80)); w=max(4,min(7,round((x1-x0)/64*8)))
    a=np.array(im.resize((w,14),Image.LANCZOS),float); a=np.clip(a*1.35,0,255); o=np.zeros((16,8)); o[1:15,(7-w)//2:(7-w)//2+w]=a; return np.round(o/17).astype(int)
def tload(n): b=bytearray(get(n)); b[0]=0x10; t=tim.scan(b)[0]; return b,t,np.array(tim.idx(b,t))
def tsave(b,t,a): tim.put(b,t,a.tolist()); b[0]=0; return bytes(b)
def build():
    R={}
    b,t,a=tload('DATA/1/FONT/FONT.TIM')
    for c,i in MI.items():
        p,r=divmod(i,441); y,x=divmod(r,21); g=cell(c); m=np.zeros((12,12),int); m[1:12,1:12][g]=2; m[:11,:11][g]=1
        s=2*p; q=a[y*12:y*12+12,x*12:x*12+12]; q&=~(3<<s); q|=m<<s
    R['DATA/1/FONT/FONT.TIM']=tsave(b,t,a)
    for k in(0,1):
        n='DATA/1/FONT/F816_%d.TIM'%k; b,t,a=tload(n)
        for c,i in MI.items():
            if i//512==k: r=i%512; a[r//32*16:r//32*16+16,r%32*8:r%32*8+8]=g8(c)
        R[n]=tsave(b,t,a)
    return R
def font4(o):
    """OVL4 2수준 한자 자리에 11×11 한글"""
    p=0x8014f044-0x80128fd0
    for c,i in IX.items():
        g=np.zeros((11,11),bool)
        if c in '.,': g[9:11,1:3]=True
        if c==',': g[8:10,1:3]=True; g[10]=False; g[10,1]=True
        if c not in '.,\u3000': g=cell(c)
        for y in range(11): v=int(''.join('1' if z else '0' for z in g[y])+'00000',2); o[p+i*22+y*2:p+i*22+y*2+2]=v.to_bytes(2,'big')
if __name__=='__main__':
    R=build(); 
    import types
    s='건담지구연방군샤아아즈나블빔라이플홋뵤핵됐교란막흡뤼'
    s=[c for c in s if c in MI]; im=np.zeros((60,320),np.uint8)
    for k,c in enumerate(s):
        g=cell(c); m=np.zeros((12,12),int); m[1:12,1:12][g]=90; m[:11,:11][g]=255; im[2:14,k*12:k*12+12]=m
        im[20:36,k*8:k*8+8]=g8(c)*17
    Image.fromarray(im).resize((1280,240),0).save('orig/m.png'); print(len(MI),max(MI.values()))
