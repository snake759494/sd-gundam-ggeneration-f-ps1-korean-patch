import sys; sys.path.insert(0,'scripts')
from pscan import *
P=get('DATA/PARA/PARA.PKD'); n=struct.unpack_from('<I',P,4)[0]
S=[struct.unpack_from('<II',P,8+i*8) for i in range(n)]
for i,(o,l) in enumerate(S): print(i,hex(o),hex(l),P[o:o+40].hex(' ',4))
