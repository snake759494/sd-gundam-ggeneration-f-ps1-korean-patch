# 그림 보기: tv.py 출력.png 배율 파일[#번호][:팔레트] ...
import sys;sys.path.insert(0,'scripts')
from files import get
import tim
from PIL import Image,ImageDraw
import struct
def fix(b,p,e,M):
    """앞 4바이트가 지워진 TIM 머리를 되살림(PKD 안쪽까지). M: 고친 위치"""
    if b[p:p+4]==b'PKD\0':
        n,=struct.unpack_from('<I',b,p+4)
        for i in range(min(n,4000)):
            o,s=struct.unpack_from('<II',b,p+8+8*i)
            if s and p+o+8<=e: fix(b,p+o,p+o+s,M)
    elif b[p:p+4]==b'\0\0\0\0' and struct.unpack_from('<I',b,p+4)[0] in(0,1,2,8,9): b[p]=0x10; M.append(p)
def load(n):
    b=bytearray(get(n)); M=[]; fix(b,0,len(b),M); b_=B(b); b_.M=M; return b_
class B(bytearray): pass
def main():
    o,z=sys.argv[1],int(sys.argv[2]); I=[]
    for a in sys.argv[3:]:
        a,_,p=a.partition(':'); a,_,k=a.partition('#'); b=load(a); T=tim.scan(b); t=T[int(k or 0)]
        print(a,k,len(T),t); I.append(tim.img(b,t,int(p or 0)))
    I=[i.resize((i.width*z,i.height*z),0) for i in I]; W=1200; x=y=h=0; P=[]
    for i in I:
        if x+i.width>W and x: x=0;y+=h+4;h=0
        P.append((x,y));x+=i.width+4;h=max(h,i.height)
    m=Image.new('RGB',(max(p[0]+i.width for p,i in zip(P,I)),y+h),(70,0,70))
    for p,i in zip(P,I): m.paste(i,p)
    m.save(o)
if __name__=='__main__': main()
