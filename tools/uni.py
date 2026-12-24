# 표기 통일(원문 기준). 줄 수·폭이 넘으면 chk.py가 알려준다
import json,re,glob
D=json.load(open('orig/all.json',encoding='utf8'));I=D['I']
def jo(t,a,b,m):
    for x,y in m: t=t.replace(a+x,b+y)
    return t.replace(a,b)
C2V=[('으로','로'),('을','를'),('이라','라'),('이다','다'),('이','가'),('은','는'),('과','와')]
V2C=[('로','으로'),('를','을'),('가','이'),('는','은'),('와','과'),('라 ','이라 '),('다.','이다.'),('였','이었')]
def fix(s,t):
    t=t.replace('1년전쟁','일년전쟁').replace('포켓 속의 전쟁','주머니 속의 전쟁').replace('신 네오지온','신생 네오지온')
    t=jo(t,'콕핏','콕피트',C2V); t=jo(t,'MS 조종사','MS 파일럿',V2C)
    t=t.replace('아스크레프오스','아스클레피오스').replace('총원 퇴함','전원 퇴함').replace('직속 호위기','호위기').replace('직엄기','호위기').replace('직위기','호위기')
    if 'ファング' in s: t=re.sub(r'(?<![가-힣])팡(?![가-힣]{2})','팽',t)
    if '試作' in s: t=re.sub(r'시작(?=기(?!관|획|세|습)|형|품| ?(?:MS|MA|건담|모빌|병기|기체|1호|2호|3호|\d))','시제',t)
    return t
if __name__=='__main__':
    n=0
    for f in glob.glob('tr/out/*.txt'):
        L=open(f,encoding='utf8').read().split('\n')
        for k,l in enumerate(L):
            if '\t' in l and l[0]!='#':
                i,t=l.split('\t'); u=fix(I[i],t)
                if u!=t: L[k]=i+'\t'+u; n+=1
        open(f,'w',encoding='utf8',newline='\n').write('\n'.join(L))
    p='tr/names.json'; s=open(p,encoding='utf8').read()
    s=s.replace('시작기','시제기').replace('시작형','시제형').replace('아스크레프오스','아스클레피오스'); open(p,'w',encoding='utf8').write(s)
    print(n)
