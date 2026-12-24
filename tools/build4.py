# 디스크4(프리미엄 디스크) 한글판: python -X utf8 scripts/build4.py [-v 미리보기.png]
import sys,os,glob,struct,shutil;sys.path.insert(0,'scripts')
import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont
from masm import asm
from iso import Disc
SRC=glob.glob('../*(Disc 4) (Premium Disc) (Track 1).bin')[0]; OUT=SRC.replace('.bin',' [KR].bin')
NEWG=0x8010f4a0; EXT=3   # 글꼴이 실제로 놓일 곳(BSS 바로 뒤, 힙 시작을 그만큼 밀어냄), 늘릴 섹터 수
def texts():
    r={}
    for l in open('tr/d4.txt',encoding='utf8'):
        if l[0]!='#' and '=' in l: k,v=l.rstrip('\n').split('=',1); r[int(k,16)]=v
    return r
def exe():
    b=bytearray(open('orig/4/SLPS_029.15','rb').read()); T=texts(); CH={}
    F=ImageFont.truetype('fonts/Galmuri14.ttf',15); G=bytearray()
    def code(c):
        if c not in CH:
            CH[c]=len(CH); im=Image.new('1',(16,15)); w=int(F.getlength(c)); ImageDraw.Draw(im).text((0 if w>=15 or c=='」' else 9 if c=='「' else (16-w)//2 if c not in " .,'" else 1,-1),c,font=F,fill=1)
            if c in '.,': im.paste(1,(2,12,4,14))
            G.extend(im.tobytes())
        n=CH[c]; return bytes((0x90+(n>>7),0x80|n&127))
    def enc(s):
        o=b''; i=0
        while i<len(s):
            if s.startswith('{p}',i): o+=b'p'; i+=3
            elif s[i:i+2] in('f1','f2'): o+=s[i:i+2].encode(); i+=2
            elif s[i]=='|': o+=b'\n'; i+=1
            else: o+=code(s[i]); i+=1
        return o+b'\0'
    a2f=lambda a:a-0x80010000+0x800
    put=lambda a,d: b.__setitem__(slice(a2f(a),a2f(a)+len(d)),d)
    for c in " .,'": code(c)   # 앞의 네 글자는 반 칸만 나아감
    E={k:enc(v) for k,v in T.items()}; assert len(G)<=EXT*2048-0x20,len(G); G+=bytes(-len(G)%4)
    # 원문 자리 + 비게 된 BIOS 글자 주소 계산 함수 자리에 번역문을 다시 배치
    FREE=[]
    for k in sorted(T):
        e=b.index(0,k); e=(e//4+1)*4; b[k:e]=bytes(e-k)
        if FREE and FREE[-1][1]==k: FREE[-1][1]=e
        else: FREE.append([k,e])
    FREE.append([a2f(0x8001e5a0),a2f(0x8001ea8c)])
    W=np.frombuffer(bytes(b),'<u4').copy()
    for k,s in sorted(E.items(),key=lambda x:-len(x[1])):
        f=min((f for f in FREE if f[1]-f[0]>=len(s)),key=lambda f:f[1]-f[0]); p=f[0]; f[0]+=(len(s)+3)//4*4; b[p:p+len(s)]=s
        old,new=k+0x8000f800,p+0x8000f800; h=np.nonzero(W==old)[0]
        if k==0x9ac+0x800:
            assert not len(h) and struct.unpack_from('<I',b,a2f(0x800181c4))[0]==0x24c609ac; put(0x800181c0,asm('lui a2,%#x'%((new+0x8000)>>16),0)); put(0x800181c4,asm('addiu a2,a2,%d'%((new&0x7fff)-(new&0x8000)),0))
        else:
            assert len(h)==1,(hex(k),h); struct.pack_into('<I',b,int(h[0])*4,new)
    f=max(FREE,key=lambda f:f[1]-f[0]); h=f[0]-0x800+0x80010000; f[0]+=0x24
    q=asm('''addiu v0,a2,-0x7080
    addiu v0,v0,-0x2000
    sltiu v0,v0,4
    beqz v0,1f
    nop
    addiu s1,s1,-8
    1: j 0x80012a28
    nop''',h); put(h,q); put(0x80012b90,asm('jal %#x'%h,0x80012b90))
    hi,lo=(NEWG+0x8000)>>16,(NEWG&0x7fff)-(NEWG&0x8000)
    c=asm(f'''andi v0,a0,0xffff
    addiu v0,v0,-0x7080
    addiu v0,v0,-0x2000
    sltiu v1,v0,0x200
    beqz v1,1f
    srl v1,v0,8
    sll v1,v1,7
    andi v0,v0,0x7f
    addu v0,v0,v1
    sll v1,v0,5
    sll v0,v0,1
    subu v0,v1,v0
    lui v1,{hi}
    addiu v1,v1,{lo}
    jr ra
    addu v0,v0,v1
    1: j 0x8001e54c
    nop''',0x8001e49c); assert len(c)<=0xb0; put(0x8001e49c,c)
    c=asm(f'''lui t0,0x8004
    ori t0,t0,0x4000
    lui t1,{hi}
    addiu t1,t1,{lo}
    addiu t2,t0,{len(G)}
    1: lw t3,0(t0)
    addiu t0,t0,4
    sw t3,0(t1)
    bne t0,t2,1b
    addiu t1,t1,4
    j 0x8003038c
    nop''',0x8001e55c); assert len(c)<=0x44; put(0x8001e55c,c)
    assert struct.unpack_from('<I',b,a2f(0x800303cc))[0]==0x2484f498
    put(0x800303cc,asm('addiu a0,a0,%d'%(-0xb60+(len(G)+15)//8*8),0))
    struct.pack_into('<I',b,0x10,0x8001e55c); struct.pack_into('<I',b,0x1c,0x34000+EXT*2048)
    print('디스크4 글자',len(CH),'글꼴',len(G),'남은 글자 자리',sum(f[1]-f[0] for f in FREE)); return bytes(b)+bytes(G).ljust(EXT*2048,b'\0')
# ---- 그림 ----
def fnt(f,s): return ImageFont.truetype('fonts/'+dict(E='NanumSquareNeo-dEb',H='NanumSquareNeo-eHv',S='SeoulHangangEB',B='NanumSquareNeo-cBd')[f]+'.ttf',s)
def glyph(text,f,w,h):
    """글자 상자를 정확히 w×h 로 맞춘 알파"""
    F=fnt(f,h*6); x0,y0,x1,y1=F.getbbox(text); im=Image.new('L',(x1-x0,y1-y0)); ImageDraw.Draw(im).text((-x0,-y0),text,font=F,fill=255)
    return np.asarray(im.resize((w,h),Image.BOX if 0 else Image.LANCZOS),float)/255
def menu():
    b=bytearray(open('orig/4/f/MENU_GRAPH_MENU.TIM','rb').read()); a=np.frombuffer(bytes(b[4128:4128+384*480]),np.uint8).reshape(480,384).copy()
    P=[np.array([((v&31)*255/31,(v>>5&31)*255/31,(v>>10&31)*255/31) for v in struct.unpack_from('<256H',b,20+512*k)]) for k in range(8)]
    Q=[np.array(struct.unpack_from('<256H',b,20+512*k)) for k in range(8)]
    pos=[(0,0),(0,80),(0,160),(192,0),(192,80)]; R=[P[k][a[y:y+80,x:x+160]].copy() for k,(x,y) in enumerate(pos)]
    # 글자 자리(글자+그림자). 배경은 다섯 단추가 같은 무늬이므로 글자가 없는 다른 단추에서 빌려 온다
    TX=[(2,10,158,54),(2,10,158,54),(28,16,128,66),(46,16,114,66),(40,14,112,68)]; K=[]
    for i,(x0,y0,x1,y1) in enumerate(TX):
        m=np.zeros((80,160),bool); m[y0:y1,x0:x1]=1
        if i<2: m[54:71,44:118]=1
        K.append(m)
    # 원문 글자 화소(글자색에 가까움)와 둘레만 실제로 지운다
    out=[r.copy() for r in R]
    def clean(i,box,col,tol,grow):
        x0,y0,x1,y1=box; d=np.abs(R[i]-np.array(col)).max(2)<tol; m=np.zeros((80,160),np.uint8); m[y0:y1,x0:x1]=d[y0:y1,x0:x1]; m=cv2.dilate(m,np.ones(grow,np.uint8),anchor=(0,0) if grow[0]>3 else (-1,-1))>0
        m[:,:4]=0; m[:,157:]=0; m[:y0]=0; m[y1:]=0; m[:,:x0]=0; m[:,x1:]=0
        im=cv2.inpaint(np.clip(R[i],0,255).astype(np.uint8),m.astype(np.uint8)*255,2,cv2.INPAINT_TELEA).astype(float); got=np.zeros((80,160),bool)
        for j in (3,2,4,1,0):
            if j==i: continue
            ok=~K[i]&~K[j]; ok[:6]=0; ok[72:]=0; ok[:,:8]=0; ok[:,150:]=0; u=m&~K[j]&~got
            if ok.sum()<200 or not u.any(): continue
            for c in range(3):
                A=np.stack([R[j][ok][:,c],np.ones(ok.sum())],1); s=np.linalg.lstsq(A,R[i][ok][:,c],rcond=None)[0]; im[...,c][u]=R[j][u][:,c]*s[0]+s[1]
            got|=u
        out[i][m]=np.clip(im[m],0,255)
    def draw(i,text,f,box,col,shadow=None):
        x0,y0,x1,y1=box; g=glyph(text,f,x1-x0,y1-y0); o=out[i]
        if shadow:
            sh=np.zeros((80,160)); dx,dy,s=shadow; sh[y0+dy:y1+dy,x0+dx:x1+dx]=np.clip(g,0,1); o*=1-cv2.GaussianBlur(sh,(0,0),.7)[...,None]*s
        g=np.clip(g*1.1,0,1)[...,None]; o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-g)+np.array(col,float)*g
    W=(255,255,255)
    for i,t in ((0,'크게 보기'),(1,'선명하게 보기')):
        clean(i,(77,11,157,22),W,150,(3,3)); clean(i,(42,57,120,71),W,170,(5,5))
        draw(i,'전용 소프트웨어','E',(80,12,150,21),W); w=58 if i==0 else 76; draw(i,t,'E',(80-w//2,57,80+w//2,69),W,(1,1,.5))
    for i,t,bx,er in ((2,'명장면',(33,19,124,62),(30,16,131,66)),(3,'설정',(50,19,111,62),(47,16,116,66))):
        c=np.median(R[i][30:55,60:100].reshape(-1,3),0); core=R[i][19:62,50:108].reshape(-1,3); q,n=np.unique(core.round(),axis=0,return_counts=True); c=q[n.argmax()]
        clean(i,er,c,48,(5,5)); draw(i,t,'H',bx,c,(3,3,.55))
    for k in range(4):
        x,y=pos[k]; ch=(np.abs(out[k]-R[k]).max(2)>.5); p=P[k]; d=((out[k][ch][:,None]-p[None])**2).sum(2); d[:,Q[k]==0]=1e12
        a[y:y+80,x:x+160][ch]=d.argmin(1)
    b[4128:4128+384*480]=a.tobytes(); return bytes(b),[P[k][a[y:y+80,x:x+160]] for k,(x,y) in enumerate(pos)]
def kai():
    b=bytearray(open('orig/4/f/MENU_GRAPH_KAI_MOJI.TIM','rb').read()); g=glyph('※ 이 영상은 개발 중인 것입니다.','E',238,14); a=np.zeros((16,256)); a[1:15,9:247]=np.clip(g*1.15,0,1)*255
    b[20:20+16*768]=np.repeat(a[...,None],3,2).astype(np.uint8).tobytes(); return bytes(b),a
def title():
    import bimg,tim
    b=bytearray(open('orig/4/f/MENU_GRAPH_OMAKETB0.TIM','rb').read()); t=tim.scan(b)[0]; a=np.array(tim.idx(b,t),np.int64).reshape(480,640) if hasattr(tim,'idx') else None
    bimg.over(a,b,t,628,445,'SD건담 G제네레이션-F 프리미엄 디스크'); tim.put(b,t,a.tolist()); return bytes(b),tim.img(b,t).convert('RGB')
def files(): return {'MENU/GRAPH/MENU.TIM':menu()[0],'MENU/GRAPH/KAI_MOJI.TIM':kai()[0],'MENU/GRAPH/OMAKETB0.TIM':title()[0],'SLPS_029.15':exe()}
def build(extra={}):
    """extra: {섹터: 2352바이트에서 24~2072 자리에 넣을 2048바이트}"""
    from cdsec import _fast,_E,_F,_B
    X=Disc(SRC); f=open(SRC,'rb'); W={}
    def sec(l): f.seek(l*2352); return np.frombuffer(f.read(2352),np.uint8).copy()
    for k,d in files().items():
        l,s=X.files[k]
        for i in range((len(d)+2047)//2048): W[l+i]=d[i*2048:i*2048+2048].ljust(2048,b'\0')
        if len(d)!=s: exe_l,exe_n,exe_o=l,len(d),s
    # 실행파일 뒤를 늘리고 SYSTEM.CNF 를 빈 자리로 옮김
    cl,cs=X.files['SYSTEM.CNF']; nl=exe_l+(exe_n+2047)//2048+2; assert cl==exe_l+(exe_o+2047)//2048
    assert not any(sec(l)[24:2072].any() for l in range(cl+1,nl+1)); W[nl]=sec(cl)[24:2072].tobytes()
    root=struct.unpack_from('<I',sec(16)[24:].tobytes(),158)[0]; r=bytearray(sec(root)[24:2072].tobytes())
    for n,l,s in ((b'SLPS_029.15;1',exe_l,exe_n),(b'SYSTEM.CNF;1',nl,cs)):
        p=r.index(n)-33; struct.pack_into('<I',r,p+2,l); struct.pack_into('>I',r,p+6,l); struct.pack_into('<I',r,p+10,s); struct.pack_into('>I',r,p+14,s)
    W[root]=bytes(r); W.update(extra)
    if not os.path.exists(OUT): shutil.copyfile(SRC,OUT)
    g=open(OUT,'r+b'); old=set()
    if os.path.exists('orig/w4.pkl'): import pickle; old=pickle.load(open('orig/w4.pkl','rb'))
    for l in old-set(W): g.seek(l*2352); g.write(sec(l).tobytes())
    for l,d in W.items():
        w=sec(l).astype(np.int64)
        if l in range(cl,nl+1): w[16:24]=np.tile([0,0,8 if l not in(nl,) else 0x89,0],2)
        assert not w[18]&0x20; w[24:2072]=np.frombuffer(d,np.uint8); _fast(w,_E,_F,_B); g.seek(l*2352); g.write(w.astype(np.uint8).tobytes())
    import pickle; pickle.dump(set(W),open('orig/w4.pkl','wb'))
    c=glob.glob('../*(Disc 4) (Premium Disc).cue')[0]; open(c[:-4]+' [KR].cue','w').write(open(c).read().replace('(Track 1).bin','(Track 1) [KR].bin')); print('디스크4 변경 섹터',len(W))
if __name__=='__main__':
    if '-v' in sys.argv:
        m=Image.new('RGB',(1300,1010)); V=menu()[1]
        for i in range(4): m.paste(Image.fromarray(V[i].astype(np.uint8)).resize((640,320),0),(i%2*650,i//2*330))
        m.paste(Image.fromarray(kai()[1].astype(np.uint8)).resize((1024,64),0),(0,665)); m.paste(title()[1].crop((0,340,640,480)),(0,740)); m.save(sys.argv[-1])
    else:
        import act4,pickle; X=act4.extra()
        if os.path.exists('orig/mvk4.pkl'): M=pickle.load(open('orig/mvk4.pkl','rb')); assert not set(M)&set(X); X.update(M)
        build(X)
