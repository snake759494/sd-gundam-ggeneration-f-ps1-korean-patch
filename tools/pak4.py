# 디스크4 ACT/DATA.PAK 목록: N=[(이름,섹터,섹터수,크기)]
import struct
u=open('orig/4/f/DATA.UPD','rb').read(); I=open('orig/4/f/DATA.IDX','rb').read(); P=open('orig/4/f/DATA.PAK','rb').read()
h=struct.unpack_from('<6I',u); N=[]
for k in range(h[1]):
    n,a,i,s=struct.unpack_from('<I8sII',u,h[0]+20*k); p=h[4]+n; m=u[p:u.index(b'\0',p)]; l=int.from_bytes(I[i*5:i*5+3],'big'); c=int.from_bytes(I[i*5+3:i*5+5],'big'); N.append((m.decode('latin1'),l,c,s))
def get(i): n,l,c,s=N[i]; return P[l*2048:l*2048+s]
if __name__=='__main__':
    for i,x in enumerate(N): print(i,x[0],x[1],x[2],x[3],end=' | ')
def idx(s): return next(i for i,x in enumerate(N) if x[0].upper().endswith(s.upper()))
def secs(b):
    n=struct.unpack_from('<I',b)[0]; p=4; o=[]
    for _ in range(n):
        if p+4>len(b): break
        s=struct.unpack_from('<I',b,p)[0]; o.append((p+4,s)); p+=4+s
    return o,p
from ctab import T as _T
T4=[c for c in _T[:840] if c not in '▶Ξ\ue000\ue001\ue002★∞']
T4+=list('…々『』握意具違陰運栄押何価過我介会怪戒界各覚閣活噛巻完干監観'
'還危奇旗既祈記宜軌技詰久及急救求去居挙供共恐況脅業局玉句区苦駆愚'
'遇君兄迎決件遺険元現言呼故悟交候功好抗構考告込今困根済際在財策札'
'参史始姉思止死視事持次識失捨謝邪守珠酒囚収讐術緒諸助唱承渉詳冗職'
'心申尽世勢声請積説然組阻創想捜早争即存損他太退題只叩奪担端談知遅'
'注張徴調沈墜追弟抵提諦撤展添転点伝殿渡賭倒島投当到討踏逃働読難任'
'認念把派馬排輩皆判班彼罪環伏幅物宮聞並片返報僕魔枚末味妙夢網耗黙'
'戻問厄役訳躍油友予葉欲来頼慮良令歴露労弄話湾&愛悪扱伊遺印鳥噂営'
'英怨屋臆音悔甘喜許係欠血権源互誤慌刻恨魂裁罪削治故呪衆従粛盾焼証'
'丈食辛酔静斉洗蒼息捉賊駄貸代誰探恥丁挑痛吐堂匂肉押薄肌抜煩皮漂病'
'夫負封払暴謀妹抹慢満務矢容留料札傲吶喚喊苔紀年日沿岸契両ヶ閉歯望'
'郷ayoudstnahwl茨園殴芽騎擬犬古候査書礎短仲統燃悲密魄')
def tx(b): return ''.join((T4[x] if x<len(T4) else '<%x>'%x) for x in struct.unpack('<%dH'%(len(b)//2),b[:len(b)//2*2]))
def lines(b,o,s):
    """자기 자리 기준 오프셋표 → [(시작,끝)] (구역 안 위치)"""
    n=struct.unpack_from('<I',b,o)[0]//4; A=[x+4*i for i,x in enumerate(struct.unpack_from('<%dI'%n,b,o))]; C=sorted(set(A))+[s]
    return [(a,C[C.index(a)+1]) for a in A]
T8=list('　・ー（）－★∀0123456789ABCDEFGHJMNPRSTWXZbcfkmzをアィイウェエォオカガキギクグケゲコゴサザシジスズゼソゾタダチッツテデトドナニネノハバパヒビピフブプヘベペホボマミムメモャヤュユョラリルレロワンヴνⅠⅡⅢⅤ囲王改拡格官艦関揮機球級旧魚胸空型径撃剣研口高号黒索殺散産仕子指式射車主十銃出衝装対大単弾中超電闘動導突二覇牌飛必百付部方砲帽用雷陸地量輪連ァ＝セ東不敗ポゥ専士I靱戦O兵邦')
def tx8(b): return ''.join((T8[x] if x<len(T8) else '<%x>'%x) for x in struct.unpack('<%dH'%(len(b)//2),b[:len(b)//2*2]))
