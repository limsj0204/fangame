# v10 스프라이트 시트 (v9 + 갸름한 턱, 상체 기울기(lean), 동작 프레임 보강)
# v9 스프라이트 시트: 3/4 측면(오른쪽을 봄). 머리는 head3.py, 몸은 옆으로 돌린 좁은 몸통.
# 팔·다리·도끼·머리카락·망토를 포즈 값으로 움직여 동작 프레임을 뽑는다.
import math, json, copy
from PIL import Image

src = open('../v8/hand.py').read()
ns = {}
exec(src[:src.index('g=[[')], ns)          # PAL 만 가져온다
PAL = ns['PAL']
exec(open('head3.py').read())

CW, CH = 72, 70          # 칸 크기
OX, OY = 22, 10          # 캐릭터 좌표(대기 그림 기준, 바닥=50) → 칸 좌표
LEGX = 2                 # 다리를 2칸 늘림(바닥 y=52)
FOOT = (17 + OX, 52 + OY)  # 발 기준점(칸 안)

class Canvas:
    def __init__(s): s.g = [['.'] * CW for _ in range(CH)]
    def put(s, x, y, c):
        x, y = int(round(x)) + OX, int(round(y)) + OY
        if 0 <= x < CW and 0 <= y < CH: s.g[y][x] = c
    def get(s, x, y):
        x, y = x + OX, y + OY
        return s.g[y][x] if 0 <= x < CW and 0 <= y < CH else '.'
    def part(s, m, cf):
        """m: {(x,y)} 마스크. 테두리는 외곽선, 안쪽은 cf(x,y)."""
        for (x, y) in m:
            edge = any((x + dx, y + dy) not in m for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            c = 'o' if edge else cf(x, y)
            if c: s.put(x, y, c)
    def img(s):
        im = Image.new('RGBA', (CW, CH))
        for y in range(CH):
            for x in range(CW):
                c = s.g[y][x]
                if c != '.': im.putpixel((x, y), tuple(int(PAL[c][i:i + 2], 16) for i in (1, 3, 5)) + (255,))
        return im

def spans(d): return {(x, y) for y, (a, b) in d.items() for x in range(a, b + 1)}
def shift(m, dx, dy): return {(x + dx, y + dy) for x, y in m}
def lerp(y, y0, y1, a, b): return round(a + (b - a) * (y - y0) / (y1 - y0))

def seg_info(px, py, pts):
    """폴리라인까지의 거리, 시작점부터의 길이 s, 진행방향 기준 좌우 오프셋 p"""
    best = None; acc = 0
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy) or 1e-6
        t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (L * L)))
        qx, qy = ax + dx * t, ay + dy * t
        d = math.hypot(px - qx, py - qy)
        p = ((px - ax) * dy - (py - ay) * dx) / L
        if best is None or d < best[0] - 1e-9: best = (d, acc + t * L, p, L)
        acc += L
    return best[0], best[1], best[2], acc

def tube(pts, r0, r1=None):
    r1 = r0 if r1 is None else r1
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; R = max(r0, r1) + 1
    m = {}
    for y in range(int(min(ys) - R), int(max(ys) + R) + 1):
        for x in range(int(min(xs) - R), int(max(xs) + R) + 1):
            d, s_, p, tot = seg_info(x, y, pts)
            r = r0 + (r1 - r0) * (s_ / tot if tot else 0)
            if d <= r: m[(x, y)] = (s_, p, tot)
    return m

# ---------------- 부위 ----------------
def lean_dx(L, y):   # 상체 기울기: 엉덩이(y=40)는 고정, 위로 갈수록 L 만큼 밀림
    return round(L * max(0, 40 - y) / 11)

