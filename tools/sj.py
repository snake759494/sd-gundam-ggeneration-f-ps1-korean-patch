# Shift-JIS 연속 문자열 통계
import re,sys
pat=re.compile(rb'(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]){4,}')
for f in sys.argv[1:]:
    b=open(f,'rb').read(); res={}
    n=tot=0; ex=[]
    for m in pat.finditer(b):
        try:s=m.group().decode('cp932')
        except: continue
        k=sum('\u3040'<=c<='\u30ff' for c in s)
        if k*3<len(s): continue
        n+=1; tot+=len(s); res[m.start()>>20]=res.get(m.start()>>20,0)+len(s)
        if n%max(1,1)==0 and len(ex)<4000: ex.append((m.start(),s))
    print(f,n,tot); print(' '.join(f'{k}:{v}' for k,v in res.items() if v>200))
    for o,s in ex[::max(1,len(ex)//25)]: print('  %x %s'%(o,s[:60]))
