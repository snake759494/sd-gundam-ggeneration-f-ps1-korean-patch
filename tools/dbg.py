# 타이틀에서 개발자 메뉴로: dbg.py → 이후 step.py
import sys;sys.path.insert(0,'scripts')
from tour import *
def title():
    quit_(); subprocess.Popen([sys.executable,'scripts/srv.py',M],stdout=open('srv.log','w'),stderr=subprocess.STDOUT); time.sleep(3)
    for k in range(120):
        a=np.array(img().resize((160,112)),int)[:75]
        if a.std()>5 and np.corrcoef(a.ravel(),ref.ravel())[0,1]>.5: return k
        c('p start;w 1' if a.mean()>25 else 'w 0.4')
if __name__=='__main__': print('타이틀',title())
