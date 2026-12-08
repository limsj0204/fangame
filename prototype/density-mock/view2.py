import json
from PIL import Image
exec(open('view_mid.py').read().split("if __name__")[0])
exec(open('mid2.py').read().split("if __name__")[0])
V10 = '../sprite-test/v10/'; sh = Image.open(V10 + 'sheet.png'); m = json.load(open(V10 + 'sheet.json'))
CW, CH = m['cell']; FX, FY = m['foot']; a = m['anims']['idle']
full = sh.crop((0, a['row'] * CH, CW, a['row'] * CH + CH)).crop((FX - 21, FY - 54, FX + 24, FY))
old = img(MID); new = img(MID2)
out = Image.new('RGB', (45 * 8 + 30 * 12 * 2 + 80, 54 * 8), (205, 228, 232))
b = full.resize((45 * 8, 54 * 8), 0); out.paste(b, (0, 0), b)
x = 45 * 8 + 40
for g in (old, new):
    s = g.resize((30 * 12, g.height * 12), 0); out.paste(s, (x, 54 * 8 - g.height * 12), s); x += 30 * 12 + 40
out.save('/tmp/claude-0/s/911643975442/scratchpad/mid2.png')
