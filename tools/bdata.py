# DATA.BIN 안 파일 재구성: {파일이름: 새 바이트(원래 크기)}
import sys,re,json,struct,unicodedata;sys.path.insert(0,'scripts')
from names import *
from ctab import enc as enc10,words
from charset import enc,IX,sj
from kset import load
from tx import *
from mfont import ix,build as fonts
import mfont
nz=lambda s:unicodedata.normalize('NFKC',s)
K=load(); NM=json.load(open('tr/names.json',encoding='utf8')); N2={nz(k):v for k,v in NM.items()}
REP=[]
FILES={}   # 자리를 다시 나눈 도감 본문: 이름 → (섹터, 섹터수, 내용)
def phtext(x,b,R):
    """본문 파일은 색인 칸 번호로 읽히므로 새 칸에 맞게 다시 나눔"""
    b=bytearray(b); h=struct.unpack_from('<92I',b); S=[F['DATA/PROF/%s%02d'%(x,i)] for i in range(44)]; p=S[0][0]; end=S[-1][0]+S[-1][1]; E=[]
    for c in range(44):
        n='DATA/PROF/%s%02d'%(x,c); o=bytearray(); T={}
        for i in range(h[2*c+2]):
            a=h[2*c+3]+80*i; f=b[a+0x49]
            if f==255: continue
            m='DATA/PROF/%s%02d'%(x,f); t=R.get(m) or get(m); q=struct.unpack_from('<I',b,a+0x4c)[0]; t=bytes(t[q:t.index(b'\0',q)+1])
            if t not in T: T[t]=len(o); o+=t
            b[a+0x49]=c; struct.pack_into('<I',b,a+0x4c,T[t])
        if not o: E.append(n); continue
        k=-(-len(o)//2048); FILES[n]=(p,k,bytes(o).ljust(k*2048,b'\xff')); p+=k
    assert p<=end,(x,p,end)
    for n in E: FILES[n]=(S[0][0],1,None)
    for i in range(44): R.pop('DATA/PROF/%s%02d'%(x,i),None)
    return bytes(b)
def phsort(b,KN):
    """도감 색인: 가나 44칸 → 한글 첫 글자(자음 14 × 모음 3갈래 + A, 0) 44칸으로 다시 나눔"""
    import unicodedata,collections
    from bimg import KO
    h=struct.unpack_from('<92I',b); n=sum(h[2:90:2]); assert h[0]==0 and h[91]==0x170+80*n
    def cell(t):
        c=unicodedata.normalize('NFKC',t.lstrip(' 　「『“"\''))[0]
        if '가'<=c<='힣':
            k=ord(c)-0xac00; j='ㄱㄱㄴㄷㄷㄹㅁㅂㅂㅅㅅㅇㅈㅈㅊㅋㅌㅍㅎ'[k//588]; v=k//28%21; g=0 if v<8 else 1 if v<18 else 2; return KO.index(chr(0xac00+'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'.index(j)*588+(0,8,18)[g]*28))
        return KO.index('0' if c.isdigit() else 'A')
    G=collections.defaultdict(list)
    for i in range(n): G[cell(KN[i])].append((unicodedata.normalize('NFKC',KN[i]),i))
    o=bytearray(b[:0x170]); q=b''; struct.pack_into('<II',o,0,0,0x170)
    for c in range(44):
        L=sorted(G[c]); struct.pack_into('<II',o,8+8*c,len(L),0x170+len(q)); q+=b''.join(b[0x170+80*i:0x170+80*i+80] for _,i in L)
    return bytes(o)+q+b[0x170+80*n:]

def tr(k): return K[k][1] if k in K else None
def jp(s): return bool(re.search('[ぁ-ヶ一-龥]',s))
def fit(n,b):
    o=get(n)
    if len(b)>len(o): REP.append(('크기 초과',n,len(b),len(o))); return None
    return b.ljust(len(o),b'\0' if o[-1:]!=b'\xff' else b'\xff')
half=lambda c:c in ' .,'
CD='\ue100'
def units(l): return sum(4 if c=='\ue0ff' else 0 if c>=CD and c<'\uf000' else 1 if half(c) else 2 for c in l)
def codes(l): return len(l)-sum('\ue100'<=c<'\uf000' for c in l)+l.count('\ue0ff')-sum(l[i]==' ' and l[i+1] in IX for i in range(len(l)-1))
def wrap(t,u,n):
    """어절 단위 줄바꿈: 폭 u(반칸 단위), 글자코드 n개 이하"""
    m=len(t)-len(t.lstrip(' ')); L=[t[:m]]; first=True
    for w in t[m:].split(' '):
        c=L[-1]+('' if first else ' ')+w; first=False
        if units(c)<=u and codes(c)<=n: L[-1]=c; continue
        if L[-1].strip(): L.append('')
        c=w
        while units(c)>u or codes(c)>n:
            k=len(c)
            while units(c[:k])>u or codes(c[:k])>n: k-=1
            L[-1]=c[:k]; c=c[k:]; L.append('')
        L[-1]=c
    return L
def even(t,u,n):
    """문장 하나를 가장 고르게 나눔(줄 수는 최소)"""
    m=len(t)-len(t.lstrip(' ')); W=t[m:].split(' '); W[0]=t[:m]+W[0]; K=len(wrap(t,u,n)); INF=1e9; B={(0,0):(0,[])}
    for k in range(K):
        for i in range(len(W)):
            if (k,i) not in B: continue
            c,L=B[k,i]
            for j in range(i+1,len(W)+1):
                x=' '.join(W[i:j])
                if units(x)>u or codes(x)>n: break
                z=c+(u-units(x))**2*(.6 if j==len(W) else 1)-(25 if x[-1] in ',.~\ue0ff' else 0)+(30 if j==len(W) and i and j-i==1 else 0)   # 끝줄에 한 낱말만 남는 것은 피함
                if z<B.get((k+1,j),(INF,))[0]: B[k+1,j]=(z,L+[x])
    G=[B[k,len(W)] for k in range(1,K+1) if (k,len(W)) in B]
    return min(G)[1] if G else wrap(t,u,n)
def flow(Q,u,n):
    """줄 목록: 넘치는 줄이 든 문장만 문장째 다시 나눔"""
    R=[];g=[]
    for i,q in enumerate(Q):
        g.append(q)
        if i+1==len(Q) or not q.strip() or not Q[i+1].strip() or re.search(r'[.!?\ue0ff」]$',q) or Q[i+1][:1]==' ' or re.search('[\ue100-\uefff]',''.join(g)+Q[i+1]):
            if all(units(x)<=u and codes(x)<=n for x in g): R+=g
            else: R+=even(' '.join(g),u,n)
            g=[]
    return R
def serif(R):
    for i in range(1,54):
        n='DATA/SERIF/%02d.BIN'%i; b=get(n)
        if not b: continue
        k=struct.unpack_from('<I',b)[0]//4; P=struct.unpack_from('<%dI'%k,b); o=bytearray(); pos={}; Q=[]
        for p in P:
            s=cs2(b,p); t,e=norml(s); v=tr(t)
            if v is None and jp(t): REP.append(('대사 미번역',n,t[:20]))
            z=(enc(v.replace('|','\r\n'))+e.encode() if v is not None else enc('.').join(y.encode('cp932') for y in s.split('。')))+b'\0'
            if z not in pos: pos[z]=k*4+len(o); o+=z
            Q.append(pos[z])
        r=fit(n,struct.pack('<%dI'%k,*Q)+bytes(o))
        if r: R[n]=r
def stext(R):
    SEP=re.compile(r'(\$(?:WK\(\)|CS\(\d+\)|RB\(\d+\)|SW\(\d+\)|WK\(\d+\))+(?:\r\n)*)'.replace(r'\$(?:WK\(\)|CS\(\d+\)|RB\(\d+\)|SW\(\d+\)|WK\(\d+\))+',r'(?:\$(?:WK\(\)|CS\(\d+\)|RB\(\d+\)|SW\(\d+\)|WK\(\d+\)))+'))
    SEP=re.compile(r'(\$(?:WK\(\)|CS\(\d+\)|RB\(\d+\)|SW\(\d+\)|WK\(\d+\))+(?:\r\n)*)')
    for n in ORD:
        if not n.startswith('DATA/S_TEXT/'): continue
        raw=get(n).rstrip(b'\0\xff').decode('cp932'); X=SEP.split(raw); o=b''
        for j,z0 in enumerate(X):
            if j&1: o+=z0.encode('cp932'); continue
            z=z0.strip('\r\n').replace('\r\n','').replace('$NL()','|'); a=len(z)-len(z.lstrip('|')); c=len(z)-len(z.rstrip('|')) if z.strip('|') else 0
            y=re.sub(r'(?:\$WF\(\d+\)…)+(?:\$WF\(\d+\))?','~',z.strip('|')); v=tr(y)
            if v is None:
                if jp(y): REP.append(('해설 미번역',n,y[:40]))
                o+=z0.encode('cp932'); continue
            L=[]
            CL=[]
            def sub(m): CL.append(m.group()); return chr(0xe100+len(CL)-1)
            for l in v.split('|'):
                q=re.sub(r'\$[A-Z]+(?:\([^)]*\))?',sub,l).replace('~','\ue0ff'); L.append(q)
            L=flow(L,32,16)
            L=[re.sub('[\ue100-\uefff]',lambda m:CL[ord(m.group())-0xe100],x).replace('\ue0ff','~') for x in L]
            rows=lambda T:sum(max(1,-(-len(re.sub(r'\$[A-Z]+\([^)]*\)','',l).replace('~','………'))//16)) for l in T)
            if len(L)>max(rows(y.split('|')),2) and not re.search(r'\$(?!NL)',v): L=even(' '.join(v.split('|')).replace('~','\ue0ff'),32,16); L=[x.replace('\ue0ff','~') for x in L]
            if len(L)>max(rows(y.split('|')),2): REP.append(('해설 줄 증가',n,rows(y.split('|')),L))
            s='$NL()\r\n'.join(L)
            m=re.match(r'[\r\n]*',z0).group(); s=m+'$NL()\r\n'*a+s+('$NL()'+('\r\n' if 0 else ''))*c
            e=re.search(r'[\r\n]*$',z0).group(); 
            o+=enc(s.replace('~','$WF(8)…$WF(8)…'),True)+e.encode()
        r=fit(n,o+b'\0')
        if r: R[n]=r
def paras(q):
    t=''
    L=q.decode('cp932').rstrip('\r\n').split('\n')
    for l in L: l=l.rstrip('\r'); t+=l+('' if len(l)>=21 else '|')
    return t.strip('|'),len(L)
def prof(R):
    POS={}
    for x in 'CMSW':
        for i in range(44):
            n='DATA/PROF/%s%02d'%(x,i); b=get(n); o=b''; p=0; S=b.rstrip(b'\xff')
            while p<len(S):
                e=S.find(b'\0',p); e=len(S) if e<0 else e; q=S[p:e]
                POS[x,i,p]=len(o)
                if q:
                    t,nl=paras(q); v=tr(t)
                    if v is None:
                        if jp(t): REP.append(('도감 미번역',n,t[:30]))
                        o+=q
                    else:
                        L=[]
                        for l in v.split('|'): L+=wrap(l,42,21)
                        if len(L)>max(nl,4)+3: REP.append(('도감 줄 증가',n,nl,len(L),v[:20]))
                        o+=b''.join(enc(l,True)+b'\n' for l in L)
                o+=b'\0'; p=e+1
            r=fit(n,o)
            if r: R[n]=r
        n='DATA/PROF/%sPH'%x; b=bytearray(get(n)); m=sum(struct.unpack_from('<92I',b)[0::2])
        KN={}
        for i in range(m):
            KN[i]=cs2(bytes(b[0x170+80*i:0x170+80*i+80])+b'\0',38)
            a=0x170+80*i; f=b[a+0x49]; off=struct.unpack_from('<I',b,a+0x4c)[0]
            if f==255: f=None
            if f is None: pass
            elif (x,f,off) not in POS: REP.append(('도감 오프셋',x,i,f,off))
            else: struct.pack_into('<I',b,a+0x4c,POS[x,f,off])
            for o in(4,38):
                t=cs2(bytes(b[a:a+80])+b'\0',o)
                if not t or not jp(t): continue
                v=N2.get(nz(t)) or tr(t); z=enc(v)
                if o==38: KN[i]=v
                if len(z)>33: z=enc(v.replace(' ',''))
                if len(z)>33: REP.append(('도감 이름',x,t,v,len(z))); z=z[:32]
                b[a+o:a+o+34]=z.ljust(34,b'\0')
        R[n]=phtext(x,phsort(bytes(b),KN),R)
    n='DATA/PROF/MSNAME.BIN'; b=bytearray(get(n))
    for i in range(861):
        t=cs2(bytes(b[33*i:33*i+33])+b'\0',0)
        if t and jp(t):
            z=enc(N2[nz(t)]); 
            if len(z)>32: z=enc(N2[nz(t)].replace(' ',''))
            assert len(z)<=32; b[33*i:33*i+33]=z.ljust(33,b'\0')
    R[n]=bytes(b)
    n='DATA/PROF/SERIES.PKD'; b=get(n); H=bytearray(b[:200]); o=b''
    for i in range(24):
        p,s=struct.unpack_from('<II',b,8+8*i); L=b[p:p+s].rstrip(b'\0\xff').decode('cp932').split('\r\n'); t=''
        for l in L: t+=l+('' if len(l)>=21 else '|')
        out=[]
        for z in t.strip('|').split('||'):
            v=tr(z.strip('|'))
            if v is None: REP.append(('시리즈',i,z[:30])); v=z
            if out: out.append('')
            for l in v.split('|'): out+=wrap(l,42,21)
        q=enc('\r\n'.join(out),True)+b'\r\n\0'; q+=b'\0'*(-len(q)%2)
        if len(out)>len(L)+2: REP.append(('시리즈 줄',i,len(L),len(out)))
        struct.pack_into('<II',H,8+8*i,200+len(o),len(q)); o+=q
    r=fit(n,bytes(H)+o)
    if r: R[n]=r
def mission(R):
    n='DATA/1/ETC/MISSION.BIN'; t=get(n).rstrip(b'\0\xff').decode('cp932'); o=[]
    for l in t.split('\r\n'):
        m=re.match('(?:[０-９]．|　　)',l); p=m.group() if m else ''; v=tr(l[len(p):]) if l and l[0]!='#' else None
        if v is None and jp(l): REP.append(('조건',l))
        o.append(l if v is None else p+v)
    r=fit(n,b'\r\n'.join(enc(x) if x[:1]!='#' else x.encode('cp932') for x in o))
    if r: R[n]=r
def names(R):
    n='DATA/PARA/PARA.PKD'; b=bytearray(get(n)); _,S=psec(); miss=set(); lg=set()
    def put(a):
        x=dec14(b[a:a+20])
        if not x or max(x)>=882: return
        s=''.join(T[v] for v in x); 
        s=nz(s)
        if s not in N2: 
            if jp(s): miss.add(s)
            # 한글이 놓인 번호를 쓰는 글자가 있으면 안 됨
            if any(mfont.B0<=v<mfont.B0+len(mfont.MI) for v in x) and not jp(s): miss.add(s)
            return
        v=N2[s]
        if len(v)>14: v=v.replace(' ','')
        if len(v)>14: lg.add((s,v)); v=v[:14]
        w=enc10(ix(v),10); b[a:a+20]=struct.pack('<10H',*w)
    for k,z in REC.items():
        o,s=S[k]
        for i in range(s//z): put(o+i*z)
    D=dict(l.rstrip('\n').split('\t') for l in open('tr/ui/para21.txt',encoding='utf8'))
    o,s=S[21]
    for i in range(s//92):
        a=o+92*i
        if i: put(a+20)
        d=struct.unpack_from('<26H',b,a+40)
        L=wrap(D[str(i)],99,13) if str(i) in D else (['없음'] if T[d[0]]=='ナ' else None)
        if L is None: miss.add(i); continue
        v=[]
        for l in (L+[''])[:2]: v+=(ix(l)+[0]*13)[:13]
        # 레코드 뒤쪽(23칸째)은 가격 값이므로 유지
        for q in range(26):
            if q==23 or d[q]>=882: continue
            struct.pack_into('<H',b,a+40+2*q,v[q])
        if len(L)>1 and len(L[1])>10: REP.append(('설명 2행',i,L))
    if miss: REP.append(('이름 미번역',len(miss),list(miss)[:30]))
    if lg: REP.append(('이름 김',len(lg),list(lg)[:20]))
    R[n]=bytes(b)
def build():
    R={}
    serif(R);stext(R);prof(R);mission(R);names(R);R.update(fonts()); return R
if __name__=='__main__':
    R=build(); print(len(R)); import collections
    print(collections.Counter(x[0] for x in REP))
    c=collections.Counter()
    for x in REP:
        c[x[0]]+=1
        if c[x[0]]<=6: print(str(x)[:400])
