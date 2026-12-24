# 새 게임 대신 원하는 화면으로: jump.py 함수1 함수2 겹침번호 → 이어서 step.py 로 조작
import sys,struct;sys.path.insert(0,'scripts')
from tour import *
def jump(a,b,ov=5):
    print('메뉴',start()); S=lambda x:(x+0x8000)>>16&0xffff
    w=[0x3c040000|S(a),0x24840000|a&0xffff,0x3c050000|S(b),0x24a50000|b&0xffff,0x08000000|(0x80139398>>2&0x3ffffff),0x24060000|ov]
    for x in sys.argv[4:]: c('fz '+x.replace('=',' '))
    c('wr 80139144 '+struct.pack('<6I',*w).hex()); c('p o;w 3'); c('p o;w 5')
if __name__=='__main__': jump(int(sys.argv[1],16),int(sys.argv[2],16),int(sys.argv[3]) if len(sys.argv)>3 else 5)
