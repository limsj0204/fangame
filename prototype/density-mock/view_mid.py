import json
from PIL import Image
ns = {}; src = open('../sprite-test/v8/hand.py').read(); exec(src[:src.index('g=[[')], ns); PAL = ns['PAL']
exec(open('mid.py').read())
def img(g):
    im = Image.new('RGBA', (len(g[0]), len(g)))
    for y, r in enumerate(g):
        for x, c in enumerate(r):
            if c != '.': im.putpixel((x, y), tuple(int(PAL[c][i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    return im
if __name__ == '__main__':
    V10 = '../sprite-test/v10/'; sh = Image.open(V10 + 'sheet.png'); m = json.load(open(V10 + 'sheet.json'))
    CW, CH = m['cell']; FX, FY = m['foot']; a = m['anims']['idle']
    full = sh.crop((0, a['row'] * CH, CW, a['row'] * CH + CH)).crop((FX - 21, FY - 54, FX + 24, FY))
    mid = img(MID)
    out = Image.new('RGB', (45 * 8 + 30 * 12 + 40, 54 * 8), (205, 228, 232))
    b = full.resize((45 * 8, 54 * 8), 0); out.paste(b, (0, 0), b)
    s = mid.resize((30 * 12, 35 * 12), 0); out.paste(s, (45 * 8 + 40, 54 * 8 - 35 * 12), s)
    out.save('/tmp/claude-0/s/911643975442/scratchpad/mid.png')
