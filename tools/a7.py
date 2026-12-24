# 막간 대화를 끝까지 넘겨 메뉴가 나오면 멈춤(아래 대화 틀이 사라지는지로 판단)
import sys;sys.path.insert(0,'scripts')
from tour import *
F=[]
for i in range(40):
    f=img().resize((320,224)); a=np.array(f,int); F.append(f)
    if a[154:159,20:200].mean(axis=(1,2)).max()<190: break
    if i and abs(a-np.array(F[-2],int)).mean()<0.2 and i>3: pass
    c('k o 0.08;w 0.9')
print(i)
D='k down 0.08;w 0.7'
for _ in range(7): c(D); F.append(img())
sheet(F[-8:],'orig/w/r9.png')
