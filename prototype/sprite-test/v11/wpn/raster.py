# GPT 무기 그림(cut_*.png, 날이 위·자루가 아래) → 리그 원본 해상도(v10 칸) 무기 격자
# 원본 컨셉: concept_board.png (GPT 4안 중 기본 도끼=B, 손도끼·대도끼·마법도끼=A) → cut_*.png 로 오려 씀
# 좌표: u = 자루를 따라 머리 쪽(+), v = 날 쪽(+). 손잡이(쥐는 곳)가 u=0.
import os
from PIL import Image
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
# 무기마다: 길이(원본 칸), 자루 끝에서 손까지, 팔레트(키 → 색). 키는 캐릭터 팔레트와 겹치지 않는 글자
# head: 그림 위에서 머리가 끝나는 비율, hu: 머리 높이(원본 칸), stick: 머리 아래 자루 길이(원본 칸)
WPN = {
 'crew':    dict(head=.37, hu=12, stick=12, grip=2.5, pal={'0': '#f3f6fb', '1': '#c3cbd9', '2': '#ff7eb6', '3': '#5ef0d8', '4': '#3aa89a', '5': '#8a93a6', '6': '#2b3240'}),
 'hatchet': dict(head=.41, hu=8, stick=7, grip=2.0, pal={'7': '#f1ebdd', '8': '#c5bba5', '9': '#ffc23a', 'a': '#b9821f', 'e': '#8a93a6', 'f': '#2b3240', 'i': '#e3e7ee'}),
 'great':   dict(head=.31, hu=19, stick=17, grip=5.0, pal={'j': '#e6ebf2', 'l': '#a9b2c3', 't': '#ff8a3a', 'z': '#ffd27a', 'A': '#6f788c', 'D': '#2b3240', 'E': '#c25a22'}),
 'magic':   dict(head=.40, hu=23, stick=16, grip=6.0, pal={'F': '#eef0f7', 'I': '#a9aec4', 'J': '#c39bff', 'K': '#ecdcff', 'M': '#7b4fe0', 'N': '#4b3a8f', 'O': '#2b3240'}),
}
SHARED = set()
def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def build(k):
    """머리와 자루를 따로 줄임: 머리는 크게(hu), 자루는 짧게(stick). 가로는 머리 배율로."""
    cfg = WPN[k]; im = Image.open(os.path.join(HERE, f'cut_{k}.png')).convert('RGBA'); W, H = im.size; px = im.load()
    hp = H * cfg['head']; sh = hp / cfg['hu']; sk = (H - hp) / cfg['stick']   # 그림 픽셀 / 칸 (머리, 자루 세로)
    xs = [x for y in range(int(H * .8), H) for x in range(W) if px[x, y][3]]
    hx = sum(xs) / len(xs)
    pal = {kk: hexrgb(v) for kk, v in cfg['pal'].items()}
    near = lambda c: min(pal, key=lambda kk: sum((a - b) ** 2 for a, b in zip(pal[kk], c)))
    total = cfg['hu'] + cfg['stick']; L = {}
    for iu in range(int(-cfg['grip']) - 1, int(total - cfg['grip']) + 2):
        t = iu + cfg['grip']          # 자루 끝에서 잰 칸
        if t < 0 or t >= total: continue
        if t < cfg['stick']: y0 = H - (t + 1) * sk; y1 = H - t * sk
        else: tt = t - cfg['stick']; y0 = hp - (tt + 1) * sh; y1 = hp - tt * sh
        for iv in range(-int(W / sh / 2) - 2, int(W / sh / 2) + 3):
            x0 = hx + (iv - .5) * sh; x1 = x0 + sh
            cnt = Counter(); tot = 0
            for y in range(max(0, int(y0)), min(H, int(y1) + 1)):
                for x in range(max(0, int(x0)), min(W, int(x1) + 1)):
                    tot += 1
                    if px[x, y][3]: cnt[near(px[x, y][:3])] += 1
            if tot and sum(cnt.values()) >= tot * .4: L[(iu, iv)] = cnt.most_common(1)[0][0]
    return L, cfg['pal']
def preview(L, pal, z=8):
    us = [p[0] for p in L]; vs = [p[1] for p in L]
    im = Image.new('RGBA', ((max(vs) - min(vs) + 1) * z, (max(us) - min(us) + 1) * z), (40, 40, 40, 255))
    for (u, v), c in L.items():
        x = (v - min(vs)) * z; y = (max(us) - u) * z
        im.paste(hexrgb(pal[c]) + (255,), (x, y, x + z, y + z))
    return im
if __name__ == '__main__':
    ims = [preview(*build(k)) for k in WPN]
    H = max(i.height for i in ims); b = Image.new('RGBA', (sum(i.width for i in ims) + 30 * len(ims), H), (20, 20, 20, 255)); x = 0
    for i in ims: b.paste(i, (x, H - i.height)); x += i.width + 30
    b.save('/tmp/claude-0/s/911643975442/scratchpad/wpn/raster.png')
