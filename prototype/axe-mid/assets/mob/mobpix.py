# GPT 몬스터 시트(src/<종류>.png, 투명 배경, 자세가 가로 한 줄) → 게임 도트 아틀라스(mobs.png + mobs.json)
#   python3 mobpix.py        → mobs.png, mobs.json (build.py 가 index.html 에 넣음)
# 과정: 자세마다 연결된 덩어리로 나눔 → 시트 하나는 같은 배율(첫 자세 키 = specs.py 의 키) → 색 48개로 줄임
#       → 칸 위상을 바꿔 가며 칸마다 최빈색(눈·불빛 같은 밝은 색은 가중) → 외톨이 점 지우고 가장자리는 외곽선 색
# 그림 1픽셀 = 월드 0.5(캐릭터·타일과 같은 밀도). 기준점: 발 가운데(매달린 것은 위 가운데)
import json, os, numpy as np
from collections import deque
from PIL import Image
from specs import MOBS
here = os.path.dirname(os.path.abspath(__file__))
OL = np.array([10, 12, 14])
# 고른 모델(시안 둘 중): {'c': 'flare', 'k': 'flare', 'm': 'sunburst', 'j': 'flare', 'n': 'flare', 'r': 'flare', 'g': 'flare', 'u': 'flare', 'egg': 'flare', 'b': 'flare', 'w': 'sunburst', 't': 'sunburst', 'y': 'flare', 'p': 'sunburst', 'v': 'sunburst', 'i': 'sunburst', 'l': 'sunburst', 'x': 'sunburst', 's': 'sunburst', 'Q': 'sunburst', 'M': 'sunburst', 'K': 'sunburst'}
# 게임에서 쓰는 자세 이름(시트 순서대로)
NAMES = {'c': 'a b', 'k': 'walk wind rush daze', 'm': 'hang sit hop', 'j': 'a b puff', 'n': 'idle swell spit', 'r': 'a b flee',
         'g': 'leap tired dig', 'u': 'small big boom', 'egg': 'egg crack', 'b': 'a b hop', 'w': 'idle wind fire', 't': 'scan alert',
         'y': 'shut open', 'p': 'shut open', 'v': 'a b aim', 'i': 'guard bash broken', 'l': 'idle aim', 'x': 'stalk slash dizzy',
         's': 'idle on', 'Q': 'a b wind stun spit', 'M': 'a b aim pods heat stomp', 'K': 'idle raise dash plunge rest'}
# 자세별 키 덮어쓰기(도트). 나머지는 시트 첫 자세 기준 같은 배율
HOVR = {'u': [14, 26, 26], 'x': [None, None, 34], 'egg': [14, 15]}
ANCHOR = {'m.hang': 'top', 'y.shut': 'top', 'y.open': 'top', 'j.a': 'top', 'j.b': 'top', 'j.puff': 'top'}


