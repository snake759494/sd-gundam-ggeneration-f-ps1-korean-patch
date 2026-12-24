import numpy as np
E=open('orig/1/SLPS_029.00','rb').read()
w=np.frombuffer(E[:len(E)//4*4],'<u4').astype(np.int64)
for st in(1,2,3,4,5,6):
    d=w[st:]-w[:-st]; ok=(d>0)&(d<6000)&(w[:-st]<98400)&(w[st:]<98400)
    for ph in range(st):
        o=ok[ph::st]; z=np.flatnonzero(~o); z=np.concatenate([[-1],z,[len(o)]])
        g=np.diff(z)-1
        for i in np.flatnonzero(g>50):
            a=ph+(z[i]+1)*st; print('stride',st*4,hex(a*4+0x8000f800),'n',g[i],w[a],w[a+(g[i])*st])
