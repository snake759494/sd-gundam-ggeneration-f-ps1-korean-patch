# EXE 엔진 수정: 파일 이름표→24비트 해시, 한글 글리프, 반 칸 공백
import struct,sys
sys.path.insert(0,'scripts')
from charset import *
from files import ORD,E as E0,cs
RAWN=[cs(0x80019ba4+struct.unpack_from('<H',E0,0x6bc4+i*2)[0]) for i in range(6127)] # 이름표 속 압축된 이름 그대로
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from masm import asm
BASE=0x80010000; TB=0x80016BC4; END=0x80024000
def fhash():
    for m in range(33,2000,2):
        H=[]
        for n in RAWN:
            v=0
            for c in n: v=(v*m+c)&0xffffff
            H.append(v)
        if len(set(H))==len(H): return m,H
def glyph(c,f=[None]):
    """13×14 비트 글리프(23바이트)"""
    if c=='\u3000': return np.zeros((14,13),bool)
    if not f[0]: f[0]=ImageFont.truetype('fonts/NanumSquareNeo-aLt.ttf',14)
    im=Image.new('1',(28,28),0); d=ImageDraw.Draw(im); d.fontmode='1'
    if c=='.': d.rectangle((9,17,10,18),fill=1)
    elif c==',': d.rectangle((9,17,10,18),fill=1); d.point((10,19),fill=1); d.point((9,20),fill=1)
    else: d.text((8,6),c,font=f[0],fill=1)
    a=np.array(im); ys,xs=np.nonzero(a)
    if c in '.,': x0,y0=8,7
    else:
        w=xs.max()-xs.min()+1; h=ys.max()-ys.min()+1
        assert w<=13,(c,w,h)
        x0=xs.min()-(13-w)//2; y0=YB+(ys.max()>=YB+14)
        if ys.max()-ys.min()>13: print('높이',c)
        if ys.min()<y0: y0=ys.min()
    return a[y0:y0+14,x0:x0+13]
