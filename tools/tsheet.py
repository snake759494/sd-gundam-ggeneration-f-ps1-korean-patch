# 순회 결과 모아 보기: tsheet.py 출력.png 장수 A1 A2 … (무대마다 고르게 뽑음, 240x168)
import sys,pickle
from PIL import Image,ImageDraw
out,n=sys.argv[1],int(sys.argv[2]); I=[]
for g in sys.argv[3:]:
    F=[Image.frombytes('RGB',(320,224),b) for b in pickle.load(open('orig/w/T_%s.pkl'%g,'rb'))]
    if len(F)>n: F=[F[round(i*(len(F)-1)/(n-1))] for i in range(n)]
    for i,f in enumerate(F):
        f=f.resize((256,179)); i or ImageDraw.Draw(f).text((2,2),g,fill=(255,255,0)); I.append(f)
W=6; o=Image.new('RGB',(256*W,179*-(-len(I)//W)))
for i,f in enumerate(I): o.paste(f,(i%W*256,i//W*179))
o.save(out); print(o.size)
