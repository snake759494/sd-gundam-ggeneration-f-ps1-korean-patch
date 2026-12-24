# 이름표 추출: PARA.PKD(10비트), PROF 색인, MSNAME
import sys; sys.path.insert(0,'scripts')
from files import *
from ctab import *
def psec():
    b=get('DATA/PARA/PARA.PKD'); n=struct.unpack_from('<I',b,4)[0]
    return b,[struct.unpack_from('<II',b,8+8*i) for i in range(n)]
REC={0:64,1:36,2:52,3:32,4:32,5:20,7:20,9:20,11:32,12:32,13:32,14:32,15:32,21:20}
def dec14(r):
    w=struct.unpack('<10H',r[:20])
    if not w[0]&0x8000: return None
    ix=[]
    for i in range(14):
        v=ch(w,i)
        if v==0: break
        ix.append(v)
    return ix
def cs2(b,a): return b[a:b.index(b'\0',a)].decode('cp932')
if __name__=='__main__':
    b,S=psec()
    for k,z in REC.items():
        o,s=S[k]; L=[]
        for i in range(s//z):
            x=dec14(b[o+i*z:o+i*z+20])
            L.append(None if x is None else ''.join(T[v] if v<882 else '<%d>'%v for v in x))
        print(k,s/z,sum(x is None for x in L),len(set(L)-{None}),[x for x in L if x][:6],[ (i,x) for i,x in enumerate(L) if x is None][:3], b[o:o+20].hex() )
