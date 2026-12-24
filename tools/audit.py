# 빌드된 무대 오버레이의 대사를 코드 참조로 되읽어 전수 검사: audit.py 시작 끝
import sys,pickle,struct,re;sys.path.insert(0,'scripts')
import numpy as np
from collections import Counter
from stage import scan,SB
from ovl import L,O
from charset import C,lin,OFF
V=pickle.load(open('build.pkl','rb'))[1]
INV={lin(i):c for i,c in enumerate(C['big'])}
W=re.compile(r'\$(?:[a-z]|[A-Z]{2}|@)(?:\([ \d,]*\))?')
def dec(z):
    r='';i=0;bad=[]
    while i<len(z):
        c=z[i]
        if 0x81<=c<=0x9f or 0xe0<=c<=0xfc:
            v=z[i]<<8|z[i+1]; i+=2
            if v in INV: r+=INV[v]
            else:
                try: q=bytes([v>>8,v&255]).decode('cp932'); r+=q
                except UnicodeDecodeError: q='?'; r+='<%04x>'%v
                if v>=0x889f or 'ぁ'<=q<='ん' or 'ァ'<=q<='ヶ' or q=='?': bad.append('%04x%s'%(v,q))
        else: r+=chr(c); i+=1
    return r,bad
def one(n):
    b,S,out=scan(n); s,k=L[n]; v=V[s*2048:s*2048+k]; R=[]
    for x in out:
        P=set()
        for r in x[3]:
            h=struct.unpack_from('<H',v,r[0])[0]; l=struct.unpack_from('<h',v,r[1])[0]; P.add((h<<16)+l-SB)
        for a in P:
            e=v.index(b'\0',a) if 0<=a<k else -1
            if e<0: R.append((n,x[0],x[2],None,['주소'],x[4],x[5])); continue
            t,bad=dec(v[a:e]); R.append((n,x[0],x[2],t,bad,x[4],x[5]))
    return R
if __name__=='__main__':
    R=[]
    for n in range(int(sys.argv[1]),int(sys.argv[2])): R+=one(n)
    pickle.dump(R,open('orig/w/au%s.pkl'%sys.argv[1],'wb')); print(len(R),Counter(b for r in R for b in r[4]).most_common(20))
