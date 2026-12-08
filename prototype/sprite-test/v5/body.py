# 양도끼 전신 대기 포즈: head.txt(직접 찍은 머리) + 몸을 픽셀 단위로 배치
from PIL import Image
import os
D = os.path.dirname(os.path.abspath(__file__))
PAL={'o':'#1e2b31','W':'#f7fbfb','w':'#cbd8dc','v':'#a9bcc2','K':'#262d33','k':'#454f58','Y':'#ecc85e','y':'#b38a2c',
 'H':'#8fe0dc','h':'#5cbcb8','d':'#3f9e9b','L':'#c8f5f1','S':'#ffeae0','s':'#f7cdbd','b':'#ffaebf',
 'I':'#2b54a8','i':'#5fa8ee','j':'#9fd4f7','p':'#ff5f9e','1':'#ffffff','m':'#c45570','T':'#f7fbfb','P':'#fca5c4','n':'#5fd0cc',
 'N':'#90e2e0','M':'#b7efe9','t':'#2c8a86','X':'#d3dee3','x':'#93a7b0','g':'#7c8f95'}
W,H=50,68
g=[['.']*W for _ in range(H)]
part=[[-1]*W for _ in range(H)]
CUR=[0]
def P(n): CUR[0]=n          # 부위 순서 (클수록 앞)
def put(x,y,c):
    if 0<=x<W and 0<=y<H: g[y][x]=c; part[y][x]=CUR[0]
def span(rows,c):            # rows: {y:(x0,x1)}
    for y,(a,b) in rows.items():
        for x in range(a,b+1): put(x,y,c)
def line(x0,y0,x1,y1,c,w=1):
    n=max(abs(x1-x0),abs(y1-y0))
    for i in range(n+1):
        x=round(x0+(x1-x0)*i/n); y=round(y0+(y1-y0)*i/n)
        for dx in range(w): put(x+dx,y,c)
HX=6   # 머리 위치 (머리 캔버스 34x38을 x=6에 놓음 → 얼굴 중심 x≈23)
cx=23

P(1)
# 1) 망토 (가장 뒤): 어깨에서 발목 근처까지, 왼쪽(뒤)으로 퍼짐
cape={}
for y in range(33,63):
    t=(y-33)/29
    cape[y]=(round(15-9*t), round(31+2*t))
span(cape,'w')
for y in range(33,44): put(cape[y][0],y,'W'); put(cape[y][0]+1,y,'W')
for y in range(44,63):            # 안쪽 민트 (아랫부분, 다이아 무늬)
    t=(y-44)/18; a=round(15-9*((y-33)/29)); 
    for x in range(a, a+round(3+5*t)):
        put(x,y,'M' if (x+y)%4 and (x-y)%4 else 'N')
P(2)
# 2) 긴 뒷머리 (어깨 아래는 팔 뒤로)
span({y:(10,15) for y in range(30,53)},'H'); span({y:(30,35) for y in range(30,50)},'H')
for y in range(30,53): put(12,y,'h')
for y in range(30,50): put(34,y,'h')
span({53:(11,14),54:(12,13)},'H'); span({50:(31,34),51:(32,33)},'H')
P(3)
# 3) 먼 쪽 팔(화면 오른쪽) - 도끼를 쥠
span({33:(30,32),34:(30,34),35:(30,35),36:(30,36),37:(30,36),38:(30,36),39:(30,36),40:(30,36),41:(31,36),42:(31,36)},'w')
for y in range(35,43): put(36,y,'v')
span({43:(31,35)},'n')
span({44:(32,35),45:(32,35),46:(33,35)},'W'); put(35,45,'w')
P(9)
# 도끼: 먼 손에서 오른쪽 아래로, 손잡이 2px, 머리는 바닥 근처
line(34,44,40,57,'W',2)
for y in range(44,58):
    x=round(34+(40-34)*(y-44)/13)+1; put(x,y,'w')
