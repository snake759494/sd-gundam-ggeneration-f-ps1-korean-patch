import sys,struct
class Disc:
    def __init__(s,path,mode='rb'):
        s.f=open(path,mode); s.files={}
        r=s.sec(16); root=r[156:190]; s.walk(struct.unpack('<I',root[2:6])[0],struct.unpack('<I',root[10:14])[0],'')
    def sec(s,l,n=2048,off=24):
        s.f.seek(l*2352+off); return s.f.read(n)
    def raw(s,l,cnt=1):
        s.f.seek(l*2352); return s.f.read(2352*cnt)
    def read(s,l,size):
        n=(size+2047)//2048; b=s.raw(l,n)
        return b''.join(b[i*2352+24:i*2352+2072] for i in range(n))[:size]
    def walk(s,l,size,p):
        d=s.read(l,size); i=0
        while i<len(d):
            n=d[i]
            if n==0: i=(i//2048+1)*2048; continue
            e=d[i:i+n]; nl=e[32]; nm=e[33:33+nl]
            lb,sz=struct.unpack('<I',e[2:6])[0],struct.unpack('<I',e[10:14])[0]
            if nm not in(b'\0',b'\1'):
                q=p+nm.decode('latin1').split(';')[0]
                if e[25]&2: s.walk(lb,sz,q+'/')
                else: s.files[q]=(lb,sz)
            i+=n
    def get(s,n): return s.read(*s.files[n])
if __name__=='__main__':
    d=Disc(sys.argv[1])
    for k,(l,s) in sorted(d.files.items(),key=lambda x:x[1]): print(f'{l:7d} {s:10d} {k}')
