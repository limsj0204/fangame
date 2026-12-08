# 원본 대기 프레임을 2/3로 면적 가중 축소 (외곽선 우선) → 손질용 밑그림. 위상(ox,oy) 4가지를 나란히
import json, sys
from collections import defaultdict
from PIL import Image
ns = {}; src = open('../sprite-test/v8/hand.py').read(); exec(src[:src.index('g=[[')], ns); PAL = ns['PAL']
inv = {tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)): k for k, v in PAL.items()}
V10 = '../sprite-test/v10/'; sh = Image.open(V10 + 'sheet.png').convert('RGBA'); m = json.load(open(V10 + 'sheet.json'))
CW, CH = m['cell']; FX, FY = m['foot']; a = m['anims']['idle']
im = sh.crop((0, a['row'] * CH, CW, a['row'] * CH + CH)).crop((FX - 21, FY - 54, FX + 24, FY))
G = [[inv.get(im.getpixel((x, y))[:3], '?') if im.getpixel((x, y))[3] else '.' for x in range(im.width)] for y in range(im.height)]
def down(ox, oy, ow=1.6):
    W, H = int((im.width + ox) / 1.5), int((im.height + oy) / 1.5)
    out = []
    for Y in range(H):
        row = ''
        for X in range(W):
            x0, y0 = X * 1.5 - ox, Y * 1.5 - oy
            acc = defaultdict(float)
            for sy in range(int(y0) - 1, int(y0) + 3):
                for sx in range(int(x0) - 1, int(x0) + 3):
                    if not (0 <= sx < im.width and 0 <= sy < im.height): continue
                    ax = max(0, min(sx + 1, x0 + 1.5) - max(sx, x0)); ay = max(0, min(sy + 1, y0 + 1.5) - max(sy, y0))
                    if ax * ay: acc[G[sy][sx]] += ax * ay * (ow if G[sy][sx] == 'o' else 1)
            tot = sum(acc.values())
            if acc.get('.', 0) > tot * .55: row += '.'; continue
            acc.pop('.', None)
            row += max(acc, key=acc.get)
        out.append(row)
    return out
def img(g):
    o = Image.new('RGBA', (len(g[0]), len(g)))
    for y, r in enumerate(g):
        for x, c in enumerate(r):
            if c != '.': o.putpixel((x, y), tuple(int(PAL[c][i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    return o
if __name__ == '__main__':
    outs = [(p, down(*p)) for p in ((0, 0), (.75, 0), (0, .75), (.75, .75))]
    k = 8; W = max(len(g[0]) for _, g in outs)
    sheet = Image.new('RGB', (len(outs) * (W * k + 10), 37 * k), (205, 228, 232))
    for i, (p, g) in enumerate(outs):
        b = img(g).resize((len(g[0]) * k, len(g) * k), 0); sheet.paste(b, (i * (W * k + 10), 0), b)
    sheet.save('/tmp/claude-0/s/911643975442/scratchpad/auto23.png')
    for p, g in outs:
        open('auto_%s_%s.txt' % p, 'w').write('\n'.join(g))
