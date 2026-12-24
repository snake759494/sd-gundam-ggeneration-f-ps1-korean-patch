# 그림 속 글자 한글화: build(R) → {파일: 바이트}
import sys;sys.path.insert(0,'scripts')
from gt import *
import glob
from titles import TT
from files import get,F as FI
STY={'A':('B',0),'B':('E',0),'C':('SE',0),'D':('SE',.2),'E':('SE',0),'F':('SE',.12),'G':('B',.12),'H':('E',0),'I':('E',0),'K':('SE',0),'L':('SE',0),'M':('E',.2),'N':('SE',0),'O':('B',0),'P':('R',0),'Q':('SE',0),'S':('B',0),'T':('E',0),'U':('E',0),'V':('SB',0),'W':('SE',0),'X':('SE',0)}
def save(b,t,a,raw): tim.put(b,t,np.asarray(a).tolist()); b[:4]=raw[:4]; return bytes(b)
def compose(b,t,text,f,h,maxw,sl,mode,k=0):
    R=ramp(b,t,k); n=len(R); top=R.max()
    c,s,m=cov(text,f,h,maxw,sl,1.0 if mode else 0)
    if mode=='dark':      # 속은 검정(1), 테두리만 밝음
        L=np.clip(s-c*1.15,0,1)*top*1.0; q=quant(L,R,[0]+list(range(2,n))); q[(c>.45)&(L<top*.3)]=1; q[(q==0)&(c>.2)]=1; return q,m
    if mode: L=np.maximum(np.clip(c*1.1,0,1)*top,s*top*mode)
    else: L=np.clip(c*1.12,0,1)*top
    q=quant(L,R,range(n)); q[L<R[1]*.5]=0; return q,m
