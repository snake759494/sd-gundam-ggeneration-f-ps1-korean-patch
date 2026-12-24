# 액션 버전: 턴 종료 직후 지도 m을 클리어한 것으로 하고 뒤 화면 촬영. a4.py m 출력 장수 [키]
import sys;sys.path.insert(0,'scripts')
from tour import *
m=int(sys.argv[1]); n=int(sys.argv[3]); k=sys.argv[4] if len(sys.argv)>4 else 'k o 0.08;w 1.5'
F=[img()]; c('wr 80010394 807e0280807e0280807e0280807e0280807e0280807e0280807e0280807e0280807e0280807e0280;k o 0.1;w 0.8;k left 0.08;w 0.5'); F.append(img()); c('k o 0.1;w 1;k left 0.08;w 0.5;k o 0.1'); t=time.time()
while time.time()-t<40:
    s=c('w 0.05;rd 8008ffbc 8').strip()
    if s[:2]!='0c': break
c('wr 8008ffc0 %02x000000;wr 80010394 c87c02804c7c0280787c02804c7c0280887d0280dc7d02804c7c02804c7c02804c7c0280807e0280'%m); print(s,time.time()-t,flush=True)
for i in range(n): F.append(img()); c(k)
print(c('rd 8008ffbc 8').strip()); sheet(F,sys.argv[2])
