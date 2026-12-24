import struct
O=open('orig/1/OVL.BIN','rb').read()
L=[]
for i in range(256):
    s,n=struct.unpack_from('<II',O,i*8)
    if n==0: break
    L.append((s,n))
if __name__=='__main__':
    print(len(L))
    for i,(s,n) in enumerate(L):
        nx=L[i+1][0] if i+1<len(L) else len(O)//2048
        b=O[s*2048:s*2048+n]; print(i,s,hex(n),(nx-s)*2048-n, b[:24].hex(' ',4))
