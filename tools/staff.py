import sys,re,json
sys.path.insert(0,'scripts')
from files import get
def lines():
    return get('DATA/1/END_XX/STAFF.BIN').split(b'\0')[0].decode('cp932','replace').split('\r\n')
def cells(l): return [c for c in re.split('　{2,}',l.strip('　')) if c]
if __name__=='__main__':
    C=get('DATA/1/END_XX/STAFFSTR.BIN').rstrip(b'\0').decode('cp932','replace'); print(len(C),repr(C[:60]),repr(C[-60:]))
    N=json.load(open('tr/names.json',encoding='utf8')); print(type(N),list(N.items())[:3] if isinstance(N,dict) else N[:3])
    U=[]
    for l in lines():
        if l.startswith('$'): continue
        for c in cells(l):
            if c not in U: U.append(c)
    print(len(U),len([u for u in U if u in N]))
    print(' | '.join(u for u in U if u not in N))
def table():
    N=json.load(open('tr/names.json',encoding='utf8')); U=[]
    for l in lines():
        if l.startswith('$'): continue
        for c in cells(l):
            if c not in U and c not in N: U.append(c)
    D=dict(N); p=0; bad=[]
    for r in open('tr/staff.txt',encoding='utf8').read().split('\n'):
        if not r: continue
        k,v=r.split('>',1); v=v.split('|')
        if U[p]!=k: bad.append((p,U[p],k)); p=U.index(k)
        for x in v: D[U[p]]=x; p+=1
    return D,bad,len(U)-p
FW=lambda s: ''.join('　' if c==' ' else chr(ord(c)+0xfee0) if '!'<=c<='~' else c for c in s)
def build(R):
    """STAFF.BIN(26자×줄)·STAFFSTR.BIN(글자 순서)·FONT_TIM #0,#1(12px 칸 21×21) 다시 만들기"""
    import tim,numpy as np,mfont
    D,bad,left=table(); assert not bad and left<=1,(bad,left)
    out=[];big=[];U=[]; L=lines(); tail=L[-1]
    def two(l):
        C=cells(l) if l[:1]!='$' else []
        if len(C)<2: return None
        t=[FW(re.sub(r'\[.*?\]$','',D[c])) for c in C]; return t,l.rindex(C[-1])
    col={} # 오른쪽 열 시작칸: 이어진 두 칸짜리 줄 묶음마다 하나로(원본처럼 왼쪽 맞춤)
    i=0
    while i<len(L)-1:
        j=i
        while j<len(L)-1 and two(L[j]): j+=1
        if j>i:
            T=[two(L[k]) for k in range(i,j)]; c=min(min(q for _,q in T),26-max(len(t[-1]) for t,_ in T))
            for k,(t,q) in zip(range(i,j),T): col[k]=c
        i=max(j,i+1)
    for i,l in enumerate(L[:-1]):
        if l[:1]=='$' or not l.strip('　'): out.append(l); continue
        C=cells(l); r=['　']*26; s=len(l)-len(l.lstrip('　')); e=len(l.rstrip('　')); t=[D[c] for c in C]
        if len(t)==1 and '  ' in t[0]: t=t[0].split('  ')
        t=[FW(re.sub(r'\[.*?\]$','',x)) for x in t]
        if len(t)==1: P=[max(0,round((s+e-len(t[0]))/2))]
        else: P=[s,e-len(t[-1])]; assert len(t)==2,(l,t)
        if i in col and len(t)==2 and col[i]-P[0]-len(t[0])>=1: P[1]=col[i]
        if len(t)==2 and P[1]-P[0]-len(t[0])<1: P=[0,26-len(t[1])]
        if P[-1]+len(t[-1])>26 or len(t)==2 and P[1]-P[0]-len(t[0])<1: big.append((i,l.strip('　'),t))
        for p,x in zip(P,t): r[p:p+len(x)]=x
        out.append(''.join(r[:26]))
    G=['　']
    for l in out:
        if l[:1]=='$': continue
        for c in l:
            if c not in G: G.append(c)
    G=[G[0]]+sorted(G[1:]); assert len(G)<=663,len(G)
    H=json.load(open('tr/charset.json',encoding='utf8')) if 0 else {c:0xb0a1+i for i,c in enumerate(G)}
    code={}
    k=0
    for c in G: # 한글은 한자 영역 코드(0x889f~)를 차례로 빌려 씀
        try: code[c]=c.encode('cp932'); assert len(code[c])==2
        except (UnicodeEncodeError,AssertionError):
            a=0x88*256+0x9f+k
            hi,lo=0x89+k//188,k%188; lo=0x40+lo+(lo>=63); code[c]=bytes([hi,lo]); k+=1
    enc=lambda s:b''.join(code[c] if c in code else c.encode() for c in s)
    n='DATA/1/END_XX/STAFF.BIN'; o=get(n); b=b'\r\n'.join(l[:5].encode()+enc(l[5:]) if l[:1]=='$' else enc(l) for l in out)+b'\r\n'
    z=o.rindex(b'\r\n')+2; assert len(b)==z,(len(b),z); R[n]=b+o[z:]
    n='DATA/1/END_XX/STAFFSTR.BIN'; o=get(n); G+=['　']*(663-len(G)); b=b'\r\n'.join(enc(''.join(G[i:i+21])) for i in range(0,663,21)); z=o.rindex(b'\r\n')+2 if 0 else len(b); R[n]=b+o[z:]
    import bimg
    for pg in(0,1):
        def fn(a,b,t):
            v=int(a.max()); m=441 if pg==0 else 222; a[:12*((m+20)//21),:252]=0
            for j in range(m):
                c=G[pg*441+j]
                if c=='　': continue
                q=mfont.cell(c); y,x=j//21*12,j%21*12; h,w=q.shape; a[y:y+min(h,12),x:x+min(w,12)]=(q[:12,:12]>0)*v
        bimg.edit(R,'DATA/1/END_XX/FONT_TIM.PKD',fn,pg)
    return big
