# 간이 정적분석: lui+addiu/ori 참조 색인
import struct,pickle,os
from capstone import *
E=open('orig/1/SLPS_029.00','rb').read()[0x800:]; B=0x80010000
def refs(E=E,B=B,lo=0x80000000,hi=0x80200000,start=0,end=None):
    R={}; reg={}
    for i in range(start,(end or len(E))-3,4):
        w=struct.unpack_from('<I',E,i)[0]; op=w>>26; rs=w>>21&31; rt=w>>16&31; im=w&0xffff; s=im-0x10000 if im&0x8000 else im
        if op==15: reg[rt]=im<<16
        elif op in(9,13,32,33,35,36,37,40,41,43) and rs in reg:
            a=(reg[rs]+(im if op==13 else s))&0xffffffff
            if lo<=a<hi: R.setdefault(a,[]).append(B+i)
            if op in(9,13): 
                if rt==rs: reg.pop(rt)
                elif rt in reg: reg.pop(rt)
        elif w==0x03e00008: reg={}
    return R
def dis(a,n,E=E,B=B):
    md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS32+CS_MODE_LITTLE_ENDIAN); md.skipdata=True
    return '\n'.join('%08x: %-7s %s'%(i.address,i.mnemonic,i.op_str) for i in md.disasm(E[a-B:a-B+n*4],a))
if __name__=='__main__':
    import sys
    c=sys.argv[1]
    if c=='d': print(dis(int(sys.argv[2],16),int(sys.argv[3])))
    if c=='x':
        R=refs(); a=int(sys.argv[2],16); b=int(sys.argv[3],16) if len(sys.argv)>3 else a+1
        for k in sorted(R):
            if a<=k<b: print(hex(k),[hex(x) for x in R[k]])
    if c=='j':
        t=int(sys.argv[2],16); w=0x0c000000|(t>>2&0x3ffffff)
        print([hex(B+i) for i in range(0,len(E)-3,4) if struct.unpack_from('<I',E,i)[0]==w])
