# 개막 이벤트 대사 순회: [GGF=2] tour3.py "A1 A2 …" [대사 장수 16] → orig/w/E_<무대>.pkl
import sys,pickle;sys.path.insert(0,'scripts')
from tour2 import *
M='2c6e1380'; SV='orig/w/menu.sav'   # 제목 화면 상태 저장(만드는 법: 메뉴에서 k f2 0.3 → duck/savestates/*.sav)
def quick():
    quit_(); subprocess.Popen([sys.executable,'scripts/srv.py','D:/ps1/SD건담G제네레이션F_일반판/work/all.m3u',os.path.abspath(SV)],stdout=open('srv%s.log'%os.environ.get('GGF',''),'w'),stderr=subprocess.STDOUT); time.sleep(2)
    for k in range(20):
        if abs(np.array(img().resize((160,112)),int)[:75]-ref).mean()<9: return True
        time.sleep(.5)
def ev(g,N):
    s,t=ord(g[0])-65,int(g[1:]); c('ufz;fz 800aaf38 %02x00;fz 800aaeea %02x00;wr 800aaf72 00;wr 800ab184 0100000001000000d84c0480904c0480;w 1.5'%(s,t))
    F=[]; d=0; t0=time.time(); on=0; same=0
    while len(F)<N and time.time()-t0<50:
        q=c('p o;w 0.12;rd 800ab184 10'); st=q[16:24]
        if st!=M:
            f=img()
            if ask(f): d+=1; c('k disc;w 2;p o;w 1.5')
            if d>6: break
            continue
        on=on or time.time(); f=img().resize((320,224)); a=small(f)
        if np.array(f).mean()>4 and not any(abs(a-small(x)).mean()<2.5 for x in F[-4:]): F.append(f); same=0
        else: same+=1
        if q[8:10]=='05' or same>14: break
    return F,d
if __name__=='__main__':
    N=int(sys.argv[2]) if len(sys.argv)>2 else 16; T0=time.time(); 
    for g in sys.argv[1].split():
        for _ in (0,1):
            try: quick(); c('k turbo'); F,d=ev(g,N)
            except Exception as e: print(g,'오류',repr(e)[:150],flush=True); F=[]; d=0
            print(g,round(time.time()-T0),'교체',d,'장',len(F),flush=True)
            if len(F)>1: pickle.dump([f.tobytes() for f in F],open('orig/w/E_%s.pkl'%g,'wb')); break
    c('quit')
