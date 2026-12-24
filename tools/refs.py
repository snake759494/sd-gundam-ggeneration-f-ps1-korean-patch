# 문자열 참조 찾기: 자료 포인터와 lui/addiu(ori, 적재 명령) 짝
import struct,numpy as np
def refs(b,base,A,skip=()):
    """A: 주소(오프셋) 집합 → {오프셋:[('p',위치)|('h',lui위치,lo위치)]}"""
    w=np.frombuffer(b[:len(b)//4*4],'<u4').tolist(); R={a:[] for a in A}; H={}; seen={}
    for k,v in enumerate(w):
        if v-base in R: R[v-base].append(('p',k*4)); continue
        op=v>>26;rs=v>>21&31;rt=v>>16&31;im=v&0xffff;s=im-65536 if im>32767 else im
        if op==15: H[rt]=(im<<16,k)
        elif op==9 and rs in H and rs:
            a=H[rs][0]+s-base
            if a in R: R[a].append(('h',H[rs][1]*4,k*4))
            if rt==rs: H.pop(rs)
        elif op==0 and v&0x3f in(0x21,0x23,0x25,0x24,0,2,3): H.pop(v>>11&31,None)
        elif op in(8,10,11,12,13,14,32,33,35,36,37): H.pop(rt,None)
        if v==0x03e00008: H={}
    return R