def draw_cape(cv, bx, by, sway, lift, L=0):
    m = set()
    bottom = 51 - lift
    for y in range(29, bottom + 1):
        k = (y - 29) / max(1, bottom - 29)
        xl = round(6 - 6 * k + sway * k)
        d = lean_dx(L, y)
        m |= {(x + bx + d, y + by) for x in range(xl, 16)}
    def cc(x, y):
        yy = y - by
        base = 'L' if yy < 35 else 'H' if yy < 42 else 'h'
        if yy >= 35 and (x + y) % 4 == 0 and (x - y) % 4 == 0: return 'L' if base != 'L' else 'H'
        return base
    cv.part(m, cc)

def draw_backhair(cv, bx, by, sway, lift):
    # 왼쪽 긴 머리, 오른쪽 머리. 아래로 갈수록 sway 만큼 밀림, lift 만큼 짧아짐
    def build(rows, cols):
        m = {}
        for y, (a, b) in rows.items():
            if y > max(rows) - lift: continue
            d = round(sway * max(0, y - 32) / 13)
            for x in range(a, b + 1): m[(x + d + bx, y + by)] = x - a
        return m
    lh = {y: (4, 11) for y in range(20, 44)}; lh.update({44: (4, 11), 45: (4, 10), 46: (4, 10), 47: (4, 9), 48: (5, 8), 49: (6, 7)})
    rh = {y: (24, 28) for y in range(20, 37)}; rh.update({37: (25, 28), 38: (26, 27)})
    for rows, pal in ((lh, 'TGGhHHhgG'), (rh, 'GhHGT')):
        m = build(rows, pal)
        cv.part(set(m), lambda x, y, m=m, pal=pal: pal[min(len(pal) - 1, m[(x, y)])])

# 3/4 상의 (x는 캐릭터 좌표). 문자: 색, '.' 빈칸. 테두리는 직접 그림.
TORSO = {   # 검정 하이넥 크롭탑 + 가슴 민트 끈, 흰 바디슈트(버튼, 검정 옆 패널, 하이컷)
 29: (11, "okkkkkkkknkkkko"),
 30: (11, "odkhkkkkknkkhko"),
 31: (11, "odkkhhkkknhhkko"),
 32: (12, "okkkkhhhhkdko"),
 33: (13, "okkkkkkkko"),
 34: (13, "ovWWWWWdWo"),
 35: (13, "ovWWWWWWWo"),
 36: (12, "okkGWWWWWWo"),
 37: (12, "oskkGWWWdWo"),
 38: (12, "osskkGWWWWo"),
 39: (13, "osskGWWWo"),
 40: (16, "oooooo"),
}
def ring(cv, cx, cy):   # 어깨 민트 고리
    for x, y in ((0, -1), (-1, 0), (1, 0), (0, 1)): cv.put(cx + x, cy + y, 'h')
    for x, y in ((0, -2), (-1, -1), (1, -1), (-2, 0), (2, 0), (-1, 1), (1, 1), (0, 2)):
        if cv.get(int(cx + x), int(cy + y)) == '.': cv.put(cx + x, cy + y, 'o')
def draw_torso(cv, bx, by, L=0):
    for y, (x0, row) in TORSO.items():
        d = lean_dx(L, y)
        for i, c in enumerate(row):
            if c != '.': cv.put(x0 + i + bx + d, y + by, c)

def draw_leg(cv, hip, knee, foot, toe=0, strap=False):
    """hip→knee→발목. foot=(fx,fy): 신발(덧신) 윗줄 가운데.
    허벅지 맨살 → 검정 밴드 → 금 밴드 → 흰 부츠(끈 고리, 옆 단추) → 흰 덧신 → 다크틸 플랫폼"""
    fx, fy = foot
    pts = [hip, knee, (fx, fy - 1)]
    m = tube(pts, 2.5)
    shoe = spans({fy: (fx - 3, fx + 3 + toe), fy + 1: (fx - 3, fx + 3 + toe), fy + 2: (fx - 3, fx + 3 + toe)})
    allm = set(m) | shoe
    def cf(x, y):
        if (x, y) in shoe and (x, y) not in m or y >= fy:
            if y == fy: return 'h' if x == fx + 1 + toe // 2 else ('v' if x <= fx - 2 else 'W')
            return 'T'
        s_, p, tot = m[(x, y)]
        if s_ <= 2.2: return 'v' if p < -1.2 else 'W'      # 흰 반바지 1줄
        if s_ <= 5.0:
            if strap and abs(s_ - 2.9 - p * 0.45) < 0.5: return 'n' if p > 0.6 else 'k'
            return 'S' if p < -1.2 else 's'
        if s_ <= 6.0: return 'k'
        if s_ <= 7.0: return 'Y'
        if abs(s_ - 7.8) < .5 and p > .6: return 'o'          # 검정 끈 고리
        if abs(s_ - 8.7) < .5 and p < -.6: return 'n'         # 옆 단추
        return 'v' if p < -1.2 else 'W'
    cv.part(allm, cf)

