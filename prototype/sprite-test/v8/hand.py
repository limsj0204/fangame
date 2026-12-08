# v8 손질판: GPT 2.6 sunburst 구도를 바탕으로 직접 찍은 38x51 대기 스프라이트
from PIL import Image
import sys
PAL={'o':'#1e2b31','k':'#262d33','d':'#3b444c','n':'#5d6970','W':'#f7fbfb','w':'#dde6e8','v':'#c9d6da','u':'#b9c6cb','V':'#93a7b0',
 'Y':'#ecc85e','y':'#b38a2c','L':'#c8f5f1','H':'#8fe0dc','h':'#5fd0cc','g':'#5cbcb8','G':'#3f9e9b','T':'#2c8a86',
 's':'#ffeae0','S':'#f7cdbd','x':'#e0a593','p':'#ffaebf','P':'#ff5f9e','q':'#ffc0d8','r':'#fca5c4',
 'B':'#1f3f8a','b':'#2b54a8','c':'#5fa8ee','C':'#9fd4f7','m':'#c45570'}
W,H=38,51
# ---- 머리 왼쪽 절반(x0..17), x17이 중심열. 오른쪽은 x -> 34-x 로 대칭
HEAD=[
"..............oooo",   #0
"............ooWWWW",   #1
"..........ooWWWWWW",   #2
"........ooWWWWWWkk",   #3
".......oWWWWWWWkkY",   #4
".....ooWWWWWWWkkYY",   #5
"....oWWWWWWWWWkkkY",   #6
"...oWWWWWWWWWWkYkY",   #7
"...owWWWWWWWWWWkYY",   #8
"...owWWWWWWWWWWWkk",   #9
"...ovwWWWWWWWWWWWW",   #10
"....ovvwwwwwwwwwww",   #11
"..oo..owWWWWWokkkk",   #12
".okdo.oWWWoooYkkkk",   #13
".odko.owokkkYYkkkk",   #14
".oko.kkokkkYkYdddd",   #15
".ookko..oooooooooo",   #16
".odoo.ohHHHLLHHHHH",   #17
"okdo..ogHHHHHHHHHH",   #18
"odo...oGhHhHHGHHHH",   #19
".oko..oGhHGHhHhHGH",   #20
"..oko.oGgoooooSSGG",   #21
".oWWo.oTGhsBBWssss",   #22
".orro.oTGhsbPbssss",   #23
".oWWo.oTGhscPcssss",   #24
".oHHo.oTGhsCcCssss",   #25
".oooo.oTGhppSsssss",   #26
"......oTGhSsssssss",   #27
".....oTGhhooooSSSS",   #28
]
g=[['.']*W for _ in range(H)]
def put(x,y,c):
    if 0<=x<W and 0<=y<H: g[y][x]=c
def part(spans,cf):
    m={(x,y) for y,(a,b) in spans.items() for x in range(a,b+1)}
    for (x,y) in m:
        edge=any((x+dx,y+dy) not in m for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)))
        put(x,y,'o' if edge else cf(x,y))
def lerp(y,y0,y1,a,b): return round(a+(b-a)*(y-y0)/(y1-y0))
# 망토(뒤) : 바깥 흰 단 + 안쪽 민트
part({y:(lerp(y,29,48,3,0),10) for y in range(29,49)},
     lambda x,y: 'L' if y<36 else 'H' if y<42 else 'h')
# 뒷머리 왼쪽 / 오른쪽
lh={y:(4,10) for y in range(20,44)}; lh.update({44:(4,9),45:(4,8),46:(5,7)})
part(lh,lambda x,y:'TGhHhgG'[min(6,x-4)])
rh={y:(24,30) for y in range(20,41)}; rh.update({41:(25,30),42:(26,29),43:(27,28)})
part(rh,lambda x,y:'GghHhGT'[min(6,x-24)])
# 상의(검정)
part({**{y:(13,21) for y in range(26,30)},30:(11,23),31:(11,23),32:(11,23),33:(12,22),34:(12,22),35:(13,21),36:(13,21)},
     lambda x,y: 'n' if x==17 and y<34 else ('d' if x==13 or (y==30 and x<16) else 'k'))
# 바디슈트(흰)
part({35:(13,21),36:(13,21),37:(12,22),38:(12,22),39:(12,22),40:(12,22)},
     lambda x,y: 'k' if 16<=x<=18 and y<=37 else ('Y' if (x,y)==(17,38) else ('v' if x==13 or y==39 else 'W')))
