# STR v2 화면 데이터의 빠른 풀기/묶기 (numba)
import numpy as np, mdec
from numba import njit
LR=np.zeros(1<<17,np.int16); LL=np.zeros(1<<17,np.int16); LN=np.zeros(1<<17,np.uint8)
def _f(c,r,l):
    n=len(c); b=int(c,2)<<(17-n); LR[b:b+(1<<17-n)]=r; LL[b:b+(1<<17-n)]=l; LN[b:b+(1<<17-n)]=n
for c,(r,l) in mdec.DEC.items(): _f(c+'0',r,l); _f(c+'1',r,-l)
_f('10',-1,0); _f('000001',-2,0)
EC=np.zeros((32,41),np.int64); EN=np.zeros((32,41),np.uint8)
for (r,l),c in mdec.ENC.items(): EC[r,l]=int(c,2); EN[r,l]=len(c)
@njit(cache=True)
def _peek(a,p,n):
    v=0; w=p>>4; o=p&15
    for i in range(3): v=v<<16|(a[w+i] if w+i<len(a) else 0)
    return (v>>(48-o-n))&((1<<n)-1)
@njit(cache=True)
def _dec(a,LR,LL,LN,MB):
    co=np.zeros((MB,6,64),np.int32); p=0
    for m in range(MB):
        for b in range(6):
            v=_peek(a,p,10); p+=10; co[m,b,0]=v-1024 if v&512 else v; i=0
            while True:
                x=_peek(a,p,17); n=LN[x]
                if n==0: return co,-1
                p+=n; r=LR[x]
                if r==-1: break
                if r==-2:
                    x=_peek(a,p,16); p+=16; r=x>>10; l=x&1023; l=l-1024 if l&512 else l
                else: l=LL[x]
                i+=r+1
                if i<64: co[m,b,i]=l
    return co,p
def dec(body,MB): return _dec(np.frombuffer(body[:len(body)//2*2],'<u2').astype(np.int64),LR,LL,LN,MB)
@njit(cache=True)
def _enc(co,lim,EC,EN,out):
    acc=0; nb=0; w=0; cnt=0
    for m in range(len(co)):
        for b in range(6):
            acc=(acc<<10)|(co[m,b,0]&1023); nb+=10; cnt+=2; run=0
            for i in range(1,lim[m]+1):
                while nb>=16: nb-=16; out[w]=(acc>>nb)&0xffff; w+=1; acc&=(1<<nb)-1
                l=co[m,b,i]
                if l==0: run+=1; continue
                q=abs(l); cnt+=1
                if run<32 and q<41 and EN[run,q]>0: acc=(acc<<(EN[run,q]+1))|(EC[run,q]<<1)|(1 if l<0 else 0); nb+=EN[run,q]+1
                else: acc=(acc<<22)|(1<<16)|(run<<10)|(l&1023); nb+=22
                run=0
            acc=(acc<<2)|2; nb+=2
            while nb>=16: nb-=16; out[w]=(acc>>nb)&0xffff; w+=1; acc&=(1<<nb)-1
            if w>len(out)-64: return -1,cnt
    acc=(acc<<10)|0x1ff; nb+=10
    while nb>=16: nb-=16; out[w]=(acc>>nb)&0xffff; w+=1; acc&=(1<<nb)-1
    if nb: out[w]=(acc<<(16-nb))&0xffff; w+=1
    return w,cnt
def enc(co,lim):
    """lim: 매크로블록마다 남길 마지막 계수 번호. (바이트열, MDEC 코드 수) — 너무 크면 None"""
    o=np.zeros(32768,np.uint16); n,c=_enc(co,lim,EC,EN,o); return (None,c) if n<0 else (o[:n].astype('<u2').tobytes(),c)
C=mdec._C; ZZ=np.array(mdec.ZZ); QT=np.array(mdec.QT,float)
def fwd(img,q,S):
    """바뀐 매크로블록 S(번호 목록)의 계수"""
    f=img.astype(float); H,Wd=f.shape[0]//2,f.shape[1]//2; R0=H//8; Y=0.299*f[...,0]+0.587*f[...,1]+0.114*f[...,2]-128; cb=(f[...,2]-Y-128)/1.772; cr=(f[...,0]-Y-128)/1.402
    cb=cb.reshape(H,2,Wd,2).mean((1,3)); cr=cr.reshape(H,2,Wd,2).mean((1,3)); B=np.zeros((len(S),6,8,8))
    for n,i in enumerate(S):
        x,y=i//R0,i%R0; B[n,0]=cr[y*8:y*8+8,x*8:x*8+8]; B[n,1]=cb[y*8:y*8+8,x*8:x*8+8]; b=Y[y*16:y*16+16,x*16:x*16+16]; B[n,2]=b[:8,:8]; B[n,3]=b[:8,8:]; B[n,4]=b[8:,:8]; B[n,5]=b[8:,8:]
    F=np.einsum('vy,mbyx,ux->mbvu',C,B,C).reshape(len(S),6,64); R=F*8/(QT*q); R[...,0]=F[...,0]/QT[0]
    return np.clip(np.rint(R[...,ZZ]),-512,511).astype(np.int32)

def rgb(co,q,w,h):
    n=len(co); r=h//16; B=np.zeros((n,6,64)); B[...,ZZ]=co; d=B[...,0]*QT[0]; B=B*QT*q/8; B[...,0]=d
    P=np.einsum('vy,mbvu,ux->mbyx',C,B.reshape(n,6,8,8),C); Y=np.zeros((h,w)); cr=np.zeros((h//2,w//2)); cb=cr.copy()
    for i in range(n):
        x,y=i//r,i%r; cr[y*8:y*8+8,x*8:x*8+8]=P[i,0]; cb[y*8:y*8+8,x*8:x*8+8]=P[i,1]; Y[y*16:y*16+16,x*16:x*16+16]=np.block([[P[i,2],P[i,3]],[P[i,4],P[i,5]]])
    Y+=128; cr=cr.repeat(2,0).repeat(2,1); cb=cb.repeat(2,0).repeat(2,1); return np.clip(np.stack([Y+1.402*cr,Y-.344*cb-.714*cr,Y+1.772*cb],-1),0,255)