def draw_arm(cv, sh, ang, length=7.5, hand=True, ring=True):
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a)
    e = (sh[0] + ux * length, sh[1] + uy * length)
    m = tube([sh, e], 1.5, 3.0)
    def cf(x, y):
        s_, p, tot = m[(x, y)]
        f = s_ / tot
        if f > .86: return 'h'
        if f > .78: return 'v'
        if .42 < f < .66 and abs(p + 0.6) < .55: return 'G'   # 팔뚝 민트 줄
        if p < -1.2: return 'v'
        if p > 1.4: return 'w'
        return 'W'
    cv.part(set(m), cf)
    hp = (e[0] + ux * 1.2, e[1] + uy * 1.2)
    if hand: draw_hand(cv, hp)
    return hp

def draw_hand(cv, hp):
    hm = {(x, y) for y in range(int(hp[1]) - 2, int(hp[1]) + 3) for x in range(int(hp[0]) - 2, int(hp[0]) + 3)
          if math.hypot(x - hp[0], y - hp[1]) <= 2.2}
    cv.part(hm, lambda x, y: 'w' if y <= hp[1] else 'u')   # 흰 장갑(회색 그림자)

def draw_axe(cv, hp, ang, flip=False):
    a = math.radians(ang); u = (math.cos(a), math.sin(a)); v = (-u[1], u[0])
    if flip: v = (-v[0], -v[1])
    hx, hy = hp
    # 자루
    p0 = (hx - u[0] * 2.5, hy - u[1] * 2.5); p1 = (hx + u[0] * 14.5, hy + u[1] * 14.5)
    hm = tube([p0, p1], 1.3)
    cv.part(set(hm), lambda x, y: 'Y' if hm[(x, y)][0] > 15.5 else 'n')
    # 머리: (uu,vv) 지역 좌표
    C = 10.5
    def vmax(uu): return 1.5 + 6.0 * math.sqrt(max(0.0, 1 - ((uu - C) / 4.6) ** 2))
    m = {}
    for y in range(int(hy - 22), int(hy + 23)):
        for x in range(int(hx - 22), int(hx + 23)):
            dx, dy = x - hx, y - hy
            uu = dx * u[0] + dy * u[1]; vv = dx * v[0] + dy * v[1]
            if C - 4.6 <= uu <= C + 4.6 and -1.8 <= vv <= vmax(uu): m[(x, y)] = (uu, vv, 0)
            elif C - 1.8 <= uu <= C + 1.8 and -3.9 <= vv < -1.8: m[(x, y)] = (uu, vv, 1)
    def cf(x, y):
        uu, vv, back = m[(x, y)]
        if back: return 'u'
        if vv > vmax(uu) - 1.7: return 'q' if uu < C - 1.5 else 'r'
        if math.hypot(uu - C, vv - 2.6) < .8: return 'h'
        if math.hypot(uu - C, vv - 2.6) < 1.5: return 'G'
        if vv < .4: return 'V'
        return 'W' if uu < C else 'v'
    cv.part(set(m), cf)

