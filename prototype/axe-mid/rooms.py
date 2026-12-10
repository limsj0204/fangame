# 한 판(런)용 방 틀 만들기 + 검사 → src.html 의 ROOM-TEMPLATES 구간에 넣는다
#   python3 rooms.py          틀 만들고 검사하고 src.html 에 씀
# 규칙: 방 한 칸 30×17, 큰 방은 가로 2칸(60×17) 또는 세로 2칸(30×34)
#   문 자리(칸마다): L{j} 왼쪽 벽 / R{j} 오른쪽 벽 (j번째 줄 바닥 위 3칸)
#                    T{i} 천장 구멍(i번째 칸 13~16열) / B{i} 바닥의 통과 발판(13~16열)
#   문 사각형 [x, y, 높이, 너비, 원래 글자]. 맵을 만들 때 안 쓰는 문은 막고(#), 전투 중엔 잠금(X)
#   위로 가기: 천장 구멍 아래 발판(4줄, 12~17열)까지 올라가서 점프 → 윗방 바닥의 통과 발판 위에 섬
#   아래로 가기: 바닥의 통과 발판에서 ↓+점프 → 아랫방 천장 구멍으로 떨어져 4줄 발판에 내림
#   표시 글자(맵에서는 빈칸으로 바뀜): c 기어다니는 놈, d 드론, B 보스, H 승강구(다음 맵), A 모루, S 상점 진열대, P 시작 자리
#   점프 높이 4칸 → 서는 높이 차이 3칸 이하, 옆 6칸 이하. 발판 아래 머리 공간 3칸 이상
#   검사: 어느 문으로 들어오든 다른 모든 문으로 나갈 수 있고, 표시 물건에 닿을 수 있어야 함
import json, re, sys
from collections import deque

RW, RH = 30, 17
HERE = __file__.rsplit('/', 1)[0]
SRC = HERE + '/src.html'


def box(g, r0, r1, c0, c1, ch='#'):
    for r in range(r0, r1 + 1):
        for c in range(c0, c1 + 1):
            g[r][c] = ch


def plat(g, r, c0, c1):
    box(g, r, r, c0, c1, '-')


def room(wu, hu, slots=None):
    """테두리 벽 + 문 자리 전부 열린 빈 방. slots: 쓸 수 있는 문 이름(없으면 전부)"""
    W, H = wu * RW, hu * RH
    g = [['.'] * W for _ in range(H)]
    box(g, 0, 0, 0, W - 1); box(g, H - 1, H - 1, 0, W - 1)
    box(g, 0, H - 1, 0, 0); box(g, 0, H - 1, W - 1, W - 1)
    d = {}
    for j in range(hu):
        d['L%d' % j] = [0, j * RH + 13, 3, 1, '.']
        d['R%d' % j] = [W - 1, j * RH + 13, 3, 1, '.']
    for i in range(wu):
        d['T%d' % i] = [i * RW + 13, 0, 1, 4, '.']
        d['B%d' % i] = [i * RW + 13, H - 1, 1, 4, '-']
    if slots:
        d = {k: v for k, v in d.items() if k in slots}
    for x, y, h, w, ch in d.values():
        box(g, y, y + h - 1, x, x + w - 1, ch)
    return g, d


def mirror(g):
    return [list(reversed(r)) for r in g]


def climb(g, ox=0):
    """천장 구멍까지 오르는 기본 발판 4단(한 칸 너비 안, ox 열부터)"""
    plat(g, 13, ox + 3, ox + 8); plat(g, 10, ox + 9, ox + 14); plat(g, 7, ox + 17, ox + 22); plat(g, 4, ox + 12, ox + 17)


T = {}


def put(g, marks):
    for ch, c, r in marks:
        assert g[r][c] == '.', (ch, c, r, g[r][c])
        g[r][c] = ch


def add(name, g, doors, kind, wu=1, hu=1, win=(), w=1):
    T[name] = {'w': wu, 'h': hu, 'kind': kind, 'wt': w, 'doors': doors, 'win': list(win), 'map': [''.join(r) for r in g]}


# ---- 전투방 1×1 ----
g, d = room(1, 1)
plat(g, 13, 4, 9); plat(g, 13, 20, 25); plat(g, 10, 11, 18); plat(g, 7, 4, 9); plat(g, 7, 20, 25); plat(g, 4, 12, 17)
put(g, [('c', 7, 15), ('c', 22, 15), ('c', 14, 9), ('d', 6, 4), ('d', 23, 4)])
add('hall', g, d, 'combat', win=[[3, 2, 5, 2], [22, 2, 5, 2]], w=3)

g, d = room(1, 1)
box(g, 13, 15, 6, 9); box(g, 13, 15, 20, 23)
plat(g, 10, 11, 18); plat(g, 7, 3, 8); plat(g, 7, 21, 26); plat(g, 4, 12, 17)
put(g, [('c', 4, 15), ('c', 25, 15), ('c', 15, 15), ('d', 5, 3), ('d', 24, 3)])
add('pillar', g, d, 'combat', win=[[3, 2, 4, 2], [23, 2, 4, 2]], w=3)