def palette_of(rgb, mask, k):
    px = rgb[mask].reshape(1, -1, 3).astype(np.uint8)
    q = Image.fromarray(px, 'RGB').quantize(colors=k, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = np.array(q.getpalette()[:k * 3]).reshape(-1, 3)
    return pal


def nearest(rgb, pal):
    d = ((rgb[..., None, :].astype(int) - pal[None, None]) ** 2).sum(-1)
    return d.argmin(-1)


def downscale(idx, op, f, X0, Y0, tw, th, wts):
    H, W = idx.shape
    ys, xs = np.mgrid[0:H, 0:W]
    cx = np.floor((xs + .5 - X0) * f).astype(int); cy = np.floor((ys + .5 - Y0) * f).astype(int)
    ok = (cx >= 0) & (cx < tw) & (cy >= 0) & (cy < th)
    cell = cy * tw + cx
    K = len(wts) + 1
    col = np.where(op, idx, K - 1)
    cnt = np.zeros((th * tw, K))
    np.add.at(cnt, (cell[ok], col[ok]), 1)
    tot = cnt.sum(1)
    opc = cnt[:, :K - 1].sum(1)
    wc = cnt[:, :K - 1] * wts[None]
    best = wc.argmax(1)
    purity = np.take_along_axis(cnt, best[:, None], 1)[:, 0] / np.maximum(opc, 1)
    opaque = (opc >= tot * .5) & (opc > 0)
    imp = ((1 - purity) * opc).sum() / max(opc.sum(), 1)
    return best.reshape(th, tw), opaque.reshape(th, tw), imp


def label(mask, q=4):
    """1/q 축소 격자에서 8방향 연결 덩어리 → (전체 해상도 라벨 지도, 덩어리 수)"""
    H, W = mask.shape
    m = mask[:H // q * q, :W // q * q].reshape(H // q, q, W // q, q).any((1, 3))
    lab = np.zeros(m.shape, int); n = 0
    for sy, sx in zip(*np.nonzero(m)):
        if lab[sy, sx]: continue
        n += 1; lab[sy, sx] = n; dq = deque([(sy, sx)])
        while dq:
            y, x = dq.popleft()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < m.shape[0] and 0 <= xx < m.shape[1] and m[yy, xx] and not lab[yy, xx]:
                        lab[yy, xx] = n; dq.append((yy, xx))
    full = np.zeros((H, W), int)
    full[:H // q * q, :W // q * q] = np.repeat(np.repeat(lab, q, 0), q, 1)
    return full * mask, n


def groups(alpha, n):
    op = alpha > 128
    lab, k = label(op)
    comps = []
    for i in range(1, k + 1):
        ys, xs = np.nonzero(lab == i)
        if len(xs) < 30: continue
        comps.append({'ids': [i], 'area': len(xs), 'x0': xs.min(), 'x1': xs.max() + 1, 'y0': ys.min(), 'y1': ys.max() + 1})
    big = max(c['area'] for c in comps)
    seeds = sorted([c for c in comps if c['area'] >= big * .12], key=lambda c: c['x0'])
    small = [c for c in comps if c['area'] < big * .12]
    def gap(a, b):
        dx = max(0, max(a['x0'], b['x0']) - min(a['x1'], b['x1'])); dy = max(0, max(a['y0'], b['y0']) - min(a['y1'], b['y1']))
        return np.hypot(dx, dy)
    def merge(a, b):
        a['ids'] += b['ids']; a['area'] += b['area']
        for key, fn in (('x0', min), ('y0', min), ('x1', max), ('y1', max)): a[key] = fn(a[key], b[key])
    while len(seeds) > n:   # 덩어리가 많으면 가장 작은 것을 가까운 것에 붙임
        i = min(range(len(seeds)), key=lambda i: seeds[i]['area'])
        j = min((j for j in range(len(seeds)) if j != i), key=lambda j: gap(seeds[i], seeds[j]))
        merge(seeds[j], seeds[i]); del seeds[i]
    for c in small: merge(min(seeds, key=lambda s: gap(s, c)), c)
    if len(seeds) < n: print('  !! 자세 수 부족', len(seeds), n)
    seeds.sort(key=lambda c: c['x0'])
    return [(np.isin(lab, c['ids']), (c['x0'], c['y0'], c['x1'], c['y1'])) for c in seeds]


def pose_pixels(a, mask, box, f, pal, wts, phases=5):
    x0, y0, x1, y1 = box
    sub = a[y0:y1, x0:x1]; so = mask[y0:y1, x0:x1] & (sub[..., 3] > 128)
    idx = nearest(sub[..., :3], pal)
    tw = int(np.ceil((x1 - x0) * f)) + 1; th = int(np.ceil((y1 - y0) * f)) + 1
    best = None
    for py in range(phases):
        for px in range(phases):
            X0 = -px / phases / f; Y0 = (y1 - y0) - th / f + py / phases / f
            r = downscale(idx, so, f, X0, Y0, tw, th, wts)
            if best is None or r[2] < best[2]: best = r
    ci, opq, _ = best
    out = np.zeros((th, tw, 4), np.uint8)
    out[opq, :3] = pal[ci[opq]]; out[opq, 3] = 255
    # 외톨이 점 지우기(이웃 불투명 0~1개)
    pad = np.pad(opq, 1)
    nb = sum(np.roll(np.roll(pad, dy, 0), dx, 1)[1:-1, 1:-1] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx)
    out[opq & (nb <= 1)] = 0
    opq = out[..., 3] > 0
    pad = np.pad(opq, 1)
    edge = opq & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    lum = out[..., :3].astype(int).sum(-1)
    out[edge & (lum > 120), :3] = OL
    ys = np.where(opq.any(1))[0]; xs = np.where(opq.any(0))[0]
    return out[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]


def anchor(p, kind):
    op = p[..., 3] > 0; h, w = op.shape
    if kind == 'mid': return w / 2, h / 2
    rows = op[:3] if kind == 'top' else op[-3:]
    xs = np.nonzero(rows.any(0))[0]
    return (xs.min() + xs.max() + 1) / 2, (0 if kind == 'top' else h)


def build(keys=None):
    poses = {}
    for k, (h, desc, plist) in MOBS.items():
        if keys and k not in keys: continue
        im = Image.open(os.path.join(here, 'src', k + '.png')).convert('RGBA'); a = np.asarray(im)
        gs = groups(a[..., 3], len(plist))
        pal = palette_of(a[..., :3], a[..., 3] > 128, 48)
        hsv = np.asarray(Image.fromarray(pal.reshape(1, -1, 3).astype(np.uint8), 'RGB').convert('HSV'))[0].astype(float) / 255
        wts = 1 + 1.6 * ((hsv[:, 1] > .45) & (hsv[:, 2] > .65)) + 1.0 * (hsv[:, 2] > .92)
        f0 = h / (gs[0][1][3] - gs[0][1][1])
        names = NAMES[k].split()
        for i, (mask, box) in enumerate(gs):
            f = HOVR[k][i] / (box[3] - box[1]) if k in HOVR and HOVR[k][i] else f0
            p = pose_pixels(a, mask, box, f, pal, wts)
            nm = names[i] if i < len(names) else f'p{i}'
            poses[f'{k}.{nm}'] = p
        print(k, [(n, poses[f'{k}.{n}'].shape[1::-1]) for n in names if f'{k}.{n}' in poses])
    return poses


def pack(poses, W=512):
    items = sorted(poses.items(), key=lambda kv: -kv[1].shape[0])
    x = y = rowh = 0; place = {}
    for key, p in items:
        h, w = p.shape[:2]
        if x + w + 1 > W: x = 0; y += rowh + 1; rowh = 0
        place[key] = (x, y); x += w + 1; rowh = max(rowh, h)
    H = y + rowh
    at = np.zeros((H, W, 4), np.uint8); meta = {}
    for key, p in items:
        px, py = place[key]; h, w = p.shape[:2]
        at[py:py + h, px:px + w] = p
        k, nm = key.split('.')
        ax, ay = anchor(p, ANCHOR.get(key, 'foot'))
        meta.setdefault(k, {})[nm] = [px, py, w, h, round(ax * 2) / 2, ay]
    return Image.fromarray(at, 'RGBA'), meta


if __name__ == '__main__':
    at, meta = pack(build())
    at.save(os.path.join(here, 'mobs.png'), optimize=True); json.dump(meta, open(os.path.join(here, 'mobs.json'), 'w'), separators=(',', ':'))
    print('atlas', at.size)
