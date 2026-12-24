# 그림 모음판: gal.py 출력.png 최대폭 정규식 [시작 개수] (지금의 [KR] 디스크1에서 읽음)
import sys,re,math;sys.path.insert(0,'scripts')
import files,tv,tim
from iso import Disc
from PIL import Image,ImageDraw
if '-o' not in sys.argv:
    D=Disc('../SD Gundam - GGeneration-F (Japan) (Disc 1) (Track 1) [KR].bin'); L=[v for k,v in D.files.items() if k.endswith('DATA.BIN')][0][0]; G=lambda n:D.read(L+files.F[n][0],files.F[n][1]*2048); files.get=G; tv.get=G
else: sys.argv.remove('-o')
o,W,p=sys.argv[1],int(sys.argv[2]),sys.argv[3]; I=[]
for n in files.ORD:
    if re.search(p,n):
        try: b=tv.load(n)
        except Exception as e: print(n,e); continue
        for k,t in enumerate(tim.scan(b)):
            if t['bpp']==16:
                import numpy as np; v=np.frombuffer(bytes(b[t['px']:t['px']+t['w']*t['h']*2]),'<u2').reshape(t['h'],t['w']).astype(int); im=Image.fromarray(np.stack([(v>>s&31)*8 for s in(0,5,10)],-1).astype('uint8'))
            else: im=tim.img(b,t)
            I.append(('%s#%d'%(n.replace('DATA/',''),k),im))
if len(sys.argv)>4: a,c=map(int,sys.argv[4:6]); I=I[a:a+c]
x=y=h=0;P=[]
for n,i in I:
    if x+i.width>W and x: x=0;y+=h+12;h=0
    P.append((x,y));x+=max(i.width,60)+4;h=max(h,i.height)
m=Image.new('RGB',(W,y+h+12),(70,0,70)); d=ImageDraw.Draw(m)
for (x,y),(n,i) in zip(P,I): m.paste(i,(x,y+11)); d.text((x,y),n,fill=(255,255,0))
m.save(o); print(len(I),m.size)