def titles(R):
    for s,v in TT.items():
        f,sl=STY[s]; mode={'F':'dark','G':'dark','D':.33,'I':.2,'U':.2}.get(s,0)
        L=v.split('/')
        for i,x in enumerate(L):
            n='DATA/1/MLOGO/%s_ST_%02d.TIM'%(s,i+1); raw=get(n); b=load(n); t=tim.scan(b)[0]; a=np.array(tim.idx(b,t)); bb=bbox(a); a[:]=0
            lines=x.split('|'); cx=(bb[0]+bb[2])/2; cx=128 if abs(cx-128)<8 else cx
            hs=[19] if len(lines)==1 else [15,14]
            H=[(bb[1]+bb[3])//2-10] if len(lines)==1 else [bb[1]+1,bb[3]-15]
            for l,h,y in zip(lines,hs,H):
                q,m=compose(b,t,l,f,h,236,sl,mode); paste(a,q,cx,y-m)
            R[n]=save(b,t,a,raw)
        n='DATA/1/MSM/ST_%s.TIM'%s; raw=get(n); b=load(n); t=tim.scan(b)[0]; o=np.array(tim.idx(b,t)); a=np.zeros_like(o); st=t['h']//len(L)
        for i,x in enumerate(L):
            bb=bbox(o[i*st:(i+1)*st]); cx=(bb[0]+bb[2])/2; cx=68 if abs(cx-68)<7 else cx; ls=x.split('|')
            for j,l in enumerate(ls):
                y=i*st+(bb[1]+bb[3])//2-6 if len(ls)==1 else i*st+(bb[1]+1 if j==0 else bb[3]-12)
                q,m=compose(b,t,l,'B',11,134,0,.12); paste(a,q,cx,y-m)
        R[n]=save(b,t,a,raw)
EMB={23:('네오 재팬 대표','도몬 카슈'),45:('','데빌 건담 군단'),46:('','네오 재팬'),47:('네오 아메리카 대표','치보데 크로켓'),48:('네오 차이나 대표','사이 사이시'),49:('네오 프랑스 대표','죠르쥬 드 샌드'),50:('네오 러시아 대표','아르고 걸스키'),51:('네오 독일 대표','슈발츠 브루더'),52:('네오 스웨덴 대표','알렌비 비어즐리'),53:('마스터 아시아','동방불패'),57:('전국 모델러 챔피언','쿄다 시로'),58:('전미 모델러 챔피언','사키 타케다'),107:('','건담 파이터'),108:('셔플 동맹','블랙 조커'),109:('셔플 동맹','잭 인 다이아'),110:('셔플 동맹','클럽 에이스'),111:('셔플 동맹','퀸 더 스페이드'),164:('','여란')}
def emblem(R):
    """전투 시범의 이름 띠: 검은 몸통 + 오른쪽·아래 밝은 테두리. 번호 = 밑번호~+15(어두움→밝음)"""
    for i,(sub,name) in EMB.items():
        n='DATA/1/EMBLEM/EB%03d.TIM'%i; raw=get(n); b=load(n); t=tim.scan(b)[0]; a=np.array(tim.idx(b,t))
        z={45:80,52:160,53:64,57:144,58:144}.get(i,128); r=a[176:232,96:256]; k=(r>=z)&(r<z+16)
        if i==23: k|=(r>0)&(np.arange(160)>2)[None]&(np.arange(56)>3)[:,None]
        y,x=np.nonzero(k); nx=x[y>=20]; X0,X1=96+nx.min(),97+nx.max(); r[k]=0
        def put(text,x0,x1,y0,h,f,wmax):
            c,_,_=cov(text,f,h*3); yy=np.nonzero((c>.4).any(1))[0]; c=c[yy[0]:yy[-1]+1]
            w=min(x1-x0,round(wmax*len(text.replace(' ',''))+h*.3*text.count(' ')))
            c=np.asarray(Image.fromarray((c*255).astype('uint8')).resize((w,h),Image.LANCZOS),float)/255
            m=np.zeros((h+2,w+2),bool); m[1:-1,1:-1]=c>.5
            L=lambda dy,dx: np.roll(np.roll(m,dy,0),dx,1)&~m
            q=np.zeros(m.shape,int); q[L(-1,0)|L(0,-1)]=z+3; q[L(1,1)]=z+11; q[L(1,0)]=z+13; q[L(0,1)]=z+15; q[m]=z
            paste(a,q,(x0+x1)/2,y0-1)
        if i==164: X0-=8; X1+=8
        put(name,X0,X1,198,29,'SB',20)
        if sub:
            ys=np.nonzero(k[:19])[1]; put('· '+sub+' ·',96+ys.min(),97+ys.max(),184,11,'B',11)
        R[n]=save(b,t,a,raw)
def st(out,lv,lo=.28,so=.4,gain=1.15):
    """테두리 번호 out, 안쪽 번호 lv(어두움→밝음)"""
    def g(c,s,m):
        q=np.zeros(c.shape,int)
        if out is not None: q[s>so]=out
        k=c>lo; v=np.clip((c*gain-lo)/(1-lo),0,.999); q[k]=np.array(lv)[(v[k]*len(lv)).astype(int)]; return q
    return g
def grad(out,rows,lo=.45,so=.4):
    """줄마다 색이 다른 그러데이션"""
    def g(c,s,m):
        q=np.zeros(c.shape,int); q[s>so]=out; H=c.shape[0]
        for y in range(H):
            v=rows[max(0,min(len(rows)-1,round((y-m)*len(rows)/(H-8))))]; q[y][c[y]>lo]=v
        return q
    return g
def word(a,box,text,f,h,sty,slant=0,stroke=1.0,cell=True,align='c',dy=0,clear=0,track=0,shadow=None):
    """box=(x0,y0,x1,y1)를 지우고 글자를 그림. cell=True면 글자마다 같은 폭의 칸 가운데에"""
    x0,y0,x1,y1=box
    if clear is not None: a[y0:y1,x0:x1]=clear
    top=y0+(y1-y0-h)//2+dy; T=list(text) if cell else [text]; n=len(T); W=(x1-x0)/n; sub=a[y0:y1,x0:x1]
    for i,ch in enumerate(T):
        if ch in ' _': continue
        if f=='G11':
            import mfont; c=np.zeros((h+8,0))
            for z in ch: c=np.hstack([c,np.vstack([np.zeros((4,11)),mfont.cell(z),np.zeros((h-7,11))])]) if z!=' ' else np.hstack([c,np.zeros((h+8,4))])
            s=c; m=4
        else: c,s,m=cov(ch,f,h,int(W) if cell else x1-x0,slant,stroke,track,1.16 if cell and h<20 else 1.0)
        q=sty(c,s,m); w=q.shape[1]
        cx=(i+.5)*W if align=='c' or cell else (x1-x0-w/2 if align=='r' else w/2)
        x=max(0,min(x1-x0-w,round(cx-w/2)))
        for j in range(q.shape[0]):
            y=top-m+j-y0
            if 0<=y<y1-y0:
                r=sub[y,x:x+w]; k=q[j]>0; r[k]=q[j][k]
def edit(R,n,fn,k=0):
    raw=R.get(n) or get(n)
    import tv; g=tv.get; tv.get=lambda z:raw; b=load(n); tv.get=g
    t=tim.scan(b)[k]; a=np.array(tim.idx(b,t)); fn(a,b,t); tim.put(b,t,a.tolist())
    for p in b.M: b[p]=0
    R[n]=bytes(b)
L5=st(1,[2,3,4,5])
def cursor(a,b,t):
    def row(y,W):
        for x0,x1,s in W: word(a,(x0,y,x1,y+16),s,'B',13,L5)
    P=[(i*32,i*32+32) for i in range(8)]; w=lambda s:[(*P[i],z) for i,z in enumerate(s.split())]
    row(160,w('반격 방어 회피 착수 지원')+[(160,200,'본거지'),(200,232,'접근')])
    row(176,w('이동 공격 출격 상승 하강 부상 잠수')); row(192,w('접속 폭발 안쪽 앞쪽 더미 확정')+[(192,232,'발사상승')])
    row(208,w('분리 수리 변형 회수 살포')+[(160,200,'교란막'),(200,232,'돌입')]); row(224,w('발사 보급 강하 출항 입항')+[(160,200,'리프트'),(200,232,'탑승')])
    row(240,w('귀함 격납 명령 부유 착지 버그 이탈'))
    word(a,(224,32,256,48),'단기','B',13,L5)
    G=grad(15,[14,13,13,12,12,11,11,10,10,9,9]); word(a,(176,98,207,112),'혼란','B',11,G); word(a,(208,98,252,112),'초강기','B',11,G)
    word(a,(118,120,151,148),'개','E',21,grad(1,[2,2,3,3,4,5,5,6,6,8,8,7,7,6,5,5,4,4,3,3,2]),.2)
def mfa(a,b,t):
    F=st(None,list(range(2,16)),.08,gain=1.05)
    for y,x,s in ((0,0,'점령본거지'),(40,0,'전멸')):
        for i,c in enumerate(s): word(a,(x+i*40,y,x+i*40+40,y+40),c,'E',34,F,stroke=0)
    for y,s in ((80,'상승하강부잠수발사승'),(104,'구조포획돌입출항귀함'),(128,'격납설치충낙_회복중')):
        for i,c in enumerate(s):
            if c!='_': word(a,(i*24,y,i*24+24,y+24),c,'B',20,F,stroke=0)
def mfb(a,b,t):
    F=st(None,list(range(2,16)),.08,gain=1.05)
    for y,s in ((0,'임무달성'),(40,'종전협정')):
        for i,c in enumerate(s): word(a,(i*40,y,i*40+40,y+40),c,'E',34,F,stroke=0)
def sucmd(a,b,t):
    for y,s in enumerate('편성 해산 생산 해체/만능 우주 비행 지상/수상 수중 개발 개조/교환 대기 확보 해제/배치 등록 배치 해제/발진 등록 발진 해제/강화 등록 삭제 설계/이름 변경 이동 변형'.split('/')):
        for i,w in enumerate(s.split()): word(a,(i*32,y*16,i*32+32,y*16+16),w,'B',13,L5)
    word(a,(94,128,128,144),'편성','B',13,L5); a[144:160,0:128]=0; word(a,(0,144,56,160),'렌탈','B',13,L5,cell=False); word(a,(56,144,128,160),'코드 입력','B',13,L5,cell=False)
    word(a,(24,160,57,176),'구입','B',13,L5); word(a,(88,160,122,176),'매각','B',13,L5); word(a,(65,176,121,192),'서포트','B',13,L5,cell=False); word(a,(32,192,64,208),'편성','B',13,L5)
def stgclr(a,b,t):
    for y,s in ((112,'적군전멸'),(128,'적본거지점령'),(144,'임무달성')):
        a[y:y+16,0:90]=0; word(a,(0,y,len(s)*15,y+16),s,'B',13,L5)
L7=st(1,[3,4,5,6,7])
def taisen(a,b,t):
    S=st(1,[4,6,9,12,14,15],.2)
    for x0,x1,s in ((66,93,'점령'),(99,126,'격추'),(129,191,'서바이벌')): word(a,(x0,80,x1,96),s,'E',12,S,.2,cell=False)
    def sm(c,s,m): q=np.zeros(c.shape,int); k=c>.5; q[1:][k[:-1]]=2; q[k]=1; return q
    for y,s in ((96,'생존'),(108,'본거지 함락'),(120,'전멸'),(132,'종전협정')):
        word(a,(64,y,125,y+12),s,'G11',11,sm,stroke=0,cell=False,align='r')
    word(a,(0,176,46,192),'격파수','B',13,L7); word(a,(0,192,72,208),'파이트 기간','B',13,L7,cell=False,align='l'); word(a,(0,208,31,224),'상금','B',13,L7); word(a,(32,208,63,224),'상품','B',13,L7)
def gfend(a,b,t):
    word(a,(14,33,62,48),'격파수','B',13,L7); word(a,(64,33,95,48),'상금','B',13,L7); word(a,(96,33,128,48),'상품','B',13,L7); word(a,(14,48,88,64),'파이트 기간','B',13,L7,cell=False,align='l')
def kitei(a,b,t):
    P=np.array([tim.rgb(v) for v in tim.pal(b,t)],float)
    def S(c,s,m):
        c=np.clip(c*1.2,0,1); r=np.zeros_like(c); r[:,1:]=c[:,:-1]; r[1:]=np.minimum(r[1:],1); y=np.minimum(c,r)
        rgb=np.stack([c*250,y*190,c*0],-1); q=1+((rgb[...,None,:]-P[1:])**2).sum(-1).argmin(-1); q[c<.18]=0; return q
    a[:]=0
    for i in range(7): word(a,(3,2+i*36//2,60,20+i*36//2),'제%d조,'%(i+1),'SE',14,S,stroke=0,cell=False,align='l',clear=None)
    word(a,(60,1,200,30),'건담 파이트','SE',19,S,.1,0,cell=False,align='l',clear=None); word(a,(60,31,250,60),'국제조약 7개조','SE',22,S,.1,0,cell=False,align='l',clear=None)
    for i,s in enumerate(('11턴 동안 10기의 적과 서바이벌하라.','대표는 소유한 유닛 1기만으로 한다.','대표는 아군 캐릭터 1명만으로 한다.','자신의 유닛이 파괴된 자는 실격된다.','적을 격파할 때마다 유닛은 응급 수리된다.','1회의 전투는 1대1을 원칙으로 한다.','대량살육병기는 사용을 금지한다.')):
        y=131+i*35//2; word(a,(3,y,254,y+18),s,'SE',14,S,stroke=0,cell=False,align='l',clear=None)
def rank2(a,b,t):
    a[:]=0; S=st(1,[4,7,10,14,15],.3); word(a,(0,2,80,103),'종','SE',88,S,stroke=2,clear=None); word(a,(0,105,80,206),'극','SE',88,S,stroke=2,clear=None)
def f2(W):
    def fn(a,b,t):
        S=st(None,[12,11,9,7,5,3,2],.15,gain=1.2)
        for x0,x1,y,s in W:
            q=a[y:y+14,x0:x1]; xs=np.nonzero((q>0).any(0))[0]; e=xs[0]
            for x in xs:
                if x-e>24: break
                e=x
            a[y:y+14,x0:x1]=0; word(a,(x0,y,x0+max(e+1-xs[0],0)+xs[0],y+14),s,'E',12,S,stroke=0,cell=False,track=1)
    return fn
F2={0:[(0,95,17,'MS개발/개조'),(96,199,17,'그룹 편성'),(0,95,33,'스테이지 MAP'),(96,199,33,'테크니컬 설정')],1:[(0,199,17,'플레이어 그룹'),(0,103,33,'게스트 그룹'),(104,199,33,'포획 리스트')],
2:[(0,119,17,'포획 유닛 정산'),(119,199,17,'지원병 등록'),(0,127,33,'ACE 유닛 등록'),(128,199,33,'MS 설계')],3:[(0,95,17,'시스템 설정'),(96,199,17,'플레이어 설정'),(0,199,33,'스테이지 MAP')],
4:[(0,95,17,'작전 선택'),(96,199,17,'플레이어 설정'),(0,199,33,'스테이지 MAP')],5:[(0,95,17,'대표 선발'),(96,199,17,'초기 배치'),(0,95,33,'스테이지 MAP'),(96,190,33,'COM군 선택'),(191,255,33,'시합 개시')]}
def f2m(a,b,t):
    G=['###..#....#...#.','..#..#..#####.#.','.#...##..#.#..##','#....#...###..#.','.####.....#...#.','#....#..#####.#.','.####.........#.']
    a[56:65,168:186]=0; m=np.zeros((9,18),bool)
    for y,r in enumerate(G):
        for x,c in enumerate(r): m[y+1,x+1]=c=='#'
    o=np.zeros_like(m); 
    for dy in(-1,0,1):
        for dx in(-1,0,1): o|=np.roll(np.roll(m,dy,0),dx,1)
    q=np.where(o,8,0)
    for y,v in enumerate([9,9,10,11,11,11,10,9,9]): q[y][m[y]]=v
    a[56:65,168:186]=q
def susub(a,b,t):
    for i,(y,w) in enumerate(((24,'발진불가'),(48,'발진중'),(72,'발진등록'),(96,'대기중'))):
        R=np.array([sum(tim.rgb(v))/3 for v in tim.pal(b,t,10+i)]); u=np.arange(1,14); a[y+3:y+17,170:240]=a[y+3:y+17,170:171]
        c,_,m=cov(w,'E',13,70,0,0,2); x=204-c.shape[1]//2; q=a[y+4-m:y+4-m+c.shape[0],x:x+c.shape[1]]; k=c>.12
        L=R[q]*(1-c)+R[u].min()*c; q[k]=u[np.abs(L[...,None]-R[u]).argmin(-1)][k]
def endf(a,b,t):
    a[2:30]=0; S=lambda c,s,m: np.where(c>.5,11,0)
    word(a,(0,3,96,15),'제작','G11',11,S,stroke=0,cell=False); word(a,(0,17,96,29),'주식회사 반다이','G11',11,S,stroke=0,cell=False)
def rule(L,th=165):
    def fn(a,b,t):
        import cv2
        P=np.array([tim.rgb(v) for v in tim.pal(b,t)],np.uint8); V=np.array(tim.pal(b,t)); im=P[a]; lo=im.min(-1); M=np.zeros(a.shape,np.uint8)
        for x0,y0,x1,y1,*_ in L:
            z=lo[y0:y1,x0:x1]; k=(z>th).astype(np.uint8); k=cv2.dilate(k,np.ones((3,3),np.uint8))&(z>th*.45); M[y0:y1,x0:x1]|=cv2.dilate(k.astype(np.uint8),np.ones((3,3),np.uint8))
        bg=cv2.inpaint(im,M,3,cv2.INPAINT_TELEA).astype(float); C=np.zeros(a.shape); D=np.zeros(a.shape)
        for x0,y0,x1,y1,x,y,s in L:
            for j,(xx,w) in enumerate(s):
                c,st_,m=cov(w,'SE',14,306-xx,0,.8); yy=y+17*j-m; h,ww=c.shape; C[yy:yy+h,xx:xx+ww]=np.maximum(C[yy:yy+h,xx:xx+ww],c); D[yy:yy+h,xx:xx+ww]=np.maximum(D[yy:yy+h,xx:xx+ww],st_)
        C=np.clip(C*1.15,0,1)[...,None]; D=D[...,None]*.6; o=bg*(1-D)*(1-C)+250*C; ch=(M>0)|(C[...,0]>.02)|(D[...,0]>.02); ok=V!=0
        for y,x in zip(*np.nonzero(ch)):
            d=((P.astype(float)-o[y,x])**2).sum(1); d[~ok]=1e9; a[y,x]=d.argmin()
    return fn
BM=[(12,64,312,100,16,68,[(16,'Ⅰ. 아군 이외의 적 세력을 전멸시키거나'),(37,'본거지를 제압하라!')]),(12,112,312,149,16,116,[(16,'Ⅱ. 턴 리밋에 의한 결판은'),(37,'그 시점의 세력으로 판정된다.')])]
MN=[(12,65,312,84,16,68,[(16,'Ⅰ. 아군의 작전 내용을 최우선으로 하라.')]),(12,104,314,123,16,107,[(16,'Ⅱ. 작전 목표 이외의 적 전멸은 작전 실패가 된다.')]),(10,142,314,181,16,145,[(12,'Ⅲ. 어느 군이든 작전 목표를 달성하면'),(37,'그 시점에 종료된다.')])]
def over(a,b,t,x1,y,text,f='E',h=17,align='r'):
    """그림 위에 동영상 자막처럼 작은 글자(흰 글자+어두운 테두리)를 팔레트 최근접색으로 얹음"""
    P=np.array([tim.rgb(v) for v in tim.pal(b,t)],float); V=np.array(tim.pal(b,t)); c,s,m=cov(text,f,h,400,0,1.6,1)
    hh,w=c.shape; x=x1-w if align=='r' else x1-w//2; q=a[y-m:y-m+hh,x:x+w]; o=P[q]*(1-s[...,None]*.9)*(1-c[...,None])+248*c[...,None]
    d=((o[:,:,None]-P)**2).sum(-1); d[:,:,V==0]=1e9; n=d.argmin(-1); k=s>.03; q[k]=n[k]
def hititle(a,b,t): over(a,b,t,628,433,'SD건담 G제네레이션-F')
def kuro(a,b,t): word(a,(2,146,188,181),'흑역사의 열람','SE',28,st(2,[5,7,9,13,15],.2),stroke=1.6,cell=False)
def bwn(a,b,t):
    S=st(10,[11,12,13,14,15],.25,.3)
    for x0,x1,y,s in ((30,112,88,'빔 코팅'),(30,112,104,'빔 교란막'),(30,112,121,'플라네이트-D'),(178,249,170,'소닉 실드')): word(a,(x0,y,x1,y+(17 if y==104 else 16)),s,'E',14,S,cell=False,align='r')
    word(a,(222,154,248,170),'망토','E',14,S,cell=False,align='l')
KO=[c for c in '가나다라마바사아자차카타파하A']+[c for c in '고노도로모보소오조초코토포호0']+[c for c in '그느드르므브스으즈츠크트프흐']
def prof(a,b,t):
    S=st(10,[12,13,14,15],.25,.35)
    for y,s in ((3,'개발 리스트'),(27,'설계 리스트')):
        a[y:y+10,178:254]=0; a[y+10:y+14,179:253]=9; a[y+14,179:253]=2; word(a,(178,y,252,y+16),s,'E',14,S,cell=False,align='r',clear=None)
    for i,c in enumerate(KO): word(a,(i%15*16,144+i//15*16,i%15*16+16,160+i//15*16),c,'B',12,L5)
def ttl(a,b,t):
    def S(c,s,m):
        q=np.zeros(c.shape,int); k=s>.35; q[k]=2; q[1:,1:][k[:-1,:-1]&(q[1:,1:]==0)]=2; L=np.clip(c*1.15,0,1); z=c>.2; q[z]=(2+L[z]*13).round().astype(int); return q
    word(a,(0,146,118,168),'흑역사 열람','E',17,S,.2,cell=False,align='l')
SL=dict(A='기동전사 건담',B='기동전사 건담 제08MS소대',C='기동전사 건담 외전 더 블루 데스티니',D='건담 외전 콜로니가 떨어진 땅에서…',E='기동전사 건담 0080 주머니 속의 전쟁',F='기동전사 건담 0083 스타더스트 메모리',G='기동전사 Z건담',H='건담 센티넬',I='기동전사 건담 ZZ',K='기동전사 건담 역습의 샤아',L='기동전사 건담 섬광의 하사웨이',M='기동전사 건담 F90',N='기동전사 건담 실루엣 포뮬러 91',O='기동전사 건담 F91',P='기동전사 크로스본 건담',Q='기동전사 V건담',S='기동무투전 G건담',T='신기동전기 건담 W',U='신기동전기 건담 W 듀얼 스토리 지 유닛',V='건담 W 엔드리스 왈츠',W='기동신세기 건담 X',X='턴에이 건담')
def slogo(k):
    def fn(a,b,t):
        P=np.array([sum(tim.rgb(v)) for v in tim.pal(b,t)]); r=np.nonzero((P[a]>60).any(1))[0]; e=r[-1]; over(a,b,t,dict(A=175,V=68).get(k,128),min(e+4,96),SL[k],'B',12,'c')
    return fn
ML=['기동전사 건담','제08MS소대','더 블루 데스티니','콜로니가 떨어진 땅에서…','주머니 속의 전쟁','스타더스트 메모리','Z건담','건담 센티넬','건담 ZZ','','역습의 샤아','섬광의 하사웨이','건담 F90','실루엣 포뮬러 91','건담 F91','크로스본 건담','V건담','','G건담','신기동전기 건담 W','듀얼 스토리 지 유닛','엔드리스 왈츠','건담 X','턴에이 건담']
def minilogo(R):
    """작품 고르기 화면의 작은 로고 아래 빈 줄에 9픽셀 한글. 자리가 모자라면 로고를 몇 줄 위로"""
    F=ImageFont.truetype([x for x in glob.glob('fonts/*') if 'Galmuri9' in x][0],10); n='DATA/1/SLOGO/MINILOGO.PKD'
    for k,x in enumerate(ML):
        if not x: continue
        def fn(a,b,t,k=k,x=x):
            z=a[0,0]; y0,y1=[f(np.nonzero((a!=z).any(1))[0]) for f in(min,max)]
            im=Image.new('1',(160,20)); ImageDraw.Draw(im).text((4,4),x,font=F,fill=1); c=np.array(im); q=np.nonzero(c); c=c[q[0].min():q[0].max()+1,q[1].min():q[1].max()+1]; h,w=c.shape
            assert w<=128,(x,w); P=np.array([sum(tim.rgb(v)) for v in tim.pal(b,t)]); v=int(P.argmax())
            if k==0: X,Y=62,43
            else:
                u=min(y0,max(0,y1+2+h-56)); a[:]=np.concatenate([a[u:],np.full((u,128),z,a.dtype)]); X,Y=(127-w,56-h) if k==21 else ((128-w)//2,min(56-h,y1-u+3))
            r=a[Y:Y+h,X:X+w]; r[c]=v
        edit(R,n,fn,k)
def asia(R):
    """EV_10_2: 東西南北 조각마다 귀퉁이에 작은 한글"""
    def fn(a,b,t):
        P=[tim.rgb(v) for v in tim.pal(b,t)]; v=max(range(16),key=lambda i:P[i][0]-P[i][2]); o=min(range(1,16),key=lambda i:sum(P[i]))
        for g,x,y in (('동',236,85),('서',5,176),('남',91,170),('북',236,176)):
            c,st,m=cov(g,'SE',13,None,0,1.2); q=np.zeros(c.shape,int); q[st>.4]=o; q[c>.45]=v; h,w=q.shape; r=a[y:y+h,x:x+w]; q=q[:r.shape[0],:r.shape[1]]; r[q>0]=q[q>0]
    edit(R,'DATA/1/MAPSUB/EV_10_2.TIM',fn,0)
def etc(R):
    minilogo(R); asia(R)
    for k in SL: edit(R,'DATA/1/SLOGO/%s_LOGO.TIM'%k,slogo(k))
    e='DATA/1/ETC/'
    for n,f,k in (('DATA/1/MAPSYS/CURSOR.TIM',cursor,0),('DATA/1/MAPSYS/M_FONT_A.TIM',mfa,0),('DATA/1/MAPSYS/M_FONT_B.TIM',mfb,0),('DATA/5/ETC/SU_CMD.TIM',sucmd,0),(e+'STGCLR.TIM',stgclr,0),(e+'TAISEN_F.TIM',taisen,0),(e+'GF_KITEI.TIM',kitei,0),(e+'GF_RANK2.TIM',rank2,0),(e+'GF_END.TIM',gfend,0),
      *(('DATA/1/FONT/FONT2_P%d.TIM'%k,f2(v),0) for k,v in F2.items()),('DATA/1/FONT/FONT2.TIM',f2m,0),('DATA/1/TITLE/HI_TITLE.TIM',hititle,0),('DATA/5/ETC/SU_SUB.TIM',susub,0),('DATA/1/END_XX/FONT_TIM.PKD',endf,3),('DATA/5/TAISEN/BM_LOAD.TIM',rule(BM,105),0),('DATA/5/TAISEN/MN_LOAD.TIM',rule(MN),0),('DATA/1/KURO/KURO_TIM.PKD',kuro,2),('DATA/1/BTLWIN/BWN_TIM.PKD',bwn,0),('DATA/4/PROFILE/PROF_TIM.PKD',prof,1),('DATA/1/TITLE/TTL_TIM.PKD',ttl,3),('DATA/1/TITLE/TTL_TIM.PKD',lambda a,b,t:over(a,b,t,314,222,'SD건담 G제네레이션-F','B',10),0)): edit(R,n,f,k)
def mirror(R,B=None):
    """지도 화면 묶음(MAPTIM.PKD) 속 사본도 같은 내용으로"""
    n='DATA/1/MTIMPK/MAPTIM.PKD'; b=bytearray(R.get(n) or get(n)); o=get(n)
    for f,p in (('FONT/FONT',64),('MAPSYS/CURSOR',33376),('MAPSYS/M_FONT_A',66688),('FONT/FONT2',181888)):
        f='DATA/1/%s.TIM'%f
        if f in R:
            x=get(f); e=min(len(x),len(o)-p,33312 if 'FONT2' not in f else 16928)
            assert o[p+4:p+e]==x[4:e],f
            b[p+4:p+e]=R[f][4:e]
    R[n]=bytes(b)
def build(B=None):
    R={}; titles(R); emblem(R); etc(R); import staff; big=staff.build(R); print('스태프 넘침',big); A=dict(B or {}); A.update(R); mirror(A); R['DATA/1/MTIMPK/MAPTIM.PKD']=A['DATA/1/MTIMPK/MAPTIM.PKD']; return R
def view(o,z,*N):
    """N: (파일,번호,팔레트)"""
    import tv; R=build(__import__('mfont').build()); g=tv.get; tv.get=lambda n:R.get(n) or g(n); sys.argv=['',o,str(z),*N]; tv.main()
if __name__=='__main__': view(*sys.argv[1:3],*sys.argv[3:])
