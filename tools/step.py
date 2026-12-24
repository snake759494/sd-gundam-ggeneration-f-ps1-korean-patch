# 단계별 촬영: step.py 출력.png "명령;…" ('@'=화면 한 장). boot 이 들어 있으면 메뉴까지 새로 켬
import sys;sys.path.insert(0,'scripts')
from tour import *
F=[]
for x in sys.argv[2].split(';'):
    x=x.strip()
    if x=='@': F.append(img())
    elif x=='boot': print('메뉴',start())
    elif x: r=c(x); (x[:2]=='rd') and print(r.strip())
if F: sheet(F,sys.argv[1],int(sys.argv[3]) if len(sys.argv)>3 else 3)
