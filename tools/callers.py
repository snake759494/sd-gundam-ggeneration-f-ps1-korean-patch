import sys,struct; sys.path.insert(0,'scripts')
from ana import E,B
O=open('orig/1/OVL.BIN','rb').read() if __import__('os').path.exists('orig/1/OVL.BIN') else b''
import ovl
def go(t):
    w=0x0c000000|(t>>2&0x3ffffff); wj=0x08000000|(t>>2&0x3ffffff)
    r=['E%x'%(B+i) for i in range(0,len(E)-3,4) if struct.unpack_from('<I',E,i)[0] in(w,wj)]
    return r
if __name__=='__main__':
    for a in sys.argv[1:]: print(a,go(int(a,16)))