def draw_smear(cv, c, a0, a1, r0=14, r1=23):
    lo, hi = min(a0, a1), max(a0, a1)
    for y in range(int(c[1] - r1 - 1), int(c[1] + r1 + 2)):
        for x in range(int(c[0] - r1 - 1), int(c[0] + r1 + 2)):
            d = math.hypot(x - c[0], y - c[1])
            if not (r0 <= d <= r1): continue
            an = math.degrees(math.atan2(y - c[1], x - c[0]))
            for k in (-360, 0, 360):
                if lo <= an + k <= hi:
                    f = (an + k - a0) / (a1 - a0)        # 0=시작, 1=끝(도끼 쪽)
                    w = (r1 - r0) * (0.25 + 0.75 * f)    # 끝으로 갈수록 두꺼움
                    if d < r1 - w: break
                    cv.put(x, y, 'W' if d > r1 - w * 0.55 else ('L' if f > .35 else 'H'))
                    break

EYES = (13, 22)      # 가까운 눈, 먼 눈 x
MOUTH = 20
def draw_head(cv, hx, hy, eyes='open'):
    for y, row in enumerate(HEAD3):
        for x, c in enumerate(row):
            if c != '.': cv.put(x + hx, y + hy, c)
    if eyes == 'closed':
        for ex in EYES:
            for y in range(22, 26):
                for x in range(ex, ex + 3): cv.put(x + hx, y + hy, 's')
            for x in range(ex, ex + 3): cv.put(x + hx, 24 + hy, 'o')
            cv.put(ex + (0 if ex == EYES[0] else 2) + hx, 25 + hy, 'o')
    if eyes == 'hurt':   # > <
        for ex, sgn in ((EYES[0], 1), (EYES[1], -1)):
            for y in range(21, 26):
                for x in range(ex, ex + 3): cv.put(x + hx, y + hy, 's')
            pts = [(0, 22), (1, 23), (2, 24), (1, 25), (0, 26)] if sgn > 0 else [(2, 22), (1, 23), (0, 24), (1, 25), (2, 26)]
            for px, py in pts: cv.put(ex + px + hx, py - 1 + hy, 'o')
        cv.put(MOUTH + hx, 26 + hy, 'm'); cv.put(MOUTH + hx, 27 + hy, 'm')
    if eyes == 'fierce':  # 눈썹 내려서 힘준 눈
        for ex in EYES:
            for x in range(ex, ex + 3): cv.put(x + hx, 22 + hy, 'o')
        cv.put(MOUTH - 1 + hx, 26 + hy, 'm'); cv.put(MOUTH + 1 + hx, 26 + hy, 'm')

# ---------------- 포즈 ----------------
def pose(**k):
    P = dict(bx=0, by=0, hx=0, hy=0, hairS=0, hairL=0, capeS=0, capeL=0,
             legB=((14, 39), (14, 43), (14, 48), 0), legF=((20, 39), (20, 43), (21, 48), 1),
             armB=100, armF=70, axe=62, flip=False, lean=0, axeOn=True, smear=None, eyes='open', fx=None,
             axeHand='F', axeFront=False, axeLayer='mid')
    P.update(k)
    if P['axeFront']: P['axeLayer'] = 'front'
    return P

