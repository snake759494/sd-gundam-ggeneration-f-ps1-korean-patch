# 번역표에 없는 틀만 모두 그림: act_all.py → orig/w/ua_<묶음>.png
import sys;sys.path.insert(0,'scripts')
from act_ui import *
O=allui(); S=spec()
for k in 'TIMNFC':
    n,ta,g,gs,w,pq=FILES[k]; h,F,R=parse(O[n,ta]); px=np.frombuffer(O[g,gs],np.uint8).reshape(-1,w); pl=pal(sec(g,pq)) if pq is not None else None
    if pl is None: pl=np.stack([np.arange(256,dtype=np.uint8)*0+60]*3,-1); pl[17]=255; pl[18]=110
    I=[]
    for i,(c,st) in enumerate(F):
        if not c or (i in S[k])!=(len(sys.argv)>1): continue
        try: I.append((i,draw([r for r in R[st:st+c] if r[4] or r[5]],px,pl)))
        except Exception as e: print(k,i,e)
    x=y=m=0; at=[]; W=900
    for i,q in I:
        if x+q.shape[1]+24>W: x=0; y+=m+2; m=0
        at.append((x,y)); x+=q.shape[1]+26; m=max(m,q.shape[0],10)
    im=Image.new('RGB',(W,max(1,y+m)),(70,0,90)); d=ImageDraw.Draw(im)
    for (i,q),(x,y) in zip(I,at): d.text((x,y),str(i),fill=(255,255,0)); im.paste(Image.fromarray(q),(x+22,y))
    im.save('orig/w/ua%d_%s.png'%(len(sys.argv),k)); print(k,len(F),im.size)
