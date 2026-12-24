# 디스크4 액션 버전 한글화: 대사·이름·글꼴·메뉴 그림·작전 화면 → {이미지 섹터: 2048바이트}
import sys,re;sys.path.insert(0,'scripts')
from pak4 import *
from act_ui import allui,mask,shade,bbox,GL,GC
from pck_view import pal
from masm import asm
import numpy as np
from PIL import Image,ImageDraw,ImageFont
SYM={'　':0,' ':0,'.':5,',':3,'!':9,'?':8,'~':13,'(':14,')':15,'「':18,'」':19,'-':21,'%':25,"'":24,'/':12,':':7,'…':T4.index('…'),'『':T4.index('『'),'』':T4.index('』'),'·':6,'・':6}
if '&' in T4: SYM['&']=T4.index('&')
for i,c in enumerate(T4[:84]): SYM.setdefault(c,i)
def ko(n):
    D={}
    for f in ([n+'_ko_1',n+'_ko_2',n+'_ko_3'] if n=='stg' else [n+'_ko']):
        for l in open('tr/act/%s.txt'%f,encoding='utf8'):
            m=re.match(r'(\d+)=(.*)',l.rstrip('\n'))
            if m and '<ffff' not in m[2]: D[int(m[1])]=m[2]
    return D
W0=dict(zip('移動 攻撃 間接 特殊 交信 捕獲 発進 変形 確定 進入不可 道路 基地 平地 森林 山 荒地 宇宙 砂漠 月都市 月面 クレーター 暗礁 海 全体 個別 命中 必中 威力 必中&威力 無敵 なし 防御 削り 全強化 集中 必中&無敵 命中&回避 足止め 部隊・威力 部隊・命&回 部隊・命&威 盾 無敵&全強化 回復 封印 近接 部隊・防御 削除 命中&威力 部隊・必中 回避 部隊・回復'.split(),
 '이동 공격 간접 특수 교신 포획 발진 변형 결정 진입불가 도로 기지 평지 숲 산 황야 우주 사막 월면도시 월면 크레이터 암초 바다 전체 개별 명중 필중 위력 필중&위력 무적 없음 방어 깎기 전강화 집중 필중&무적 명중&회피 정지 부대·위력 부대·명&회 부대·명&위 방패 무적&전강화 회복 봉인 근접 부대·방어 삭제 명중&위력 부대·필중 회피 부대·회복'.split()))
W0['宇宙■']='우주벽'
def norm(s): return re.sub(r' +',' ',s.replace('　',' ')).rstrip() if s.strip(' 　') else ''
TEXT=[('stg','\\stg.pck',1),('sak','\\sakusen.pck',1),('btl','battle.pck',10),('bto','btl_o.dat',-1),('opn','OPENING.PCK',1),('ed1','ENDING1.DAT',-1),('ed2','ENDING2.DAT',-1),('qs','K_NAME.PCK',5)]
def names():
    import json,unicodedata
    J=json.load(open('tr/names.json',encoding='utf8')); nz=lambda s:re.sub(r'[\s　・･·]','',unicodedata.normalize('NFKC',s)).lower(); D={}
    for a,v in J.items():
        if isinstance(v,str): D.setdefault(nz(re.sub(r'\[.*?\]','',a)),re.sub(r'\[.*?\]','',v))
    b=get(idx('\\K_NAME.PCK')); O={}; k=0; own={}
    for l in open('tr/act/names.txt',encoding='utf8').read().split('\n'):
        if l.startswith('#'): k=int(l[1:]); own[k]={}
        elif l: own[k].update({int(x.partition('=')[0]):x.partition('=')[2] for x in l.split('/')})
    for k in range(1,5):
        o,s=secs(b)[0][k]; L=[tx8(b[o+a:o+e]) for a,e in lines(b,o,s)]; O[k]={}
        for i,t in enumerate(L):
            if t.strip('　') and not t.startswith('<'): O[k][i]=own[k].get(i) or D[nz(t)]
    return O
