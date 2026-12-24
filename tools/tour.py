# 무대 순회 촬영: tour.py "시리즈글자스테이지 …" [장수] → orig/w/A1.png. 소켓으로 직접 조작, 메모리로 무대가 올라온 것을 확인
import subprocess,sys,os,time,socket,numpy as np
from PIL import Image
M='D:/ps1/SD건담G제네레이션F_일반판/work/all.m3u'
def c(x,t=60):
    for _ in range(200):
        try: s=socket.create_connection(('127.0.0.1',2397+int(os.environ.get('GGF') or 0)),timeout=t); break
        except OSError: time.sleep(0.5)
    s.sendall(x.encode()); o=b''
    while True:
        b=s.recv(65536)
        if not b: return o.decode()
        o+=b
ref=np.array(Image.open('img/ref_menu.png').convert('RGB').resize((160,112)),int)[:75]
def img(f='orig/t%s.png'%os.environ.get('GGF','')): c('shot '+f); return Image.open(f).convert('RGB')
def quit_():
    try: s=socket.create_connection(('127.0.0.1',2397+int(os.environ.get('GGF') or 0)),timeout=3); s.sendall(b'quit'); s.recv(99); s.close(); time.sleep(1)
    except OSError: pass
def start():
    quit_(); subprocess.Popen([sys.executable,'scripts/srv.py',M],stdout=open('srv%s.log'%os.environ.get('GGF',''),'w'),stderr=subprocess.STDOUT); time.sleep(3)
    for k in range(60):
        if abs(np.array(img().resize((160,112)),int)[:75]-ref).mean()<9: return True
        c('p start;w 0.5')
base=lambda: c('rd 8018880c 40').strip()
def warp(s,t):
    global T0; T0=time.time()
    ok=start(); c('fz 800aaf38 %02x00;fz 800aaeea %02x00'%(s,t)); b=base(); print('  메뉴',round(time.time()-T0),flush=True)
    for n in range(60):
        if n in(14,30) and s not in(23,24,25): c('k disc;w 2;k disc;w 3' if s>17 else 'k disc;w 3'); img('orig/w/_d%d.png'%n)
        c('p o;w 0.8' if n<7 or n%3 else 'p start;w 0.8'); q=base()
        if q!=b and q.strip('0'):
            b=q
            print('  ',n,q[:16],round(time.time()-T0),flush=True)
            if n>4: return ok,n
    return ok,-1
def sheet(F,out,W=4):
    F=[f.resize((320,224)) for f in F]; o=Image.new('RGB',(320*W,224*((len(F)+W-1)//W)))
    for i,f in enumerate(F): o.paste(f,(i%W*320,i//W*224))
    o.save(out)
if __name__=='__main__':
    N=int(sys.argv[2]) if len(sys.argv)>2 else 12
    for g in sys.argv[1].split():
        T=time.time()
        try:
            print(g,flush=True); r=warp(ord(g[0])-65,int(g[1:])); F=[]; c('k turbo;w 1;p start;w 2')
            for i in range(N): F.append(img()); c('p o;w 0.3;p o;w 0.3')
            sheet(F,'orig/w/%s.png'%g); print(g,r,c('rd 800aaf38 2;rd 800aaeea 2').split(),'%d초'%(time.time()-T),flush=True)
        except Exception as e: print(g,'오류',repr(e)[:200],flush=True)
    c('quit'); print('끝')
