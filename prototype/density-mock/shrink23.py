# v10 대기 프레임을 2/3 해상도로 자동 축소해서 문자 격자로 뽑기 (손질용 밑그림)
import json
from collections import Counter
from PIL import Image
V10 = '../sprite-test/v10/'
ns = {}; src = open('../sprite-test/v8/hand.py').read(); exec(src[:src.index('g=[[')], ns); PAL = ns['PAL']
inv = {tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)): k for k, v in PAL.items()}
sh = Image.open(V10 + 'sheet.png').convert('RGBA'); m = json.load(open(V10 + 'sheet.json'))
CW, CH = m['cell']; FX, FY = m['foot']; a = m['anims']['idle']
im = sh.crop((0, a['row'] * CH, CW, a['row'] * CH + CH)).crop((FX - 21, FY - 54, FX + 24, FY))  # 45×54
g = [[inv.get(im.getpixel((x, y))[:3], '?') if im.getpixel((x, y))[3] else '.' for x in range(im.width)] for y in range(im.height)]
W, H = im.width * 2 // 3, im.height * 2 // 3
out = []
for y in range(H):
    row = ''
    for x in range(W):
        cs = [g[int(y * 1.5 + j)][int(x * 1.5 + i)] for j in (0, .75, 1.4) for i in (0, .75, 1.4)]
        op = [c for c in cs if c != '.']
        if len(op) < 5: row += '.'; continue
        cnt = Counter(op)
        if cnt['o'] >= 3: row += 'o'; continue
        row += max(cnt, key=lambda c: (cnt[c], c != 'o'))
    out.append(row)
open('small_auto.txt', 'w').write('\n'.join(out))
print('\n'.join('%2d %s' % (i, r) for i, r in enumerate(out)))
print('full'); print('\n'.join('%2d %s' % (i, ''.join(r)) for i, r in enumerate(g)))
