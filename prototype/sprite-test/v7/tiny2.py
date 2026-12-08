# v7b: GPT 작은 시안의 포인트(큰 리본, 넓은 민트 머리, 망토 안감, 고양이 입, 둥근 도끼)를 반영해 다시 찍은 작은 양도끼
from PIL import Image
import os
D=os.path.dirname(os.path.abspath(__file__))
PAL=dict(o='#1e2b31',W='#f7fbfb',w='#c4d2d6',K='#262d33',k='#4a555e',Y='#ecc85e',H='#8fe0dc',h='#4fb3ae',
 S='#ffeae0',E='#2b54a8',e='#ff5f9e',j='#9fd4f7',b='#ffaebf',r='#d4667f',n='#5fd0cc',t='#2c8a86',g='#8e9ca2',
 X='#d6e1e5',x='#93a7b0',P='#fca5c4',M='#3f9e9b',N='#5fd0cc')
W,H=30,31; OX,OY=1,1
def frame(bob=0, blink=False):
    G=[['.']*W for _ in range(H)]
    def put(x,y,c):
        X,Y=x+OX,y+OY
        if 0<=X<W and 0<=Y<H: G[Y][X]=c
    def span(y,a,b,c):
        for x in range(a,b+1): put(x,y,c)
    def hp(x,y,c): put(x,y+bob,c)
    def hspan(y,a,b,c):
        for x in range(a,b+1): hp(x,y,c)
    # 1) 망토 안감 (다리 사이로 보임)
    for y in range(17,27): span(y,6,15,'M'); put(6,y,'W'); put(15,y,'W')
    for y in range(18,27,2): put(7+(y//2)%2*6,y,'N')
    # 2) 긴 머리 뒷부분 (무릎까지, 아래로 갈수록 넓게)
    for y in range(13,26):
        span(y,4,5,'H'); span(y,16,17,'H'); put(4,y,'h') if y%3 else None; put(17,y,'h') if y%3==1 else None
    span(26,4,5,'H'); span(26,16,17,'H')
    # 3) 몸통
    span(14,9,12,'K'); put(8,14,'g'); put(13,14,'g')
    span(15,7,14,'K'); put(6,15,'n'); put(15,15,'n')
    span(16,8,13,'K'); span(17,8,13,'K'); put(10,16,'n'); put(10,17,'n'); put(13,17,'k')
    span(18,8,13,'W'); span(19,9,12,'W'); put(10,18,'n'); put(11,18,'n'); put(13,18,'w'); put(12,19,'w')
    # 4) 다리
    for x0 in (8,12):
        span(20,x0,x0+1,'S'); span(21,x0,x0+1,'K'); put(x0 if x0==8 else x0+1,21,'Y')
        for y in (22,23,24,25): span(y,x0,x0+1,'W'); put(x0+1,y,'w')
    put(9,20,'K')
    span(26,7,9,'W'); span(26,12,14,'W'); span(27,7,9,'t'); span(27,12,14,'t')
    # 5) 소매 + 장갑
    for y in (15,16,17,18,19):
        span(y,5,7,'W'); span(y,14,16,'W')
    for y in (17,18,19): put(7,y,'w'); put(16,y,'w')
    span(20,5,7,'n'); span(20,14,16,'n')
    span(21,5,6,'W'); span(21,15,16,'W')
    # 6) 도끼 (오른손에서 오른쪽 아래, 둥근 머리)
    for (x,y) in [(17,21),(18,22),(19,22),(20,23)]: put(x,y,'W')
    put(17,22,'w'); put(18,23,'w')
    for y,a,b in [(20,23,24),(21,22,25),(22,21,25),(23,21,25),(24,21,25),(25,22,25),(26,23,24)]: span(y,a,b,'X')
    for x,y in [(26,21),(26,22),(26,23),(26,24),(26,25),(25,26),(25,20)]: put(x,y,'P')
    put(23,23,'n'); put(22,25,'x'); put(23,26,'x'); put(21,24,'x')
    # 7) 머리
    for y,a,b in [(0,7,14),(1,5,16),(2,4,17),(3,4,17),(4,4,17)]: hspan(y,a,b,'W')
    hspan(4,4,17,'w')
    hp(10,1,'K'); hp(11,1,'K'); hp(9,2,'K'); hp(10,2,'Y'); hp(11,2,'Y'); hp(12,2,'K'); hp(10,3,'K'); hp(11,3,'K')
    hspan(5,5,16,'K'); hp(6,5,'Y'); hp(7,5,'Y'); hp(14,5,'Y'); hp(15,5,'Y')
    hspan(6,4,17,'H'); hspan(6,8,13,'K')                   # 챙 가운데가 앞머리 위로
    for x in range(5,17): hp(x,7,'H')
    for x in (6,7,9,12,14,15): hp(x,8,'H')
    for y in range(7,14): hp(4,y,'H'); hp(5,y,'H'); hp(16,y,'H'); hp(17,y,'H'); hp(4,y,'h'); hp(17,y,'h')
    for y in range(8,13):
        for x in range(6,16):
            if G[y+bob+OY][x+OX]=='.' : hp(x,y,'S')
    for x in (8,10,11,13): hp(x,8,'S')
    hspan(13,8,13,'S')
    # 리본 고리 + 태그
    for (cx,tx) in ((1,2),(18,19)):
        for dx,dy in [(0,0),(1,0),(2,0),(0,1),(2,1),(0,2),(1,2),(2,2)]: hp(cx+dx,5+dy,'K')
        hp(cx+1,6,'k'); hp(tx,8,'W'); hp(tx,9,'P'); hp(tx,10,'n')
    # 눈, 볼, 입
    if blink:
        hspan(10,7,8,'o'); hspan(10,13,14,'o')
    else:
        hspan(9,7,8,'o'); hspan(9,13,14,'o'); hp(6,9,'o'); hp(15,9,'o')
        hp(7,10,'E'); hp(8,10,'e'); hp(13,10,'e'); hp(14,10,'E')
        hp(7,11,'j'); hp(8,11,'E'); hp(13,11,'E'); hp(14,11,'j')
    hp(6,12,'b'); hp(7,12,'b'); hp(14,12,'b'); hp(15,12,'b')
    hp(10,12,'r'); hp(11,12,'r')
    # 외곽선
    out=[r[:] for r in G]
    for y in range(H):
        for x in range(W):
            if G[y][x]!='.': continue
            if any(0<=x+dx<W and 0<=y+dy<H and G[y+dy][x+dx]!='.' for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))): out[y][x]='o'
    return out
def img(G):
    im=Image.new('RGBA',(W,H))
    for y in range(H):
        for x in range(W):
            c=G[y][x]
            if c!='.': im.putpixel((x,y),tuple(int(PAL[c][i:i+2],16) for i in (1,3,5))+(255,))
    return im
fr=[img(frame(0)),img(frame(0)),img(frame(1)),img(frame(1,True))]
for i,f in enumerate(fr): f.save(os.path.join(D,f'b_idle_{i}.png'))
