# 무기별 캐릭터 시트: 기존 시트(손질 포함)에서 옛 도끼 픽셀만 지우고 새 무기를 그려 넣음.
# 칸은 큰 무기가 잘리지 않게 사방 PAD 만큼 넓힘. 결과: sheet_w{0..3}.png · axe_w{0..3}.png · sheet_w.json
import os, sys, math, json
from PIL import Image, ImageChops
V11 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(V11, 'wpn'))
import raster
ns = {'__name__': 'wrig', '__file__': os.path.join(V11, 'rig.py')}
cwd = os.getcwd(); os.chdir(V11); exec(open('rig.py').read(), ns); os.chdir(cwd)
R, SCanvas, PAL = ns['R'], ns['SCanvas'], ns['PAL']
CW, CH, SOX, SOY, K = ns['CW'], ns['CH'], ns['SOX'], ns['SOY'], ns['K']
PAD = 16
NW, NH = CW + 2 * PAD, CH + 2 * PAD
class NCanvas(SCanvas):
    def __init__(s): s.g = [['.'] * NW for _ in range(NH)]
    def sput(s, X, Y, c):
        X, Y = int(round(X)) + PAD, int(round(Y)) + PAD
        if 0 <= X < NW and 0 <= Y < NH: s.g[Y][X] = c
    def sget(s, X, Y):
        X += PAD; Y += PAD
        return s.g[Y][X] if 0 <= X < NW and 0 <= Y < NH else '.'
    def img(s):
        im = Image.new('RGBA', (NW, NH))
        for y in range(NH):
            for x in range(NW):
                c = s.g[y][x]
                if c != '.': im.putpixel((x, y), tuple(int(PAL[c][i:i + 2], 16) for i in (1, 3, 5)) + (255,))
        return im
ORDER = ['crew', 'hatchet', 'great', 'magic']
def thicken(L):
    """자루가 1~2칸이면 작은 격자로 줄일 때 사라지므로 3칸(-1..1)으로"""
    rows = {}
    for (u, v), c in L.items(): rows.setdefault(u, {})[v] = c
    out = dict(L)
    for u, r in rows.items():
        if len(r) <= 2:
            c = r.get(0) or r.get(1) or r.get(-1) or next(iter(r.values()))
            for v in (-1, 0, 1): out.setdefault((u, v), c)
    return out
def make_draw(L):
    us = [p[0] for p in L]; vs = [p[1] for p in L]; RR = max(max(map(abs, us)), max(map(abs, vs))) + 2
    def draw(cv, hp, ang, flip=False):
        a = math.radians(ang); u = (math.cos(a), math.sin(a)); v = (-u[1], u[0])
        if flip: v = (-v[0], -v[1])
        hx, hy = hp; m = {}
        for y in range(int(hy - RR), int(hy + RR) + 1):
            for x in range(int(hx - RR), int(hx + RR) + 1):
                dx, dy = x - hx, y - hy
                key = (int(math.floor(dx * u[0] + dy * u[1] + .5)), int(math.floor(dx * v[0] + dy * v[1] + .5)))
                if key in L: m[(x, y)] = L[key]
        cv.part(set(m), lambda x, y: m[(x, y)])
    return draw
DRAWS = []
for k in ORDER:
    L, pal = raster.build(k)
    for kk, vv in pal.items():
        assert kk not in PAL or PAL[kk] == vv or kk in raster.SHARED, (k, kk)
        PAL[kk] = vv
    DRAWS.append(make_draw(thicken(L)))
orig_draw = R['draw_axe']
def pad(im):
    b = Image.new('RGBA', (NW, NH)); b.paste(im, (PAD, PAD)); return b
# 손으로 그린 휘두름 프레임: patch.py 의 도끼 조각을 지우고, 앞 팔 장갑에서 옛 도끼 머리 쪽으로 새 무기를 그림
import re
def parse_segs():
    segs = {}; cur = None; sec = ''
    for line in open(os.path.join(V11, 'patch.py')):
        m = re.match(r'^(_A\w+) = \[', line)
        if m: cur = m.group(1); sec = ''; segs[cur] = []
        if cur is None: continue
        c = re.search(r'#\s*(.*)', line)
        if c and not re.search(r'\(\d+, \d+, "', line[:c.start()]): sec = c.group(1)
        for y, x, t in re.findall(r'\((\d+), (\d+), "([^"]*)"\)', line):
            kind = 'axe' if ('도끼' in sec and '팔' not in sec) else 'arm' if '앞 팔' in sec else 'other'
            segs[cur].append((int(y), int(x), t, kind))
        if line.startswith(']'): cur = None
    return segs
