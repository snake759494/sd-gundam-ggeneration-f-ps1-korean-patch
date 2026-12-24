import os
K=open(os.path.join(os.path.dirname(__file__),'kan.txt'),encoding='utf8').read()
T="　■▶▼、。．・：？！＿ー／～（）［］「」＋－×＝’％＃＊○△□0123456789ⅠⅡⅢⅣⅤ∀Ξαβγν\ue000ABCDEFGHIJKLMNOPQRSTUVWXYZ\ue001\ue002★∞bikmrxzぁあぃいぅうぇえぉおかがきぎ"
T+="くぐけげこごさざしじすずせぜそぞただちぢっつづてでとどなにぬねのはばぱひびぴふぶぷへべぺほぼぽまみむめもゃやゅゆょよらりるれろわをんァアィイゥウェエォオカガキギクグケゲ"
T+="コゴサザシジスズセゼソゾタダチヂッツヅテデトドナニヌネノハバパヒビピフブプヘベペホボポマミムメモャヤュユョヨラリルレロワヲンヴ"
assert len(T)==252,len(T)
T+=K[:567]; assert T[818]=='緑',T[818]
T+="林輪類冷霊裂蓮連路老郎録和鷲腕曼墟炸礫茶隕暴烈統酒仲巡航還旗波死炉枢技"+"\ue003\ue004\ue005\ue006\ue007\ue008\ue009"+"参英決削籏到殲点代島初済賞品覧予圧\ue00a\ue00b\ue00c\ue00d"
assert len(T)==882,len(T)
M=[(0,0,0x3ff,0,0,0),(0,0,0,1,6,0xffc0),(1,4,0x3f,2,12,0xf000),(0,0,0,2,2,0xffc),(2,8,3,3,8,0xff00),(3,2,0xff,4,14,0xc000),(0,0,0,4,4,0x3ff0),(4,6,0xf,5,10,0xfc00)]
def ch(w,i):
    a,s,m,b,t,n=M[i&7]; k=i//8*5; return ((w[k+a]&m)<<s)|((w[k+b]&n)>>t)
def words(n): return ((n-1)*10+15)//16+1
def enc(ix,nw):
    w=[0]*nw
    for i,v in enumerate(ix):
        a,s,m,b,t,n=M[i&7]; k=i//8*5
        if m: w[k+a]|=(v>>s)&m
        if n: w[k+b]|=(v<<t)&n
    w[0]|=0x8000; return w