# 다리 (뒷다리 왼쪽, 앞다리 오른쪽) : 허벅지 살 → 끈 → 금색 밴드 → 흰 부츠 → 신발
def leg(x0,x1,toe):
    sp={y:(x0,x1) for y in range(39,48)}; sp.update({48:(x0-1+toe,x1+toe),49:(x0-1+toe,x1+toe),50:(x0-1+toe,x1+toe)})
    cx=(x0+x1)//2
    def cf(x,y):
        if y<=41: return 's' if x>x0+1 else 'S'
        if y==42: return 'k'
        if y==43: return 'Y'
        if y==44 and x==cx: return 'k'
        if y>=49: return 'T'
        return 'v' if x==x0+1 else 'W'
    part(sp,cf)
leg(12,16,0); leg(18,22,1)
# 소매 (왼팔 = 뒤)
part({29:(10,12),30:(9,12),31:(8,12),32:(8,12),33:(7,12),34:(7,12),35:(6,12),36:(6,12),37:(6,12),38:(6,12),39:(7,11)},
     lambda x,y:'h' if y==37 else ('v' if x==7 or y==38 or (x==10 and 32<=y<=36) else 'W'))
part({39:(8,11),40:(8,11),41:(9,11)},lambda x,y:'s')
# 도끼 자루 + 머리
AX={40:(30,33),41:(30,35),42:(30,36),43:(30,37),44:(30,37),45:(30,37),46:(30,36),47:(30,35),48:(30,33)}
def axc(x,y):
    if x>=AX[y][1]-1 and 41<=y<=47: return 'r'
    if (x,y)==(33,44): return 'h'
    if (x,y) in ((32,44),(33,45)): return 'G'
    if y<=42: return 'W'
    return 'u' if y>=46 else 'v'
part(AX,axc)
handle={}
for y in range(36,50):
    cx=lerp(y,36,49,25,31); handle[y]=(cx-1,cx+1)
part(handle,lambda x,y:'n' if y<47 else 'd')
# 소매 (오른팔 = 앞) + 손(자루 쥠)
part({29:(22,24),30:(22,25),31:(22,26),32:(22,26),33:(22,27),34:(22,27),35:(22,28),36:(22,28),37:(22,28),38:(23,27)},
     lambda x,y:'h' if y==36 else ('v' if y==37 or x==27 or (x==24 and 32<=y<=35) else 'W'))
part({37:(24,27),38:(24,27),39:(25,27)},lambda x,y:'s')
# 어깨 민트 고리
put(10,30,'h'); put(24,30,'h')
# 머리 붙이기
for y,row in enumerate(HEAD):
    row=row.ljust(18,'.')
    for x,c in enumerate(row):
        if c!='.': put(x,y,c)
        m=34-x
        if m!=x and c!='.': put(m,y,c)
# 오른눈 하이라이트를 왼눈과 같은 쪽(오른쪽)으로 + 입
for i,c in enumerate('BBW'): put(21+i,22,c)
put(17,26,'m')
put(14,29,'h'); put(20,29,'h')
import copy
base=copy.deepcopy(g)
def blink(gg):
    for ex in (11,21):
        for y in range(22,26):
            for x in range(ex,ex+3): gg[y][x]='s'
        for x in range(ex,ex+3): gg[24][x]='o'
        gg[25][ex+(0 if ex==11 else 2)]='o'
def bob(gg,n):
    for y in range(38,-1,-1):
        for x in range(W):
            src=gg[y-n][x] if y-n>=0 else '.'
            if y>=n: gg[y][x]=gg[y-n][x]
            else: gg[y][x]='.'
frames=[]
for f in range(4):
    gg=copy.deepcopy(base)
    if f==3: blink(gg)
    if f in (1,2): bob(gg,1)
    frames.append(gg)
def toim(gg):
    im=Image.new('RGBA',(W,H))
    for y in range(H):
        for x in range(W):
            c=gg[y][x]
            if c!='.': im.putpixel((x,y),tuple(int(PAL[c][i:i+2],16) for i in (1,3,5))+(255,))
    return im
for f,gg in enumerate(frames): toim(gg).save(f'idle_{f}.png')
g=base
im=Image.new('RGBA',(W,H))
for y in range(H):
    for x in range(W):
        c=g[y][x]
        if c!='.': im.putpixel((x,y),tuple(int(PAL[c][i:i+2],16) for i in (1,3,5))+(255,))
im.save('hand.png')
k=8; c=Image.new('RGB',(W*k*2+60,H*k+40),(205,228,232))
b=im.resize((W*k,H*k),0); c.paste(b,(20,20),b)
ref=Image.open('sun_snap.png').convert('RGBA'); rb=ref.resize((ref.width*k,ref.height*k),0); c.paste(rb,(W*k+40,20),rb)
c.save('hand_preview.png')
