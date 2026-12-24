import sys,json,re,unicodedata,os
N=lambda s:unicodedata.normalize('NFKC',s).replace('·','・')
G={}
for g in '123':
    for l in open('tr/name%s.out.txt'%g,encoding='utf8').read().split('\n'):
        if not l.strip(): continue
        c,j,k=l.split('\t')
        if '改' in j: k=k.replace('카이','개') if 'カイ' not in j else k
        G.setdefault(j,k.strip())
json.dump(G,open('tr/names.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
# 부분 이름(성/이름)도 용어로
P={}
for j,k in G.items():
    j0=re.sub(r'[\[(].*','',j); k0=re.sub(r'[\[(].*','',k).strip()
    if len(j0)>=3 or re.search('[一-鿿]',j0) and len(j0)>=2: P.setdefault(j0,k0)
    a=j0.split('・'); b=k0.split(' ')
    if len(a)==len(b)>1:
        for x,y in zip(a,b):
            if len(x)>=3 and re.fullmatch('[ァ-ヴー]+',x): P.setdefault(x,y)
U=json.load(open('tr/src.json',encoding='utf8'))
LIM=11000
os.makedirs('tr/in',exist_ok=True); os.makedirs('tr/out',exist_ok=True)
ids={}; ch=[]; cur=None
for i,(k,v) in enumerate(U.items(),1):
    kd=v['kind']; kd={'sr':'nt','mi':'nt'}.get(kd,kd); ids[i]=k
    if cur is None or cur[0]!=kd or cur[1]>LIM or (cur[1]>LIM*0.8 and v['grp']!=cur[3]): cur=[kd,0,[],None]; ch.append(cur)
    if v['grp']!=cur[3]: cur[2].append('## '+v['grp']); cur[3]=v['grp']
    cur[2].append('%d\t%s\t%s'%(i,N(v['sp']) if v['sp'] else '',k)); cur[1]+=len(k)
json.dump(ids,open('tr/ids.json','w',encoding='utf8'),ensure_ascii=False)
import collections
cnt=collections.Counter(); 
keys=sorted(P,key=len,reverse=True)
for kd,n,L,_ in ch:
    cnt[kd]+=1; t=N('\n'.join(L)); g=[]
    tt=t
    for j in keys:
        if j in tt: g.append((j,P[j])); 
    open('tr/in/%s%02d.txt'%(kd,cnt[kd]),'w',encoding='utf8',newline='\n').write('# 용어: '+' / '.join('%s=%s'%x for x in g)+'\n'+'\n'.join(L)+'\n')
print(cnt,len(ids)); print(''.join(open('tr/in/st12.txt',encoding='utf8').readlines()[:25])[:6000])
s=set(''.join(G.values())); print(len(s),len([c for c in s if '가'<=c<='힣']))
