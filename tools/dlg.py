# 무대 대사창에 임의 대사 흘려 넣기: dlg.py arm(무대에 들어간 뒤, 첫 대사 전) | run 출력접두 [시작] : orig/w/dl.pkl 목록을 차례로 띄워 촬영
import sys,struct,pickle;sys.path.insert(0,'scripts')
from tour import *
from masm import asm
from charset import lin,C
W=0x8019b000; S=W+0x100; F=W+0xf0   # 짧은 무대(A1 등) 오버레이 뒤의 빈 곳
hi=lambda a:(a+0x8000)>>16&0xffff
lo=lambda a:((a&0xffff)^0x8000)-0x8000
bs=lambda c: c if isinstance(c,bytes) else struct.pack('<%dI'%len(c),*c)
def code():
    return bs(asm(f'''addiu sp,sp,-24
sw ra,16(sp)
1: lui a1,{hi(S)}
addiu a1,a1,{lo(S)}
lui v0,0x8018
lh a0,0x7bfc(v0)
jal 0x8015d3e8
nop
jal 0x8015d980
nop
lui v0,{hi(F)}
lw v0,{lo(F)}(v0)
nop
bne v0,zero,1b
nop
lw ra,16(sp)
nop
jr ra
addiu sp,sp,24''',W)), bs(asm(f'j {W:#x}\nnop',0x8015da20))
IX={c:i for i,c in enumerate(C['big'])}
def put(t):
    o=b''.join(lin(IX[c]).to_bytes(2,'big') if c in IX and c!='\u3000' else c.encode('cp932') for c in t); assert len(o)<250,t
    c('wr %x %s'%(S,(o+b'\0\0').hex()))
def arm(): a,b=code(); c('wr %x 01000000'%F); put('여기부터$n시험$k'); c('wr %x %s'%(W,a.hex())); c('wr 8015da20 '+b.hex())
if __name__=='__main__':
    if sys.argv[1]=='arm': arm()
    else:
        L=[p.strip()+'$k' for t in pickle.load(open('orig/w/dl.pkl','rb')) for p in t.replace('$d','').split('$k') if p]; k=int(sys.argv[3]) if len(sys.argv)>3 else 0; N=int(sys.argv[4]) if len(sys.argv)>4 else len(L); t0=time.time(); B=[]
        print('쪽',len(L))
        for i in range(k,min(k+N,len(L))):
            put(L[i]); c('k o 0.06;w 0.5'); f=img().resize((320,224)); B.append(f.tobytes())
            if len(B)%20==0: pickle.dump(B,open('orig/w/%s.pkl'%sys.argv[2],'wb'))
        pickle.dump(B,open('orig/w/%s.pkl'%sys.argv[2],'wb')); print(len(B),round(time.time()-t0))
