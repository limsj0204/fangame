# 한 판(런)용 방 틀 만들기 + 검사 → src.html 의 ROOM-TEMPLATES 구간에 넣는다
#   python3 rooms.py          틀 만들고 검사하고 src.html 에 씀
# 규칙: 방 한 칸 30×17, 큰 방은 가로 2칸(60×17) 또는 세로 2칸(30×34)
#   문: 왼쪽 L / 오른쪽 R 사각형 [x, y, 높이, 너비]. 이웃이 없으면 막고, 전투 중엔 잠금(X)
#   표시 글자(맵에서는 빈칸으로 바뀜): c 기어다니는 놈, d 드론, B 보스, H 승강구(다음 맵), A 모루, S 상점 진열대, P 시작 자리
#   점프 높이 4칸 → 서는 높이 차이 3칸 이하, 옆 6칸 이하. 발판 아래 머리 공간 3칸 이상
import json, re, sys
from collections import deque

RW, RH = 30, 17
HERE = __file__.rsplit('/', 1)[0]
SRC = HERE + '/src.html'


def blank(wu, hu):
    W, H = wu * RW, hu * RH
    return [['.'] * W for _ in range(H)], W, H


def box(g, r0, r1, c0, c1, ch='#'):
    for r in range(r0, r1 + 1):
        for c in range(c0, c1 + 1):
            g[r][c] = ch


def plat(g, r, c0, c1):
    box(g, r, r, c0, c1, '-')


def shell(g, W, H):   # 테두리 1칸 벽, 바닥
    box(g, 0, 0, 0, W - 1); box(g, H - 1, H - 1, 0, W - 1)
    box(g, 0, H - 1, 0, 0); box(g, 0, H - 1, W - 1, W - 1)


def put(g, marks):
    for ch, c, r in marks:
        assert g[r][c] == '.', (ch, c, r, g[r][c])
        g[r][c] = ch


def hroom(wu):        # 가로 방: 문은 바닥 바로 위 3칸
    g, W, H = blank(wu, 1); shell(g, W, H)
    box(g, 13, 15, 0, 0, '.'); box(g, 13, 15, W - 1, W - 1, '.')
    return g, W, H, {'L': [0, 13, 3, 1], 'R': [W - 1, 13, 3, 1]}


T = {}


def add(name, g, doors, kind, wu=1, hu=1, win=()):
    T[name] = {'w': wu, 'h': hu, 'kind': kind, 'doors': doors, 'win': list(win), 'map': [''.join(r) for r in g]}


# ---- 전투방 1×1 ----
g, W, H, d = hroom(1)
plat(g, 13, 5, 10); plat(g, 13, 19, 24); plat(g, 10, 11, 18); plat(g, 7, 4, 9); plat(g, 7, 20, 25)
put(g, [('c', 8, 15), ('c', 22, 15), ('c', 14, 9), ('d', 6, 4), ('d', 23, 4)])
add('hall', g, d, 'combat', win=[[12, 2, 6, 2]])

g, W, H, d = hroom(1)
box(g, 10, 15, 13, 16); plat(g, 13, 8, 11); plat(g, 13, 18, 21); plat(g, 7, 3, 8); plat(g, 7, 21, 26)
put(g, [('c', 5, 15), ('c', 24, 15), ('c', 14, 9), ('d', 5, 4), ('d', 24, 4)])
add('pillar', g, d, 'combat', win=[[3, 2, 4, 2], [23, 2, 4, 2]])

g, W, H, d = hroom(1)
plat(g, 13, 4, 8); plat(g, 10, 10, 14); plat(g, 7, 16, 20); plat(g, 10, 22, 26); box(g, 14, 15, 24, 26)
put(g, [('c', 6, 15), ('c', 12, 9), ('c', 18, 15), ('c', 25, 13), ('d', 18, 3)])
add('stairs', g, d, 'combat', win=[[4, 2, 5, 3]])

# ---- 전투방 2×1 ----
g, W, H, d = hroom(2)
box(g, 7, 15, 28, 31)
plat(g, 13, 14, 19); plat(g, 10, 20, 25); plat(g, 10, 6, 11); plat(g, 7, 4, 9); plat(g, 4, 10, 15)
plat(g, 13, 40, 45); plat(g, 10, 34, 39); plat(g, 10, 48, 53); plat(g, 7, 50, 55); plat(g, 4, 44, 49)
box(g, 14, 15, 47, 49)
put(g, [('c', 8, 15), ('c', 36, 15), ('c', 52, 15), ('c', 29, 6), ('d', 14, 2), ('d', 46, 2)])
add('cargo', g, d, 'combat', 2, win=[[18, 1, 7, 2], [38, 1, 7, 2]])

g, W, H, d = hroom(2)
box(g, 13, 15, 18, 21); box(g, 13, 15, 38, 41)
plat(g, 10, 12, 17); plat(g, 10, 22, 27); plat(g, 10, 32, 37); plat(g, 10, 42, 47); plat(g, 7, 27, 32)
plat(g, 13, 4, 9); plat(g, 13, 50, 55)
put(g, [('c', 10, 15), ('c', 29, 15), ('c', 50, 15), ('c', 14, 9), ('c', 45, 9), ('d', 29, 4)])
add('hangar', g, d, 'combat', 2, win=[[6, 2, 5, 3], [49, 2, 5, 3]])

