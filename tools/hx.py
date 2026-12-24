# 팔레트 번호 보기: hx.py 파일[#n] x y w h
import sys;sys.path.insert(0,'scripts')
from tv import load
import tim
n,_,k=sys.argv[1].partition('#'); b=load(n); t=tim.scan(b)[int(k or 0)]; x,y,w,h=map(int,sys.argv[2:6]); I=tim.idx(b,t)
for r in I[y:y+h]: print(''.join('.' if v==0 else '%x'%v for v in r[x:x+w]))
