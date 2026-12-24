# 글자 배정: 대사(SJIS 0x989F부터 선형)와 메뉴(글자번호)
import json,os
from kset import sets,ko
_c='tr/charset.json'
def build():
    K,S=sets()
    d=S['st']|S['se']|S['nt']|S['ui']|S['mi']
    a=d|S['pr']|S['sr']|S['ui4']|S['name']
    BIG=['.',',','\u3000']+sorted(d); NB=len(BIG); BIG+=sorted(a-d)
    m=S['name']|S['lab']|S['mi']
    json.dump(dict(big=''.join(BIG),nb=NB,menu=''.join(sorted(m))),open(_c,'w',encoding='utf8'),ensure_ascii=False)
    print('대사',NB,'도감 포함',len(BIG),'메뉴',len(m))
def lin(i): # 선형 번호 → SJIS (0x989F=0)
    v=i+94; hi=0x98+v//188; r=v%188; lo=0x40+r+(r>=0x3f)
    if hi>=0xa0: hi+=0x40
    return hi<<8|lo
if __name__=='__main__': build()
C=json.load(open(_c,encoding='utf8')) if os.path.exists(_c) else None
if C:
    IX={c:i for i,c in enumerate(C['big'])}; NB=C['nb']; NALL=len(C['big'])
    OFF=1500 # 앞 반 칸을 합친 글자(스크롤 해설 전용)
FW={'·':'・','-':'－','~':'～','"':'”',"'":'’','`':'‘','\\':'￥'}
def sj(c,pre=False):
    if c==' ': return b'\x81\x40'
    if c=='_': c='\u3000'
    if c in IX: return lin(IX[c]+(OFF if pre else 0)).to_bytes(2,'big')
    if '!'<=c<='~' and c not in FW: c=chr(ord(c)+0xfee0)
    return FW.get(c,c).encode('cp932')
import re
W=re.compile(r'\$(?:[a-z]|[A-Z]{2}|@)(?:\([ \d,]*\))?')
def enc(t,merge=False):
    """화면 문자열 → 바이트. $코드·개행은 그대로"""
    o=b'';p=0
    def tx(s):
        r=b'';k=0
        while k<len(s):
            c=s[k]
            if c in '\r\n': r+=c.encode()
            elif merge and c==' ' and k+1<len(s) and s[k+1] in IX: r+=sj(s[k+1],True);k+=1
            else: r+=sj(c)
            k+=1
        return r
    for m in W.finditer(t): o+=tx(t[p:m.start()])+m.group().encode();p=m.end()
    return o+tx(t[p:])
