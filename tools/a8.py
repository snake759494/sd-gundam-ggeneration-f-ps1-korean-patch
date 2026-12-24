# 액션 버전: 대사를 다 넘기고 지도 메뉴까지
import sys;sys.path.insert(0,'scripts')
from tour import *
def menu(f): a=np.array(f.resize((320,224)),int); return a[40:44,122:218].mean()>150 and a[165,125:215].mean()>120
def go(T=100):
    t=time.time(); n=0
    while time.time()-t<T:
        c('k o 0.06;w 0.1;'*5+'k x 0.06;w 0.3;k x 0.06;w 0.3;k start 0.08;w 0.5')
        f=img(); a=np.array(f.resize((320,224)),int)[60:160,124:216]; print(round(a.mean()),end=' ')
        if menu(f): return True
        c('k start 0.08;w 0.1')
    return False
if __name__=='__main__': print(go(),c('rd 8008ffbc 8')); img('orig/w/a8.png')
