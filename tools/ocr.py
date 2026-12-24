import sys; sys.path.insert(0,'scripts')
from files import *
import numpy as np, struct, json
from PIL import Image,ImageDraw,ImageFont
def cells():
    b=get('DATA/1/FONT/FONT.TIM'); o=8+struct.unpack_from('<I',b,8)[0]
    p=np.frombuffer(b[o+12:o+12+128*256],np.uint8); q=np.stack([p&15,p>>4],1).reshape(256,256)
    return [((q>>(0 if i<441 else 2))&3)[(i%441)//21*12:(i%441)//21*12+12,(i%21)*12:(i%21)*12+12] for i in range(882)]
C=cells()
if __name__=='__main__':
    print(np.unique(np.concatenate([c.ravel() for c in C[300:800]]),return_counts=True))
    for i in(260,270,500): print('\n'.join(''.join('.#o+'[v] for v in r) for r in C[i])); print()
    f=ImageFont.truetype('C:/Windows/Fonts/msgothic.ttc',12)
    def g(ch):
        im=Image.new('1',(14,14)); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((1,1),ch,font=f,fill=1); return np.array(im).astype(int)
    K=[bytes([a,b]).decode('cp932') for a in range(0x88,0x99) for b in range(0x40,0xfd) if b!=0x7f and 0x889f<=a*256+b<=0x9872]
    G=np.stack([g(k) for k in K])
    n0=252; idx=range(n0,882)
    S=np.zeros((len(idx),len(K)))
    for r,i in enumerate(idx):
        m=(C[i]==1).astype(int)
        if m.sum()==0 : continue
        best=None
        for dy in(0,1,2):
            for dx in(0,1,2):
                w=G[:,dy:dy+12,dx:dx+12]; s=2*(w*m).sum((1,2))/(w.sum((1,2))+m.sum()+1e-9)
                best=s if best is None else np.maximum(best,s)
        S[r]=best
    # 단조 DP
    N,M=S.shape; D=np.full((N+1,M+1),-1e9); D[0]=0; P=[]
    for r in range(N):
        c=D[r][:-1]+S[r]; run=np.maximum.accumulate(np.concatenate([[-1e9],c])); D[r+1]=run
    # 역추적
    out=[];j=M
    for r in range(N,0,-1):
        while D[r][j]==D[r][j-1]: j-=1
        out.append(j-1); j-=1
    out=out[::-1]; T=''.join(K[k] for k in out); print(T); print([(i+n0,K[k],round(S[i][k],2)) for i,k in enumerate(out) if S[i][k]<.75])
    open('orig/kan.txt','w',encoding='utf8').write(T)