def render(P):
    cv = Canvas(); bx, by = P['bx'], P['by']; L = P['lean']
    dS, dH = lean_dx(L, 31), lean_dx(L, 29)          # 어깨, 머리(목) 이동량
    draw_cape(cv, bx, by, P['capeS'], P['capeL'], L)
    draw_backhair(cv, bx + dH, by, P['hairS'], P['hairL'])
    # 3/4 측면(오른쪽 향함): 가까운 쪽 = 화면 왼쪽, 먼 쪽 = 화면 오른쪽(몸 앞)
    # 먼 다리(오른쪽 엉덩이) 먼저, 가까운 다리(왼쪽 엉덩이) 위에
    for leg, strap in ((P['legF'], False), (P['legB'], True)):
        hip, knee, foot, toe = leg
        draw_leg(cv, (hip[0] + bx, hip[1]), (knee[0] + bx * .5, knee[1]), foot, toe, strap)   # legs() 가 by 를 이미 반영
    shN, shA = (11 + bx + dS, 31 + by), (22 + bx + dS, 31 + by)   # 가까운 팔(빈손), 먼 팔(도끼)
    a = math.radians(P['armF']); hp = (shA[0] + math.cos(a) * 8.7, shA[1] + math.sin(a) * 8.7)
    lay = P['axeLayer']
    def axe_and_hand():
        if P['axeOn']: draw_axe(cv, hp, P['axe'], P['flip'])
        draw_hand(cv, hp)
    if P['smear']: draw_smear(cv, shA, *P['smear'])
    draw_arm(cv, shA, P['armF'], hand=False, ring=False)      # 먼 팔 소매는 몸 뒤
    if lay == 'back': axe_and_hand()
    draw_torso(cv, bx, by, L)
    if lay == 'mid': axe_and_hand()
    draw_arm(cv, shN, P['armB'])
    ring(cv, 10 + bx + dS, 30 + by); ring(cv, 26 + bx + dS, 30 + by)
    draw_head(cv, P['hx'] + bx + dH, P['hy'] + by, P['eyes'])
    if lay == 'front': axe_and_hand()
    if P['fx']: P['fx'](cv)
    return cv

def leg(hip, foot, kneeFwd=1.0, toe=0):
    hx, hy = hip; fx, fy = foot; fy += LEGX
    mx, my = (hx + fx) / 2, (hy + fy - 1) / 2
    L = math.hypot(fx - hx, fy - 1 - hy)
    bend = max(0, (9 + LEGX - L)) * 0.9 + kneeFwd     # 다리가 짧아질수록 무릎이 앞으로
    return ((hx, hy), (mx + bend, my), (fx, fy), toe)

HB, HF = (15, 39), (20, 39)
def legs(b, f, by=0, kb=1.0, kf=1.0):
    return dict(legB=leg((HB[0], HB[1] + by), b, kb, 2), legF=leg((HF[0], HF[1] + by), f, kf, 2))

def dust(pts):
    def fx(cv):
        for x, y, c in pts: cv.put(x, y, c)
    return fx

ANIMS = {}
# 대기: 확정된 손그림 프레임 사용
IDLE = dict(armB=103, armF=48, axe=58, flip=True)
ANIMS['idle'] = [pose(**IDLE, **legs((14, 48), (22, 48))),
                 pose(by=1, **IDLE, **legs((14, 48), (22, 48), 1)),
                 pose(by=1, **IDLE, **legs((14, 48), (22, 48), 1)),
                 pose(eyes='closed', **IDLE, **legs((14, 48), (22, 48)))]
# 달리기 6프레임 (몸 앞으로 기울임, 머리카락/망토 뒤로 날림)
RUN = [  # (뒷발, 앞발, 몸 y, 뒷팔 각도, 앞팔 각도, 도끼 각도)
    ((9, 47), (24, 48), 0, 50, 50, 22),
    ((12, 48), (19, 46), 1, 80, 60, 26),
    ((16, 46), (14, 48), 0, 120, 68, 32),
    ((23, 48), (10, 47), 0, 140, 68, 32),
    ((19, 46), (13, 48), 1, 110, 60, 26),
    ((14, 48), (17, 46), 0, 75, 52, 22),
]
ANIMS['run'] = [pose(bx=1, lean=2, by=by - 1 if i % 3 == 2 else by, hairS=-3 - (i % 3 == 2), capeS=-4, capeL=(i % 3 == 2), armB=ab, armF=af, axe=ax,
                     **legs(b, f, by)) for i, (b, f, by, ab, af, ax) in enumerate(RUN)]
# 점프: 도약(쭉 뻗음) → 상승(무릎 당김) / 낙하: 정점(웅크림) → 낙하(다리 내리고 팔 위로, 머리카락·망토 위로) / 착지(찌그러짐)
ANIMS['jump'] = [pose(by=-1, lean=1, hairS=-1, capeS=-2, capeL=-1, armB=-70, armF=135, axe=150, axeLayer='back',
                      **legs((13, 49), (19, 48), -1, .2, .2)),
                 pose(by=-1, lean=1, hairS=-1, hairL=2, capeS=-2, capeL=3, armB=-140, armF=25, axe=10,
                      **legs((12, 45), (21, 44), -1, 2, 2))]
