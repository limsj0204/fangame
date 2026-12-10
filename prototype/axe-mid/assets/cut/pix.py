# 컷신 그림 도트화: 원본(src/*.png, 1536×1024) → 384×216 도트 그림(16:9로 자르고, 색 96개, 4×4 칸마다 가장 많은 색)
#   python3 pix.py src/p4_alarm__sunburst.png p4_alarm.png 50   (마지막 숫자: 세로로 자를 위치, 없으면 가운데)
import sys, numpy as np
from PIL import Image


def pixelate(src, out, oy=None, W=384, H=216, colors=96):
    im = Image.open(src).convert('RGB')
    w, h = im.size; ch = w * 9 // 16
    if oy is None: oy = (h - ch) // 2
    im = im.crop((0, oy, w, oy + ch)).resize((W * 4, H * 4), Image.LANCZOS)
    q = im.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    a = np.asarray(q).reshape(H, 4, W, 4).transpose(0, 2, 1, 3).reshape(H, W, 16)
    m = np.apply_along_axis(lambda v: np.bincount(v, minlength=colors).argmax(), 2, a).astype(np.uint8)
    o = Image.fromarray(m, 'P'); o.putpalette(q.getpalette()); o = o.convert('RGB'); o.save(out)
    return o


if __name__ == '__main__':
    pixelate(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)
