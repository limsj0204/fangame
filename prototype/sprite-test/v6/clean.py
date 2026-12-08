# GPT 그림을 8px 격자로 옮긴 snapped.png를 정리하고 얼굴을 다시 찍어서 idle.png로
from PIL import Image
from collections import Counter
import os
D=os.path.dirname(os.path.abspath(__file__))
im=Image.open(os.path.join(D,'snapped.png')).convert('RGBA'); W,H=im.size
g=[[None]*W for _ in range(H)]
for y in range(H):
    for x in range(W):
        r,gg,b,a=im.getpixel((x,y))
        if a: g[y][x]='#%02x%02x%02x'%(r,gg,b)
C=dict(o='#1e2b31',K='#262d33',S='#ffeae0',s='#f7cdbd',b='#ffaebf',D='#1f3f8a',I='#2b54a8',i='#5fa8ee',j='#9fd4f7',
       p='#ff5f9e',q='#ffc0d8',W='#f7fbfb',m='#c45570',h='#5cbcb8',H='#8fe0dc')
C['1']='#ffffff'
BLUE={'#1f3f8a','#2b54a8','#5fa8ee','#9fd4f7'}
FACE={38:(27,46),39:(25,48),40:(25,48),41:(25,48),42:(25,48),43:(25,48),44:(25,48),45:(25,48),46:(25,48),47:(25,48),48:(26,47),49:(27,47),50:(28,46),51:(31,43)}
def inface(x,y): return y in FACE and FACE[y][0]<=x<=FACE[y][1]
N4=((1,0),(-1,0),(0,1),(0,-1))
def nb(x,y): return [g[y+dy][x+dx] for dx,dy in N4 if 0<=x+dx<W and 0<=y+dy<H]
# 1) 얼굴 밖의 파란 점 → 주변 다수색
for y in range(H):
    for x in range(W):
        if g[y][x] in BLUE and not inface(x,y):
            c=Counter(v for v in nb(x,y) if v and v not in BLUE).most_common(1)
            if c: g[y][x]=c[0][0]
# 2) 외톨이 픽셀 정리 (얼굴 제외, 두 번)
for _ in range(2):
    ng=[r[:] for r in g]
    for y in range(H):
        for x in range(W):
            v=g[y][x]
            if v is None or inface(x,y): continue
            n=nb(x,y)
            if v in n: continue
            c=Counter(n).most_common(1)[0]
            if c[1]>=3: ng[y][x]=c[0]
    g=ng
# 3) 얼굴 다시 찍기
for y,(a,b) in FACE.items():
    for x in range(a,b+1): g[y][x]=C['S']
for x in range(31,43): g[38][x]=C['s']          # 앞머리 그림자
EYE=[".ooooo.",
     "ooDDDoo",
     "WD11IDW",
     "WD1IIDW",
     "WIIppIW",
     "WiqppiW",
     ".jiiij.",
     "..jjj.."]
for x0,flip in ((26,False),(41,True)):
    for j,row in enumerate(EYE):
        row=row[::-1] if flip else row
        for i,c in enumerate(row):
            if c!='.': g[38+j][x0+i]=C[c]
    fx=x0+7 if flip else x0-1
    g[38][fx]=C['o']; g[39][fx]=C['o']; g[37][fx+(1 if flip else -1)]=C['o']   # 바깥 속눈썹
for k in range(3):                                   # 볼 빗금
    for x,y in ((26+2*k,46),(25+2*k,47)):
        g[y][x]=C['b']; g[y][73-x]=C['b']
for x,y in ((35,48),(36,49),(37,49),(38,48)): g[y][x]=C['m']   # 입
# 4) 외곽선 닫기: 실루엣 가장자리 픽셀 중 밝은 색은 외곽선으로
def lum(h): return int(h[1:3],16)*.3+int(h[3:5],16)*.59+int(h[5:7],16)*.11
ng=[r[:] for r in g]
for y in range(H):
    for x in range(W):
        v=g[y][x]
        if v is None: continue
        edge=any(not(0<=x+dx<W and 0<=y+dy<H) or g[y+dy][x+dx] is None for dx,dy in N4)
        if edge and lum(v)>90: ng[y][x]=C['o']
g=ng
out=Image.new('RGBA',(W,H))
for y in range(H):
    for x in range(W):
        if g[y][x]: out.putpixel((x,y),tuple(int(g[y][x][i:i+2],16) for i in (1,3,5))+(255,))
out.save(os.path.join(D,'idle.png'))
Z=6; c=Image.new('RGBA',(W*Z+W*2+W+80,H*Z+20),(214,236,236,255))
c.alpha_composite(out.resize((W*Z,H*Z),Image.NEAREST),(10,10)); c.alpha_composite(out.resize((W*2,H*2),Image.NEAREST),(W*Z+30,10)); c.alpha_composite(out,(W*Z+30,H*2+30))
c.save(os.path.join(D,'idle_preview.png'))
fz=Image.new('RGBA',(30*16,22*16)); fz.alpha_composite(out.crop((22,32,52,54)).resize((30*16,22*16),Image.NEAREST)); 
bgf=Image.new('RGBA',fz.size,(214,236,236,255)); bgf.alpha_composite(fz); bgf.save(os.path.join(D,'face_zoom.png'))
