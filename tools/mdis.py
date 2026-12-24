import sys,struct
from capstone import *
def load(f):
    d=open('orig/'+f,'rb').read()
    if f.startswith('SLPM'): return d[0x800:],0x80010000
    return d,None
def dis(d,base,a,n):
    md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS32+CS_MODE_LITTLE_ENDIAN); md.skipdata=True
    return ['%08x: %-8s %s'%(i.address,i.mnemonic,i.op_str) for i in md.disasm(d[a-base:a-base+n*4],a)]
if __name__=='__main__':
    d,b=load('SLPM_863.12'); 
    if len(sys.argv)>3: b=int(sys.argv[3],16); d=open('orig/BIN/'+sys.argv[4],'rb').read()
    print('\n'.join(dis(d,b,int(sys.argv[1],16),int(sys.argv[2]))))
