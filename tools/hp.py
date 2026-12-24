# 치트: 유닛 목록에서 적(또는 전체) HP를 바꿈. hp.py [적HP]  / 인자 없으면 목록만
import subprocess,sys,struct
def c(x): return subprocess.run([sys.executable,'scripts/c.py',x],capture_output=True,text=True,timeout=60).stdout
c('dump orig/ram.bin'); b=open('orig/ram.bin','rb').read()
for a in range(0xe10ec-0x80*8,0xe10ec+0x80*80,0x80):
    h,z,e,m=struct.unpack_from('<4H',b,a)
    if z==0 and 0<h<60000 and 0<m<400 and e<=m:
        print(hex(a),h,e,m,b[a-44:a].hex(' ',2),b[a+8:a+44].hex(' ',2))
        if len(sys.argv)>1 and a!=0xe10ec: c('wr %x %s'%(0x80000000+a,struct.pack('<I',int(sys.argv[1])).hex()))
