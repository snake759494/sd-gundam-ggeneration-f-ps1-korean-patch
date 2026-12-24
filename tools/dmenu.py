# 새로 켜서 개발자 메뉴까지: dmenu.py [아래로 누를 횟수 → 선택]
import sys;sys.path.insert(0,'scripts')
from tour import *
def dm(n=None):
    r=start(); c('wr 800aaf72 01;wr 800ab184 0100000001000000b8460680a4440680;w 4'); print('메뉴',r)
    if n is not None: c(';'.join(['p down;w 0.4']*n+['p o;w 4']))
if __name__=='__main__': dm(int(sys.argv[1]) if len(sys.argv)>1 else None)
