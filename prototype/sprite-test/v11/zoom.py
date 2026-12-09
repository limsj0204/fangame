# 한 프레임을 크게 키우고 격자·좌표를 그린 확인용 이미지: python3 zoom.py out.png anim frame [y0 y1]
import json, sys
from PIL import Image, ImageDraw
sh = Image.open('sheet.png'); m = json.load(open('sheet.json')); CW, CH = m['cell']
out, n, f = sys.argv[1], sys.argv[2], int(sys.argv[3])
y0, y1 = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (0, CH)
a = m['anims'][n]; k = 14
c = sh.crop((f * CW, a['row'] * CH + y0, f * CW + CW, a['row'] * CH + y1))
im = Image.new('RGB', (CW * k + 24, (y1 - y0) * k + 16), (205, 228, 232))
im.paste(c.resize((CW * k, (y1 - y0) * k), 0), (24, 16), c.resize((CW * k, (y1 - y0) * k), 0))
d = ImageDraw.Draw(im)
for x in range(CW + 1): d.line([24 + x * k, 16, 24 + x * k, im.height], fill=(170, 190, 195) if x % 5 else (120, 140, 150))
for y in range(y1 - y0 + 1): d.line([24, 16 + y * k, im.width, 16 + y * k], fill=(170, 190, 195) if (y + y0) % 5 else (120, 140, 150))
for x in range(0, CW, 5): d.text((24 + x * k + 2, 2), str(x), fill=(0, 0, 0))
for y in range(y0, y1, 5): d.text((2, 16 + (y - y0) * k + 2), str(y), fill=(0, 0, 0))
im.save(out)
