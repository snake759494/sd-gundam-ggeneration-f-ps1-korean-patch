import sys; sys.path.insert(0,'scripts')
from pscan import *
import re
P=get('DATA/PARA/PARA.PKD')
n=struct.unpack_from('<I',P,4)[0]; S=struct.unpack_from('<%dI'%n,P,8); print(n,[hex(x) for x in S],len(P))
bad=set('■▶▼∀×＊○△□∞＃％')
def good(s):
    t=s.rstrip('　'); c=t[:12]
    return len(t)>=2 and not(set(c)&bad) and len(re.findall('[ァ-ヴー一-龥A-Zぁ-ん・]',c))>=len(c)*.8 and re.search('[ァ-ヴー]{3}|[ぁ-ん]{2}|[A-Z]{2}|[一-龥]{2}',c)
if __name__=='__main__':
    b=P; R=[(o,s) for o,s in scan(b) if good(s)]
    # 간격 통계로 표 추정
    import collections
    for i in range(n):
        a=S[i]; e=S[i+1] if i+1<n else len(b)
        r=[(o,s) for o,s in R if a<=o<e]; d=collections.Counter(y[0]-x[0] for x,y in zip(r,r[1:]))
        print(i,hex(a),e-a,len(r),d.most_common(4),[(hex(o-a),s[:14]) for o,s in r[:6]])
