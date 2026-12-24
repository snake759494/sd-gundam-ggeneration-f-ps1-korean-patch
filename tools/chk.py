# 번역 검사: python -X utf8 scripts/chk.py st01 [st02 ...]
import sys,re
def cells(l): return sum(0.5 if c==' ' else 1 for c in re.sub(r'\$[A-Za-z]+(\([^)]*\))?','',l).replace('~','……'))
def orig(l): return len(re.sub(r'\$[A-Za-z]+(\([^)]*\))?','',l).replace('~','……'))
OK=set("|~.,!?…・-()「」『』'\"“”:/%&+*=[]♪<>★☆○●△▲▼□×■αβγνΞ∀θ〈〉②℃;@#δ")
def one(n):
    I={};O={};bad=[]
    for l in open('tr/in/%s.txt'%n,encoding='utf8').read().split('\n')[1:]:
        if l and not l.startswith('##'): i,sp,t=l.split('\t'); I[int(i)]=t
    for l in open('tr/out/%s.txt'%n,encoding='utf8').read().split('\n'):
        if not l.strip() or l.startswith('#'): continue
        a=l.split('\t')
        if len(a)!=2 or not a[0].strip().isdigit(): bad.append(('형식 오류',l[:60])); continue
        if int(a[0]) in O: bad.append((a[0],'번호 중복'))
        O[int(a[0])]=a[1]
    for i in I:
        if i not in O: bad.append((i,'번역 누락')); continue
        s,t=I[i],O[i]
        if not t.strip(): bad.append((i,'빈 번역'))
        if re.search('[\u3040-\u30fa\u30fd-\u30ff\u4e00-\u9fff\u3131-\u318e]',t): bad.append((i,'가나/한자/자모 잔존',t[:40]))
        x=[c for c in t if not('가'<=c<='힣' or c in OK or ' '<=c<='~' or '\uff01'<=c<='\uff5e' or 'Ⅰ'<=c<='Ⅹ')]
        if x: bad.append((i,'쓸 수 없는 문자',''.join(set(x))))
        for c in t:
            if '가'<=c<='힣':
                try: c.encode('euc_kr')
                except UnicodeEncodeError: bad.append((i,'완성형 밖 음절',c))
        A=re.findall(r'\$[A-Za-z]+(?:\([^)]*\))?',s); B=re.findall(r'\$[A-Za-z]+(?:\([^)]*\))?',t)
        if A!=B: bad.append((i,'$코드 불일치',A,B))
        if n[:2] in('st','se'):
            w=max(12,max(map(orig,s.split('|')))) if n[:2]=='st' else max(12,max(map(orig,s.split('|'))))
            h=max(3,len(s.split('|')))
            q=t.split('|')
            if s.count('▼')!=t.count('▼'): bad.append((i,'▼ 개수 불일치'))
            if len(q)>h: bad.append((i,'줄 수 초과 %d>%d'%(len(q),h)))
            for l in q:
                if cells(l)>w: bad.append((i,'줄 폭 초과 %.1f>%d'%(cells(l),w),l))
        elif n[:2]=='nt':
            q=t.split('|'); w=max(map(orig,s.split('|')))
            if w<30:
                w=max(w,14)
                if len(q)>max(1,s.count('|')+1): bad.append((i,'줄 수 초과'))
                for l in q:
                    if cells(l)>w: bad.append((i,'줄 폭 초과 %.1f>%d'%(cells(l),w),l))
            elif cells(t)>orig(s): bad.append((i,'전체 길이 초과'))
        elif cells(t)>orig(s): bad.append((i,'전체 길이 초과 %.0f>%d'%(cells(t),orig(s))))
    for i in O:
        if i not in I: bad.append((i,'없는 번호'))
    return I,O,bad
if __name__=='__main__':
    for n in sys.argv[1:]:
        try: I,O,bad=one(n)
        except FileNotFoundError: print(n,'출력 파일 없음'); continue
        print(n,'원문 %d 번역 %d 문제 %d'%(len(I),len(O),len(bad)))
        for b in bad[:60]: print('  ',*b)
