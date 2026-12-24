import sys; sys.path.insert(0,'scripts')
from ctab import *
from files import *
import re,collections
W=lambda b,o,n:struct.unpack_from('<%dH'%n,b,o)
def scan(b,minlen=2):
    r=[];i=0;L=len(b)-4
    a=np.frombuffer(b[:len(b)//2*2],'<u2'); c=np.flatnonzero((a>=0x8000)&(a<0x8372))
    for p in c:
        o=int(p)*2
        nx=min(len(b),o+44); w=W(b,o,(nx-o)//2)
        # 다음 0x8xxx 머리 전까지 길이
        s=''
        nch=(len(w)-1)*16//10+1
        for k in range(nch):
            if (k//8*5+M[k&7][3])>=len(w): break
            v=ch(w,k)
            if v>=882 : s=None if k<1 else s; break
            s+=T[v]
        if s: r.append((o,s))
    return r
import numpy as np
if __name__=='__main__':
    for nm,b in (('EXE',E),('OVL',open('orig/1/OVL.BIN','rb').read())):
        R=[(o,s) for o,s in scan(b) if len(re.findall('[ァ-ヴー]{3}|[ぁ-ん]{3}|[一-龥]{3}',s[:8]))]
        print(nm,len(R)); [print(hex(o),s) for o,s in R[:60]]
    cnt=collections.Counter()
    for n in ORD:
        if not n.startswith('DATA') or '/MAP' in n or 'FACE' in n or 'EMBL' in n or 'UNIT/' in n: continue
        b=get(n); 
        R=[1 for o,s in scan(b) if len(re.findall('[ァ-ヴー]{4}|[ぁ-ん]{4}|[一-龥]{4}',s[:8]))]
        if len(R)>3: cnt[n]=len(R)
    print(cnt.most_common(60))
