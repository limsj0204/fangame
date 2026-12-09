# 주요 프레임 손질: 자동 생성 위에 덮어 그림. 행마다 (시작 열, 문자열), '_' 는 그대로 둠, '.' 는 지움.
IDLE_BODY = {   # 대기(위 자세) 몸통·팔·다리·도끼 (머리 아래 27~41행)
 27: (17, "_oGhoWhokhhkkknohGo"),
 28: (17, "oGGhohWokkkhhkdoWWo"),
 29: (17, "oGGhoWWokkkkkkkoWWo"),
 30: (17, "oGGhoWWovWWWWdWoWwo"),
 31: (17, "oGGhovWokkWWWWWohho"),
 32: (17, "oGGhohhoskkWWWWowwo"),
 33: (17, "oGGhowwossokWWWouuo"),
 34: (16, "ohGGhouuoksoosSooono.oooo"),
 35: (16, "oLhGGhooosSoosSo..onoWWro"),
 36: (15, "ohhGGhhoookkookko...ooVWGro"),
 37: (15, "oLhhGGhoooYYooYYo...oVhGro"),
 38: (15, "ohLhoGGoonWo.oWno...oVVvo"),
 39: (14, "ohhLhhoGoovWo.oWWo...oooo"),
 40: (14, "ohLhhLhhooWhWooWhWo"),
 41: (14, "ooooooooooTTTooTTTo"),
}
def shifted(body, dy, rows):
    """rows 범위의 윗몸을 dy 만큼 내리고, 그만큼 다리 윗줄을 지움(발은 그대로)"""
    out = {}
    lo, hi = rows
    for y, v in body.items():
        if y < lo or y > hi + dy: out[y] = v
    for y in range(lo, hi + 1): out[y + dy] = body[y]
    return out
def bob(body, lo=27, hi=34, xsplit=35):
    """숨쉬기 아래 프레임: xsplit 이하(몸) 열만 lo..hi 줄을 1칸 내리고 hi+1 줄(허벅지 윗줄)을 버림.
    오른쪽(도끼 머리)은 바닥에 그대로"""
    W = 48
    g = {y: ['.'] * W for y in range(lo - 1, 43)}
    for y, (x0, t) in body.items():
        for j, c in enumerate(t):
            if c != '_': g[y][x0 + j] = c
    out = {y: row[:] for y, row in g.items()}
    for y in range(lo, hi + 2):
        src = y - 1 if y > lo else None
        for x in range(xsplit + 1):
            out[y][x] = g[src][x] if src is not None else '.'
    return {y: (0, ''.join(r)) for y, r in out.items() if y > lo}
PATCH = {
 ('idle', 0): IDLE_BODY, ('idle', 2): IDLE_BODY,
 ('idle', 1): bob(IDLE_BODY),
}
def no_axe(body):
    """빈손 대기: 도끼 자루·머리를 지우고 먼 팔 장갑까지만"""
    col = lambda y, x: body[y][1][x - body[y][0]] if y in body and 0 <= x - body[y][0] < len(body[y][1]) else '.'
    gy = max(y for y in body if col(y, 33) == 'u' and col(y, 34) == 'u')
    out = {}
    for y, (x0, t) in body.items():
        if y == gy: t = t[:35 - x0 + 1]
        elif y == gy + 1: t = t[:32 - x0 + 1] + 'oo'
        elif y > gy + 1: t = t[:32 - x0 + 1]
        out[y] = (x0, t.ljust(43 - x0, '.'))
    return out
for k in [k for k in PATCH if k[0] == 'idle']: PATCH[('idle_e', k[1])] = no_axe(PATCH[k])
PRE = {}   # (동작, 프레임) → fn(cv): 줄 패치 전에 실행
def idle_head():
    cv = render(ANIMS['idle'][0]); return [r[:] for r in cv.g]
GROUND_CLIP = {('land', 0), ('land', 1), ('land_e', 0), ('land_e', 1), ('attack1', 4), ('attack2', 0), ('slam', 2)}
def ground_clip(cv):
    """땅에 선 프레임: 바닥(41줄) 아래로 내려간 망토·도끼를 자르고 잘린 자리에 밑 외곽선"""
    for x in range(len(cv.g[0])):
        if any(cv.g[y][x] != '.' for y in range(42, len(cv.g))) and cv.g[41][x] != '.': cv.g[41][x] = 'o'
    for y in range(42, len(cv.g)): cv.g[y] = ['.'] * len(cv.g[y])
def apply_patch(cv, name, i):
    _apply_patch(cv, name, i)
    if (name, i) in GROUND_CLIP: ground_clip(cv)