YB=6; HOOK4={}
def patch(e):
    e=bytearray(e); w=lambda a,b: e.__setitem__(slice(a-BASE,a-BASE+len(b)),b)
    m,H=fhash(); T=b''.join(v.to_bytes(3,'little') for v in H); T+=b'\0'*(-len(T)%4)
    G=b''
    for c in C['big'][:NB]:
        b=''.join('1' if v else '0' for v in glyph(c).ravel()).ljust(184,'0'); G+=int(b,2).to_bytes(23,'big')
    e[TB-BASE:END-BASE]=b'\0'*(END-TB)
    gp=TB+len(T); buf=(gp+len(G)+7)&~3; tab=buf+32; acc=tab+256; code=acc+4
    w(TB,T); w(gp,G)
    hl=lambda a:((a+0x8000)>>16&0xffff,(a&0xffff)-(0x10000 if a&0x8000 else 0))
    D=dict(m=m)
    for n,v in dict(tb=TB,g=gp,buf=buf,tab=tab,acc=acc,cnt=0x800ab0e0).items(): D[n+'h'],D[n+'l']=hl(v)
    # 파일 이름 → 번호
    s=f'''
 lui $t3,{D['tbh']}
 addiu $t3,$t3,{D['tbl']}
 move $t0,$zero
 addiu $t4,$zero,{m}
1: lbu $t1,0($a0)
 addiu $a0,$a0,1
 beqz $t1,2f
 nop
 multu $t0,$t4
 mflo $t0
 b 1b
 addu $t0,$t0,$t1
2: sll $t0,$t0,8
 lui $t2,{D['cnth']}
 lh $t2,{D['cntl']}($t2)
 move $v0,$zero
3: lwr $t1,0($t3)
 lwl $t1,3($t3)
 addiu $t3,$t3,3
 sll $t1,$t1,8
 beq $t1,$t0,4f
 addiu $v0,$v0,1
 bne $v0,$t2,3b
 nop
 addiu $sp,$sp,-24
 sw $ra,16($sp)
 jal 0x8007654c
 addiu $a0,$zero,1
 lw $ra,16($sp)
 addiu $sp,$sp,24
4: jr $ra
 addiu $v0,$v0,-1
'''
    b=asm(s,0x8005ef98); assert len(b)<=0x8005f0a0-0x8005ef98; w(0x8005ef98,b)
    pc=[code]
    def put(s):
        b=asm(s,pc[0]); a=pc[0]; w(a,b); pc[0]+=len(b); assert pc[0]<=END; return a
    # v0=글자코드(BE) → v0=1 반칸 (t8,t9만 사용)
    half=put(f'''
 addiu $t8,$zero,0x4081
 lhu $v0,0($v0)
 nop
 beq $v0,$t8,1f
 ori $t8,$zero,0x9f98
 beq $v0,$t8,1f
 ori $t8,$zero,0xa098
 beq $v0,$t8,1f
 andi $t8,$v0,0xff
 sll $t8,$t8,8
 srl $v0,$v0,8
 or $t8,$t8,$v0
 ori $v0,$zero,{lin(OFF)}
 sltu $t8,$t8,$v0
 bnez $t8,2f
 move $v0,$zero
 jr $ra
 addiu $v0,$zero,2
1: addiu $v0,$zero,1
2: jr $ra
 nop
''')
    # 글리프: a0=글자 포인터
    gl=put(f'''
 lbu $t0,0($a0)
 lbu $t1,1($a0)
 addiu $t2,$t0,-0x98
 bltz $t2,9f
 sltiu $t3,$t0,0xe0
 bnez $t3,1f
 nop
 addiu $t2,$t2,-0x40
1: sll $t3,$t2,2
 subu $t3,$t3,$t2
 sll $t3,$t3,4
 subu $t3,$t3,$t2
 sll $t2,$t3,2
 addiu $t1,$t1,-0x40
 sltiu $t3,$t1,0x40
 bnez $t3,2f
 addu $t2,$t2,$t1
 addiu $t2,$t2,-1
2: addiu $t2,$t2,-94
 bltz $t2,9f
 slti $t3,$t2,{OFF}
 bnez $t3,3f
 nop
 addiu $t2,$t2,-{OFF}
3: slti $t3,$t2,{NB}
 beqz $t3,9f
 sll $t3,$t2,1
 addu $t3,$t3,$t2
 sll $t3,$t3,3
 subu $t3,$t3,$t2
 lui $t0,{D['gh']}
 addiu $t0,$t0,{D['gl']}
 addu $t0,$t0,$t3
 lui $v0,{D['bufh']}
 addiu $v0,$v0,{D['bufl']}
 addiu $t1,$v0,0
 addiu $t4,$zero,14
 move $t5,$zero
 move $t6,$zero
4: sltiu $t3,$t6,13
 beqz $t3,5f
 lbu $t7,0($t0)
 addiu $t0,$t0,1
 sll $t5,$t5,8
 or $t5,$t5,$t7
 b 4b
 addiu $t6,$t6,8
5: addiu $t6,$t6,-13
 srlv $t7,$t5,$t6
 andi $t7,$t7,0x1fff
 sll $t7,$t7,2
 srl $t3,$t7,8
 sb $t3,0($t1)
 sb $t7,1($t1)
 addiu $t4,$t4,-1
 bnez $t4,4b
 addiu $t1,$t1,2
 jr $ra
 sh $zero,0($t1)
9: addiu $sp,$sp,-0x20
 j 0x8006f6c4
 sw $ra,0x18($sp)
''')
    w(0x8006f6bc,asm(f'j {gl}\nnop',0x8006f6bc))
    # 칸 올릴 때 반칸 여부 기록
    h1=put(f'''
 addiu $sp,$sp,-24
 sw $ra,16($sp)
 lw $v0,0x2c($s0)
 jal {half}
 nop
 andi $t0,$a1,0xf0
 andi $t1,$a0,0xf0
 srl $t1,$t1,4
 or $t0,$t0,$t1
 lui $t1,{D['tabh']}
 addu $t0,$t0,$t1
 sb $v0,{D['tabl']}($t0)
 lw $ra,16($sp)
 j 0x80070f18
 addiu $sp,$sp,24
''')
    w(0x800714fc,asm(f'jal {h1}',0x800714fc)[:4])
    def disp(gpv,hi):
        return put(f'''
 {'sll $t3,$t2,1' if hi else 'move $t3,$t2'}
 addu $v0,$v0,$t3
 lui $t4,{D['acch']}
 bnez $s0,1f
 lw $t3,{D['accl']}($t4)
 move $t3,$zero
1: nop
 subu $v0,$v0,$t3
 lbu $t5,0x40($sp)
 lbu $t6,0x41($sp)
 srl $t5,$t5,4
 andi $t6,$t6,0xf0
 or $t5,$t5,$t6
 lui $t6,{D['tabh']}
 addu $t5,$t5,$t6
 lbu $t5,{D['tabl']}($t5)
 lh $t6,0x10($s1)
 beqz $t5,2f
 addu $t6,$t6,{gpv}
 addiu $t6,$t6,1
 {'nop' if hi else 'srl $t6,$t6,1'}
 andi $t5,$t5,2
 beqz $t5,2f
 addu $t3,$t3,$t6
 addu $v0,$v0,$t6
 subu $t3,$t3,$t6
 subu $t3,$t3,$t6
2: jr $ra
 sw $t3,{D['accl']}($t4)
''')
    h2=disp('$v1',0); h2h=disp('$a0',1)
    w(0x80071274,asm(f'jal {h2}\nmflo $t2',0x80071274)[:8])
    w(0x800711b8,asm(f'jal {h2h}\nmflo $t2',0x800711b8)[:8]); w(0x800711c0,b'\0'*4)
    # 진짜 빈 그림(원본 0x8009f450 은 '없는 글자' 무늬)
    pc[0]=(pc[0]+3)&~3; bl=pc[0]; pc[0]+=32; e[bl-BASE:bl-BASE+32]=b'\0'*32; blh,bll=hl(bl)
    # 스크롤 해설: x=8*(s0-반칸 수+합친 글자 수)
    def scr(rb,loop,end,draw):
        x=put(f'''
 addiu $sp,$sp,-24
 sw $ra,16($sp)
 move $t0,{rb}
 slti $t2,$s0,0x20
 bnez $t2,1f
 addu $t1,{rb},$s0
 addiu $t1,{rb},0x20
1: sll $t3,$s0,3
2: beq $t0,$t1,3f
 nop
 jal {half}
 move $v0,$t0
 beqz $v0,5f
 addiu $v0,$v0,-1
 beqz $v0,5f
 addiu $t3,$t3,-8
 addiu $t3,$t3,16
5: b 2b
 addiu $t0,$t0,2
3: slti $t2,$s0,0x20
 beqz $t2,4f
 nop
 jal {half}
 move $v0,$t0
 addiu $v0,$v0,-2
 bnez $v0,4f
 nop
 addiu $t3,$t3,8
4: move $a0,$t3
 lw $ra,16($sp)
 nop
 jr $ra
 addiu $sp,$sp,24
''')
        z=put(f'''
 slti $v0,$s0,0x20
 beqz $v0,1f
 addu $a0,$s0,{rb}
 j {loop}
 nop
1: jal {x}
 nop
 slti $t0,$a0,241
 beqz $t0,2f
 lui $v0,{blh}
 j {draw}
 addiu $v0,$v0,{bll}
2: j {end}
 nop
''')
        return x,z
    x,z=scr('$s4',0x80072694,0x80072774,0x800726f0)
    w(0x80072744,asm(f'jal {x}\nnop',0x80072744)); w(0x80072768,asm(f'j {z}\nnop',0x80072768))
    x,z=scr('$s3',0x80072fcc,0x800730bc,0x80073018)
    w(0x80073090,asm(f'jal {x}\nnop',0x80073090)); w(0x800730b0,asm(f'j {z}\nnop',0x800730b0))
    ptab=(pc[0]+3)&~3; pc[0]=ptab+22*22; e[ptab-BASE:pc[0]-BASE]=b'\0'*(22*22)
    pacc=pc[0]; pc[0]+=4; ph,pl=hl(ptab); qh,ql=hl(pacc)
    p1=put(f'''
 addiu $t0,$zero,2
 bne $a2,$t0,1f
 slti $t0,$a1,{OFF}
 bnez $t0,1f
 nop
 addiu $a1,$a1,-{OFF}
1: j 0x8012e348
 nop
''')
    row='''
 sll $t2,$t1,7
 sll $t3,$t1,5
 addu $t2,$t2,$t3
 sll $t3,$t1,3
 addu $t2,$t2,$t3
 addu $t2,$t2,$t1
 addu $t2,$t2,$t1
 addu $t2,$t2,$t1
 srl $t2,$t2,11
 sll $t3,$t2,4
 sll $t4,$t2,2
 addu $t3,$t3,$t4
 addu $t3,$t3,$t2
 addu $t3,$t3,$t2
'''
    # 미리 그려 두는 글상자(구조체가 스택에 있음)는 올리는 자리를 4점 단위로 옮김
    gs=pc[0]; pc[0]+=4; e[gs-BASE:gs-BASE+4]=b'\0'*4; gsh,gsl=hl(gs)
    p2=put(f'''
 lh $t0,0x38($s1)
 lh $t1,0x3a($s1)
 subu $t0,$a0,$t0
 move $t8,$t0
 subu $t1,$a1,$t1
 andi $t1,$t1,0xff
{row}
 sll $t4,$t0,7
 sll $t5,$t0,5
 addu $t4,$t4,$t5
 sll $t5,$t0,3
 addu $t4,$t4,$t5
 addu $t4,$t4,$t0
 addu $t4,$t4,$t0
 addu $t4,$t4,$t0
 srl $t4,$t4,9
 addu $t3,$t3,$t4
 srl $t4,$s1,4
 andi $t4,$t4,63
 sll $t4,$t4,9
 addu $t3,$t3,$t4
 lui $t4,0x8018
 addu $t3,$t3,$t4
 move $t5,$zero
 addiu $t0,$zero,3
 bne $s3,$t0,1f
 andi $t1,$s0,0xffff
 bnez $t1,3f
 nop
 b 3f
 addiu $t5,$zero,1
1: addiu $t0,$zero,2
 bne $s3,$t0,3f
 slti $t0,$t1,3
 bnez $t0,3f
 addiu $t5,$zero,1
 slti $t0,$t1,{OFF}
 bnez $t0,3f
 move $t5,$zero
 addiu $t5,$zero,2
3: lui $t4,0x801f
 sltu $t4,$s1,$t4
 bnez $t4,8f
 lui $t6,{gsh}
 bnez $t8,4f
 lw $t7,{gsl}($t6)
 move $t7,$zero
4: nop
 addiu $t4,$zero,2
 bne $t5,$t4,5f
 nop
 addiu $t7,$t7,1
5: addu $a0,$a0,$t7
 addiu $t4,$zero,1
 bne $t5,$t4,6f
 nop
 addiu $t7,$t7,-1
 addiu $t4,$zero,3
 beq $s3,$t4,7f
 addiu $t4,$zero,2
 bne $t1,$t4,6f
 nop
7: nop
 addiu $t7,$t7,-1
 jr $ra
 sw $t7,{gsl}($t6)
6: j 0x8012ebcc
 sw $t7,{gsl}($t6)
8: j 0x8012ebcc
 sb $t5,-0x8000($t3)
''')
    p3=put(f'''
 addu $v0,$v0,$a3
 lui $t9,{qh}
 bnez $s2,1f
 lw $t8,{ql}($t9)
 move $t8,$zero
1: nop
 subu $v0,$v0,$t8
 lhu $t1,0x36($s0)
 lhu $t2,0x3a($s0)
 nop
 subu $t1,$t1,$t2
 sll $t0,$s4,16
 sra $t0,$t0,16
 sll $t2,$t0,3
 sll $t0,$t0,2
 addu $t0,$t0,$t2
 addu $t1,$t1,$t0
 andi $t1,$t1,0xff
{row}
 andi $t4,$s1,0xffff
 addu $t3,$t3,$t4
 srl $t4,$s0,4
 andi $t4,$t4,63
 sll $t4,$t4,9
 addu $t3,$t3,$t4
 lui $t4,0x8018
 addu $t3,$t3,$t4
 lbu $t5,-0x8000($t3)
 sra $t6,$v1,1
 beqz $t5,2f
 andi $t5,$t5,2
 beqz $t5,2f
 addu $t8,$t8,$t6
 addu $v0,$v0,$t6
 subu $t8,$t8,$t6
 subu $t8,$t8,$t6
2: jr $ra
 sw $t8,{ql}($t9)
''')
    # OVL6 줄거리 해설: 올릴 때 기록, 그릴 때 x 보정
    p7=put(f'''
 addiu $sp,$sp,-24
 sw $ra,16($sp)
 jal {half}
 move $v0,$a0
 andi $t0,$a1,0xff
 lui $t1,{D['tabh']}
 addu $t0,$t0,$t1
 sb $v0,{D['tabl']}($t0)
 lw $ra,16($sp)
 j 0x80072b20
 addiu $sp,$sp,24
''')
    p6=put(f'''
 lbu $t0,0xe($s1)
 lbu $t1,0xf($s1)
 srl $t0,$t0,4
 andi $t1,$t1,0xf0
 or $t0,$t0,$t1
 lui $t1,{D['tabh']}
 addu $t0,$t0,$t1
 lbu $t5,{D['tabl']}($t0)
 sll $t2,$s2,1
 addu $t2,$s0,$t2
 lhu $t2,0($t2)
 lhu $t3,4($s1)
 lui $t6,{D['acch']}
 addiu $t4,$t3,0xa0
 andi $t4,$t4,0xffff
 bne $t4,$t2,1f
 lw $t7,{D['accl']}($t6)
 move $t7,$zero
1: nop
 beqz $t5,2f
 subu $t3,$t3,$t7
 andi $t5,$t5,2
 beqz $t5,2f
 addiu $t7,$t7,8
 addiu $t3,$t3,8
 addiu $t7,$t7,-16
2: sh $t3,4($s1)
 sw $t7,{D['accl']}($t6)
 lhu $v0,8($s1)
 jr $ra
 nop
''')
    # 같은 프레임의 글자 올리기를 역순이 아닌 차례대로 실행(빈칸이 다음 글자를 덮지 않게)
    sv=pc[0]; pc[0]+=8; e[sv-BASE:sv-BASE+8]=b'\0'*8; svh,svl=hl(sv)
    lk=put(f'''
 lui $t3,{svh}
 lw $v0,0($a0)
 lw $t1,{svl}($t3)
 and $v1,$v0,$s3
 bne $v1,$t1,1f
 lw $t2,{svl+4}($t3)
 lw $t1,0($s2)
 lw $v0,0($t2)
 and $t1,$t1,$fp
 and $t4,$v0,$s3
 or $t1,$t1,$t4
 sw $t1,0($s2)
 and $v0,$v0,$fp
 or $v0,$v0,$t0
 sw $v0,0($t2)
 jr $ra
 sw $s2,{svl+4}($t3)
1: lw $t1,0($s2)
 and $v0,$v0,$fp
 and $t1,$t1,$fp
 or $t1,$t1,$v1
 sw $t1,0($s2)
 or $v0,$v0,$t0
 sw $v0,0($a0)
 sw $t0,{svl}($t3)
 jr $ra
 sw $s2,{svl+4}($t3)
''')
    for a,o in((0x8007291c,0x3fc),(0x8007331c,0x28)):
        w(a,asm(f'''
 lui $a0,0x800b
 lw $a0,-0x4c88($a0)
 lw $t0,0x18($sp)
 lw $a0,4($a0)
 lui $at,0x8012
 sw $s1,0x69e8($at)
 jal {lk}
 addiu $a0,$a0,{o}
''',a)+b'\0'*40)
    HOOK4.update(p1=p1,p2=p2,p3=p3,p6=p6,p7=p7)
    print('해시 곱수',m,'글리프',hex(gp),len(G),'코드',hex(code),hex(pc[0]),'남음',END-pc[0])
    return e,pc[0]
if __name__=='__main__':
    e,_=patch(open('orig/1/SLPS_029.00','rb').read()[0x800:])
    im=np.zeros((4*18,40*16),np.uint8); s='인류가 늘어난 인구를 우주로 이민시킨 지 반세기, 쀍뒘흡 건담.그렇군,왔는가뵤퓨쥐쐈곯읊됐홋훌'
    s=[c for c in s if c in IX]
    for i,c in enumerate(s): g=glyph(c)*255; y,x=divmod(i,40); im[y*18+1:y*18+15,x*14+1:x*14+14]=g
    Image.fromarray(im).resize((1280,144),0).save('orig/m.png')
