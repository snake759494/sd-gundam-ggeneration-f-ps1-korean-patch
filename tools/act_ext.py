# 액션 버전 글 뽑기 → tr/act/in_*.txt   (형식: 줄 앞 번호는 구역 안 줄 번호, 빈 줄 = 쪽 구분, @=말하는 이 번호)
import sys,os;sys.path.insert(0,'scripts')
from pak4 import *
S=[('stg','\\stg.pck',1),('sak','\\sakusen.pck',1),('btl','battle.pck',10),('bto','btl_o.dat',-1),('opn','OPENING.PCK',1),('ed1','ENDING1.DAT',-1),('ed2','ENDING2.DAT',-1),('end','ENDING.DAT',-1),('qs','K_NAME.PCK',5)]
def sec(f,k):
    b=get(idx(f)); return b,*(secs(b)[0][k] if k>=0 else (0,len(b)))
def text(f,k):
    b,o,s=sec(f,k); return [tx(b[o+a:o+e]) for a,e in lines(b,o,s)]
if __name__=='__main__':
    os.makedirs('tr/act',exist_ok=True)
    for n,f,k in S:
        L=text(f,k); out=[]; used=set()
        if n in('stg','sak'):
            b,o,s=sec(f,0); c=struct.unpack_from('<%dI'%(s//4),b,o); i=0; pg=[]
            while i<len(c):   # 명령(번호, 값) 순서로 훑어 쪽을 나눔
                if c[i]==3: out.append('@%d'%c[i+1])
                elif c[i]==4 and c[i+1]<len(L): pg.append(c[i+1])
                elif pg: out+=['%d=%s'%(x,L[x]) for x in pg if x not in used]+['']; used|=set(pg); pg=[]
                if c[i] in(1,2) and out and out[-1]!='---': out.append('---')
                i+=2
            r=[x for x in range(len(L)) if x not in used]; print(n,'순서표에 없는 줄',len(r),r[:20]); out+=['%d=%s'%(x,L[x]) for x in r]
        else: out=['%d=%s'%(i,x) for i,x in enumerate(L)]
        open('tr/act/%s.txt'%n,'w',encoding='utf8').write('\n'.join(out)+'\n'); print(n,len(L),sum(map(len,L)),max(map(len,L)))
