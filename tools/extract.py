import sys,json,re,unicodedata,os; sys.path.insert(0,'scripts')
from names import *
from stage import scan
from tx import *
b,S=psec(); o,s=S[15]
CN=[''.join(T[v] for v in dec14(b[o+i*32:o+i*32+20])) for i in range(993)]
def nm(i): return CN[i] if i is not None and i<993 else '?'
U={}   # key -> dict
def add(kind,grp,t,sp='',extra=None):
    if not re.search('[^\x00-\x7f…、。！？・ー　－～\uff10-\uff19\uff21-\uff3a｜|$~▼]',t): return
    k=t
    if k in U: return
    U[k]=dict(kind=kind,grp=grp,sp=sp)
# 무대
for n in range(8,122):
    b_,S_,out=scan(n)
    for x in out: add('st','%03d'%n,norm(x[2])[1],nm(x[4]))
nst=len(U)
# SERIF: 인물별
SER=[None]
for i in range(1,64):
    b_=get('DATA/SERIF/%02d.BIN'%i)
    if not b_: SER.append([]);continue
    k=struct.unpack_from('<I',b_)[0]//4
    SER.append([cs2(b_,p) for p in struct.unpack_from('<%dI'%k,b_)])
    if i==52: SP52=k
for c in range(993):
    for i in range(1,54):
        if i!=52 and c<len(SER[i]): add('se','%03d'%c,norml(SER[i][c])[0],CN[c])
for c,s in enumerate(SER[52]): add('se','z',norml(s)[0],'필살 대사')
nse=len(U)
# 도감
for n in 'CMSW':
    for i in range(44):
        b_=get('DATA/PROF/%s%02d'%(n,i)); p=0
        for q in b_.rstrip(b'\xff').split(b'\0'):
            if q:
                L=q.decode('cp932').rstrip('\r\n').split('\n'); t=''
                for l in L: l=l.rstrip('\r'); t+=l+('' if len(l)>=21 else '|')
                add('pr',n+'%02d'%i,t.strip('|'),{'C':'인물','M':'기체','S':'지원기','W':'함선'}[n])
npr=len(U)
b_=get('DATA/PROF/SERIES.PKD')
for i in range(24):
    o,s=struct.unpack_from('<II',b_,8+8*i)
    L=b_[o:o+s].rstrip(b'\0\xff').decode('cp932').split('\r\n'); t=''
    for l in L: t+=l+('' if len(l)>=21 else '|')
    for z in t.strip('|').split('||'): add('sr','%02d'%i,z.strip('|'),'시리즈 줄거리')
for n in ORD:
    if n.startswith('DATA/S_TEXT/'):
        t=get(n).rstrip(b'\0\xff').decode('cp932')
        for z in re.split(r'\$(?:WK\(\)|CS\(\d+\)|RB\(\d+\)|SW\(\d+\)|WK\(\d+\))+(?:\r\n)*',t):
            z=z.strip('\r\n').replace('\r\n','').replace('$NL()','|').strip('|'); z=re.sub(r'(?:\$WF\(\d+\)…)+(?:\$WF\(\d+\))?','~',z)
            add('nt',n[12:16],z,'해설')
t=get('DATA/1/ETC/MISSION.BIN').rstrip(b'\0\xff').decode('cp932')
for l in t.split('\r\n'):
    if l and not l.startswith('#') : add('mi','m',re.sub('^(?:[０-９]．|　　)','',l),'승패 조건')
print(nst,nse-nst,npr-nse,len(U)-npr)
json.dump(U,open('tr/src.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
import collections
c=collections.Counter(); 
for k,v in U.items(): c[v['kind']]+=len(k)
print(c)
for kd in ('st','se','pr','sr','nt','mi'):
    L=[(k,v) for k,v in U.items() if v['kind']==kd]
    print('==',kd,len(L)); 
    for k,v in L[5:9]+L[-3:]: print(v['grp'],v['sp'],k[:300])
rs=set()
for k in U: rs|=set(re.findall(r'\$[A-Za-z]+',k))
print(rs, sorted({ch for k in U for ch in k if not re.match('[\u3040-\u30ff\u4e00-\u9fff]',ch)}))