ANIMS['fall'] = [pose(lean=0, hairL=4, hairS=1, capeL=5, armB=-165, armF=-10, axe=-25, **legs((13, 46), (21, 45), 0, 2, 2)),
                 pose(lean=-1, hairL=7, hairS=1, capeS=-1, capeL=8, armB=-125, armF=-35, axe=-55, **legs((12, 48), (21, 47), 0, .5, 1))]
ANIMS['land'] = [pose(by=3, lean=2, hy=0, armB=55, armF=75, axe=70, flip=True, hairS=1, capeS=1, **legs((9, 48), (25, 48), 3, 1.5, 1.5)),
                 pose(by=1, lean=1, armB=90, armF=55, axe=62, flip=True, **legs((12, 48), (23, 48), 1))]
# 1타: 위에서 앞아래로 내려찍기 (뒤로 젖혀 예비 → 앞으로 내딛으며 휘두름 → 깊게 숙인 충격 → 따라감 → 회수)
ANIMS['attack1'] = [
    pose(lean=-2, by=1, armF=158, axe=165, axeLayer='back', armB=20, hairS=1, capeS=1, **legs((11, 48), (21, 47), 1)),
    pose(bx=2, lean=2, by=2, armF=12, axe=12, smear=(165, 372), armB=145, eyes='fierce', hairS=-3, capeS=-4, **legs((8, 48), (26, 48), 2)),
    pose(bx=2, lean=3, by=3, hy=1, armF=62, axe=72, smear=(12, 62), armB=155, eyes='fierce', hairS=-1, capeS=-2, **legs((8, 48), (26, 48), 3, 1.5, 1.5)),
    pose(bx=2, lean=2, by=2, armF=70, axe=80, armB=120, eyes='fierce', hairS=2, capeS=1, **legs((8, 48), (26, 48), 2, 1.5, 1.5)),
    pose(bx=1, lean=1, by=1, armF=50, axe=52, armB=90, hairS=1, **legs((10, 48), (24, 48), 1)),
]
# 2타: 아래에서 위로 올려베기 (낮게 웅크려 도끼를 뒤아래로 → 몸을 펴며 올려침 → 살짝 뜀 → 버팀 → 회수)
ANIMS['attack2'] = [
    pose(bx=1, lean=1, by=3, armF=128, axe=128, flip=True, axeLayer='back', armB=25, hairS=2, capeS=0, eyes='fierce', **legs((8, 48), (25, 48), 3, 1.5, 1.5)),
    pose(bx=2, lean=-1, by=0, armF=-15, axe=-15, flip=True, axeFront=True, smear=(128, -15), armB=150, eyes='fierce', hairS=-2, capeS=-3, **legs((10, 48), (24, 47), 0)),
    pose(bx=2, lean=-3, by=-2, armF=-62, axe=-68, flip=True, axeFront=True, smear=(-15, -62), armB=170, eyes='fierce', hairS=-1, hairL=2, capeS=-2, capeL=3,
         **legs((12, 46), (22, 45), -2, 1, 1)),
    pose(bx=1, lean=-2, by=-1, armF=-60, axe=-62, flip=True, axeFront=True, armB=140, hairS=1, capeL=1, **legs((11, 48), (23, 48), -1)),
    pose(lean=0, by=1, armF=25, axe=35, flip=True, axeFront=True, armB=95, hairS=1, **legs((11, 48), (22, 48), 1)),
]
# 던지기: 뒤로 젖혀 예비 → 앞으로 내딛으며 놓음 → 빈손
ANIMS['throw'] = [pose(bx=-1, lean=-2, armF=158, axe=165, axeLayer='back', armB=25, hairS=1, **legs((11, 48), (21, 48))),
                  pose(bx=2, lean=3, by=1, armF=-10, axe=-10, armB=150, axeOn=False, eyes='fierce', hairS=-3, capeS=-4, **legs((9, 48), (25, 48), 1)),
                  pose(bx=1, lean=1, armF=8, armB=120, axeOn=False, hairS=0, capeS=-1, **legs((10, 48), (24, 48)))]
