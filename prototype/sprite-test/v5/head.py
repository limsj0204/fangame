from PIL import Image
import math
W,H=34,38
OY=3
PAL={'o':'#1e2b31','W':'#f7fbfb','w':'#cbd8dc','v':'#a9bcc2','K':'#262d33','k':'#454f58','Y':'#ecc85e','y':'#b38a2c',
 'H':'#8fe0dc','h':'#5cbcb8','d':'#3f9e9b','L':'#c8f5f1','S':'#ffeae0','s':'#f7cdbd','b':'#ffaebf',
 'I':'#2b54a8','i':'#5fa8ee','j':'#9fd4f7','p':'#ff5f9e','1':'#ffffff','m':'#c45570','T':'#f7fbfb','P':'#fca5c4','n':'#90e2e0'}
g=[['.']*W for _ in range(H)]
def put(x,y,c):
    y+=OY
    if 0<=x<W and 0<=y<H: g[y][x]=c
def get(x,y):
    y+=OY
    return g[y][x] if 0<=x<W and 0<=y<H else '.'
def setc(x,y,c): put(x,y,c)
def ellipse(cx,cy,rx,ry,c,cond=lambda x,y:True):
    for y in range(-OY,H-OY):
        for x in range(W):
            if ((x+.5-cx)/rx)**2+((y+.5-cy)/ry)**2<=1 and cond(x,y): put(x,y,c)
# 1) 뒷머리 덩어리 + 양옆 긴 머리
ellipse(17,19,11.5,10.5,'H', lambda x,y: y<24 or x<10 or x>24)
for y in range(18,H-OY):
    for x in range(4,10): put(x,y,'H')
    for x in range(24,30): put(x,y,'H')
# 2) 얼굴
ellipse(17,19.6,8.6,7.0,'S')
for y in range(24,28):
    for x in range(10,24):
        if abs(x+.5-17)< (28-y)*2.0: put(x,y,'S')
# 3) 앞머리 (일자, 끝이 살짝 들쭉)
for y in range(10,16):
    for x in range(7,27): put(x,y,'H')
for x in [8,11,14,17,20,23,25]: put(x,16,'H')
for x in [12,13,21,22]: put(x,16,'H')
put(17,16,'h'); put(17,17,'h'); put(18,15,'h')   # 가운데 갈라지는 가닥
# 옆머리 앞쪽 (얼굴 감싸기)
for y in range(14,H-OY):
    put(8,y,'H'); put(9,y,'H') if y<23 else None
    put(25,y,'H'); put(24,y,'H') if y<23 else None
# 4) 모자: 둥글고 넓은 윗부분
ellipse(17,5.8,15,7.4,'W', lambda x,y: y<=10)
# 챙 (가운데가 살짝 내려옴)
for x in range(4,30):
    top=10 if abs(x-17)>8 else 11
    bot=12 if abs(x-17)>9 else 13
    for y in range(top,bot+1): put(x,y,'K')
for x in range(7,27):
    put(x,10 if abs(x-17)>8 else 11,'k') if abs(x-17)<9 else None
# 챙의 금색 물결
for x,y in [(10,12),(11,11),(12,12),(13,12),(21,12),(22,12),(23,11),(24,12),(16,13),(17,13),(18,13)]: put(x,y,'Y')
# 엠블럼
ellipse(17,3.5,3.4,3.2,'K')
for x,y in [(17,1),(17,2),(17,3),(16,4),(18,4),(15,3),(19,3),(17,5)]: put(x,y,'Y')
put(16,2,'y'); put(18,2,'y')
# 모자 아래 반원 장식
for x in [15,16,18,19]: put(x,8,'v')
for x in [14,20]: put(x,7,'v')
put(17,9,'P')
# 5) 리본 + 태그 (양옆)
for (cx,sgn) in [(4,-1),(29,1)]:
    for dx,dy in [(0,0),(1,0),(0,1),(1,1),(-1,-1),(2,-1),(-1,2),(2,2)]: put(cx+dx,10+dy,'K')
    for y in range(13,22):
        put(cx,y,'T'); put(cx+1,y,'T')
    put(cx,17,'P'); put(cx+1,17,'P'); put(cx,18,'P'); put(cx+1,18,'n'); put(cx,19,'n'); put(cx+1,19,'n')
    put(cx,12,'K'); put(cx+1,12,'K')
# 6) 눈 (4x6), 홍채 파랑, 가운데 분홍, 하이라이트
EYE=["oooo",
     "I1Io",
     "I1pI",
     "IppI",
     "ippi",
     "jiij",
     ".jj."]
for ex in (11,20):
    for j,row in enumerate(EYE):
        for i,c in enumerate(row):
            if c!='.': put(ex+i,17+j,c)
put(10,17,'o'); put(10,16,'o')      # 왼눈 바깥 속눈썹
put(24,17,'o'); put(24,16,'o')      # 오른눈 바깥 속눈썹
# 7) 볼, 입
for x in (10,11,12): put(x,24,'b')
for x in (21,22,23): put(x,24,'b')
put(16,25,'m'); put(17,25,'m')
# 8) 음영: 얼굴 위쪽(앞머리 그림자), 머리카락 결
for x in range(10,25):
    if get(x,17)=='S': put(x,17,'s')
for y in range(19,H-OY):
    put(6,y,'h'); put(27,y,'h')
for y in range(14,31): 
    if get(9,y)=='H': put(9,y,'h')
    if get(24,y)=='H': put(24,y,'h')
for x in range(9,26,3): put(x,14,'L') if get(x,14)=='H' else None
# 모자 음영(아래쪽)
for x in range(3,31):
    for y in range(5,12):
        if get(x,y)=='W' and get(x,y+1)!='W': put(x,y,'w')
# 9) 외곽선
out=[r[:] for r in g]
for y in range(H):
    for x in range(W):
        if g[y][x]!='.': continue
        if any(0<=x+dx<W and 0<=y+dy<H and g[y+dy][x+dx]!='.' for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))): out[y][x]='o'
g=out
open(__file__.replace('head.py','head.txt'),'w').write('\n'.join(''.join(r) for r in g))
im=Image.new('RGBA',(W,H))
for y in range(H):
    for x in range(W):
        c=g[y][x]
        if c!='.': im.putpixel((x,y),tuple(int(PAL[c][i:i+2],16) for i in (1,3,5))+(255,))
im.save(__file__.replace('head.py','head.png')); big=Image.new('RGBA',(W*14,H*14),(150,190,200,255)); big.alpha_composite(im.resize((W*14,H*14),Image.NEAREST)); big.save(__file__.replace('head.py','head_big.png'))
