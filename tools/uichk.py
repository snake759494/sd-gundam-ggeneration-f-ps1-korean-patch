import sys,re; sys.path.insert(0,'scripts')
from ovl import O,L
from ana import E
W=re.compile(r'\$[a-z](?:\(\d+\))?')
def z(t): # 화면 문자열 → SJIS 바이트(한글은 2바이트로 계산)
    return sum(1 if m.start()>=0 and 0 else len(m.group()) for m in W.finditer(t))+2*len(W.sub('',t))
def rd(b,o):
    e=b.index(b'\0',o); r=e
    while r<len(b) and b[r]==0 and (r%4 or r==e): r+=1
    return b[o:e],r-o
def load():
    R={}
    for f,i in(('0',0),('1',1),('5a',5),('5b',5),('6',6),('e',-1),('4',4),('sv',-1)):
        try: t=open('tr/ui/%s.txt'%f,encoding='utf8').read()
        except OSError: continue
        for l in t.split('\n'):
            if '\t' in l: a,s=l.split('\t'); R[i,int(a,16)]=s
    return R
if __name__=='__main__':
    R=load(); miss=[]
    for (i,a),t in R.items():
        b=E if i<0 else O[L[i][0]*2048:L[i][0]*2048+L[i][1]]
        s,room=rd(b,a); s=s.decode('cp932'); n=z(t)-(1 if s[:1].isdigit() and s[0]<':' else 0)
        A=W.findall(s);B=W.findall(t)
        w=lambda q:[sum(.5 if c==' ' else 1 for c in W.sub('',x)) for x in q.split('$n')]
        f=[]
        if n>=room: f.append('바이트 %d>=%d'%(n,room))
        if [x for x in A if x!='$n' and not x.startswith('$w')]!=[x for x in B if x!='$n' and not x.startswith('$w')]: f.append('코드')
        if max(w(t))>max(max(w(s)),13 if i==5 and s[0].isdigit() else 0): f.append('폭 %.1f>%d'%(max(w(t)),max(w(s))))
        if f: print(i,hex(a),f,s,'=>',t)
    u=0
    for l in open('tr/ui.txt',encoding='utf8'):
        if l[0]=='=': u=int(l.split()[1]); continue
        q=l.rstrip('\n').split(' ',2)
        if u in(1,4,5,6,-1) and len(q[2])>3 and (u,int(q[0],16)) not in R: miss.append((u,q[0],q[2][:30]))
    print(len(R),'미번역',len(miss),miss[-60:])
