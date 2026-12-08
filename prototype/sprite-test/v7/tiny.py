# 특징만 살린 아주 작은 양도끼 (키 약 26px), 한 픽셀씩 직접 배치
from PIL import Image
import os
D=os.path.dirname(os.path.abspath(__file__))
PAL=dict(o='#1e2b31',W='#f7fbfb',w='#c4d2d6',K='#262d33',k='#4a555e',Y='#ecc85e',H='#8fe0dc',h='#4fb3ae',
 S='#ffeae0',s='#f4c9b8',E='#2b54a8',e='#ff5f9e',b='#ffaebf',m='#c45570',n='#5fd0cc',t='#2c8a86',
 X='#d6e1e5',r='#e3889c',x='#93a7b0',P='#fca5c4',M='#b4efe9')
W,H=26,28; OX,OY=1,1
def frame(bob=0, blink=False):
    g=[['.']*W for _ in range(H)]
    def put(x,y,c):
        X,Y=x+OX,y+OY
        if 0<=X<W and 0<=Y<H: g[Y][X]=c
    def span(y,a,b,c):
        for x in range(a,b+1): put(x,y,c)
    hb=bob   # 머리만 위아래로
    # 망토 (뒤, 왼쪽만 보임)
    for y in range(13,23): span(y,1,2,'W')
    for y in range(19,23): put(1,y,'M')
    # 긴 뒷머리 (양옆)
    for y in range(12,21): put(3,y,'H'); put(14,y,'H')
    for y in range(12,21,2): put(3,y,'h'); put(14,y,'h')
    # 몸통
    span(12,6,11,'K'); put(5,12,'n'); put(12,12,'n')
    span(13,6,11,'K'); span(14,6,11,'K'); put(8,13,'n'); put(8,14,'n'); put(11,14,'k')
    span(15,6,11,'W'); span(16,7,10,'W'); put(11,15,'w'); put(10,16,'w'); put(8,15,'n'); put(9,15,'n')
    # 다리
    for x0 in (6,10):
        span(17,x0,x0+1,'S'); span(18,x0,x0+1,'K'); put(x0+(0 if x0==6 else 1),18,'Y')
        for y in (19,20,21): span(y,x0,x0+1,'W'); put(x0+1,y,'w')
    span(22,5,7,'W'); span(22,10,12,'W'); span(23,5,7,'t'); span(23,10,12,'t')
    put(7,17,'K')
    # 소매 + 장갑
    for y in (13,14,15): span(y,4,5,'W'); span(y,12,13,'W')
    put(5,15,'w'); put(13,15,'w')
    span(16,4,5,'n'); span(16,12,13,'n')
    span(17,4,5,'W'); span(17,12,13,'W')
    # 도끼: 오른손에서 오른쪽 아래로, 날은 오른쪽
    for (x,y) in [(14,18),(15,19),(16,20),(17,21)]: put(x,y,'W')
    put(15,18,'w'); put(16,19,'w')
    for x,y,c in [(20,18,'X'),(21,18,'P'),(19,19,'X'),(20,19,'X'),(21,19,'X'),(22,19,'P'),(18,20,'X'),(19,20,'X'),(20,20,'n'),(21,20,'X'),(22,20,'P'),
                  (18,21,'X'),(19,21,'X'),(20,21,'X'),(21,21,'X'),(22,21,'P'),(19,22,'x'),(20,22,'X'),(21,22,'X'),(22,22,'P'),(20,23,'x'),(21,23,'P')]: put(x,y,c)
    # 머리 (얼굴 정면)
    def hp(x,y,c): put(x,y+hb,c)
    for y,a,b in [(0,6,11),(1,4,13),(2,3,14),(3,3,14),(4,3,14)]:
        for x in range(a,b+1): hp(x,y,'W')
    for x in range(3,15): hp(x,4,'w')
    hp(8,1,'K'); hp(9,1,'K'); hp(8,2,'Y'); hp(9,2,'K'); hp(8,3,'K'); hp(9,3,'K')   # 엠블럼
    for x in range(4,14): hp(x,5,'K')
    hp(5,5,'Y'); hp(12,5,'Y')
    for x,y in [(2,5),(1,5),(15,5),(16,5),(2,6),(15,6)]: hp(x,y,'K')   # 리본
    hp(2,7,'W'); hp(15,7,'W'); hp(2,8,'P'); hp(15,8,'n')                # 태그
    for x in range(3,15): hp(x,6,'H'); hp(x,7,'H')
    hp(3,6,'h'); hp(14,6,'h'); hp(6,7,'h'); hp(11,7,'h')
    for y in range(8,12): hp(3,y,'H'); hp(4,y,'H'); hp(13,y,'H'); hp(14,y,'H'); hp(3,y,'h'); hp(14,y,'h')
    for y in range(8,11):
        for x in range(5,13): hp(x,y,'S')
    for x in range(6,12): hp(x,11,'S')
    if blink:
        hp(6,9,'o'); hp(7,9,'o'); hp(10,9,'o'); hp(11,9,'o')
    else:
        hp(6,8,'o'); hp(7,8,'o'); hp(10,8,'o'); hp(11,8,'o')
        hp(6,9,'E'); hp(7,9,'e'); hp(10,9,'e'); hp(11,9,'E')
    hp(5,10,'b'); hp(12,10,'b'); hp(8,10,'r'); hp(9,10,'r')
    # 외곽선 (바깥)
    out=[r[:] for r in g]
    for y in range(H):
        for x in range(W):
            if g[y][x]!='.': continue
            if any(0<=x+dx<W and 0<=y+dy<H and g[y+dy][x+dx]!='.' for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))): out[y][x]='o'
    return out
def img(g):
    im=Image.new('RGBA',(W,H))
    for y in range(H):
        for x in range(W):
            c=g[y][x]
            if c!='.': im.putpixel((x,y),tuple(int(PAL[c][i:i+2],16) for i in (1,3,5))+(255,))
    return im
frames=[img(frame(0)),img(frame(0)),img(frame(1)),img(frame(1,True))]
for i,f in enumerate(frames): f.save(os.path.join(D,f'idle_{i}.png'))
open(os.path.join(D,'idle_0.txt'),'w').write('\n'.join(''.join(r) for r in frame(0)))
# 미리보기: ×14, ×4, ×1 + 프레임 4장
Z=14; c=Image.new('RGBA',(W*Z+W*4+W*2+120,H*Z+30),(214,236,236,255))
c.alpha_composite(frames[0].resize((W*Z,H*Z),Image.NEAREST),(10,10))
c.alpha_composite(frames[0].resize((W*4,H*4),Image.NEAREST),(W*Z+40,10))
c.alpha_composite(frames[0],(W*Z+40,H*4+30)); c.alpha_composite(frames[3],(W*Z+40+W+8,H*4+30))
for i,f in enumerate(frames): c.alpha_composite(f.resize((W*2,H*2),Image.NEAREST),(W*Z+40,H*4+70+i*0)) if False else None
c.save(os.path.join(D,'preview.png'))
