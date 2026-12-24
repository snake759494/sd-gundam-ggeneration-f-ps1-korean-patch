# DATA.BIN 전체를 섹터 경계 머리말로 훑어 형식별로 정리
import struct,collections
D=open('orig/1/DATA.BIN','rb').read()
c=collections.Counter(); runs=[]
for o in range(0,len(D),2048):
    m=D[o:o+4]
    if m[:3]==b'PKD' or m in(b'NPAC',b'pQES',b'pBAV') or m==b'\x10\0\0\0': c[m]+=1
print(c)
# FF 채움으로 구분된 구간들: 텍스트 영역 176M~181M
prev=None
o=176<<20; starts=[]
while o<181<<20:
    if D[o-4:o]==b'\xff'*4 and D[o:o+4]!=b'\xff'*4: starts.append(o)
    o+=2048
print(len(starts))
for s in starts[:40]+starts[-15:]: print(hex(s),hex(s//2048),D[s:s+32].hex(' ',4),D[s:s+40].decode('cp932','replace').replace('\n','|').replace('\0','.'))
