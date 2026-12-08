# 지정한 동작들의 프레임을 줄로 늘어놓은 확인용 이미지
import json, sys
from PIL import Image, ImageDraw
sh = Image.open('sheet.png'); m = json.load(open('sheet.json')); CW, CH = m['cell']
names = sys.argv[2].split(','); k = int(sys.argv[3]) if len(sys.argv) > 3 else 3
cols = max(m['anims'][n]['frames'] for n in names)
out = Image.new('RGB', (cols * CW * k + 70, len(names) * CH * k), (205, 228, 232)); d = ImageDraw.Draw(out)
for r, n in enumerate(names):
    a = m['anims'][n]; d.text((4, r * CH * k + 4), n, fill=(30, 43, 49))
    for f in range(a['frames']):
        c = sh.crop((f * CW, a['row'] * CH, f * CW + CW, a['row'] * CH + CH)).resize((CW * k, CH * k), 0)
        out.paste(c, (70 + f * CW * k, r * CH * k), c)
    d.line([0, (r + 1) * CH * k - 1, out.width, (r + 1) * CH * k - 1], fill=(175, 195, 200))
out.save(sys.argv[1])
