# 공용 오버레이(0,4,5,6,7)와 EXE 의 화면 문자열·라벨 기록
import sys,re,struct;sys.path.insert(0,'scripts')
from ovl import O,L
from ana import E
from uichk import load,rd
from ui4 import ov4,sv
from ulist import SP
from charset import enc
from mfont import ix,font4
from refs import refs
from masm import asm
import engine,board
BAS={0:0x80128fd0,1:0x80128fd0,4:0x80128fd0,5:0x80128fd0,6:0x8018880c,-1:0x80010000}
REP=[]
hi=lambda a:(a+0x8000)>>16
def conv(s,o):
    p=b''
    if o[:1].isdigit() and s[:1]==o[:1].decode(): p=o[:1]; s=s[1:]
    m=len(s)-len(s.lstrip('_')); s=s[:m]+s[m:].rstrip('_').replace('_',' ')
    return p+enc(s)+b'\0'
def place(i,b,T,extra=()):
    """T:{오프셋:문자열}. 같은 lui 값이 유지되는 자리로만 옮김"""
    base=BAS[i]; R=refs(bytes(b),base,set(T)); free=[]; todo=[]
    for a,s in T.items():
        o,room=rd(bytes(b),a); z=conv(s,o)
        if R[a] and not(i==0 and len(z)<=room): todo.append((z,a,room)); free.append([a,room])
        elif len(z)<=room: b[a:a+room]=z.ljust(room,b'\0')
        else: REP.append(('참조 없음·초과',i,hex(a),len(z),room,s))
    for a,n in extra: free.append([a,n])
    free.sort(); m=[]
    for f in free:
        if m and sum(m[-1])==f[0]: m[-1][1]+=f[1]
        else: m.append(f)
    for a,n in m: b[a:a+n]=b'\0'*n
    used=0
    for z,a,room in sorted(todo,key=lambda x:-len(x[0])):
        ln=len(z); ok=all(r[0]=='p' for r in R[a])
        c=[f for f in m if f[1]>=ln and (ok or hi(base+f[0])==hi(base+a) and hi(base+f[0]+ln)==hi(base+a))]
        if not c: REP.append(('자리 없음',i,hex(a),ln,room)); continue
        f=min(c,key=lambda f:(-f[1] if ok else f[1])); p=f[0]; b[p:p+ln]=z; k=(ln+3)&~3; f[0]+=k; f[1]-=k; used+=ln
        for r in R[a]:
            if r[0]=='p': struct.pack_into('<I',b,r[1],base+p)
            else: struct.pack_into('<H',b,r[2],(base+p)&0xffff)
    return b
def labels(i,b):
    D={}
    for l in open('tr/ui/u.txt',encoding='utf8').read().split('\n'):
        if '\t' not in l: continue
        k,t=l.split('\t'); q=k.split()
        if q[0]=='5obj':
            if i!=5: continue
            a=0x43ff0+0x50*int(q[1]); x=t.split('|'); v=ix(x[0]); w=ix(x[1]) if len(x)>1 else []
            assert len(v)+1+len(w)<=38,t; r=(v+[0]+w).__add__([0]*38)[:38]
            struct.pack_into('<40H',b,a,len(v),len(w),*r); continue
        if int(q[0])!=i: continue
        a=int(q[1],16); n=int(q[2]); c=int(q[3]); v=ix(t)
        if len(v)>n: REP.append(('라벨 김',i,hex(a),n,t)); v=v[:n]
        if c: struct.pack_into('<H',b,a-2*c,len(v))
        struct.pack_into('<%dH'%n,b,a,*(v+[0]*(n-len(v))))
def build():
    U=load(); R={}
    e,end=engine.patch(E)
    T={a:s for (i,a),s in U.items() if i==-1}; e=bytearray(e)
    for a,s in sv().items():
        o,room=rd(bytes(e),a); z=enc(s.replace('_',' '))+b'\0'; assert len(z)<=room,(s,len(z),room); e[a:a+room]=z.ljust(room,b'\0')
    place(-1,e,T,[((end+3&~3)-0x80010000,0x80024000-(end+3&~3))]); labels(-1,e); R[-1]=bytes(e)
    H=engine.HOOK4
    for i in(0,1,4,5,6,7):
        b=bytearray(O[L[i][0]*2048:][:L[i][1]])
        if i==4:
            for a,s in ov4().items():
                o,room=rd(bytes(b),a); z=enc(s)+b'\0'
                if len(z)>room: REP.append(('OVL4 초과',hex(a),len(z),room,s)); continue
                b[a:a+room]=z.ljust(room,b'\0')
            font4(b); w=lambda a,s:b.__setitem__(slice(a-BAS[4],a-BAS[4]+len(asm(s,a))),asm(s,a))
            w(0x8012e274,f"jal {H['p1']}"); w(0x8012e29c,f"jal {H['p2']}"); w(0x8012d888,f"jal {H['p3']}\nmflo $a3")
        if i in(0,1,5,6): place(i,b,{a:s for (k,a),s in U.items() if k==i})
        if i==6:
            w=lambda a,s:b.__setitem__(slice(a-BAS[6],a-BAS[6]+len(asm(s,a))),asm(s,a))
            w(0x8018cf80,f"jal {H['p7']}"); w(0x8018da18,f"jal {H['p6']}\nnop")
            # '슬롯 1'은 원문보다 한 글자 짧음: 번호·A 글자 자리
            for a,x,y in((0x8018a4d4,9,7),(0x8018a4e4,9,7),(0x8018a534,13,11),(0x8018a540,13,11)): assert b[a-BAS[6]]==x; b[a-BAS[6]]=y
        labels(i,b)
        if i==5: print('입력판',board.ovl5(b))
        if i==6: print('이름 변환 빠짐',board.ovl6(b))
        R[i]=bytes(b)
    return R
if __name__=='__main__':
    R=build(); 
    for x in REP: print(x)
    print(len(R))
