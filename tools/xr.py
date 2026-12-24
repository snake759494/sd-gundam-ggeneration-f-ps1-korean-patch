# 덤프(orig/ram.bin)에서 주소를 참조하는 코드 찾기: xr.py 주소 …  (jal 대상 / lui+lo16)
import sys,struct
r=open('orig/ram.bin','rb').read(); w=struct.unpack('<%dI'%(len(r)//4),r)
for a in sys.argv[1:]:
    a=int(a,16); hi=((a+0x8000)>>16)&0xffff; lo=a&0xffff; o=[]; j=0x0c000000|(a>>2&0x3ffffff)
    for k,v in enumerate(w):
        if v==j: o.append('J%x'%(k*4))
        if v>>26==15 and v&0xffff==hi:
            t=v>>16&31
            for q in range(k+1,min(k+16,len(w))):
                x=w[q]
                if x&0xffff==lo and x>>26 in(9,13,32,33,34,35,36,37,40,41,43) and x>>21&31==t: o.append('%s%x'%('W' if x>>26 in(40,41,43) else 'R',q*4)); break
    print('%x'%a,o)
