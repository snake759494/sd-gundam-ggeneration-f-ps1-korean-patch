import sys,os,hashlib
sys.path.insert(0,os.path.dirname(__file__))
from iso import Disc
n=sys.argv[1]; import glob
p=[x for x in glob.glob('../*Track 1).bin') if f'(Disc {n})' in x and '[KR]' not in x][0]
d=Disc(p); os.makedirs(f'orig/{n}',exist_ok=True)
for k in d.files:
    if '/' in k or 'WARN' in k: continue
    b=d.get(k); h=hashlib.md5(b).hexdigest(); print(n,k,len(b),h,flush=True)
    if n in '14' or not any(os.path.exists(f'orig/1/{k}') and k==x for x in('DATA.BIN','U_D.BIN')) : open(f'orig/{n}/{k}','wb').write(b)
