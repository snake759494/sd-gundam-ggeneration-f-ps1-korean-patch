# 글꼴별 한글 음절 집합
import glob,json,re,sys
sys.path.insert(0,'scripts')
def load():
    I={};O={}
    for f in glob.glob('tr/out/*.txt'):
        for l in open(f,encoding='utf8').read().split('\n'):
            if '\t' in l and l[0]!='#': i,t=l.split('\t'); O[i]=(f.replace('\\','/').split('/')[-1][:2],t)
    ids=json.load(open('tr/ids.json',encoding='utf8'))
    return {ids[i]:v for i,v in O.items() if i in ids}
def ko(s): return {c for c in s if '가'<=c<='힣'}
def sets():
    import uichk,ui4
    K=load(); S={}
    src=json.load(open('tr/src.json',encoding='utf8'))
    for k,(g,t) in K.items(): S.setdefault(src[k]['kind'],set()).update(ko(t))
    S['ui']=set().union(*[ko(t) for (i,a),t in uichk.load().items()],*[ko(t) for t in ui4.sv().values()])
    S['ui4']=set().union(*[ko(t) for t in ui4.ov4().values()])
    N=json.load(open('tr/names.json',encoding='utf8'))
    S['name']=set().union(*[ko(v) for v in N.values()])
    S['lab']=ko(open('tr/ui/u.txt',encoding='utf8').read())|ko(open('tr/ui/para21.txt',encoding='utf8').read())
    return K,S
if __name__=='__main__':
    K,S=sets(); print(len(K),{k:len(v) for k,v in S.items()})
    d=S['st']|S['se']|S['nt']|S['ui']
    print('대사',len(d),'도감',len(d|S['pr']|S['sr']|S['ui4']|S['name']),'메뉴',len(S['name']|S['lab']),'메뉴+승패',len(S['name']|S['lab']|S.get('mi',set())),'+sr',len(S['name']|S['lab']|S['mi']|S['sr']))
