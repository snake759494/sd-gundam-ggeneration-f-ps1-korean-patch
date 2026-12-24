import sys,struct; sys.path.insert(0,'scripts')
from ana import E,B
from ovl import L,O
import numpy as np
W=np.frombuffer(E[:len(E)//4*4],'<u4'); V=np.frombuffer(O,'<u4')
for t in sys.argv[1:]:
    a=int(t,16); w=0x0c000000|(a>>2&0x3ffffff)
    ov={}
    for p in np.flatnonzero(V==w)*4:
        i=max(k for k,(s,n) in enumerate(L) if s*2048<=p); ov.setdefault(i,[]).append(hex(int(p)-L[i][0]*2048))
    print(t,[hex(B+int(i)*4) for i in np.flatnonzero(W==w)],{k:(len(v),v[:6]) for k,v in ov.items()})