SEGS = parse_segs()
def shifted(lst, dy, ymax=99): return [(y + dy, x, t, k) for y, x, t, k in lst if y + dy <= ymax]
HAND = {('attack1', 1): SEGS['_A1F1'], ('attack1', 2): SEGS['_A1F2'], ('attack1', 3): SEGS['_A1F2'],
        ('attack2', 1): SEGS['_A2F1'], ('attack2', 2): SEGS['_A2F2'], ('attack2', 3): shifted(SEGS['_A2F2'], 1, 32)}
def pix(lst, kinds, chars=None):
    return [(x + j, y) for y, x, t, k in lst if k in kinds for j, c in enumerate(t) if c not in '_.' and (chars is None or c in chars)]
def cen(ps): return (sum(p[0] for p in ps) / len(ps) + .5, sum(p[1] for p in ps) / len(ps) + .5)
def hand_pose(lst):
    g = cen(pix(lst, ('arm',), 'u')); h = cen(pix(lst, ('axe',), 'WwvVhGrq')); e = cen(pix(lst, ('axe',), 'r'))
    ang = math.atan2(h[1] - g[1], h[0] - g[0]); u = (math.cos(ang), math.sin(ang)); v = (-u[1], u[0])
    flip = (v[0] * (e[0] - h[0]) + v[1] * (e[1] - h[1])) < 0
    return ((g[0] - SOX) / K, (g[1] - SOY) / K), math.degrees(ang), flip
def overlay(dst, src):
    dp, sp = dst.load(), src.load()
    for y in range(NH):
        for x in range(NW):
            if sp[x, y][3]: dp[x, y] = sp[x, y]
def frame_set(name, i, p):
    R['Canvas'] = SCanvas; R['draw_axe'] = orig_draw
    old = pad(ns['render_p'](name, i, p).img())
    outs = []
    if (name, i) in HAND:   # 손그림 휘두름
        lst = HAND[(name, i)]
        keep = set(pix(lst, ('arm', 'other')))
        base = old.copy(); bp = base.load()
        for (x, y) in set(pix(lst, ('axe',))) - keep: bp[x + PAD, y + PAD] = (0, 0, 0, 0)
        hp, ang, flip = hand_pose(lst)
        for d in DRAWS:
            cv = NCanvas(); d(cv, hp, ang, flip); res = base.copy(); overlay(res, cv.img()); outs.append(res)
        return outs
    if name == 'idle':      # 대기: 빈손 대기(손질 포함) 위에 무기
        old = pad(ns['render_p']('idle_e', i, ns['ANIMS']['idle_e'][i]).img())
    R['Canvas'] = NCanvas
    O = render_img(p); E = render_img(dict(p, axeOn=False))
    for d in DRAWS:
        R['draw_axe'] = d; N = render_img(p); R['draw_axe'] = orig_draw
        res = old.copy(); rp = res.load(); op, ep, np_ = O.load(), E.load(), N.load()
        for y in range(NH):
            for x in range(NW):
                if name != 'idle' and op[x, y] != ep[x, y]: rp[x, y] = ep[x, y]      # 옛 도끼 자리 → 도끼 없는 그림
                if np_[x, y] != ep[x, y]: rp[x, y] = np_[x, y]    # 새 무기
        outs.append(res)
    R['Canvas'] = SCanvas
    return outs
def render_img(p): return R['render'](p).img()
if __name__ == '__main__':
    ANIMS, FPS = ns['ANIMS'], ns['FPS']
    sheets = [{} for _ in ORDER]
    for name, ps in ANIMS.items():
        for i, p in enumerate(ps):
            for w, im in enumerate(frame_set(name, i, p)): sheets[w].setdefault(name, []).append(im)
    meta0 = json.load(open(os.path.join(V11, 'sheet.json')))
    cols = max(len(v) for v in sheets[0].values())
    meta = {'cell': [NW, NH], 'foot': [meta0['foot'][0] + PAD, meta0['foot'][1] + PAD], 'anims': {}, 'axe': []}
    for w, fr in enumerate(sheets):
        sheet = Image.new('RGBA', (NW * cols, NH * len(fr)))
        for r, (name, ims) in enumerate(fr.items()):
            for c, im in enumerate(ims): sheet.paste(im, (c * NW, r * NH))
            meta['anims'][name] = {'row': r, 'frames': len(ims), 'fps': FPS[name]}
        sheet.save(os.path.join(V11, f'sheet_w{w}.png'))
        cv = NCanvas(); DRAWS[w](cv, (0, 0), 0, True); ax = cv.img(); b2 = ax.getbbox(); ax.crop(b2).save(os.path.join(V11, f'axe_w{w}.png'))
        meta['axe'].append({'size': [b2[2] - b2[0], b2[3] - b2[1]], 'grip': [SOX + PAD - b2[0], SOY + PAD - b2[1]]})
    json.dump(meta, open(os.path.join(V11, 'sheet_w.json'), 'w'), ensure_ascii=False, indent=1)
    print(meta['cell'], meta['foot'], meta['axe'])
