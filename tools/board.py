# 이름 입력판(OVL5)과 전작 이름 변환표(OVL6)
import sys,struct,json,collections;sys.path.insert(0,'scripts')
from ctab import T
from mfont import ix,MI
from ovl import O,L
KA='아이우에오카키쿠케코사시스세소타치츠테토나니누네노하히후헤호마미무메모야유요라리루레로와오은아이우에오야유요츠'
DA='가기구게고자지즈제조다지즈데도바비부베보파피푸페포'
HIR='あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをんぁぃぅぇぉゃゅょっ'
HD='がぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽ'
M={a:b for a,b in zip(HIR+HD,KA+DA)}; M.update({chr(ord(a)+96):b for a,b in list(M.items())}); M['ヴ']='브'
def syll(n):
    c=collections.Counter()
    for v in json.load(open('tr/names.json',encoding='utf8')).values():
        for w in set(v): c[w]+=1
    base='김이박최정강조윤장임한오서신권황안송유홍전고문손양배백허남심노하곽성차주우구민준현지수영호진은혜경미선희재상철동석훈승태원연아빈건담하나라마바사자카타파'
    r=[]
    for w in base+''.join(x for x,_ in c.most_common()):
        if '가'<=w<='힣' and w in MI and w not in r: r.append(w)
        if len(r)==n: break
    return sorted(r)
def ovl5(b):
    P=[a for a in range(0x4767c,0x47808,2) if T[struct.unpack_from('<H',b,a)[0]] not in '　ー・']
    S=syll(len(P)); assert len(S)==len(P)
    for a,c in zip(P,S): struct.pack_into('<H',b,a,ix(c)[0])
    return ''.join(S)
def ovl6(b):
    miss=set()
    for a in range(0x6690,0x6690+2*215,2):
        v=struct.unpack_from('<H',b,a)[0]; c=T[v] if v<len(T) else ''
        if c in M:
            if M[c] not in MI: miss.add(M[c]); struct.pack_into('<H',b,a,0)
            else: struct.pack_into('<H',b,a,ix(M[c])[0])
        elif c=='ー': struct.pack_into('<H',b,a,ix('-')[0])
    return miss
