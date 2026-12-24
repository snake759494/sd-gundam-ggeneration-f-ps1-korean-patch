import struct
from PIL import Image
def scan(d):
    r=[];i=0
    while i<len(d)-20:
        if d[i:i+4]==b'\x10\0\0\0':
            fl,=struct.unpack_from('<I',d,i+4)
            if fl in(0,1,2,8,9):
                j=i+8; ok=1; c=None
                if fl&8:
                    n,x,y,w,h=struct.unpack_from('<IHHHH',d,j)
                    if n!=12+w*h*2 or w>1024 or h>512: ok=0
                    c=(j+12,w*h); j+=n
                if ok and j+12<=len(d):
                    n,x,y,w,h=struct.unpack_from('<IHHHH',d,j)
                    if n==12+w*h*2 and w and h<=512:
                        r.append(dict(off=i,bpp={0:4,1:8,2:16}[fl&7],clut=c,w=w*{0:4,1:2,2:1}[fl&7],h=h,px=j+12)); i=j+n; continue
        i+=4
    return r
def pal(d,t,k=0):
    n=16 if t['bpp']==4 else 256; o=t['clut'][0]+k*n*2
    return [struct.unpack_from('<H',d,o+i*2)[0] if o+i*2+2<=len(d) else 0 for i in range(n)]
def idx(d,t):
    w,h,p=t['w'],t['h'],t['px']
    if t['bpp']==8: return [list(d[p+y*w:p+y*w+w]) for y in range(h)]
    b=w//2; return [[(d[p+y*b+x//2]>>(4*(x&1)))&15 for x in range(w)] for y in range(h)]
def put(d,t,I):
    w,h,p=t['w'],t['h'],t['px']
    for y in range(h):
        if t['bpp']==8: d[p+y*w:p+y*w+w]=bytes(I[y])
        else:
            for x in range(0,w,2): d[p+y*w//2+x//2]=I[y][x]|I[y][x+1]<<4
rgb=lambda v:((v&31)*255//31,(v>>5&31)*255//31,(v>>10&31)*255//31)
def img(d,t,k=0):
    P=[rgb(v) for v in pal(d,t,k)]; I=idx(d,t); im=Image.new('RGB',(t['w'],t['h']))
    im.putdata([P[v] for r in I for v in r]); return im
