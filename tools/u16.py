import sys,struct;sys.path.insert(0,'scripts')
from ovl import O,L
from ctab import T
from ana import E
def bb(i): return E if i<0 else O[L[i][0]*2048:][:L[i][1]]
def dump(i,a,e,w=40):
    b=bb(i)
    for k in range(a,e,w*2):
        print('%x '%k+''.join('_' if v==0 else T[v] if v<882 else '<%x>'%v for v in struct.unpack_from('<%dH'%min(w,(e-k)//2),b,k)))
if __name__=='__main__': dump(int(sys.argv[1]),int(sys.argv[2],16),int(sys.argv[3],16),int(sys.argv[4]) if len(sys.argv)>4 else 40)
