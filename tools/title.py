# 어떤 상태에서든 타이틀 메뉴(New Game)까지 이동
import subprocess,sys,time,numpy as np
from PIL import Image
ref=np.array(Image.open('img/ref_menu.png').convert('RGB').resize((160,112)),int)[:75]
def c(s): return subprocess.run([sys.executable,'scripts/c.py',s],capture_output=True,text=True).stdout
for k in range(30):
    c('shot orig/t.png'); im=Image.open('orig/t.png').convert('RGB'); a=np.array(im.resize((160,112)),int)[:75]
    if abs(a-ref).mean()<9: print('메뉴',k); break
    c('p start;w 1')
else: print('실패')
