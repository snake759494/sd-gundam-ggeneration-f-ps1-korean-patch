# 오버레이 함수 구조: fn.py 오버레이번호 문자열주소… → 참조 함수 시작과 부른 곳
import sys,struct;sys.path.insert(0,'scripts')
from ovl import O,L
from ana import E
i=int(sys.argv[1]); B=0x80128fd0 if i<6 else 0x8018880c; d=O[L[i][0]*2048:][:L[i][1]]; w=struct.unpack('<%dI'%(len(d)//4),d[:len(d)//4*4])
ew=struct.unpack('<%dI'%(len(E)//4),E[:len(E)//4*4])
def start(k):
    while k>0 and w[k]&0xffff8000!=0x27bd8000: k-=1
    return B+k*4
def callers(a):
    j=0x0c000000|(a>>2&0x3ffffff); r=[('o%x'%(B+k*4),'%x'%start(k)) for k,v in enumerate(w) if v==j]+[('E%x'%(0x80010000+k*4),'') for k,v in enumerate(ew) if v==j]
    return r+[('p%x'%(B+k*4),'') for k,v in enumerate(w) if v==a]+[('Ep%x'%(0x80010000+k*4),'') for k,v in enumerate(ew) if v==a]
if __name__=='__main__':
    for a in sys.argv[2:]:
        a=int(a,16); S=set()
        for k,v in enumerate(w):
            if v>>26 in(9,13) and v&0xffff==a&0xffff:
                for q in range(max(0,k-20),k):
                    if w[q]>>26==15 and w[q]&0xffff==((a+0x8000)>>16)&0xffff and w[q]>>16&31==v>>21&31: S.add(start(k))
        if not S: S={a}
        for s in S:
            print('%x'%a,'함수 %x'%s, callers(s))
