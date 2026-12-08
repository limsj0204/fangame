# idle.png(93x120)를 작은 크기로 줄이고 얼굴을 그 크기에 맞게 다시 찍기
from PIL import Image
from collections import defaultdict
import os, sys
D=os.path.dirname(os.path.abspath(__file__))
src=Image.open(os.path.join(D,'idle.png')).convert('RGBA'); SW,SH=src.size
OL=(0x1e,0x2b,0x31)
def shrink(TH):
    r=SH/TH; W=round(SW/r); H=TH
    g=[[None]*W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            acc=defaultdict(float); tot=0
            y0,y1=y*r,(y+1)*r; x0,x1=x*r,(x+1)*r
            for sy in range(int(y0),min(SH,int(y1)+1)):
                oy=min(y1,sy+1)-max(y0,sy)
                if oy<=0: continue
                for sx in range(int(x0),min(SW,int(x1)+1)):
                    ox=min(x1,sx+1)-max(x0,sx)
                    if ox<=0: continue
                    p=src.getpixel((sx,sy)); w=ox*oy; tot+=w
                    acc[p[:3] if p[3] else None]+=w
            if acc.get(None,0)>tot*.5: continue
            acc.pop(None,None)
            if acc.get(OL,0)>=tot*.3: g[y][x]=OL; continue      # 얇은 외곽선 살리기
            g[y][x]=max(acc,key=acc.get)
    return g,W,H,r
C=dict(o=(0x1e,0x2b,0x31),S=(0xff,0xea,0xe0),s=(0xf7,0xcd,0xbd),b=(0xff,0xae,0xbf),D=(0x1f,0x3f,0x8a),I=(0x2b,0x54,0xa8),
 i=(0x5f,0xa8,0xee),j=(0x9f,0xd4,0xf7),p=(0xff,0x5f,0x9e),q=(0xff,0xc0,0xd8),W=(0xf7,0xfb,0xfb),m=(0xc4,0x55,0x70))
C['1']=(255,255,255)
EYES={68:["oooo","D1ID","IppI","iqqi",".jj."], 44:["ooo","IpI",".j."]}
def face(g,W,H,r,TH):
    # 원본 얼굴: 피부 x 25..48, y 38..51 / 눈 중심 x 29, 44 / 눈 위 y 38
    def sx(v): return v/r
    fy0,fy1=round(38/r),round(50/r)
    for y in range(fy0,fy1+1):
        # 피부 폭 (원본 얼굴 행 범위를 줄여서)
        sy=y*r
        a,b=(25,48) if sy<47 else (27,47) if sy<50 else (31,43)
        for x in range(round(sx(a)),round(sx(b))):
            g[y][x]=C['S']
    E=EYES[TH]; ew=len(E[0]); cx=36.5/r
    gap=round((44-29)/r)                       # 두 눈 중심 사이
    lx=round(cx-gap/2-ew/2); rx=lx+gap
    ey=round(38/r)
    for x0,flip in ((lx,False),(rx,True)):
        for j,row in enumerate(E):
            row=row[::-1] if flip else row
            for i,c in enumerate(row):
                if c!='.': g[ey+j][x0+i]=C[c]
        fx=x0+ew if flip else x0-1
        g[ey][fx]=C['o']
    by=ey+len(E)
    g[by][lx]=C['b']; g[by][rx+ew-1]=C['b']
    if TH>=60: g[by][lx+1]=C['b']; g[by][rx+ew-2]=C['b']
    my=by+(1 if TH>=60 else 0); mx=round(cx)
    g[my][mx-1]=C['m']; g[my][mx]=C['m']
def outline(g,W,H):
    lum=lambda c:c[0]*.3+c[1]*.59+c[2]*.11
    ng=[r[:] for r in g]
    for y in range(H):
        for x in range(W):
            v=g[y][x]
            if v is None: continue
            if any(not(0<=x+dx<W and 0<=y+dy<H) or g[y+dy][x+dx] is None for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))) and lum(v)>90: ng[y][x]=C['o']
    return ng
outs={}
for TH in (68,44):
    g,W,H,r=shrink(TH); face(g,W,H,r,TH); g=outline(g,W,H)
    im=Image.new('RGBA',(W,H))
    for y in range(H):
        for x in range(W):
            if g[y][x]: im.putpixel((x,y),g[y][x]+(255,))
    im.save(os.path.join(D,f'idle_{TH}.png')); outs[TH]=im; print(TH,im.size)
# 비교 이미지: 같은 표시 높이 + 실제 크기, 이전 v5/v4와 나란히
v5=Image.open(os.path.join(D,'..','v5','idle.png')).convert('RGBA')
items=[(src,'93x120',4),(outs[68],'68',7),(outs[44],'44',11),(v5,'v5',7)]
Wt=sum(i.width*z+30 for i,_,z in items)+20; Ht=max(i.height*z for i,_,z in items)+40+130
c=Image.new('RGBA',(Wt,Ht),(214,236,236,255)); x=20
for i,_,z in items:
    c.alpha_composite(i.resize((i.width*z,i.height*z),Image.NEAREST),(x,20+ (max(j.height*k for j,_,k in items)-i.height*z)))
    c.alpha_composite(i,(x,Ht-i.height-10)); x+=i.width*z+30
c.save(os.path.join(D,'shrink_preview.png'))
