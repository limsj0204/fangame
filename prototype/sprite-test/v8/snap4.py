# 배경(밝든 어둡든)을 모서리에서 채우기로 제거 → 팔레트 매핑 → 격자 스냅 → 외곽선 다시
import numpy as np, sys
from PIL import Image
from collections import deque
f,s=sys.argv[1],float(sys.argv[2]); dark=len(sys.argv)>3 and sys.argv[3]=='dark'
PALH=['#1e2b31','#262d33','#3b444c','#5d6970','#8e9ca2','#b9c6cb','#dde6e8','#f7fbfb','#3f9e9b','#5cbcb8','#8fe0dc','#c8f5f1','#2c8a86','#5fd0cc','#b4efe9',
 '#ffeae0','#f7cdbd','#e0a593','#ffaebf','#1f3f8a','#2b54a8','#5fa8ee','#9fd4f7','#ff5f9e','#ffc0d8','#fca5c4','#c45570','#ecc85e','#b38a2c','#c9d6da','#93a7b0']
P=np.array([[int(h[i:i+2],16) for i in (1,3,5)] for h in PALH],float)
a=np.asarray(Image.open(f).convert('RGB')).astype(float); Hh,Ww=a.shape[:2]
lum=a@np.array([.3,.59,.11])
if dark: cand=lum<float(sys.argv[4]) if len(sys.argv)>4 else lum<75
else:
    bg=np.median(a[:8,:8].reshape(-1,3),0); cand=np.abs(a-bg).sum(2)<28
isbg=np.zeros_like(cand); dq=deque([(0,0),(0,Ww-1),(Hh-1,0),(Hh-1,Ww-1)])
for p in dq: isbg[p]=True
GRAD=dark and len(sys.argv)>5
while dq:
    y,x=dq.popleft()
    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
        ny,nx=y+dy,x+dx
        if 0<=ny<Hh and 0<=nx<Ww and not isbg[ny,nx] and cand[ny,nx] and (not GRAD or abs(a[ny,nx]-a[y,x]).sum()<float(sys.argv[5])): isbg[ny,nx]=True; dq.append((ny,nx))
wgt=np.array([.3,.59,.11])*3
Q=(((a[:,:,None,:]-P[None,None])**2)*wgt).sum(3).argmin(2)
def score(px,py):
    t=0
    for by in np.arange(py,Hh-s,s):
        for bx in np.arange(px,Ww-s,s):
            b=Q[int(by):int(by+s),int(bx):int(bx+s)].ravel(); t+=np.bincount(b).max()/len(b)
    return t
_,px,py=max((score(px,py),px,py) for px in np.arange(0,s,max(1,s/12)) for py in np.arange(0,s,max(1,s/12)))
nx=int((Ww-px)//s); ny=int((Hh-py)//s); g=[[None]*nx for _ in range(ny)]
for j in range(ny):
    for i in range(nx):
        y0,x0=int(py+j*s),int(px+i*s); y1,x1=int(py+(j+1)*s),int(px+(i+1)*s); m=max(1,int(s*.2))
        blk=Q[y0+m:y1-m,x0+m:x1-m]; bb=isbg[y0+m:y1-m,x0+m:x1-m]
        if bb.mean()>.5: continue
        g[j][i]=int(np.bincount(blk[~bb].ravel(),minlength=len(P)).argmax())
# 외곽선: 바깥 빈칸 중 스프라이트에 닿은 곳 + 이미 테두리에 있는 어두운 색은 유지
out=[r[:] for r in g]
for j in range(ny):
    for i in range(nx):
        if g[j][i] is None and any(0<=j+dy<ny and 0<=i+dx<nx and g[j+dy][i+dx] is not None and g[j+dy][i+dx]>1 for dy,dx in ((1,0),(-1,0),(0,1),(0,-1))): out[j][i]=0
im=Image.new('RGBA',(nx,ny))
for j in range(ny):
    for i in range(nx):
        if out[j][i] is not None: im.putpixel((i,j),tuple(int(v) for v in P[out[j][i]])+(255,))
im=im.crop(im.getbbox()); name=f.replace('.png',f'_q{s:g}'+('_g' if dark and len(sys.argv)>5 else '')+'.png'); im.save(name); print(name,im.size)