g, d = room(1, 1)
climb(g)
box(g, 14, 15, 21, 25); plat(g, 10, 20, 25)
put(g, [('c', 6, 15), ('c', 11, 9), ('c', 23, 13), ('c', 18, 15), ('d', 24, 4)])
add('stairs', g, d, 'combat', win=[[3, 2, 6, 3]], w=2)
add('stairsM', mirror(g), d, 'combat', win=[[21, 2, 6, 3]], w=2)

# ---- 전투방 2×1 ----
g, d = room(2, 1)
box(g, 13, 15, 27, 32); plat(g, 10, 26, 33)
for gg in (g,):
    plat(gg, 13, 4, 9); plat(gg, 10, 10, 15); plat(gg, 7, 4, 9); plat(gg, 4, 12, 17); plat(gg, 7, 19, 23)
    plat(gg, 13, 50, 55); plat(gg, 10, 44, 49); plat(gg, 7, 50, 55); plat(gg, 4, 42, 47); plat(gg, 7, 36, 40)
put(g, [('c', 8, 15), ('c', 22, 15), ('c', 38, 15), ('c', 52, 15), ('c', 29, 12), ('d', 21, 3), ('d', 38, 3)])
add('cargo', g, d, 'combat', 2, win=[[18, 1, 7, 2], [35, 1, 7, 2]], w=2)

g, d = room(2, 1)
box(g, 13, 15, 20, 23); box(g, 13, 15, 36, 39)
plat(g, 10, 24, 35); plat(g, 7, 27, 32)
climb(g); climb_r = None
plat(g, 13, 51, 56); plat(g, 10, 45, 50); plat(g, 7, 37, 42); plat(g, 4, 42, 47)
put(g, [('c', 10, 15), ('c', 29, 15), ('c', 49, 15), ('c', 29, 9), ('c', 47, 9), ('d', 29, 4)])
add('hangar', g, d, 'combat', 2, win=[[5, 2, 5, 3], [50, 2, 5, 3]], w=2)

# ---- 전투방 1×2 (세로로 긴 방) ----
g, d = room(1, 2)
box(g, 16, 16, 1, 6); box(g, 16, 16, 23, 28)            # 윗칸 바닥 양쪽 턱(L0·R0 문 앞)
plat(g, 30, 4, 9); plat(g, 30, 20, 25); plat(g, 27, 11, 18)
plat(g, 24, 4, 9); plat(g, 24, 20, 25); plat(g, 21, 11, 18)
plat(g, 18, 7, 11); plat(g, 18, 18, 22)
plat(g, 13, 8, 12); plat(g, 13, 17, 21); plat(g, 10, 11, 18); plat(g, 7, 4, 9); plat(g, 7, 20, 25); plat(g, 4, 12, 17)
put(g, [('c', 6, 32), ('c', 23, 32), ('c', 14, 26), ('c', 3, 15), ('c', 26, 15), ('d', 6, 21), ('d', 23, 21), ('d', 14, 6)])
add('tower', g, d, 'combat', 1, 2, win=[[3, 3, 4, 3], [23, 3, 4, 3], [12, 19, 6, 3]], w=2)

g, d = room(1, 2)
box(g, 16, 16, 1, 6); box(g, 16, 16, 23, 28)
box(g, 30, 32, 19, 24)                                   # 아랫칸 오른쪽 상자
plat(g, 30, 4, 9); plat(g, 27, 11, 16); plat(g, 24, 18, 23); plat(g, 21, 10, 15); plat(g, 24, 3, 8)
plat(g, 18, 18, 22); plat(g, 18, 6, 10)
climb(g)
put(g, [('c', 8, 32), ('c', 18, 32), ('c', 21, 29), ('c', 3, 15), ('c', 26, 15), ('d', 20, 21), ('d', 7, 3)])
add('well', g, d, 'combat', 1, 2, win=[[22, 19, 5, 3], [3, 3, 5, 2]], w=1)
add('wellM', mirror(g), d, 'combat', 1, 2, win=[[3, 19, 5, 3], [22, 3, 5, 2]], w=1)

# ---- 특수 방 ----
g, d = room(1, 1)
climb(g)
put(g, [('P', 9, 15)])
add('start', g, d, 'start', win=[[3, 2, 7, 3], [21, 10, 6, 2]])

g, d = room(1, 1)
climb(g)
put(g, [('H', 22, 15)])
add('exit', g, d, 'exit', win=[[3, 2, 7, 3]])

g, d = room(1, 1)
climb(g)
put(g, [('A', 22, 15)])
add('anvil', g, d, 'anvil', win=[[3, 2, 7, 2]])

g, d = room(1, 1)
plat(g, 13, 21, 26); plat(g, 10, 15, 20); plat(g, 7, 7, 12); plat(g, 4, 12, 17)
put(g, [('S', 4, 15), ('S', 8, 15), ('S', 19, 15), ('S', 24, 15)])
add('shop', g, d, 'shop', win=[[20, 2, 7, 2]])

