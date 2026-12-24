# 액션 버전 조각 그림 글자 → 한글. 틀마다 글자 묶음을 찾아 새 글자 그림으로 바꾸고 빈 자리에 다시 채움
import sys,re;sys.path.insert(0,'scripts')
from spr4 import *
from PIL import ImageFont
FILES={'T':('TITLE_F.PCK',0,'TITLE_F.PCK',5,384,1),'I':('INTER_F.PCK',0,'INTER_F.PCK',4,384,1),'M':('K_SYS_MAP_D.PCK',0,'K_SYS_MAP_G.PCK',0,384,1),'N':('K_SYS_MAP_D.PCK',1,'K_SYS_MAP_G.PCK',2,256,3),'F':('FORMAT.PCK',0,'FORMAT.PCK',1,128,None),'C':('CPYRIGHT.PCK',0,'CPYRIGHT.PCK',1,128,None)}
PAIR=((17,18),(19,18),(81,82),(83,82),(33,37))
GL,GC=(ImageFont.truetype('fonts/'+n,12) for n in('Galmuri11.ttf','Galmuri11-Condensed.ttf'))
def mask(t,f):
    w=int(f.getlength(t)); im=Image.new('L',(w+14,16)); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((1,1),t,font=f,fill=255); a=np.array(im)>0
    return a
def bbox(a): y,x=np.where(a); return y.min(),y.max()+1,x.min(),x.max()+1
def shade(a,m,s):   # 밝은 글자 + 오른쪽·아래 그늘
    p=np.pad(a,((0,1),(0,1))); o=np.zeros(p.shape,np.uint8); q=p.copy(); q[:,1:]|=p[:,:-1]; q[1:]|=p[:-1]; q[1:,1:]|=p[:-1,:-1]; o[q]=s; o[p]=m; return o
def pair(px,r):
    if abs(r[8]-r[6])+1!=r[4] or r[8]<r[6] or r[5]>14: return None
    v=set(px[r[3]:r[3]+r[5],r[1]*128+r[2]:r[1]*128+r[2]+r[4]].ravel().tolist())-{0,10}
    return next((p for p in PAIR if v and v<=set(p)),None)
def clus(P,px,gap=9):
    T=[(j,p) for j,p in enumerate(P) if pair(px,p)]; T.sort(key=lambda t:(t[1][11],t[1][6])); L=[]
    for t in T:
        for l in L:
            if any(abs(t[1][11]-x[1][11])<=3 for x in l) or any(min(t[1][11],x[1][11])-max(t[1][7],x[1][7])>=min(t[1][5],x[1][5])-2 for x in l): l.append(t); break
        else: L.append([t])
    L.sort(key=lambda l:min(x[1][7] for x in l)); R=[]
    for l in L:
        l.sort(key=lambda t:t[1][6]); g=[l[0]]
        for t in l[1:]:
            if t[1][6]-max(x[1][8] for x in g)<=gap: g.append(t)
            else: R.append(g); g=[t]
        R.append(g)
    return R
def spec():
    S={k:{} for k in FILES}
    for l in open('tr/act/ui.txt',encoding='utf8').read().split('\n'):
        m=re.match(r'((?:[TIMNFC]\d+,?)+)=(.*)$',l)
        if m:
            for t in m[1].split(','): S[t[0]][int(t[1:])]=m[2].split('|')
    return S
