# 글자번호(u16) 라벨 목록: (ovl, 글자 시작, 칸 수, 개수칸 있음)
import sys,re;sys.path.insert(0,'scripts')
from u16 import *
def rd(b,a,n): return ''.join('_' if v==0 else T[v] if v<882 else '<%x>'%v for v in struct.unpack_from('<%dH'%n,b,a))
SP=[]
def tab(i,a,e,st,cnt):
    for k in range(a,e,st*2): SP.append((i,k+2*cnt,st-cnt,cnt))
for a,n in((0x69e,5),(0x6a8,7),(0x6b6,6),(0x6ce,5)): SP.append((-1,a,n,0))
tab(-1,0x6d8,0x730,2,0); tab(-1,0x780,0x7a4,3,0); tab(-1,0x7a4,0x8a8,5,0); tab(-1,0x8b4,0xa7c,11,0)
for a,n in((0x8b048,9),(0x8b05a,5),(0x8b068,9),(0x8b07a,9),(0x8b08c,18),(0x8b0b0,9),(0x8b0c2,9)): SP.append((-1,a,n,0))
for a,n in((0x8b05c,5),(0x8b0d4,4),(0x8b0dc,4),(0x8b0e4,4),(0x8b0ec,2),(0x8b0f0,2),(0x8b0f4,2),(0x8b0f8,2),(0x8b0fc,2),(0x8b100,2),(0x8b10c,10),(0x8b120,6),(0x8b12c,2),(0x8b130,2),(0x8b134,2),(0x8b146,7),(0x8b154,8)): SP.append((-1,a,n,0))
SP=[x for x in SP if x[:2]!=(-1,0x8b05a)]
for a,n in((0x5d4,5),(0x5de,5),(0x5e8,5),(0x5f2,5),(0x4284,2),(0x4288,4),(0x4290,4),(0x42b4,6)): SP.append((5,a,n,0))
tab(5,0x43f58,0x43f58+0x1e*5,15,1)
tab(5,0x46f54,0x46f54+0x1e*8,15,1)
tab(5,0x47cf4,0x483a2,15,1)
tab(5,0x48d6c,0x48d6c+0x22*25,17,1)
tab(5,0x49214,0x49214+20*9,10,1)
tab(5,0x49308,0x49308+16*5,8,1)
for a,n in((0x47044,2),(0x47048,2),(0x4704c,2),(0x47050,2),(0x492ca,1),(0x492cc,1),(0x492d4,1),(0x492d6,1)): SP.append((5,a,n,0))
for a,n in((0x6858,8),(0x6868,14),(0x6884,10)): SP.append((6,a,n,0))
tab(7,0x2690,0x2690+20*23,10,0)
for a,n,c in((0x124f0,14,1),(0x1250e,13,1),(0x1252c,13,1),(0x1254a,13,1),(0x12568,13,1),(0x12586,14,1),(0x126b0,16,2),(0x126e8,16,2),(0x12720,21,2),(0x12758,26,2),(0x12790,26,2),(0x127c8,24,2),(0x12800,24,2),(0x12838,24,2),(0x12870,23,2)): SP.append((0,a,n,c))
def obj():
    for k in range(20):
        a=0x43fee+0x50*k; yield a
if __name__=='__main__':
    for i,a,n,c in SP: print('%d %x %d %d\t%s'%(i,a,n,c,rd(bb(i),a,n).rstrip('_')))
