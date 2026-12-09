# v11 스프라이트 시트: 중간안(D). 원본(v10)의 2/3 해상도.
# 동작(포즈 값)과 팔·다리·도끼·머리카락·망토 계산은 v10 을 그대로 쓰고,
# 부위 모양을 원본 해상도로 계산한 다음 2/3 격자로 옮겨 찍는다(외곽선은 작은 격자에서 다시 그림).
# 머리와 몸통은 작은 크기로 손그림(head_s.py).
import math, json, os
from collections import defaultdict
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(os.path.join(HERE, '..', 'v10'))
R = {'__name__': 'v10rig'}; exec(open('rig.py').read(), R)
os.chdir(HERE)
PAL = R['PAL']
exec(open('head_s.py').read())

K = 2 / 3
AREA_TH = 0.9             # 작은 칸을 원본 부위가 이만큼(최대 2.25) 덮으면 칠함
CW, CH = 48, 47           # 칸 크기
SOX, SOY = 15, 7          # 원본 캐릭터 좌표 (0,0) → 칸 좌표

class SCanvas:
    def __init__(s): s.g = [['.'] * CW for _ in range(CH)]
    def sput(s, X, Y, c):                     # 작은 격자 좌표(칸 기준)
        X, Y = int(round(X)), int(round(Y))
        if 0 <= X < CW and 0 <= Y < CH: s.g[Y][X] = c
    def sget(s, X, Y): return s.g[Y][X] if 0 <= X < CW and 0 <= Y < CH else '.'
    def put(s, x, y, c):                      # 원본 캐릭터 좌표 → 작은 격자 (효과 점 찍기용)
        s.sput(x * K + SOX, y * K + SOY, c)
    def get(s, x, y): return s.sget(int(round(x * K + SOX)), int(round(y * K + SOY)))
    def part(s, m, cf):
        """m: 원본 좌표 마스크. 작은 격자 칸마다 덮는 면적으로 안/밖을 정하고, 가장 많이 덮는 원본 픽셀 색을 씀."""
        if not m: return
        xs = [p[0] for p in m]; ys = [p[1] for p in m]
        X0, X1 = int((min(xs)) * K + SOX) - 1, int((max(xs) + 1) * K + SOX) + 1
        Y0, Y1 = int((min(ys)) * K + SOY) - 1, int((max(ys) + 1) * K + SOY) + 1
        inside = {}
        for Y in range(Y0, Y1 + 1):
            for X in range(X0, X1 + 1):
                fx0, fy0 = (X - SOX) / K, (Y - SOY) / K     # 이 칸이 덮는 원본 영역 [fx0, fx0+1.5)
                best, area = None, 0.0
                for fy in range(int(math.floor(fy0)), int(math.floor(fy0 + 1.5)) + 1):
                    ay = max(0, min(fy + 1, fy0 + 1.5) - max(fy, fy0))
                    for fx in range(int(math.floor(fx0)), int(math.floor(fx0 + 1.5)) + 1):
                        if (fx, fy) not in m: continue
                        a = ay * max(0, min(fx + 1, fx0 + 1.5) - max(fx, fx0))
                        area += a
                        if best is None or a > best[0]: best = (a, fx, fy)
                if area >= AREA_TH: inside[(X, Y)] = best[1:]
        for (X, Y), (fx, fy) in inside.items():
            edge = any((X + dx, Y + dy) not in inside for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            c = 'o' if edge else cf(fx, fy)
            if c: s.sput(X, Y, c)
    def img(s):
        im = Image.new('RGBA', (CW, CH))
        for y in range(CH):
            for x in range(CW):
                c = s.g[y][x]
                if c != '.': im.putpixel((x, y), tuple(int(PAL[c][i:i + 2], 16) for i in (1, 3, 5)) + (255,))
        return im

def sx(x): return int(round(x * K)) + SOX
def sy(y): return int(round(y * K)) + SOY

def draw_head(cv, hx, hy, eyes='open'):
    X0, Y0 = sx(hx) + HEAD_DX, sy(hy) + HEAD_DY
    for y, row in enumerate(HEAD_S):
        for x, c in enumerate(row):
            if c != '.': cv.sput(X0 + x, Y0 + y, c)
    if eyes == 'open': return
    for ex in EYES_S:
        for y in range(EYE_Y, EYE_Y + 3):
            for x in range(ex, ex + 2): cv.sput(X0 + x, Y0 + y, 's')
    if eyes == 'closed':
        for ex in EYES_S:
            cv.sput(X0 + ex, Y0 + EYE_Y + 1, 'o'); cv.sput(X0 + ex + 1, Y0 + EYE_Y + 1, 'o')
    elif eyes == 'hurt':      # > <
        for ex, pts in ((EYES_S[0], ((0, 0), (1, 1), (0, 2))), (EYES_S[1], ((1, 0), (0, 1), (1, 2)))):
            for px, py in pts: cv.sput(X0 + ex + px, Y0 + EYE_Y + py, 'o')
        cv.sput(X0 + MOUTH_S, Y0 + EYE_Y + 3, 'm')
    elif eyes == 'fierce':    # 눈 위를 눌러 힘준 눈
        ns_ = dict(zip(range(len(HEAD_S)), HEAD_S))
        for ex in EYES_S:
            for y in range(3):
                for x in range(2): cv.sput(X0 + ex + x, Y0 + EYE_Y + y, HEAD_S[EYE_Y + y][ex + x])
            cv.sput(X0 + ex, Y0 + EYE_Y, 'o'); cv.sput(X0 + ex + 1, Y0 + EYE_Y, 'o')

def draw_torso(cv, bx, by, L=0):
    for j, row in enumerate(TORSO_S):
        yfull = (TORSO_Y + j - SOY) / K
        d = round(K * R['lean_dx'](L, yfull))
        for i, c in enumerate(row):
            if c != '.': cv.sput(TORSO_X + i + sx(bx) - SOX + d, TORSO_Y + j + sy(by) - SOY, c)

def ring(cv, cx, cy):     # 어깨 민트 고리(작은 크기: 1칸)
    X, Y = sx(cx), sy(cy)
    cv.sput(X, Y, 'h')

# 대기: 숨쉬듯 위아래로 1칸 (위 → 아래, 눈 깜빡임은 위 자세에서)
_IDLE = dict(armB=103, armF=48, axe=58, flip=True)
_legs = R['legs']; _pose = R['pose']
R['ANIMS']['idle'] = [_pose(**_IDLE, **_legs((14, 48), (22, 48))),
                      _pose(by=1, **_IDLE, **_legs((14, 48), (22, 48), 1)),
                      _pose(eyes='closed', **_IDLE, **_legs((14, 48), (22, 48)))]
R['ANIMS']['idle_e'] = [dict(p, axeOn=False) for p in R['ANIMS']['idle']]
# 뒷머리: 머리 옆(얼굴 높이)에서는 왼쪽 끝을 머리 윤곽선에 맞춰, 태그와 머리 사이에 윤곽선이 두 줄 생기지 않게 함
def draw_backhair(cv, bx, by, sway, lift):
    def build(rows):
        m = {}
        for y, (a, b) in rows.items():
            if y > max(rows) - lift: continue
            d = round(sway * max(0, y - 32) / 13)
            for x in range(a, b + 1): m[(x + d + bx, y + by)] = x - a
        return m
    lh = {y: (6 if y < 29 else 5 if y < 31 else 4, 11) for y in range(20, 44)}
    lh.update({44: (4, 11), 45: (4, 10), 46: (4, 10), 47: (4, 9), 48: (5, 8), 49: (6, 7)})
    rh = {y: (24, 28) for y in range(20, 37)}; rh.update({37: (25, 28), 38: (26, 27)})
    for rows, pal in ((lh, 'TGGhHHhgG'), (rh, 'GhHGT')):
        m = build(rows)
        cv.part(set(m), lambda x, y, m=m, pal=pal: pal[min(len(pal) - 1, m[(x, y)])])
R['draw_backhair'] = draw_backhair
R['Canvas'] = SCanvas; R['draw_head'] = draw_head; R['draw_torso'] = draw_torso; R['ring'] = ring
ANIMS, FPS, render, draw_axe = R['ANIMS'], R['FPS'], R['render'], R['draw_axe']

exec(open(os.path.join(HERE, 'patch.py')).read())
def render_p(name, i, p):
    cv = render(p); apply_patch(cv, name, i); return cv
if __name__ == '__main__':
    frames = {n: [render_p(n, i, p).img() for i, p in enumerate(ps)] for n, ps in ANIMS.items()}
    idle = frames['idle'][0]; bb = idle.getbbox()
    FOOT = (sx(17), bb[3])
    cols = max(len(v) for v in frames.values())
    sheet = Image.new('RGBA', (CW * cols, CH * len(frames)))
    meta = {'cell': [CW, CH], 'foot': list(FOOT), 'anims': {}}
    for r, (name, fr) in enumerate(frames.items()):
        for c, im in enumerate(fr): sheet.paste(im, (c * CW, r * CH))
        meta['anims'][name] = {'row': r, 'frames': len(fr), 'fps': FPS[name]}
    sheet.save('sheet.png')
    cv = SCanvas(); draw_axe(cv, (0, 0), 0, True)
    ax = cv.img(); b2 = ax.getbbox(); ax.crop(b2).save('axe.png')
    meta['axe'] = {'size': [b2[2] - b2[0], b2[3] - b2[1]], 'grip': [SOX - b2[0], SOY - b2[1]]}
    json.dump(meta, open('sheet.json', 'w'), ensure_ascii=False, indent=1)
    print(sheet.size, meta['foot'], meta['axe'])
