import re,numpy as np
E=open('orig/1/SLPS_029.00','rb').read()[0x800:]; B=0x80010000
# 16KB 단위: 0비율, jr ra 수(코드), SJIS 글자 수
for o in range(0,len(E),0x4000):
    b=E[o:o+0x4000]; z=b.count(0)/len(b); jr=sum(b[i:i+4]==b'\x08\0\xe0\x03' for i in range(0,len(b),4))
    sj=sum(len(m.group())//2 for m in re.finditer(rb'(?:[\x81-\x84\x88-\x9f][\x40-\xfc]){4,}',b))
    print(hex(B+o),'%.2f'%z,jr,sj,end=' | ' if (o//0x4000)%4!=3 else '\n')
z=np.frombuffer(E,np.uint8)==0
i=np.flatnonzero(np.diff(np.concatenate([[0],z.view(np.int8),[0]])))
r=i.reshape(-1,2); 
print('\n0 구간',[(hex(B+a),b-a) for a,b in r if b-a>1500])