g, d = room(2, 1, ['L0', 'R0'])
plat(g, 12, 6, 12); plat(g, 12, 47, 53); plat(g, 9, 24, 35)
put(g, [('B', 44, 13), ('H', 30, 15)])
add('boss', g, d, 'boss', 2, win=[[10, 2, 8, 3], [42, 2, 8, 3]])


# ---------- 검사 ----------
def check(name, t):
    G = [list(r) for r in t['map']]
    H, W = len(G), len(G[0])
    assert H == t['h'] * RH and all(len(r) == W for r in G) and W == t['w'] * RW, name
    solid = lambda x, y: x < 0 or y < 0 or x >= W or y >= H or G[y][x] == '#'
    stand = lambda x, y: not solid(x, y) and not solid(x, y - 1) and y + 1 < H and G[y + 1][x] in '#-'
    def fall(x, y):
        while y + 1 < H and not solid(x, y + 1) and G[y + 1][x] != '-':
            y += 1
        return (x, y) if stand(x, y) else None
    def bfs(s):
        seen = {s}; q = deque([s])
        while q:
            x, y = q.popleft(); nxt = []
            for dx in (-1, 1):
                if not solid(x + dx, y) and not solid(x + dx, y - 1):
                    nxt.append(fall(x + dx, y))
            if y + 2 < H and G[y + 1][x] == '-':          # ↓+점프로 발판 아래로(맨 아래 통과 발판은 방 밖이라 제외)
                nxt.append(fall(x, y + 1))
            for up in range(1, 4):
                if any(solid(x, y - k) for k in range(1, up + 2)):
                    break
                for dx in range(-6, 7):
                    tx, ty = x + dx, y - up
                    s1 = 1 if dx > 0 else -1
                    if stand(tx, ty) and all(not solid(x + s1 * k, ty) and not solid(x + s1 * k, ty - 1) for k in range(1, abs(dx) + 1)):
                        nxt.append((tx, ty))
            for n in nxt:
                if n and n not in seen:
                    seen.add(n); q.append(n)
        return seen
    errs = []
    arr = {}
    for k, (x, y, h, w, ch) in t['doors'].items():
        if k[0] == 'L': a = [fall(1, y + h - 1)]
        elif k[0] == 'R': a = [fall(W - 2, y + h - 1)]
        elif k[0] == 'T': a = [fall(x + 1, 1), fall(x + 2, 1)]
        else: a = [(x + 1, H - 2) if stand(x + 1, H - 2) else None]
        if None in a: errs.append('%s 들어온 자리에 설 곳 없음' % k); continue
        arr[k] = a
    def leaves(k, seen):
        x, y, h, w, ch = t['doors'][k]
        if k[0] != 'T':
            return all(a in seen for a in arr[k])
        return any((sx, sy) in seen and sy <= 3 and all(not solid(sx, yy) for yy in range(0, sy)) for sx in range(x, x + w) for sy in range(1, 4))
    for k in arr:
        for a in arr[k]:
            seen = bfs(a)
            for k2 in t['doors']:
                if k2 != k and k2 in arr and not leaves(k2, seen):
                    errs.append('%s → %s 못 감' % (k, k2))
            for y, row in enumerate(G):
                for x, ch in enumerate(row):
                    if ch in 'HASP' and fall(x, y) not in seen:
                        errs.append('%s에서 %s(%d,%d) 못 닿음' % (k, ch, x, y))
    # 발판 아래 머리 공간: 발판 바로 아래 1~2칸에 서는 자리가 생기면 안 됨(키 2칸 + 여유)
    for y in range(1, H - 3):
        for x in range(W):
            if G[y][x] == '-' and any(G[y + k][x] in '#-' for k in (1, 2)):
                errs.append('발판(%d,%d) 아래 머리 공간 부족' % (x, y))
    # 물건은 문 구멍(13~16열) 위에 두지 않기
    for y, row in enumerate(G):
        for x, ch in enumerate(row):
            if ch in 'HASP' and (x % RW) in range(12, 18) and t['kind'] != 'boss':
                errs.append('%s(%d,%d) 통과 발판 위' % (ch, x, y))
    return sorted(set(errs))


bad = 0
for k, t in T.items():
    e = check(k, t)
    print('%-10s %dx%d %-6s %-28s %s' % (k, t['w'], t['h'], t['kind'], ','.join(t['doors']), '; '.join(e[:6]) + (' …' if len(e) > 6 else '') if e else 'ok'))
    bad += bool(e)
if bad:
    sys.exit(1)

s = open(SRC).read()
js = 'const TPL = ' + json.dumps(T, ensure_ascii=False, separators=(',', ':')).replace('],"', '],\n"') + ';'
s2, n = re.subn(r'(// ROOM-TEMPLATES-BEGIN\n).*?(// ROOM-TEMPLATES-END)', lambda m: m.group(1) + js + '\n' + m.group(2), s, flags=re.S)
assert n == 1, 'ROOM-TEMPLATES 구간 없음'
open(SRC, 'w').write(s2)
print('src.html 에 방 틀', len(T), '개')