def _apply_patch(cv, name, i):
    if (name, i) in PRE: PRE[(name, i)](cv)
    p = PATCH.get((name, i))
    if not p: return
    if name in ('idle', 'idle_e'):   # 원본 렌더 잔여물(도끼 머리 등) 지우고 덮어쓰기
        for y in range(28 if i == 1 else 27, 43):
            for x in range(12, 47): cv.g[y][x] = '.'
    for y, (x0, s) in p.items():
        for j, c in enumerate(s):
            if c == '_': continue
            cv.g[y][x0 + j] = c if c != '.' else '.'

# ---------- 손으로 그린 동작 프레임 ----------
def frame(segs, y0, y1, keep=(), clear=()):
    """y0..y1 줄을 새로 그림('.'로 비우고 segs 를 얹음). keep 줄은 렌더를 두고 segs 만 얹음"""
    out = {}
    keep = set(keep) | {y for y, x, t in segs if not y0 <= y <= y1}
    rows = sorted(set(range(y0, y1 + 1)) | keep)
    g = {y: (['_'] * 48 if y in keep else ['.'] * 48) for y in rows}
    for cy0, cy1, cx0, cx1 in clear:          # 렌더 잔여물 지울 칸
        for y in range(cy0, cy1 + 1):
            g.setdefault(y, ['_'] * 48)
            for x in range(cx0, cx1 + 1): g[y][x] = '.'
    rows = sorted(g)
    for y, x, s in segs:
        for j, c in enumerate(s):
            if c != '_' and 0 <= x + j < 48: g[y][x + j] = c
    return {y: (0, ''.join(g[y])) for y in rows}

def cape(segs, edges, bottom, shade):
    """망토: edges={y: 왼쪽 외곽선 x}. 몸(segs)에 닿을 때까지 shade(y, i)로 채움. bottom 줄은 외곽선"""
    occ = {}
    for y, x, t in segs:
        for j, c in enumerate(t):
            if c != '_': occ.setdefault(y, set()).add(x + j)
    out = []
    for y, x0 in edges.items():
        xs = occ.get(y, set())
        x1 = min([x for x in xs if x > x0] or [x0 + 1])
        if y == bottom: out.append((y, x0, 'o' * (x1 - x0)))
        else: out.append((y, x0, 'o' + ''.join(shade(y, x0 + 1 + i, i) for i in range(x1 - x0 - 1))))
    return out

# 1타 f1: 앞으로 크게 내리친 순간. 도끼 팔은 앞으로 쭉, 반대 팔은 뒤로, 다리는 크게 벌림
_A1F1 = [
    # 몸통
    (28, 27, "okhhkkkno"), (29, 27, "okkkhhkdo"), (30, 27, "okkkkkkko"),
    (31, 27, "ovWWWWdWo"), (32, 27, "okkWWWWWo"), (33, 27, "okkWWWWWo"),
    # 앞 팔(도끼)
    (28, 36, "ooooo"), (29, 35, "oWWwuuo"), (30, 35, "ovWwuuo"), (31, 35, "oooouuo"), (32, 39, "oo"),
    # 도끼(날이 아래)
    (28, 43, "ooo"), (29, 43, "ouo"),
    (30, 41, "ooVVVoo"), (31, 41, "oWWvvvo"), (32, 41, "oWWhvo"),
    (33, 42, "oWGvo"), (34, 42, "orrro"), (35, 43, "ooo"),
    # 뒷 팔: 뒤아래로
    (28, 24, "oWh"), (29, 23, "oWWW"), (30, 22, "oWWoG"), (31, 21, "owwoGG"), (32, 20, "ouuohGG"), (33, 20, "oooohhG"),
    # 머리카락(뒤로 날림)
    (28, 21, "oGG"), (29, 19, "oGGh"),
    # 다리: 뒷다리는 뒤로 뻗고 앞다리는 굽힘
    (34, 26, "ooksSoosSoo"),
    (35, 26, "osSo"), (35, 32, "osSo"),
    (36, 25, "okko"), (36, 33, "okko"),
    (37, 24, "oYYo"), (37, 33, "oYYo"),
    (38, 23, "onWo"), (38, 33, "oWno"),
    (39, 22, "ovWo"), (39, 33, "oWWo"),
    (40, 21, "oWhWo"), (40, 33, "oWhWo"),
    (41, 21, "oTTTo"), (41, 33, "oTTTo"),
]
def flow(y, x, i):   # 뒤로 날리는 망토(밝은 판) + 경계선 + 머리카락(진한 청록) — 대기 그림과 같은 구성
    if i == 0: return 'L'
    if i in (1, 2): return 'L' if (x + y) % 3 == 0 else 'h'
    if i == 3: return 'o'
    return 'T' if (x + y) % 4 == 0 else 'G'
