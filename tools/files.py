import struct
E=open('orig/1/SLPS_029.00','rb').read()[0x800:]; B=0x80010000
u32=lambda a:struct.unpack_from('<I',E,a-B)[0]
def cs(a): e=E.index(b'\0',a-B); return E[a-B:e]
TOK=[]; a=0x8009e200
while E[u32(a)-B]: TOK.append((cs(u32(a)),cs(u32(a+4)))); a+=8
def exp(b):
    for l,c in TOK: b=b.replace(c,l)
    return b.decode('latin1')
F={}; ORD=[]
for i in range(6127):
    o=struct.unpack_from('<H',E,0x6bc4+i*2)[0]; v=u32(0x80010c04+i*4)
    n=exp(cs(0x80019ba4+o)); F[n]=(v&0xfffff,v>>20,i); ORD.append(n)
D=None
def data():
    global D
    if D is None: D=open('orig/1/DATA.BIN','rb').read()
    return D
def get(n): s,c,_=F[n]; return data()[s*2048:(s+c)*2048]
if __name__=='__main__':
    import collections,re
    print(TOK)
    pat=re.compile(rb'(?:[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]){3,}')
    g=collections.OrderedDict()
    for n in ORD:
        b=get(n); k=re.sub(r'\d+','#',n); k=re.sub(r'/[A-Z]_ROOM','/?_ROOM',k)
        t=0
        for m in pat.finditer(b):
            try:s=m.group().decode('cp932')
            except:continue
            if sum('\u3040'<=c<='\u30ff' for c in s)*3>=len(s): t+=len(s)
        x=g.setdefault(k,[0,0,0,n,b[:4]]); x[0]+=1;x[1]+=F[n][1];x[2]+=t
    for k,x in g.items(): print(k,x)
    tot=sorted((v[0],v[1],k) for k,v in F.items()); 
    e=0
    for s,c,k in tot:
        if s!=e: print('gap',e,s,k)
        e=max(e,s+c)
