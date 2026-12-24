# 액션 버전 PCK 그림 시트 보기: pck_view.py 출력.png 파일[:시트[:팔레트]] ...
import sys;sys.path.insert(0,'scripts')
from pak4 import *
from PIL import Image,ImageDraw
import numpy as np
def pal(b): return np.array([((v&31)*8,(v>>5&31)*8,(v>>10&31)*8) for v in struct.unpack('<256H',b)],np.uint8)
def sheet(n,k=None,p=0):
    b=get(idx('\\'+n)); S=secs(b)[0]; P=[b[o:o+s] for o,s in S if s==512]; R=[]
    for i,(o,s) in enumerate(S):
        if s>=16384 and s%256==0 and (k is None or i==k):
            a=np.frombuffer(b[o:o+s],np.uint8).reshape(-1,256); R.append((i,pal(P[p])[a]))
    return R
def _m():
  pass
if __name__=='__main__':
    T=[]
    for a in sys.argv[2:]:
        v=a.split(':'); T+=[(v[0]+':%d'%i,x) for i,x in sheet(v[0],int(v[1]) if len(v)>1 and v[1] else None,int(v[2]) if len(v)>2 else 0)]
    H=max(x.shape[0] for _,x in T)+12; im=Image.new('RGB',(260*len(T),H),(60,0,60)); d=ImageDraw.Draw(im)
    for i,(n,x) in enumerate(T): im.paste(Image.fromarray(x),(i*260,12)); d.text((i*260,0),n,fill=(255,255,0))
    print(im.size); im.save(sys.argv[1])
def sec(n,k): b=get(idx('\\'+n)); o,s=secs(b)[0][k]; return b[o:o+s]
def nib(b,w):
    a=np.frombuffer(b,np.uint8).reshape(-1,w); return np.stack([a&15,a>>4],-1).reshape(len(a),w*2)