_A1F1 += cape(_A1F1, {30: 17, 31: 17, 32: 16, 33: 16, 34: 15, 35: 15, 36: 14, 37: 14, 38: 13, 39: 13, 40: 13, 41: 13}, 41, flow)
A1F1 = frame(_A1F1, 28, 42, keep=(26, 27))
for y in (26, 27): A1F1[y] = (0, '_' * 17 + '...' + A1F1[y][1][20:])   # 휘두름 꼬리 잔상 지움
PATCH[('attack1', 1)] = A1F1

def smear(cx, cy, a0, a1, r0, r1, occ=()):
    """휘두름 잔상: 중심 (cx,cy), 각도 a0→a1(도, 0=앞, 90=아래), 반지름 r0..r1. 끝(a1)쪽이 진하다"""
    import math
    out = []
    for y in range(0, 47):
        for x in range(0, 48):
            if (x, y) in occ: continue
            d = math.hypot(x - cx, y - cy); a = math.degrees(math.atan2(y - cy, x - cx))
            if not (r0 <= d <= r1): continue
            t = (a - a0) / (a1 - a0)
            if not (0 <= t <= 1): continue
            w = (d - r0) / (r1 - r0)            # 0 안쪽 .. 1 바깥
            if t < 0.35 and w < 0.5: continue   # 꼬리는 가늘게
            out.append((y, x, 'W' if w > 0.55 else 'L' if t > 0.3 else 'H'))
    return out

def occupied(segs):
    return {(x + j, y) for y, x, t in segs for j, c in enumerate(t) if c != '_'}

# 1타 f2: 내려친 끝. 몸을 낮추고 도끼 머리가 앞쪽 바닥 가까이
_A1F2 = [
    # 몸통(머리가 2칸 내려와 몸통을 4줄로 줄임)
    (30, 27, "okhhkkkno"), (31, 27, "okkkhhkdo"), (32, 27, "ovWWWWdWo"), (33, 27, "okkWWWWWo"),
    # 앞 팔(도끼): 앞아래로
    (30, 36, "ooo"), (31, 35, "oWWWo"), (32, 36, "oWWWo"), (33, 37, "owwo"), (34, 37, "ouuo"), (35, 38, "ouuo"),
    # 도끼: 자루가 비스듬히, 날은 앞쪽
    (36, 39, "onoooo"),
    (37, 40, "ooWWWro"), (38, 41, "oVGWrro"), (39, 41, "oVhWrro"), (40, 41, "oVVvro"), (41, 42, "oooo"),
    # 뒷 팔: 뒤로 뻗음
    (30, 21, "oooooo"), (31, 20, "ouuwWWW"), (32, 20, "ouuoooo"), (33, 21, "oo"),
    # 다리: 깊게 벌린 자세
    (34, 26, "ooksSoosSoo"),
    (35, 25, "osSo"), (35, 33, "osSo"),
    (36, 23, "okko"), (36, 34, "okko"),
    (37, 22, "oYYo"), (37, 34, "oYYo"),
    (38, 20, "onWo"), (38, 34, "oWno"),
    (39, 19, "ovWo"), (39, 34, "oWWo"),
    (40, 18, "oWhWo"), (40, 34, "oWhWo"),
    (41, 18, "oTTTo"), (41, 34, "oTTTo"),
]
_A1F2 += cape(_A1F2, {30: 19, 31: 18, 32: 18, 33: 17, 34: 17, 35: 16, 36: 16, 37: 15, 38: 15, 39: 14, 40: 14, 41: 14}, 41, flow)
_A1F2 = smear(36, 31, -25, 50, 7, 11.5, occupied(_A1F2)) + _A1F2
A1F2 = frame(_A1F2, 30, 44)
PATCH[('attack1', 2)] = A1F2