# 끌려가기(도끼 걸고 당겨짐): 팔 앞으로 쭉, 다리 뒤로
ANIMS['pull'] = [pose(bx=1, lean=3, armF=-15, armB=160, axeOn=False, hairS=-5, hairL=2, capeS=-6, capeL=3, eyes='fierce',
                      **legs((9, 46), (15, 47), 0, 1, 1))]
# 내려찍기: 공중 예비(도끼 머리 위) → 몸 숙여 낙하 → 착지 충격
ANIMS['slam'] = [pose(by=-1, lean=-2, armF=-62, axe=-62, axeFront=True, flip=True, armB=-120, hairL=-1, capeL=1, **legs((12, 45), (21, 44), -1, 2, 2)),
                 pose(lean=3, armF=80, axe=88, armB=-140, hairL=6, capeL=7, eyes='fierce', **legs((12, 44), (22, 45), 0, 2, 2)),
                 pose(by=4, lean=3, hy=1, armF=62, axe=45, armB=150, eyes='fierce', hairS=1,
                      fx=dust([(x, 52 - (abs(x - 40) % 3 == 0), 'v') for x in range(28, 50)] + [(27, 50, 'w'), (51, 50, 'w'), (25, 48, 'W'), (53, 48, 'W'), (24, 46, 'w'), (54, 46, 'w')]),
                      **legs((8, 48), (26, 48), 4, 1.5, 1.5))]
# 피격
ANIMS['hurt'] = [pose(bx=-1, lean=-3, hx=-1, armF=125, axe=125, axeLayer='back', armB=-160, eyes='hurt', hairS=2, capeS=2, **legs((12, 48), (19, 47)))]

# 도끼를 던져서 빈손일 때 쓰는 동작
for n in ('idle', 'run', 'jump', 'fall', 'land'):
    ANIMS[n + '_e'] = [dict(p, axeOn=False) for p in ANIMS[n]]
FPS = {'idle': 6, 'run': 12, 'jump': 6, 'fall': 6, 'land': 12, 'attack1': 14, 'attack2': 14, 'throw': 12, 'pull': 1, 'slam': 10, 'hurt': 1, 'idle_e': 6, 'run_e': 12, 'jump_e': 6, 'fall_e': 6, 'land_e': 12}

if __name__ == '__main__':
    frames = {}
    for name, poses in ANIMS.items():
        frames[name] = [render(p).img() for p in poses]
    cols = max(len(v) for v in frames.values())
    sheet = Image.new('RGBA', (CW * cols, CH * len(frames)))
    meta = {'cell': [CW, CH], 'foot': list(FOOT), 'anims': {}}
    for r, (name, fr) in enumerate(frames.items()):
        for c, im in enumerate(fr): sheet.paste(im, (c * CW, r * CH))
        meta['anims'][name] = {'row': r, 'frames': len(fr), 'fps': FPS[name]}
    sheet.save('sheet.png')
    cv = Canvas(); draw_axe(cv, (0, 0), 0, True)
    ax = cv.img(); bb = ax.getbbox(); ax.crop(bb).save('axe.png')
    meta['axe'] = {'size': [bb[2] - bb[0], bb[3] - bb[1]], 'grip': [OX - bb[0], OY - bb[1]]}
    json.dump(meta, open('sheet.json', 'w'), ensure_ascii=False, indent=1)
    k = 4
    pv = Image.new('RGB', (CW * cols * k, CH * len(frames) * k), (205, 228, 232))
    b = sheet.resize((sheet.width * k, sheet.height * k), 0); pv.paste(b, (0, 0), b)
    pv.save('sheet_preview.png'); print(sheet.size, {k_: len(v) for k_, v in frames.items()})