# ---- 세로 통로(1×2): 오르는 통로, 내려가는 통로는 좌우를 뒤집어서 ----
g, W, H = blank(1, 2); shell(g, W, H)
box(g, 30, 32, 0, 0, '.'); box(g, 13, 15, W - 1, W - 1, '.')
box(g, 16, 16, 22, 29)
for r, c0 in ((30, 12), (27, 4), (24, 12), (21, 4), (18, 12)):
    plat(g, r, c0, c0 + 5)
plat(g, 13, 15, 20); plat(g, 10, 7, 12); plat(g, 7, 15, 20); plat(g, 4, 6, 11)
box(g, 10, 11, 24, 26)
put(g, [('d', 8, 25), ('d', 22, 12), ('c', 25, 15)])
up = g
add('shaftUp', up, {'L': [0, 30, 3, 1], 'R': [W - 1, 13, 3, 1]}, 'shaft', 1, 2, win=[[22, 4, 4, 3]])
dn = [list(reversed(r)) for r in up]
add('shaftDown', dn, {'L': [0, 13, 3, 1], 'R': [W - 1, 30, 3, 1]}, 'shaft', 1, 2, win=[[4, 4, 4, 3]])

# ---- 특수 방 ----
g, W, H, d = hroom(1)
plat(g, 12, 18, 24); plat(g, 9, 9, 14)
put(g, [('P', 4, 14)])
add('start', g, d, 'start', win=[[9, 2, 12, 3]])

g, W, H, d = hroom(1)
plat(g, 12, 4, 9); plat(g, 12, 20, 25)
put(g, [('H', 15, 15)])
add('exit', g, d, 'exit', win=[[11, 2, 8, 3]])

g, W, H, d = hroom(1)
plat(g, 12, 4, 9); plat(g, 12, 20, 25)
put(g, [('A', 15, 15)])
add('anvil', g, d, 'anvil', win=[[11, 2, 8, 2]])

g, W, H, d = hroom(1)
plat(g, 10, 12, 17)
put(g, [('S', 6, 15), ('S', 12, 15), ('S', 18, 15), ('S', 24, 15)])
add('shop', g, d, 'shop', win=[[10, 2, 10, 2]])

g, W, H, d = hroom(2)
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
    def door_cell(k):   # 문 안쪽 첫 칸의 발 자리
        x, y, h, w = t['doors'][k]
        x = x + w if x == 0 else x - 1
        return fall(x, y + h - 1)
    def bfs(s):
        seen = {s}; q = deque([s])
        while q:
            x, y = q.popleft(); nxt = []
            for dx in (-1, 1):
                if not solid(x + dx, y) and not solid(x + dx, y - 1):
                    nxt.append(fall(x + dx, y))
            for up in range(1, 4):
                if any(solid(x, y - k) for k in range(1, up + 2)):
                    break
                for dx in range(-6, 7):
                    tx, ty = x + dx, y - up
                    if stand(tx, ty) and all(not solid(x + (1 if dx > 0 else -1) * k, ty) and not solid(x + (1 if dx > 0 else -1) * k, ty - 1) for k in range(1, abs(dx) + 1)):
                        nxt.append((tx, ty))
            for n in nxt:
                if n and n not in seen:
                    seen.add(n); q.append(n)
        return seen
    errs = []
    L, R = door_cell('L'), door_cell('R')
    if not L or not R:
        errs.append('문 앞에 설 자리 없음')
    else:
        a, b = bfs(L), bfs(R)
        if R not in a: errs.append('왼쪽 문 → 오른쪽 문 못 감')
        if L not in b: errs.append('오른쪽 문 → 왼쪽 문 못 감(되돌아가기)')
        for y, row in enumerate(G):
            for x, ch in enumerate(row):
                if ch in 'HASP' and fall(x, y) not in a:
                    errs.append('%s(%d,%d) 못 닿음' % (ch, x, y))
    # 발판 아래 머리 공간: 발판 바로 아래 1~2칸에 서는 자리가 생기면 안 됨(키 2칸 + 여유)
    for y in range(1, H - 3):
        for x in range(W):
            if G[y][x] == '-' and any(G[y + k][x] in '#-' for k in (1, 2)):
                errs.append('발판(%d,%d) 아래 머리 공간 부족' % (x, y))
    return errs


bad = 0
for k, t in T.items():
    e = check(k, t)
    print('%-10s %dx%d %-6s %s' % (k, t['w'], t['h'], t['kind'], '; '.join(e) if e else 'ok'))
    bad += bool(e)
if bad:
    sys.exit(1)

s = open(SRC).read()
js = 'const TPL = ' + json.dumps(T, ensure_ascii=False, separators=(',', ':')).replace('],"', '],\n"') + ';'
s2, n = re.subn(r'(// ROOM-TEMPLATES-BEGIN\n).*?(// ROOM-TEMPLATES-END)', lambda m: m.group(1) + js + '\n' + m.group(2), s, flags=re.S)
assert n == 1, 'ROOM-TEMPLATES 구간 없음'
open(SRC, 'w').write(s2)
print('src.html 에 방 틀', len(T), '개')