# 2타 f1: 아래에서 앞위로 올려친 순간. 도끼는 어깨 높이 앞으로, 잔상은 아래→앞
_A2F1 = [
    (27, 25, "okhhkkkno"), (28, 25, "okkkhhkdo"), (29, 25, "okkkkkkko"),
    (30, 25, "ovWWWWdWo"), (31, 25, "okkWWWWWo"), (32, 25, "okkWWWWWo"),
    # 앞 팔(도끼): 어깨에서 앞으로, 살짝 위
    (25, 34, "ooooo"), (26, 34, "WWwuu"), (27, 33, "ovWwuu"), (28, 34, "oooooo"),
    # 도끼(날이 위)
    (22, 43, "ooo"), (23, 42, "orrro"), (24, 42, "oWGvo"), (25, 41, "oWWhvo"),
    (26, 39, "oooWWvvvo"), (27, 39, "ooooVVVoo"), (28, 43, "ouo"), (29, 43, "ooo"),
    # 뒷 팔·머리카락
    (27, 22, "oWh"), (28, 21, "oWWW"), (29, 20, "oWWoG"), (30, 19, "owwoGG"), (31, 18, "ouuohGG"), (32, 18, "oooohhG"),
    (27, 19, "oGG"), (28, 17, "oGGh"),
    # 다리: 뒷발 딛고 앞발 살짝 듦
    (33, 24, "ooksSoosSoo"),
    (34, 25, "osSo"), (34, 31, "osSo"),
    (35, 24, "okko"), (35, 32, "osSo"),
    (36, 23, "oYYo"), (36, 32, "okko"),
    (37, 23, "onWo"), (37, 32, "oYYo"),
    (38, 22, "ovWo"), (38, 32, "oWno"),
    (39, 21, "oWWo"), (39, 32, "oWhWo"),
    (40, 21, "oWhWo"), (40, 32, "oTTTo"),
    (41, 21, "oTTTo"),
]
_A2F1 += cape(_A2F1, {29: 18, 30: 17, 31: 16, 32: 16, 33: 15, 34: 15, 35: 15, 36: 14, 37: 14, 38: 14, 39: 13, 40: 13, 41: 13}, 41, flow)
_A2F1 = smear(33, 28, -12, 85, 9.5, 13, occupied(_A2F1)) + _A2F1
PATCH[('attack2', 1)] = frame(_A2F1, 27, 44, keep=(25, 26), clear=[(20, 26, 40, 47)])

# 2타 f2: 뛰어오르며 도끼를 머리 위 앞으로. 오른쪽 얼굴·모자는 대기 머리에서 복원
def _a2f2_head(cv, dx=-1, dy=-1):
    h = idle_head()
    for y in range(6, 26):
        for x in range(31, 42):
            cv.g[y][x] = h[y - dy][x - dx]
_A2F2 = [
    (26, 24, "okhhkkkno"), (27, 24, "okkkhhkdo"), (28, 24, "okkkkkkko"),
    (29, 24, "ovWWWWdWo"), (30, 24, "okkWWWWWo"), (31, 24, "okkWWWWWo"),
    # 앞 팔: 앞위로 치켜듦
    (26, 32, "oWWo"), (25, 33, "oWWo"), (24, 34, "owwoo"), (23, 36, "ouuo"), (22, 36, "ouuo"),
    # 자루와 도끼 머리(날이 앞위)
    (21, 37, "ono"), (20, 38, "ono"), (19, 38, "ono"), (18, 39, "ono"),
    (17, 39, "oVvo"), (16, 38, "oVhWro"), (15, 38, "oVGWrro"), (14, 39, "oWWrro"), (13, 40, "oooo"),
    # 뒷 팔: 뒤로 뻗음
    (26, 18, "oooooo"), (27, 17, "ouuwWWW"), (28, 17, "ouuoooo"), (29, 18, "oo"),
    # 다리: 공중에서 앞무릎을 듦
    (32, 23, "ooksSoosSoo"),
    (33, 24, "osSo"), (33, 30, "osSSSo"),
    (34, 24, "okko"), (34, 33, "okko"),
    (35, 24, "oYYo"), (35, 33, "oYYo"),
    (36, 24, "onWo"), (36, 33, "oWno"),
    (37, 23, "ovWo"), (37, 33, "oWhWo"),
    (38, 23, "oWhWo"), (38, 33, "oTTTo"),
    (39, 23, "oTTTo"),
]
_A2F2 += cape(_A2F2, {29: 18, 30: 17, 31: 17, 32: 16, 33: 16, 34: 15, 35: 15, 36: 15, 37: 14, 38: 14, 39: 14}, 39, flow)
_A2F2 = smear(33, 25, -62, -5, 9.5, 13, occupied(_A2F2)) + _A2F2
PRE[('attack2', 2)] = _a2f2_head
PATCH[('attack2', 2)] = frame(_A2F2, 26, 44)

