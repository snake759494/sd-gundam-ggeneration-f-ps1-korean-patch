# 번역 단위 정규화: 원문 → (앞코드, 본문, 뒤코드)
import re
C=r'\$[a-zA-Z@](?:\([ \d]*\))?'
def norm(s):
    """무대/UI 문자열($코드)."""
    s=re.sub(r'\$w\(16\)(…+)\$w\(2\)','~',s)
    m=re.match(r'((?:%s)*)(.*?)((?:%s|\u3000(?=\$|$))*)$'%(C.replace('a-zA-Z','a-moz A-Z'.replace(' ','')),C),s,re.S)
    p,t,q=m.groups()
    t=t.replace('$n','|')
    return p,t,q
def denorm(t): return t.replace('~','$w(16)……$w(2)').replace('|','$n')
def norml(s):
    """줄바꿈 문자열(SERIF 등)"""
    t=s.replace('\r\n','\n'); b=t.rstrip('\n'); return b.replace('\n','|'), s[len(s.rstrip('\r\n')):]