def small(px,F,R,p):   # 공격 무늬, 포획 성공/실패
    lum=p.astype(int).sum(1)
    def rect(i,k=-1): r=R[F[i][1]:F[i][1]+F[i][0]]; r=r[k]; x=r[1]*128+r[2]; return px[r[3]:r[3]+r[5],x:x+r[4]]
    for i in range(137,146):
        t=[r for r in R[F[i][1]:F[i][1]+F[i][0]] if r[4]==24][0]; q=px[t[3]:t[3]+t[5],t[1]*128+t[2]:t[1]*128+t[2]+24]
        c=sorted(set(q.ravel().tolist())-{0},key=lambda v:lum[v]); a=mask('공격',GC); y0,y1,x0,x1=bbox(a); a=a[y0:y1,x0:x1]
        b=np.zeros((16,24),bool); y=(16-a.shape[0])//2; b[y:y+a.shape[0],1:1+a.shape[1]]=a; o=np.pad(b,1); e=sum(np.roll(o,(j,k),(0,1)) for j in(-1,0,1) for k in(-1,0,1))[1:-1,1:-1]>0
        q[:]=0; q[e]=c[0]; q[b]=c[-1]
    def word(t,H,W,q):
        b=np.zeros((H,W),bool)
        for j,s in enumerate(t): a=mask(s,GC); y0,y1,x0,x1=bbox(a); a=a[y0:y1,x0:x1]; y=(H//2-a.shape[0])//2+j*H//2; b[y:y+a.shape[0],(W-a.shape[1])//2:][:,:a.shape[1]]=a
        return b
    rng=np.random.default_rng(1)
    def paint(q,b,keep=1.0):
        old=q.copy(); vs=[v for v in np.unique(old) if v]; dk=min(vs,key=lambda v:lum[v]) if len(vs)>1 else None; H,W=q.shape; b=b[:H]
        o=np.pad(b,1); e=sum(np.roll(o,(j,k),(0,1)) for j in(-1,0,1) for k in(-1,0,1))[1:-1,1:-1]>0; q[:]=0
        for y in range(H):
            c=[v for v in old[y] if v and v!=dk] or [max(vs,key=lambda v:lum[v])]; c=max(c,key=lambda v:lum[v])
            if dk is not None: q[y][e[y]]=dk
            q[y][b[y]]=c
        if keep<1: q[rng.random(q.shape)>keep]=0
    S,Fw=('포획','성공'),('포획','실패')
    paint(rect(160),word(S,31,24,0)); paint(rect(162),word(S,31,24,0)); paint(rect(161),word(S,32,16,0)); paint(rect(159),word(S,31,24,0)[6:26],.75)
    paint(rect(170),word(Fw,32,16,0)); paint(rect(171),word(Fw,31,24,0)[1:29],.8); paint(rect(172),word(Fw,31,24,0)[4:29],.55); paint(rect(173),word(Fw,31,24,0)[12:28],.4)
def convert(k,S,log=None):
    n,ta,g,gs,w,pq=FILES[k]; gname=g; b=bytearray(sec(n,ta)); h,F,R=parse(b); px=np.frombuffer(sec(g,gs),np.uint8).reshape(-1,w).copy(); org=px.copy()
    plan={}; use=np.zeros(px.shape,bool); drop=np.zeros(px.shape,bool); done={}
    box=lambda r:(slice(r[3],r[3]+(r[5] or 256)),slice(r[1]*128+r[2],r[1]*128+r[2]+(r[4] or 256)))
    for i,(c,st) in enumerate(F):
        P=R[st:st+c]; T=S.get(i); gone=set()
        if T:
            C=clus(P,px)
            if len(T)==3 and T[1]=='=' and i in(91,102,189) and len(C)==3: C=[C[0]+C[1],C[2]]; T=[T[0],T[2]]
            if len(C)!=len(T): print('  !',k,i,'묶음',len(C),'번역',len(T),[(g[0][1][6],g[0][1][7],max(x[1][8] for x in g)-g[0][1][6]+1) for g in C]); C=[]
            new=[]
            for t,G in zip(T,C):
                if t=='=': continue
                gone|={j for j,_ in G}; x0=min(r[6] for _,r in G); x1=max(r[8] for _,r in G)+1; y0=min(r[7] for _,r in G); y1=max(r[11] for _,r in G)+1; m,s=pair(px,G[0][1]); left=t[0]=='<' or x1-x0<60; t=t.lstrip('<')
                a=mask(t.replace('\t',''),GL); f=bbox(a)
                if '\t' in t:   # 예/아니오: 뒤 낱말은 30점 오른쪽
                    u,v=(mask(z,GC) for z in t.split('\t')); a=np.zeros((16,80),bool); a[:,:u.shape[1]]|=u; a[:,x1-x0-26:][:,:v.shape[1]]|=v; f=bbox(a)
                if k in 'TIM' and x1-x0>60 or len(t)==1 or k=='M' and i in(107,108) or f[3]-f[2]+1>x1-x0+(6 if x1-x0>90 else 0): a=mask(t,GC); f=bbox(a)
                W=f[3]-f[2]+1
                if W>x1-x0+2: print('  길이 넘침',k,i,t,W,x1-x0)
                a=shade(a[f[0]:f[1],f[2]:f[3]],m,s); X=x0 if left else (x0+x1-W+1)//2;
                mid={('I',134):377,('M',107):345,('M',108):345}.get((k,i))   # 세로 메뉴는 모든 낱말을 같은 가운데에
                if mid and t not in('전투','그리드'): X=(mid-W+1)//2
                ink=[r for _,r in G if r[5]>=9]; yb=max(r[11] for r in ink)+1
                new.append((a,X,yb-14+f[0],t,len(G),W>120 or True))
                for j,r in enumerate(P):   # 글자 자리 안에 남은 부스러기
                    if j not in gone and r[4]<=16 and r[8]-r[6]+1==r[4] and r[11]-r[7]+1==r[5] and x0-3<=r[6] and r[8]<=x1+13 and y0-2<=r[7] and r[11]<=y1+1 and (x1-x0>60 or (k,i)==('M',106)): gone.add(j)
            if len(new)==2 and 8<new[1][2]-new[0][2]<13:
                g2=13-(new[1][2]-new[0][2]); new=[(new[0][0],new[0][1],new[0][2]-(g2+1)//2,*new[0][3:]),(new[1][0],new[1][1],new[1][2]+g2//2,*new[1][3:])]
            lim=min(w,240); nn=[]
            for x in new:
                a,X=x[0],x[1]
                while a.shape[1]>lim:
                    e=[c for c in range(lim//2,lim) if not a[:,c].any()]; c=e[-1] if e else lim; nn.append((a[:,:c],X,*x[2:])); a=a[:,c:]; X+=c
                nn.append((a,X,*x[2:]))
            new=nn
            plan[i]=(new,gone)
        for j,r in enumerate(P): (drop if j in gone else use)[box(r)]=True
    # 여러 문장에 같이 나오는 앞·뒤 부분은 한 번만 그리도록 나눔(빈 세로줄에서만)
    U={}
    for i,(new,gone) in plan.items():
        spare=len(gone)-len(new)
        for x in new:
            key=x[0].tobytes()+bytes(x[0].shape); U.setdefault(key,[x[0],spare]); U[key][1]=min(U[key][1],spare); spare-=max(0,U[key][1]) if 0 else 0
    parts={key:[(0,v[0])] for key,v in U.items()}
    def cuts(a): e=~a.any(0); return [c for c in range(24,a.shape[1]-24) if e[c-1] and e[c-2] and not e[c]]
    def trimx(a): xs=np.where(a.any(0))[0]; return a[:,:xs[-1]+1]
    kk=lambda a:trimx(a).tobytes()+bytes(trimx(a).shape)
    ys={key:0 for key in U}
    while True:
        cnt={}
        for key,(a,sp) in U.items():
            if len(parts[key])>1 or sp<1: continue
            for c in cuts(a):
                for part in (a[:,:c],a[:,c:]): cnt.setdefault(kk(part),[]).append((key,c))
        whole={kk(p):key for key,v in parts.items() for _,p in v}
        best=max(cnt,key=lambda z:(len(cnt[z])-(0 if z in whole else 1))*(z[-1]),default=None)
        if best is None or len(cnt[best])-(0 if best in whole else 1)<1: break
        for key,c in cnt[best]: a=U[key][0]; parts[key]=[(0,trimx(a[:,:c])),(c,trimx(a[:,c:]))]
    for i,(new,gone) in plan.items():
        plan[i]=([(q,x[1]+d,x[2],x[3]) for x in new for d,q in parts[x[0].tobytes()+bytes(x[0].shape)]],gone)
    # 남는 조각(겹치는 것끼리 묶음)과 새 글자를 통째로 다시 배치
    keep={}
    for i,(c,st) in enumerate(F):
        for j in range(c):
            if i not in plan or j not in plan[i][1]:
                r=R[st+j]; x=r[1]*128+r[2]
                if not r[4] and not r[5]: continue
                keep.setdefault((x,r[3],r[4] or 256,r[5] or 256),[]).append(st+j)
    G=[[*k,[k]] for k in keep]; ch=True
    while ch:
        ch=False; Z=[]
        for g in sorted(G,key=lambda g:-g[2]*g[3]):
            for z in Z:
                if g[0]<z[0]+z[2] and z[0]<g[0]+g[2] and g[1]<z[1]+z[3] and z[1]<g[1]+g[3]:
                    X,Y=max(g[0]+g[2],z[0]+z[2]),max(g[1]+g[3],z[1]+z[3]); z[0]=min(g[0],z[0]); z[1]=min(g[1],z[1]); z[2]=X-z[0]; z[3]=Y-z[1]; z[4]+=g[4]; ch=True; break
            else: Z.append(g)
        G=Z
    items=[(org[z[1]:z[1]+z[3],z[0]:z[0]+z[2]],z) for z in G]; at={}; seen=set()
    for v in plan.values():
        for x in v[0]:
            y=x[0].tobytes()+bytes(x[0].shape)
            if y not in seen: seen.add(y); items.append((x[0],y))
    HH=px.shape[0]; area=sum(a.size for a,_ in items); print(' ',k,'조각',len(items),'넓이',area,'/',px.size,'남긴 것',sum(z[2]*z[3] for z in G),sorted([tuple(z[:4]) for z in G],key=lambda z:-z[2]*z[3])[:14])
    px[:]=0; sky=np.zeros(w,int); moved={}; hole=np.ones((HH+1,w+1),bool); hole[HH]=False; hole[:,w]=False
    for a,z in sorted(items,key=lambda t:(-t[0].shape[0],-t[0].shape[1])):
        H,W=a.shape; I=np.pad(hole[:HH,:w].astype(int).cumsum(0).cumsum(1),((1,0),(1,0))); ok=I[H:,W:]-I[:-H,W:]-I[H:,:-W]+I[:-H,:-W]==H*W; ys,xs=np.where(ok); spot=None
        for y,x in zip(ys,xs):
            p=max(0,-(-(x+W-256)//128)); u=x-p*128
            if u<0: continue
            spot=(p,u,y,x); break
        if spot is None: print('  자리 없음',k,a.shape); continue
        p,u,y,x=spot; px[y:y+H,x:x+W]=a; hole[y:y+H,x:x+W]=False
        if isinstance(z,bytes): at[z]=[(p,u,y,0,W,H)]
        else:
            for q in z[4]: moved[q]=(x+q[0]-z[0],y+q[1]-z[1])
    R=[list(r) for r in R]
    for q,js in keep.items():
        x,y=moved.get(q,(0,0)); W=q[2]; p=max(0,-(-(x+W-256)//128))
        for j in js: R[j][1],R[j][2],R[j][3]=p,x-p*128,y; struct.pack_into('<2B4B8h',b,h[1]+j*22,*R[j])
    for i,(new,gone) in plan.items():
        c,st=F[i]; P=[r for j,r in enumerate(R[st:st+c]) if j not in gone]; Q=[]
        for a,X,Y,t in new:
            for p,u,v,d,W,H in at.get(a.tobytes()+bytes(a.shape),[]): x=X+d; Q.append((0,p,u,v,W,H,x,Y,x+W-1,Y,x+W-1,Y+H-1,x,Y+H-1))
        P+=Q
        if len(P)>c: print('  조각 넘침',k,i,len(P),c); P=P[:c]
        for j,r in enumerate(P): struct.pack_into('<2B4B8h',b,h[1]+(st+j)*22,*r)
        done.setdefault((c,st),[]).append(i); struct.pack_into('<H',b,h[0]+i*4,len(P))
    for i,(c,st) in enumerate(F):   # 같은 조각을 함께 쓰는 틀
        if (c,st) in done and i not in plan: struct.pack_into('<H',b,h[0]+i*4,struct.unpack_from('<H',b,h[0]+done[c,st][0]*4)[0])
    if k=='N': _,F2,R2=parse(bytes(b)); small(px,F2,R2,pal(sec(gname,pq)))
    return bytes(b),px.tobytes(),(h,F,R,org)
def allui():
    S=spec(); O={}
    for k in FILES:
        n,ta,g,gs,w,pq=FILES[k]; a,b,_=convert(k,S[k]); O[n,ta]=a; O[g,gs]=b
    return O
if __name__=='__main__':
  O=allui()
  for k in 'TIMNFC':
    n,ta,g,gs,w,pq=FILES[k]; h,F,R=parse(O[n,ta]); px=np.frombuffer(O[g,gs],np.uint8).reshape(-1,w); pl=pal(sec(g,pq)) if pq is not None else None
    if pl is None: pl=np.stack([np.arange(256,dtype=np.uint8)*0+60]*3,-1); pl[17]=255; pl[18]=110
    I=[(i,draw(R[F[i][1]:F[i][1]+F[i][0]],px,pl)) for i in sorted(spec()[k])+(list(range(137,146))+[159,160,161,162,170,171,172,173] if k=='N' else [])]
    x=y=m=0; at=[]; W=760
    for i,q in I:
        if x+q.shape[1]+24>W: x=0; y+=m+2; m=0
        at.append((x,y)); x+=q.shape[1]+26; m=max(m,q.shape[0],10)
    im=Image.new('RGB',(W,y+m),(70,0,90)); d=ImageDraw.Draw(im)
    for (i,q),(x,y) in zip(I,at): d.text((x,y),str(i),fill=(255,255,0)); im.paste(Image.fromarray(q),(x+22,y))
    im.resize((W*2,im.size[1]*2),0).save('orig/v_%s.png'%k); print(im.size)
