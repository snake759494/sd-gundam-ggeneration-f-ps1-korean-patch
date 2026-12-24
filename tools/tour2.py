# 재부팅 없이 무대 순회: [GGF=2] tour2.py "B1 B2 …" [누르기 수] → orig/w/T_<무대>.pkl(서로 다른 화면). 무대 하나 10~30초
import sys,pickle;sys.path.insert(0,'scripts')
from tour import *
R=np.array(Image.open('orig/w/disc_ref.png').resize((320,224)),int)[158:176,40:168].mean(2)>110   # 디스크 안내 글자 모양
small=lambda f:np.array(f.resize((80,56)),int)
def go(g):
    s,t=ord(g[0])-65,int(g[1:]); c('ufz;fz 800aaf38 %02x00;fz 800aaeea %02x00;wr 800aaf72 01;wr 800ab184 0100000001000000d84c0480904c0480'%(s,t))
def ask(f):   # '디스크 안내' 화면인가
    b=np.array(f.resize((320,224)),int)[158:176,40:168].mean(2)>110; return (b&R).sum()>.75*R.sum() and b.sum()<1.4*R.sum()
def one(g,N):
    go(g); F=[]; c('w 1.5'); d=k=0
    while k<N:
        f=img()
        if ask(f):
            d+=1; c('k disc;w 2;p o;w 1.5')
            if d>6: break
            continue
        if np.array(f).mean()>4 and not any(abs(small(f)-small(x)).mean()<2.5 for x in F[-3:]): F.append(f.resize((320,224)))
        q=c('p o;w 0.2;rd 800ab184 5'); k+=1
        if q[8:10]=='05' and k>2: F.append(img().resize((320,224))); break   # 본거지에 들어감
    return F,d
if __name__=='__main__':
    N=int(sys.argv[2]) if len(sys.argv)>2 else 14; t0=time.time()
    print('메뉴',start(),flush=True); c('k turbo')
    for g in sys.argv[1].split():
        for _ in (0,1):
            try: F,d=one(g,N)
            except Exception as e: print(g,'오류',repr(e)[:150],flush=True); F=[]; d=0
            print(g,round(time.time()-t0),'교체',d,'장',len(F),flush=True)
            if len(F)>2: pickle.dump([f.tobytes() for f in F],open('orig/w/T_%s.pkl'%g,'wb')); break
            print('다시 켬',start(),flush=True); c('k turbo')
    c('quit')