def rebuild(b,o,s,K,enc,name,grow=False):
    L=lines(b,o,s); n=len(L); body=bytearray(); off=[]; base=n*4
    for i,(a,e) in enumerate(L):
        off.append(base+len(body)-4*i)
        t=K.get(i); raw=b[o+a:o+e]
        if i==n-1 or t is None or raw[:2]==b'\xff\xff': body+=raw; continue
        body+=enc(t) or b'\0\0'
    r=struct.pack('<%dI'%n,*off)+bytes(body)
    if grow: s=max(s,min(len(r),-(-s//2048)*2048))
    if len(r)>s: raise SystemExit('넘침 %s %d>%d'%(name,len(r),s))
    return r+b[o+len(r):o+s] if 0 else r+bytes(s-len(r))
def make():
    D={}   # 파일번호 → bytearray
    def F(n):
        i=idx(n if '\\' in n else '\\'+n)
        if i not in D: D[i]=bytearray(get(i))
        return D[i]
    T={n:{i:norm(t) for i,t in ko(n).items()} for n,_,_ in TEXT}; NM=names()
    # 12점 글꼴 자리 배정
    use=sorted({c for K in T.values() for t in K.values() for c in t}|{c for v in W0.values() for c in v}); need=[c for c in use if c not in SYM]; bad=[c for c in need if not '가'<=c<='힣']
    keep=set(SYM.values());  slot=[i for i in range(84,len(T4)) if i not in keep]; M=dict(SYM); M.update(zip(need,slot)); tail=max(M[c] for c in need)+1; assert max(keep)<tail or 1; tail=max(tail,max(k for k in keep)+1); print('끝 자리',tail,len(T4)); print('12점 한글',len(need),'빈 자리',len(slot),'글꼴에 없는 글자',bad)
    f=F('FONT_F.DAT')
    def pack(a): a=a.reshape(a.shape[0],-1,4).astype(np.uint8); return (a[...,0]<<6|a[...,1]<<4|a[...,2]<<2|a[...,3]).tobytes()
    def gl(c,font,w):
        m=mask(c,font); g=np.zeros((12,w),bool); q=m[2:14,1:1+w]; g[:q.shape[0],:q.shape[1]]=q; g=g[:11,:w-1] if w==12 else g[:11]; q=shade(g,1,2)[:12,:w]; return q
    for c in need: f[M[c]*36:M[c]*36+36]=pack(gl(c,GL,12))
    for c,x in (('.',5),(',',3),('!',9),('?',8),('·',6),(':',7)): f[x*36:x*36+36]=pack(gl(c,GL,12))
    e12=lambda t:struct.pack('<%dH'%len(t),*(M[c] for c in t))
    for n,fn,k in TEXT:
        b=F(fn); o,s=secs(bytes(b))[0][k] if k>=0 else (0,len(b)); b[o:o+s]=rebuild(bytes(b),o,s,T[n],e12,n,k<0)
    b=F('K_NAME.PCK')
    for k in (0,6):
        o,s=secs(bytes(b))[0][k]; L=[tx(b[o+a:o+e]).rstrip('　') for a,e in lines(b,o,s)]; b[o:o+s]=rebuild(bytes(b),o,s,{i:W0[t] for i,t in enumerate(L) if t in W0},e12,'이름%d'%k); print('안 옮긴 말',k,{t for t in L if t not in W0})
    # 8점 글꼴
    f8=F('FONT8_F.DAT'); S8={c:i for i,c in enumerate(T8) if not re.match(r'[\u3040-\u30ff\u4e00-\u9fff]',c)}; S8.update({'　':0,' ':0,'(':3,')':4,'-':5,'·':1})
    use=sorted({c for K in NM.values() for t in K.values() for c in t}); need=[c for c in use if c not in S8]; slot=[i for i,c in enumerate(T8) if S8.get(c)!=i and i>6]+list(range(206,256)); far=[i for i in range(342,2100) if i*24-8192>=tail*36 and i*24-8192+24<=len(f)]; slot+=far; print('8점 글자',len(need),'빈 자리',len(slot),[c for c in need if not '가'<=c<='힣'])
    S8.update(zip(need,slot)); f8+=bytes(256*24-len(f8))
    for c in need:   # 256번 뒤는 메모리에서 바로 이어지는 12점 글꼴의 남는 칸
        q=pack(gl(c,GC,8)); i=S8[c]*24
        if S8[c]<256: f8[i:i+24]=q
        else: f[i-8192:i-8192+24]=q
    e8=lambda t:struct.pack('<%dH'%len(t),*(S8[c] for c in t))
    for k,K in NM.items(): o,s=secs(bytes(b))[0][k]; b[o:o+s]=rebuild(bytes(b),o,s,K,e8,'이름%d'%k)
    for (n,k),v in allui().items(): q=F(n); o,s=secs(bytes(q))[0][k]; assert len(v)==s; q[o:o+s]=v
    for n,v in missions().items(): q=F(n); o,s=secs(bytes(q))[0][0]; q[o:o+s]=v
    for n,g,ps,x1,y,gr in (('TITLE_F.PCK',6,4,292,134,150),('INTER_F.PCK',5,3,292,147,150)): q=F(n); o,s=secs(bytes(q))[0][g]; q[o:o+s]=logo(n,g,ps,x1,y,gr).tobytes()
    q=F('WSHOWTO.PCK'); o,s=secs(bytes(q))[0][2]; q[o:o+s]=howto()
    from act_ms import allms
    for n,v in allms().items():
        if isinstance(n,str): q=F(n); assert len(q)==len(v); q[:]=v
    return D
MI={1:('오데사',['아 바오아 쿠 최종 결전에서 지온군과','프로스트 형제를 꺾은 개더비트 부대는','돌연 오데사에 출현한다.','현지 연방군을 도와 지온군과 싸운다…'],'넬 아가마 격침'),
2:('벨파스트',['보급을 위해 벨파스트에 기항한','개더비트 부대는 지온군과 OZ의','습격을 받았다…'],'넬 아가마 격침'),
3:('하와이',['OZ가 하와이에 있다는 정보를 얻은','개더비트 부대는 결전을 벌이고자','하와이 제도 진주만 기지를 공격한다…'],'넬 아가마 격침'),
4:('위성 궤도',['패주한 OZ를 쫓아 우주로 올라온','개더비트 부대는 시마 가라하우가','이끄는 해병대의 매복에 걸렸다…'],'넬 아가마 격침'),
5:('『D·O·M·E』',['『D·O·M·E』라 자칭하는 존재에게서','정보를 얻은 개더비트 부대는','『D·O·M·E』를 OZ로부터 해방하고자','달로 향했다…'],'넬 아가마 격침'),
6:('달 궤도',['OZ의 손에서 『D·O·M·E』를 해방한','개더비트 부대는 달 궤도에서','마지막 결전에 나선다…'],'넬 아가마 격침'),
7:('오데사',['오데사 작전에 참가한 화이트베이스대는','「이세계에서 왔다」는 사나이 젝스와','협력하여 지온군과 싸운다…'],'화이트베이스 격침'),
8:('하와이',['OZ가 하와이에 있다는 정보를 얻은','화이트베이스대와 젝스는','OZ에 결전을 벌이고자','하와이 제도 진주만 기지를 공격한다…'],'화이트베이스 격침'),
11:(None,['플레이어 부대로 겨루는 대전입니다.','전술을 구사해 적군을 쓰러뜨리세요.'],'아군 전멸')}
def clean(a,p,box,bright):
    """box 안 밝은 글자(와 그늘)를 지우고 둘레 무늬로 메움"""
    x0,y0,x1,y1=box; q=a[y0:y1,x0:x1]; c=p[q].astype(int); L=c.sum(2); m=bright(c); d=m.copy()
    for dy in(-1,0,1):
        for dx in(-1,0,1): d|=np.roll(m,(dy,dx),(0,1))
    H,W=q.shape; src=q.copy(); 
    for y,x in zip(*np.where(d)):
        for r in range(1,W):
            t=next(((yy,xx) for yy,xx in ((y,x-r),(y,x+r),(y-r,x),(y+r,x)) if 0<=yy<H and 0<=xx<W and not d[yy,xx]),None)
            if t: q[y,x]=src[t]; break
    return d
def near(p,c): return int(((p.astype(int)-c)**2).sum(1).argmin())
def put(a,p,t,x,y,main,dark,font=GL,align='l',limit=999):
    m=mask(t,font); f=bbox(m)
    if f[3]-f[2]>limit: m=mask(t,GC); f=bbox(m)
    g=shade(m[1:13,f[2]:f[3]],1,2); W=g.shape[1]
    if W>limit+1: print('  작전 화면 글자 넘침',t,W,limit)
    if align=='c': x-=W//2
    R=a[y:y+g.shape[0],x:x+W]; g=g[:R.shape[0],:R.shape[1]]; R[g==2]=near(p,dark); R[g==1]=near(p,main)
def missions():
    O={}; lit=lambda c:c.min(2)>=128; yel=lambda c:(c[...,0]>120)&(c[...,2]<c[...,0]-50)
    for n,(tt,body,lose) in MI.items():
        b=get(idx('\\K_MISSION%d.PCK'%n)); S=secs(b)[0]; a=np.frombuffer(b[S[0][0]:S[0][0]+65536],np.uint8).reshape(256,256).copy(); p=pal(b[S[1][0]:S[1][0]+512])
        dx=0
        if tt: clean(a,p,(90,32,206,50),lambda c:c.min(2)>=105); f=ImageFont.truetype('fonts/Galmuri14.ttf',15); m=mask2(tt,f); y0,y1,x0,x1=bbox(m); m=m[y0:y1,x0:x1]; X=145-m.shape[1]//2+(0 if n!=5 else 1); Y=41-m.shape[0]//2; s=shade(m,1,2); R=a[Y:Y+s.shape[0],X:X+s.shape[1]]; R[s==2]=near(p,(24,24,24)); R[s==1]=near(p,(232,232,232))
        ys=69 if n==11 else 60; L=len(re.findall('.',''))+len(body); N0={1:4,2:3,3:3,4:3,5:4,6:3,7:3,8:4,11:2}[n]
        x=36 if n==5 else 34; x=35 if n==5 else x
        clean(a,p,(25,ys-3,256,ys+16*N0-1),lambda c:c.min(2)>=112)
        for i,t in enumerate(body): put(a,p,t,(x if n!=11 else 34),ys+16*i,(232,232,232),(16,16,16),GC if 0 else GL,limit=221)
        for y,t in ((140,'승리 조건  적군 전멸'),(164,'패배 조건  '+lose)): clean(a,p,(50,y-2,239,y+14),yel); put(a,p,t,59,y,(248,176,32),(32,16,0))
        O['K_MISSION%d.PCK'%n]=a.tobytes()
    return O
def mask2(t,f):
    im=Image.new('L',(int(f.getlength(t))+16,26)); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((2,3),t,font=f,fill=255); return np.array(im)>0
def logo(n,g,ps,x1,y,gray=240):
    """로고 아래 동영상 자막처럼 작은 한글(흰 글자+어두운 테두리)"""
    b=get(idx('\\'+n)); S=secs(b)[0]; a=np.frombuffer(b[S[g][0]:S[g][0]+98304],np.uint8).reshape(256,384).copy(); P=pal(b[S[ps][0]:S[ps][0]+512]).astype(float)
    f=ImageFont.truetype('fonts/NanumSquareNeo-dEb.ttf',44); t='SD건담 G제네레이션 액션 버전'; w=int(f.getlength(t))//4+6; im=[]
    for k in(0,5): q=Image.new('L',(w*4,64)); ImageDraw.Draw(q).text((10,6),t,font=f,fill=255,stroke_width=k); im.append(np.asarray(q.resize((w,16),Image.BOX),float)/255)
    c,s=im; R=a[y:y+16,x1-w:x1]; o=P[R]*(1-s[...,None]*.85)*(1-c[...,None])+gray*c[...,None]; m=s>.05
    d=((o[:,:,None]-P)**2).sum(-1); R[m]=d.argmin(-1)[m]; return a
HOW=[(8,'【통신 순서】'),(9,'1) 플레이스테이션 준비'),(17,'· 슬롯 1에 15블록 이상 비어 있는 포켓스테이션을'),(22,'꽂아 주세요.'),(9,'2) 원더스완 준비'),(17,'· “개더비트”와 원더웨이브를 연결하고 전원을 켜세요.'),(17,'· 메뉴에서 「통신」→「원더웨이브」를 골라 대기시킵니다.'),(17,'· 두 기기 사이에 물건을 놓지 마세요.'),(9,'3) 준비 완료'),(17,'· 준비가 끝나면 ○ 버튼을 눌러 진행하세요.'),(17,'· 통신 중에는 기기를 움직이거나 전원을 끄지 마세요.')]
def howto():
    b=get(idx('\\WSHOWTO.PCK')); S=secs(b)[0]; o,s=S[2]; a=np.frombuffer(b[o:o+s],np.uint8).reshape(256,256).copy(); p=pal(b[S[1][0]:S[1][0]+512]); dk=lambda c:c.sum(2)<510
    clean(a,p,(5,6,256,155),dk)
    for bx in ((0,170,13,256),(24,168,40,208),(48,168,61,197)): clean(a,p,bx,dk)
    k=near(p,(16,12,8))
    for i,(x,t) in enumerate(HOW):
        m=mask2(t,GC); f=bbox(m); y=7+i*13+(2 if i else 0); q=m[3:17,f[2]:f[3]]; w=q.shape[1]
        if x+w>255: print('  안내 넘침',t,x+w)
        R=a[y:y+14,x:x+w]; R[q[:,:R.shape[1]]]=k
    return a.tobytes()
def exe():
    b=bytearray(open('orig/4/f/ACT_MAIN.EXE','rb').read())
    c=asm('''blez s3,9f
sw zero,0x18(sp)
sll v0,s3,3
addu v0,v0,s3
sll v0,v0,3
addu v0,v0,s4
1: addiu v0,v0,-2
bne v0,s4,1b
sh zero,0(v0)
sb s2,0x4c4(gp)
2: blez s2,9f
lhu a0,0(s1)
addiu s1,s1,2
addiu s2,s2,-1
sw s3,0x10(sp)
lw a2,0x18(sp)
addu a1,s4,zero
sltiu v0,a0,10
sll v0,v0,2
subu v0,a2,v0
addiu v0,v0,6
sw v0,0x18(sp)
jal 0x80046b28
addu a3,zero,zero
j 2b
nop
9: nop''',0x80046a98); c=c if isinstance(c,bytes) else struct.pack('<%dI'%len(c),*c)
    assert len(c)==27*4,len(c); o=0x46a98-0x10000+2048; b[o:o+len(c)]=c
    # 끝의 반환값(v0=1)·복귀는 그대로
    return bytes(b)
def extra(pak=140700,ex=162226):
    X={}
    for i,b in make().items():
        n,l,c,z=N[i]; o=get(i); assert len(b)<=c*2048,n
        for k in range(c):
            q=bytes(b[k*2048:k*2048+2048]).ljust(2048,b'\0'); w=o[k*2048:k*2048+2048].ljust(2048,b'\0')
            if q!=w: X[pak+l+k]=q
    b=exe(); o=open('orig/4/f/ACT_MAIN.EXE','rb').read()
    for k in range(257):
        if b[k*2048:k*2048+2048]!=o[k*2048:k*2048+2048]: X[ex+k]=b[k*2048:k*2048+2048]
    return X
if __name__=='__main__':
    D=make(); M=missions(); im=Image.new('RGB',(256*3,220*3))
    for i,(n,v) in enumerate(M.items()): b=get(idx('\\'+n)); S=secs(b)[0]; im.paste(Image.fromarray(pal(b[S[1][0]:S[1][0]+512])[np.frombuffer(v,np.uint8).reshape(256,256)][:220]),(i%3*256,i//3*220))
    im.resize((1536,1320),0).save('orig/v1.png'); exe()