# 버팀 프레임(f3)은 깔끔한 f2 자세를 잔상 없이 다시 씀
def no_smear(segs): return [(y, x, t) for y, x, t in segs if t not in ('W', 'L', 'H')]
def shift_down(cv, dy, y1):
    """0..y1 줄을 dy 만큼 내림(머리 높이를 다른 프레임에 맞출 때)"""
    for y in range(y1, -1, -1):
        cv.g[y + dy] = cv.g[y][:]
    for y in range(dy): cv.g[y] = ['.'] * len(cv.g[y])
PRE[('attack1', 3)] = lambda cv: shift_down(cv, 2, 29)
PATCH[('attack1', 3)] = frame(no_smear(_A1F2), 30, 44)
# 2타 f3: 위는 f2(한 칸 내림), 아래는 땅을 딛은 f1 다리
PATCH[('attack2', 3)] = frame([(y + 1, x, t) for y, x, t in no_smear(_A2F2) if y + 1 <= 32] +
                              [(y, x, t) for y, x, t in no_smear(_A2F1) if y >= 33], 27, 44)
PRE[('attack2', 3)] = lambda cv: _a2f2_head(cv, -1, 0)

# ---------- 달리기 6프레임: 윗몸·팔·도끼·망토는 렌더 그대로, 다리만 손으로 다시 ----------
exec(open(os.path.join(HERE, 'runparts.py')).read())
def no_legs(name, i):
    keep = R['draw_leg']; R['draw_leg'] = lambda *a, **k: None
    try: cv = render(ANIMS[name][i])
    finally: R['draw_leg'] = keep
    return cv
def _run_pre(i):
    def f(cv):
        nl = no_legs('run', i)
        for y in range(len(cv.g)): cv.g[y] = nl.g[y][:]
    return f
for _i in range(6): PRE[('run', _i)] = _run_pre(_i)
# 다리 관절(칸 좌표): (가까운 다리, 먼 다리) 각각 hip, knee, ankle. 3~5 프레임은 둘을 바꿈
RUN_LEGS = [
    (((30, 34), (32, 36), (33, 40)), ((27, 34), (26, 36), (23, 39))),   # 0 앞발 내딛고 뒷발 차고 나감
    (((29, 35), (30, 37), (29, 40)), ((27, 35), (25, 37), (22, 37))),   # 1 낮게: 디딘 발은 몸 아래, 뒷발은 뒤로 접힘
    (((28, 33), (28, 36), (27, 40)), ((30, 33), (33, 34), (33, 37))),   # 2 높게: 디딘 발 밀고 반대 무릎 앞으로
]
def _run_legs(i):
    def f(cv):
        A, B = RUN_LEGS[i % 3]
        if i >= 3: A, B = B, A
        g = {}
        stamp(g, leg(*B)); stamp(g, leg(*A))
        for (x, y), c in g.items(): cv.g[y][x] = c
    return f
def _legs_pre(name, i, joints=None):
    """렌더를 다리 없이 다시 그리고, 다리만 깨끗하게 얹음. joints 없으면 포즈의 다리 관절을 작은 칸으로 옮겨 씀"""
    def f(cv):
        nl = no_legs(name, i)
        for y in range(len(cv.g)): cv.g[y] = nl.g[y][:]
        if joints: A, B = joints
        else:
            P = ANIMS[name][i]; bx = P['bx']
            def J(lg):
                (hx, hy), (kx, ky), (fx, fy), _ = lg
                c = lambda x, y: (int(round(x * K)) + SOX - 1, int(round(y * K)) + SOY)
                return (c(hx + bx, hy), c(kx + bx * .5, ky), c(fx, fy))
            A, B = J(P['legB']), J(P['legF'])          # A 가까운 다리(위에), B 먼 다리
        g = {}; stamp(g, leg(*B)); stamp(g, leg(*A))
        for (x, y), c in g.items(): cv.g[y][x] = c
    return f
def _run_joints(i):
    A, B = RUN_LEGS[i % 3]
    return (B, A) if i >= 3 else (A, B)
for _n in ('run', 'run_e'):
    for _i in range(6): PRE[(_n, _i)] = _legs_pre(_n, _i, _run_joints(_i))
LEG_FRAMES = {'jump': 2, 'fall': 2, 'land': 2, 'jump_e': 2, 'fall_e': 2, 'land_e': 2, 'slam': 3, 'throw': 3, 'hurt': 1, 'pull': 1}
for _n, _c in LEG_FRAMES.items():
    for _i in range(_c): PRE[(_n, _i)] = _legs_pre(_n, _i)
for _n in ('attack1', 'attack2'):
    for _i in (0, 4): PRE[(_n, _i)] = _legs_pre(_n, _i)
