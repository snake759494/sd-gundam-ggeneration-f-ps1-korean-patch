# 시범 전투에서 이름 띠 확인: eb.py 출력.png 023 109 … (파일 이름을 메모리에서 바꿔치기)
import sys;sys.path.insert(0,'scripts')
from tour import *
from dbg import title
L=sys.argv[2:]; F=[]
def st(n): c('fz 80028284 '+n.encode().hex()+'00')
title(); st(L[0]); c('k turbo'); t=time.time(); on=False
while L and time.time()-t<180:
    f=img(); a=np.array(f,int); H=a.shape[0]
    v=a[int(H*.42):int(H*.55),:80].mean()<8 and a[int(H*.62):int(H*.82)].mean()>25 and a[int(H*.12):int(H*.33)].mean()>25
    if v: last=f
    if on and not v:
        F.append(last); print(L.pop(0),round(time.time()-t),flush=True); sheet(F,sys.argv[1])
        if L: st(L[0])
    on=v
    if not v: c('w 0.1')
c('quit')
