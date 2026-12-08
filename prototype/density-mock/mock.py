# 캐릭터/맵 도트 밀도 맞추기 비교 목업 (같은 화면 배율로 3가지)
# A 지금: 맵 1픽셀 = 캐릭터 3픽셀
# B 캐릭터를 맵 밀도로 자동 축소 (캐릭터 1픽셀 = 맵 1픽셀)
# C 맵을 캐릭터 밀도로 다시 그림 (타일 8 → 24픽셀)
import json
from collections import Counter
from PIL import Image, ImageDraw
V10 = '../sprite-test/v10/'
sh = Image.open(V10 + 'sheet.png').convert('RGBA'); m = json.load(open(V10 + 'sheet.json'))
CW, CH = m['cell']; FX, FY = m['foot']
a = m['anims']['idle']
char = sh.crop((0, a['row'] * CH, CW, a['row'] * CH + CH))
hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)

MAP = ["#..........",
       "#..........",
       "#..........",
       "#....-----.",
       "#..........",
       "#..........",
       "#..........",
       "###########"]
TW, TH = len(MAP[0]), len(MAP)
K = 6  # 화면 배율: 맵 1픽셀 = 화면 6픽셀

def tiles8():
    im = Image.new('RGBA', (TW * 8, TH * 8), hx('#12181c')); d = ImageDraw.Draw(im)
    for ty, row in enumerate(MAP):
        for tx, c in enumerate(row):
            x, y = tx * 8, ty * 8
            if c == '#':
                d.rectangle([x, y, x + 7, y + 7], fill=hx('#26323a'))
                d.line([x, y, x, y + 7], fill=hx('#1d272d')); d.line([x, y + 7, x + 7, y + 7], fill=hx('#1d272d'))
                if ty == 0 or MAP[ty - 1][tx] != '#': d.line([x, y, x + 7, y], fill=hx('#56676f'))
                if (tx + ty) % 3 == 0: d.point([(x + 2, y + 3), (x + 5, y + 3)], fill=hx('#3a4a52'))
            elif c == '-':
                d.rectangle([x, y, x + 7, y + 2], fill=hx('#8a989e')); d.line([x, y, x + 7, y], fill=hx('#c7d0d3'))
                d.rectangle([x + (tx % 2) * 4, y + 2, x + (tx % 2) * 4 + 1, y + 2], fill=hx('#ffd34d'))
    return im

def tiles24():
    S = 24
    im = Image.new('RGBA', (TW * S, TH * S), hx('#12181c')); d = ImageDraw.Draw(im)
    # 배경 벽 패널 줄눈
    for x in range(0, TW * S, 48): d.line([x, 0, x, TH * S], fill=hx('#161e23'))
    for y in range(0, TH * S, 60): d.line([0, y, TW * S, y], fill=hx('#161e23'))
    for ty, row in enumerate(MAP):
        for tx, c in enumerate(row):
            x, y = tx * S, ty * S
            if c == '#':
                top = ty == 0 or MAP[ty - 1][tx] != '#'
                d.rectangle([x, y, x + S - 1, y + S - 1], fill=hx('#26323a'))
                d.rectangle([x + 2, y + 2, x + S - 3, y + S - 3], fill=hx('#2b3840'))
                d.line([x + 2, y + 2, x + S - 3, y + 2], fill=hx('#34444c')); d.line([x + 2, y + 2, x + 2, y + S - 3], fill=hx('#34444c'))
                d.line([x + S - 3, y + 3, x + S - 3, y + S - 3], fill=hx('#1f2a30')); d.line([x + 3, y + S - 3, x + S - 3, y + S - 3], fill=hx('#1f2a30'))
                d.line([x, y, x, y + S - 1], fill=hx('#1d272d')); d.line([x, y + S - 1, x + S - 1, y + S - 1], fill=hx('#1d272d'))
                for rx, ry in ((5, 5), (S - 7, 5), (5, S - 7), (S - 7, S - 7)):
                    d.rectangle([x + rx, y + ry, x + rx + 1, y + ry + 1], fill=hx('#4a5a62')); d.point((x + rx, y + ry), fill=hx('#6b7c84'))
                if (tx + ty) % 3 == 0:
                    for k in range(3): d.line([x + 8, y + 9 + k * 3, x + 15, y + 9 + k * 3], fill=hx('#1f2a30'))
                if top:
                    d.rectangle([x, y, x + S - 1, y + 2], fill=hx('#56676f')); d.line([x, y, x + S - 1, y], fill=hx('#8a989e'))
                    for k in range(0, S, 6): d.point((x + k + 2, y + 1), fill=hx('#3a4a52'))
            elif c == '-':
                d.rectangle([x, y, x + S - 1, y + 8], fill=hx('#8a989e'))
                d.rectangle([x, y, x + S - 1, y + 1], fill=hx('#c7d0d3'))
                d.line([x, y + 8, x + S - 1, y + 8], fill=hx('#56676f')); d.line([x, y + 9, x + S - 1, y + 9], fill=hx('#2b3840'))
                d.line([x, y, x, y + 8], fill=hx('#6b7c84'))
                lx = x + (6 if tx % 2 else 14); d.rectangle([lx, y + 5, lx + 4, y + 6], fill=hx('#ffd34d')); d.point((lx, y + 5), fill=hx('#fff0a8'))
                d.point([(x + 3, y + 4), (x + S - 4, y + 4)], fill=hx('#56676f'))
    return im

