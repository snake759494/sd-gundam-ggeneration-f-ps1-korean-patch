import sys; sys.path.insert(0,'scripts')
from ovl import O,L
from ana import dis
i=int(sys.argv[1]); s,n=L[i]; b=O[s*2048:s*2048+n]; B=0x80128fd0 if i<6 else 0x8018880c
print(dis(int(sys.argv[2],16),int(sys.argv[3]),b,B))
