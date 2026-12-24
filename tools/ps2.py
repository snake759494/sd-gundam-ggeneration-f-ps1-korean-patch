import sys; sys.path.insert(0,'scripts')
from para import *
from ovl import L,O
def run(nm,b,base=0):
    # 머리+끝이 확실한 것만: 문자열이 good 이고 겹치지 않음
    last=-1; out=[]
    for o,s in scan(b):
        if o<last: continue
        t=s
        if good(s):
            # 다음 머리(0x8xxx)까지의 단어 수로 자름
            out.append((o,s)); last=o+4
    print('==',nm,len(out)); print(' | '.join('%x:%s'%(base+o,s.rstrip('　')[:18]) for o,s in out)[:int(sys.argv[1])])
run('EXE-ro',E[:0x1a000],0x80010000); run('EXE-data',E[0x8c000:0x9b000],0x8009c000)
for i in range(0,7): s,n=L[i]; run('OVL%d'%i,O[s*2048:s*2048+n])