def shrink3(im):
    """3×3 칸마다 가장 많은 색(외곽선 가중)으로 자동 축소"""
    w, h = im.width // 3, im.height // 3
    o = Image.new('RGBA', (w, h))
    for y in range(h):
        for x in range(w):
            cs = [im.getpixel((x * 3 + i, y * 3 + j)) for j in range(3) for i in range(3)]
            op = [c for c in cs if c[3]]
            if len(op) < 4: continue
            cnt = Counter(op)
            o.putpixel((x, y), cnt.most_common(1)[0][0])
    return o

def scene(bg, bgk, ch, chk, label):
    W, H = TW * 8 * K, TH * 8 * K
    out = Image.new('RGB', (W, H + 30), (30, 34, 38))
    out.paste(bg.resize((bg.width * bgk, bg.height * bgk), 0), (0, 30))
    floor = 30 + 7 * 8 * K; fx = 3 * 8 * K
    c = ch.resize((ch.width * chk, ch.height * chk), 0)
    out.paste(c, (fx - FX * chk // (K // chk if False else 1) if False else fx - c.width // 2, floor - c.height), c)
    ImageDraw.Draw(out).text((8, 8), label, fill=(255, 220, 80))
    return out

# 캐릭터 발이 칸 바닥에 오도록 잘라 둠
body = char.crop((FX - 33, 0, FX + 33, FY))
A = scene(tiles8(), K, body, 2, 'A  now: map 1px = char 3px')
small = shrink3(body.crop((0, body.height % 3, body.width, body.height)))
B = scene(tiles8(), K, small, K, 'B  char auto-shrunk to map density')
C = scene(tiles24(), 2, body, 2, 'C  map redrawn at char density (24px tiles)')
out = Image.new('RGB', (A.width * 3 + 40, A.height), (30, 34, 38))
for i, s in enumerate((A, B, C)): out.paste(s, (i * (A.width + 20), 0))
out.save('density_compare.png'); print(out.size)

# ---- 중간안: 캐릭터 2/3 손그림 + 맵 16픽셀 타일 ----
def tiles16():
    S = 16
    im = Image.new('RGBA', (TW * S, TH * S), hx('#12181c')); d = ImageDraw.Draw(im)
    for x in range(0, TW * S, 64): d.line([x, 0, x, TH * S], fill=hx('#161e23'))
    for y in range(0, TH * S, 80): d.line([0, y, TW * S, y], fill=hx('#161e23'))
    for ty, row in enumerate(MAP):
        for tx, c in enumerate(row):
            x, y = tx * S, ty * S
            if c == '#':
                top = ty == 0 or MAP[ty - 1][tx] != '#'
                d.rectangle([x, y, x + S - 1, y + S - 1], fill=hx('#26323a'))
                d.line([x + 1, y + 1, x + S - 2, y + 1], fill=hx('#34444c')); d.line([x + 1, y + 1, x + 1, y + S - 2], fill=hx('#34444c'))
                d.line([x, y, x, y + S - 1], fill=hx('#1d272d')); d.line([x, y + S - 1, x + S - 1, y + S - 1], fill=hx('#1d272d'))
                for rx, ry in ((3, 3), (S - 4, 3), (3, S - 4), (S - 4, S - 4)): d.point((x + rx, y + ry), fill=hx('#56676f'))
                if (tx + ty) % 3 == 0:
                    for k in range(2): d.line([x + 5, y + 6 + k * 3, x + 10, y + 6 + k * 3], fill=hx('#1f2a30'))
                if top:
                    d.rectangle([x, y, x + S - 1, y + 1], fill=hx('#56676f')); d.line([x, y, x + S - 1, y], fill=hx('#8a989e'))
            elif c == '-':
                d.rectangle([x, y, x + S - 1, y + 5], fill=hx('#8a989e'))
                d.line([x, y, x + S - 1, y], fill=hx('#c7d0d3'))
                d.line([x, y + 5, x + S - 1, y + 5], fill=hx('#56676f')); d.line([x, y + 6, x + S - 1, y + 6], fill=hx('#2b3840'))
                lx = x + (4 if tx % 2 else 10); d.rectangle([lx, y + 3, lx + 2, y + 3], fill=hx('#ffd34d'))
    return im

import importlib.util
exec(open('view_mid.py').read().split("if __name__")[0])
midc = img(MID)
D = scene(tiles16(), 3, midc, 3, 'D  middle: char redrawn at 2/3, map 16px tiles')
out = Image.new('RGB', (A.width * 3 + 40, A.height), (30, 34, 38))
for i, s in enumerate((A, D, C)): out.paste(s, (i * (A.width + 20), 0))
out.save('density_compare_mid.png'); print(out.size)
big = Image.open('/tmp/claude-0/s/911643975442/scratchpad/mid.png'); big.save('mid_vs_full.png')
