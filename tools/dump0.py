import re
pat=re.compile(rb'(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]){2,}')
for f,a,e in(('DATA.BIN',176<<20,181<<20),('OVL.BIN',0,99<<20)):
    b=open('orig/1/'+f,'rb').read()[a:e]; S={}; tot=0
    for m in pat.finditer(b):
        try:s=m.group().decode('cp932')
        except:continue
        if any('\u3040'<=c<='\u30ff' for c in s): S[s]=S.get(s,0)+1; tot+=len(s)
    print(f,len(S),sum(map(len,S)),tot, sorted(S.items(),key=lambda x:-x[1]*len(x[0]))[:15])