for x,y in [(37,50),(38,50),(37,51),(38,51)]: put(x,y,'K')
# 도끼 머리 (날은 오른쪽 위를 향함)
span({53:(41,42),54:(40,44),55:(39,45),56:(38,46),57:(38,47),58:(38,47),59:(39,47),60:(40,46),61:(42,45)},'X')
for x,y in [(45,56),(46,57),(46,58),(46,59),(45,60),(44,61)]: put(x,y,'x')
span({53:(43,44),54:(45,46),55:(46,47),56:(47,48),57:(48,48),58:(48,48),59:(48,48),60:(47,47)},'P')
put(41,57,'n'); put(42,57,'n'); put(41,58,'n'); put(42,58,'n')
span({58:(36,37),59:(35,37),60:(36,37)},'X')
P(4)
# 4) 몸통: 목(하이넥) + 검은 상의
span({31:(21,25),32:(20,26)},'K'); put(23,32,'n')
span({33:(17,29),34:(16,29),35:(16,29),36:(16,29),37:(17,29),38:(17,28),39:(18,28)},'K')
for y in range(33,40): put(28 if y<38 else 27,y,'k')       # 가장자리 반사광
for y in range(34,40): put(23,y,'n')                       # 가운데 민트 지퍼선
put(22,36,'g'); put(24,36,'g')
span({35:(25,27),36:(25,27)},'g'); put(26,35,'Y')           # 가슴 시계 (주황 LED 대신 노랑)
# 어깨 패드 + 민트 매듭
span({32:(15,18),33:(14,17)},'K'); span({32:(28,30),33:(29,31)},'K')
for x,y in [(11,32),(12,31),(10,33),(11,34),(35,32),(34,31),(36,33),(35,34)]: put(x,y,'n')
# 5) 흰 레오타드
span({40:(18,28),41:(18,28),42:(18,28),43:(19,27),44:(20,26),45:(21,25)},'W')
for y in range(40,45): put(27 if y<43 else 26,y,'w')
put(20,41,'n'); put(26,41,'n'); put(23,41,'n'); put(23,42,'n')
span({40:(17,17),41:(17,17),42:(17,17)},'K'); span({40:(29,29),41:(29,29)},'K')   # 옆 검은 패널
P(5)
# 6) 다리 (가까운 다리=화면 왼쪽, 먼 다리=화면 오른쪽 살짝 앞)
def leg(x0,y0,far):
    sk='s' if far else 'S'; wh='w' if far else 'W'
    span({y:(x0,x0+4) for y in range(y0,y0+5)},sk)
    for y in range(y0,y0+5): put(x0+4,y,'s')
    span({y0+5:(x0,x0+4)},'K'); put(x0+2,y0+5,'Y')                   # 가터 + 금색 링
    span({y:(x0,x0+4) for y in range(y0+6,y0+11)},wh)                 # 부츠 허벅지
    span({y:(x0+1,x0+4) for y in range(y0+11,y0+15)},wh)              # 정강이
    for y in range(y0+6,y0+15): put(x0+4,y,'w' if not far else 'v')
    put(x0+2,y0+10,'K'); put(x0+1,y0+11,'K'); put(x0+3,y0+11,'K')    # 무릎 리본
    span({y0+15:(x0,x0+5),y0+16:(x0,x0+6),y0+17:(x0,x0+6)},wh)        # 뭉툭한 신발
    put(x0+3,y0+16,'g')
    span({y0+18:(x0,x0+6)},'t')                                        # 청록 밑창
leg(24,45,True)
P(6)
leg(18,45,False)
for x in range(18,23): put(x,47,'K')    # 허벅지 스트랩
put(22,48,'K')
P(8)
# 7) 가까운 팔(화면 왼쪽): 큰 흰 소매
span({33:(12,16),34:(10,16),35:(9,16),36:(8,16),37:(8,16),38:(8,16),39:(8,15),40:(8,15),41:(8,15),42:(9,15),43:(9,15)},'W')
for y in range(36,44): put(15 if y>38 else 16,y,'w')
for x in range(9,16): put(x,43,'w')
span({44:(9,14)},'n'); span({45:(10,13)},'n')
span({46:(10,13),47:(10,13),48:(11,13)},'W'); put(13,47,'w')        # 장갑
for y in (36,39,42): put(10,y,'n')                                   # 소매 민트 라인
P(10)
# 8) 머리 얹기
head=[l for l in open(os.path.join(D,'head.txt')).read().split('\n')]
for y,row in enumerate(head):
    for x,c in enumerate(row):
        if c=='.': continue
        if y>=31 and not (17<=HX+x<=29): continue
        put(HX+x,y,c)
# 9) 안쪽 선: 앞 부위와 맞닿은 뒤 부위 픽셀을 어둡게 (머리는 자체 외곽선이 있어서 제외)
mark=[]
for y in range(H):
    for x in range(W):
        a=part[y][x]
        if a<0 or a==10 or g[y][x] in 'oK': continue
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            nx,ny=x+dx,y+dy
            if 0<=nx<W and 0<=ny<H and part[ny][nx]>a and part[ny][nx]!=10: mark.append((x,y)); break
for x,y in mark: g[y][x]='o'
# 10) 외곽선 (머리 외곽선은 이미 있음)
out=[r[:] for r in g]
for y in range(H):
    for x in range(W):
        if g[y][x]!='.': continue
        if any(0<=x+dx<W and 0<=y+dy<H and g[y+dy][x+dx] not in '.' for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))): out[y][x]='o'
g=out
open(os.path.join(D,'idle.txt'),'w').write('\n'.join(''.join(r) for r in g))
im=Image.new('RGBA',(W,H))
for y in range(H):
    for x in range(W):
        c=g[y][x]
        if c!='.': im.putpixel((x,y),tuple(int(PAL[c][i:i+2],16) for i in (1,3,5))+(255,))
im.save(os.path.join(D,'idle.png'))
Z=8; big=Image.new('RGBA',(W*Z+W*2+60,H*Z+20),(214,236,236,255))
big.alpha_composite(im.resize((W*Z,H*Z),Image.NEAREST),(10,10)); big.alpha_composite(im.resize((W*2,H*2),Image.NEAREST),(W*Z+30,10)); big.alpha_composite(im,(W*Z+30,H*2+30))
big.save(os.path.join(D,'idle_preview.png'))
