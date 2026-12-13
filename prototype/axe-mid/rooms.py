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
    W, H = int(wu * RW), hu * RH   # 보스방은 1.5칸(45열)도 있음
    g = [['.'] * W for _ in range(H)]
    box(g, 0, 0, 0, W - 1); box(g, H - 1, H - 1, 0, W - 1)
    box(g, 0, H - 1, 0, 0); box(g, 0, H - 1, W - 1, W - 1)
    d = {}
    for j in range(hu):
        d['L%d' % j] = [0, j * RH + 13, 3, 1, '.']
        d['R%d' % j] = [W - 1, j * RH + 13, 3, 1, '.']
    for i in range(int(wu)):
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


def add(name, g, doors, kind, wu=1, hu=1, win=(), w=1, ch=None, theme=None):
    T[name] = {'w': wu, 'h': hu, 'kind': kind, 'wt': w, 'doors': doors, 'win': list(win), 'map': [''.join(r) for r in g]}
    if ch is not None:
        T[name]['ch'] = ch
    if theme:
        T[name]['theme'] = theme


# ---- 전투방 ----
# 자리 글자: f 바닥·발판(유충·껍질벌레), h 매달림(천장·발판 밑, 천장 매달이), o 궤도 가운데(포자 해파리), q 둥지(포자 주머니)
# 화물 상자 '=': 단단하지만 도끼로 부서짐. 상자가 있든 없든 모든 문이 이어져야 함
g, d = room(1, 1)
plat(g, 13, 4, 9); plat(g, 13, 20, 25); plat(g, 10, 11, 18); plat(g, 7, 4, 9); plat(g, 7, 20, 25); plat(g, 4, 12, 17)
box(g, 15, 15, 10, 11, '='); box(g, 14, 15, 18, 18, '=')
put(g, [('f', 7, 15), ('f', 22, 15), ('f', 14, 9), ('h', 15, 11), ('h', 24, 1), ('o', 6, 10), ('o', 23, 10)])
add('hall', g, d, 'combat', win=[[3, 2, 5, 2], [22, 2, 5, 2]], w=3)

g, d = room(1, 1)
box(g, 13, 15, 6, 9); box(g, 13, 15, 20, 23)
plat(g, 10, 11, 18); plat(g, 7, 3, 8); plat(g, 7, 21, 26); plat(g, 4, 12, 17)
box(g, 12, 12, 20, 20, '=')
put(g, [('f', 4, 15), ('f', 25, 15), ('f', 15, 15), ('f', 8, 12), ('h', 5, 8), ('h', 24, 8), ('o', 15, 6), ('o', 5, 10)])
add('pillar', g, d, 'combat', win=[[3, 2, 4, 2], [23, 2, 4, 2]], w=3)

g, d = room(1, 1)
climb(g)
box(g, 14, 15, 21, 25); plat(g, 10, 20, 25)
box(g, 15, 15, 9, 10, '='); box(g, 14, 14, 10, 10, '=')
put(g, [('f', 6, 15), ('f', 11, 9), ('f', 23, 13), ('f', 18, 15), ('o', 24, 5), ('h', 12, 11), ('h', 23, 11), ('o', 5, 10)])
add('stairs', g, d, 'combat', win=[[3, 2, 6, 3]], w=2)
add('stairsM', mirror(g), d, 'combat', win=[[21, 2, 6, 3]], w=2)

g, d = room(2, 1)
box(g, 13, 15, 27, 32); plat(g, 10, 26, 33)
plat(g, 13, 4, 9); plat(g, 10, 10, 15); plat(g, 7, 4, 9); plat(g, 4, 12, 17); plat(g, 7, 19, 23)
plat(g, 13, 50, 55); plat(g, 10, 44, 49); plat(g, 7, 50, 55); plat(g, 4, 42, 47); plat(g, 7, 36, 40)
box(g, 14, 15, 24, 24, '='); box(g, 15, 15, 25, 25, '='); box(g, 15, 15, 34, 35, '=')
put(g, [('f', 8, 15), ('f', 21, 15), ('f', 38, 15), ('f', 52, 15), ('q', 30, 12), ('o', 21, 10), ('o', 38, 10), ('h', 13, 11), ('h', 46, 11)])
add('cargo', g, d, 'combat', 2, win=[[18, 1, 7, 2], [35, 1, 7, 2]], w=2)

g, d = room(2, 1)
box(g, 13, 15, 20, 23); box(g, 13, 15, 36, 39)
plat(g, 10, 24, 35); plat(g, 7, 27, 32)
climb(g)
plat(g, 13, 51, 56); plat(g, 10, 45, 50); plat(g, 7, 37, 42); plat(g, 4, 42, 47)
put(g, [('f', 10, 15), ('f', 29, 15), ('f', 49, 15), ('f', 29, 9), ('q', 47, 9), ('o', 29, 4), ('h', 30, 11), ('h', 19, 8), ('o', 53, 9)])
add('hangar', g, d, 'combat', 2, win=[[5, 2, 5, 3], [50, 2, 5, 3]], w=2)

g, d = room(1, 2)
box(g, 16, 16, 1, 6); box(g, 16, 16, 23, 28)            # 윗칸 바닥 양쪽 턱(L0·R0 문 앞)
plat(g, 30, 4, 9); plat(g, 30, 20, 25); plat(g, 27, 11, 18)
plat(g, 24, 4, 9); plat(g, 24, 20, 25); plat(g, 21, 11, 18)
plat(g, 18, 7, 11); plat(g, 18, 18, 22)
plat(g, 13, 8, 12); plat(g, 13, 17, 21); plat(g, 10, 11, 18); plat(g, 7, 4, 9); plat(g, 7, 20, 25); plat(g, 4, 12, 17)
put(g, [('f', 6, 32), ('f', 23, 32), ('f', 14, 26), ('f', 5, 15), ('f', 24, 15), ('o', 6, 21), ('o', 23, 21), ('h', 6, 8), ('h', 15, 28)])
add('tower', g, d, 'combat', 1, 2, win=[[3, 3, 4, 3], [23, 3, 4, 3], [12, 19, 6, 3]], w=2)

g, d = room(1, 2)
box(g, 16, 16, 1, 6); box(g, 16, 16, 23, 28)
box(g, 30, 32, 19, 24)                                   # 아랫칸 오른쪽 상자
plat(g, 30, 4, 9); plat(g, 27, 11, 16); plat(g, 24, 18, 23); plat(g, 21, 10, 15); plat(g, 24, 3, 8)
plat(g, 18, 18, 22); plat(g, 18, 6, 10)
climb(g)
put(g, [('f', 8, 32), ('f', 16, 32), ('f', 21, 29), ('f', 5, 15), ('f', 24, 15), ('q', 4, 32), ('o', 20, 21), ('h', 5, 1), ('h', 13, 22), ('o', 8, 6)])
add('well', g, d, 'combat', 1, 2, win=[[22, 19, 5, 3], [3, 3, 5, 2]], w=1)
add('wellM', mirror(g), d, 'combat', 1, 2, win=[[3, 19, 5, 3], [22, 3, 5, 2]], w=1)

# ---- 2층 방: 단단한 바닥(#)으로 위·아래층이 나뉨. 위층은 바닥 틈이나 계단으로만 오름 ----
# 갑판: 양쪽 위층 바닥, 가운데 틈에 발판 하나
g, d = room(1, 1)
box(g, 10, 10, 1, 10); box(g, 10, 10, 19, 28)
plat(g, 13, 12, 17); plat(g, 7, 4, 9); plat(g, 7, 20, 25); plat(g, 4, 12, 17)
box(g, 9, 9, 2, 2, '='); box(g, 9, 9, 27, 27, '=')
put(g, [('f', 5, 15), ('f', 24, 15), ('f', 6, 9), ('f', 23, 9), ('h', 7, 11), ('h', 22, 11), ('o', 6, 13), ('o', 23, 13), ('o', 15, 7)])
add('deck', g, d, 'combat', win=[[3, 2, 5, 2], [22, 2, 5, 2]], w=2)

# 선반: 한쪽에 넓은 위층, 반대쪽은 탁 트인 아래층
g, d = room(1, 1)
box(g, 10, 10, 1, 17)
plat(g, 13, 20, 25); plat(g, 7, 5, 10); plat(g, 4, 12, 17)
box(g, 8, 9, 2, 3, '='); box(g, 15, 15, 9, 9, '=')
put(g, [('f', 6, 15), ('f', 24, 15), ('f', 13, 9), ('h', 8, 11), ('h', 14, 11), ('h', 23, 1), ('o', 24, 8), ('o', 5, 13)])
add('shelf', g, d, 'combat', win=[[20, 2, 6, 3]], w=1)
add('shelfM', mirror(g), d, 'combat', win=[[4, 2, 6, 3]], w=1)

# 중층 격납고(가로 2칸): 긴 위층 갑판, 양 끝 계단과 가운데 틈으로 오르내림
g, d = room(2, 1)
box(g, 10, 10, 9, 26); box(g, 10, 10, 33, 50)          # 계단 상자와 갑판 사이 틈 3칸(캐릭터가 점프해서 상자에 오를 머리 공간)
box(g, 13, 15, 3, 5); box(g, 13, 15, 54, 56)
plat(g, 13, 27, 32)
plat(g, 7, 19, 24); plat(g, 7, 35, 40); plat(g, 4, 12, 17); plat(g, 4, 42, 47)
box(g, 9, 9, 10, 11, '='); box(g, 15, 15, 21, 21, '='); box(g, 9, 9, 48, 48, '=')
put(g, [('f', 18, 15), ('f', 40, 15), ('f', 20, 9), ('f', 44, 9), ('h', 22, 11), ('h', 37, 11), ('h', 30, 1), ('o', 29, 6), ('o', 38, 13), ('q', 14, 9)])
add('loft', g, d, 'combat', 2, win=[[3, 2, 6, 2], [51, 2, 6, 2]], w=2)

# 벙커(세로 2칸): 두꺼운 층 바닥 사이 지그재그 통로
g, d = room(1, 2)
box(g, 16, 16, 1, 11); box(g, 16, 16, 18, 28)
plat(g, 30, 4, 9); plat(g, 27, 11, 16); plat(g, 24, 18, 23); plat(g, 21, 11, 16); plat(g, 18, 12, 17)
plat(g, 13, 20, 25); plat(g, 10, 11, 18); plat(g, 7, 4, 9); plat(g, 4, 12, 17)
box(g, 30, 32, 21, 24); box(g, 15, 15, 9, 10, '=')
put(g, [('f', 5, 15), ('f', 24, 15), ('f', 7, 32), ('f', 18, 32), ('h', 6, 17), ('h', 23, 17), ('o', 6, 12), ('o', 24, 27), ('q', 25, 32)])
add('bunker', g, d, 'combat', 1, 2, win=[[3, 2, 6, 3], [4, 20, 6, 3]], w=2)

# ---- 1챕터(격납고) 전용 ----
# 화물칸: 상자 더미가 엄폐물·발판, 껍질벌레가 돌진하면 상자가 부서짐
g, d = room(1, 1)
climb(g)
box(g, 14, 15, 9, 10, '='); box(g, 15, 15, 11, 11, '='); box(g, 13, 15, 22, 23, '='); box(g, 15, 15, 21, 21, '='); box(g, 15, 15, 24, 24, '=')
plat(g, 10, 22, 26)
put(g, [('k', 6, 15), ('f', 19, 15), ('f', 24, 9), ('h', 13, 11), ('o', 7, 8)])
add('crates', g, d, 'combat', win=[[9, 2, 6, 2]], w=2, ch=[0], theme='shell')

# 포자 둥지(가로 2칸): 발판 위 포자 주머니 둘, 천장에 매달이, 가운데 궤도 해파리
g, d = room(2, 1)
climb(g)
plat(g, 10, 22, 27); plat(g, 13, 27, 32); plat(g, 10, 32, 37)
plat(g, 13, 51, 56); plat(g, 10, 45, 50); plat(g, 7, 37, 42); plat(g, 4, 42, 47)
box(g, 15, 15, 40, 41, '='); box(g, 14, 15, 19, 19, '=')
put(g, [('n', 24, 9), ('n', 47, 9), ('f', 9, 15), ('f', 30, 15), ('f', 50, 15), ('h', 29, 1), ('h', 39, 8), ('o', 30, 7)])
add('nest', g, d, 'combat', 2, win=[[5, 2, 5, 3], [27, 2, 6, 2], [50, 2, 5, 3]], w=2, ch=[0], theme='nest')

# ---- 2챕터(기관 구역) 전용: 컨베이어 벨트(< > 단단한 바닥, 위에 서면 밀림) · 증기 분출구(V, 바닥에서 주기적으로 뿜음) ----
# 보일러실: 바닥 벨트가 가운데 분출구 쪽으로 밀어 줌
g, d = room(1, 1)
climb(g)
box(g, 16, 16, 2, 10, '>'); box(g, 16, 16, 19, 27, '<')
plat(g, 10, 21, 26)
put(g, [('V', 11, 15), ('V', 18, 15), ('f', 7, 15), ('f', 23, 15), ('f', 23, 9), ('f', 5, 12), ('h', 11, 11), ('h', 24, 1), ('q', 22, 9)])
add('boiler', g, d, 'combat', win=[[3, 2, 6, 2]], w=3, ch=[1])
add('boilerM', mirror(g), d, 'combat', win=[[21, 2, 6, 2]], w=2, ch=[1])

# 컨베이어 홀(가로 2칸): 가운데 두 벨트 단이 증기 구덩이 쪽으로 밀어 넣음
g, d = room(2, 1)
climb(g)
plat(g, 13, 51, 56); plat(g, 10, 45, 50); plat(g, 7, 37, 42); plat(g, 4, 42, 47)
box(g, 13, 15, 21, 27, '>'); box(g, 13, 15, 32, 38, '<')
box(g, 16, 16, 3, 10, '<'); box(g, 16, 16, 49, 56, '>')
plat(g, 10, 27, 32)   # 벨트 단 위에서 3칸(점프 4칸이라 4칸 차이는 겨우 닿음)
put(g, [('V', 29, 15), ('V', 30, 15), ('V', 18, 15), ('f', 8, 15), ('f', 24, 12), ('f', 35, 12), ('f', 52, 15), ('f', 41, 15), ('h', 30, 1), ('h', 12, 11), ('q', 53, 12), ('f', 29, 9)])
add('belt', g, d, 'combat', 2, win=[[5, 2, 5, 3], [50, 2, 5, 3]], w=3, ch=[1])

# 배관 통로: 2층. 위층 바닥은 벨트, 아래층엔 분출구 둘
g, d = room(1, 1)
box(g, 10, 10, 1, 10, '>'); box(g, 10, 10, 19, 28, '<')
plat(g, 13, 12, 17); plat(g, 7, 4, 9); plat(g, 7, 20, 25); plat(g, 4, 12, 17)
put(g, [('V', 8, 15), ('V', 21, 15), ('f', 5, 15), ('f', 24, 15), ('f', 6, 9), ('f', 23, 9), ('h', 15, 11), ('h', 6, 11), ('h', 23, 11)])
add('pipes', g, d, 'combat', win=[[3, 2, 5, 2], [22, 2, 5, 2]], w=3, ch=[1])

# 냉각탑(세로 2칸): 지그재그 발판, 층마다 분출구
g, d = room(1, 2)
box(g, 16, 16, 1, 6); box(g, 16, 16, 23, 28)
plat(g, 30, 4, 9); plat(g, 27, 11, 16); plat(g, 24, 18, 23); plat(g, 21, 10, 15); plat(g, 24, 3, 8)
plat(g, 18, 18, 22); plat(g, 18, 6, 10)
box(g, 33, 33, 18, 27, '<')
climb(g)
put(g, [('V', 14, 26), ('V', 22, 23), ('V', 10, 32), ('f', 6, 32), ('f', 22, 32), ('f', 5, 15), ('f', 24, 15), ('f', 12, 26), ('h', 13, 22), ('h', 20, 19), ('q', 19, 23)])
add('cooler', g, d, 'combat', 1, 2, win=[[22, 19, 5, 3], [3, 3, 5, 2]], w=2, ch=[1])

# 발전실: 가운데 높은 발전기 단(벨트 윗면), 양쪽 낮은 바닥
g, d = room(1, 1, ['L0', 'R0', 'T0'])
box(g, 12, 15, 11, 18, '#'); box(g, 12, 12, 11, 18, '>')
plat(g, 13, 3, 7); plat(g, 13, 22, 26); plat(g, 9, 6, 10); plat(g, 9, 19, 23); plat(g, 6, 11, 18); plat(g, 3, 13, 16)
put(g, [('V', 9, 15), ('V', 20, 15), ('f', 5, 15), ('f', 24, 15), ('f', 14, 11), ('f', 8, 8), ('f', 21, 8), ('h', 14, 7), ('h', 5, 1), ('h', 24, 1), ('q', 16, 11)])
add('dynamo', g, d, 'combat', win=[[2, 2, 5, 2], [23, 2, 5, 2]], w=2, ch=[1])

# ---- 3챕터(함교 구역) 전용: 레이저 격벽(L, 천장에서 바닥까지 주기적으로 켜짐) ----
# 함교 복도(가로 2칸): 격벽 둘을 지나며 싸움, 높은 저격 자리
g, d = room(2, 1)
climb(g)
plat(g, 13, 51, 56); plat(g, 10, 45, 50); plat(g, 7, 37, 42); plat(g, 4, 42, 47)
box(g, 13, 15, 27, 32); plat(g, 10, 26, 33); plat(g, 7, 23, 27); plat(g, 7, 32, 36)
put(g, [('L', 19, 1), ('L', 40, 1), ('f', 9, 15), ('f', 23, 15), ('f', 36, 15), ('f', 50, 15), ('f', 29, 9), ('f', 25, 6), ('f', 34, 6), ('h', 30, 11), ('q', 29, 12)])
add('corridor', g, d, 'combat', 2, win=[[5, 2, 5, 3], [27, 1, 6, 2], [50, 2, 5, 3]], w=3, ch=[2])

# 통신실: 가운데 격벽, 양쪽 높은 콘솔 단
g, d = room(1, 1)
box(g, 13, 15, 4, 7); box(g, 13, 15, 22, 25)
plat(g, 10, 9, 13); plat(g, 10, 16, 20); plat(g, 7, 4, 8); plat(g, 7, 21, 25); plat(g, 4, 12, 17)
put(g, [('L', 10, 11), ('L', 19, 11), ('f', 5, 12), ('f', 24, 12), ('f', 13, 15), ('f', 16, 15), ('f', 11, 9), ('f', 18, 9), ('f', 6, 6), ('h', 15, 5), ('q', 15, 15)])
add('comms', g, d, 'combat', win=[[9, 1, 4, 2], [17, 1, 4, 2]], w=3, ch=[2])
# 관측실: 큰 창, 넓은 아래층과 얇은 위 통로
g, d = room(1, 1)
plat(g, 13, 4, 9); plat(g, 13, 20, 25); plat(g, 10, 10, 19); plat(g, 7, 3, 8); plat(g, 7, 21, 26); plat(g, 4, 11, 18)
put(g, [('L', 10, 11), ('L', 19, 11), ('f', 6, 15), ('f', 23, 15), ('f', 15, 15), ('f', 14, 9), ('f', 5, 6), ('f', 24, 6), ('h', 6, 8), ('h', 23, 8), ('q', 12, 15)])
add('observ', g, d, 'combat', win=[[6, 1, 18, 4]], w=2, ch=[2])

# 전략실(세로 2칸): 가운데 홀로그램 탁자, 층을 가르는 격벽
g, d = room(1, 2)
box(g, 16, 16, 1, 9); box(g, 16, 16, 20, 28)
plat(g, 30, 5, 10); plat(g, 30, 19, 24); plat(g, 27, 11, 18); plat(g, 24, 4, 9); plat(g, 24, 20, 25); plat(g, 21, 11, 18); plat(g, 18, 6, 10); plat(g, 18, 19, 23)
plat(g, 13, 8, 12); plat(g, 13, 17, 21); plat(g, 10, 11, 18); plat(g, 7, 4, 9); plat(g, 7, 20, 25); plat(g, 4, 12, 17)
put(g, [('L', 8, 17), ('L', 21, 17), ('f', 6, 32), ('f', 23, 32), ('f', 14, 30), ('f', 14, 26), ('f', 5, 15), ('f', 24, 15), ('f', 7, 23), ('f', 22, 23), ('h', 14, 28), ('q', 22, 32)])
add('strat', g, d, 'combat', 1, 2, win=[[3, 3, 4, 3], [23, 3, 4, 3], [11, 18, 8, 2]], w=2, ch=[2])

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

# 보스방: 챕터마다 1칸(한 화면). 보스는 가운데, 처치하면 그 아래 승강구
# 발판: 바닥에서 3칸 위 양쪽 + 거기서 3칸 위 가운데(점프 4칸이라 3칸 차이까지 편하게 오름)
g, d = room(1, 1, ['L0', 'R0'])   # 1 철갑 젤리 여왕: 돌진을 피할 양쪽 발판, 가운데 높은 발판
plat(g, 13, 3, 8); plat(g, 13, 21, 26); plat(g, 10, 11, 18)
put(g, [('B', 15, 13), ('H', 15, 15)])
add('boss1', g, d, 'boss', win=[[4, 2, 6, 3], [20, 2, 6, 3]])
g, d = room(1, 1, ['L0', 'R0'])   # 2 폭주 기관 수호기: 양쪽 바닥 벨트가 수호기 쪽으로 밀어 줌
box(g, 16, 16, 2, 7, '>'); box(g, 16, 16, 22, 27, '<')
plat(g, 13, 3, 8); plat(g, 13, 21, 26); plat(g, 10, 12, 17)   # 옆 발판 끝에서 가운데까지 4칸(이동 속도 1.3에서도 닿게)
put(g, [('B', 15, 13), ('H', 15, 15)])
add('boss2', g, d, 'boss', win=[[4, 2, 5, 3], [21, 2, 5, 3]])
g, d = room(1, 1, ['L0', 'R0'])   # 3 침입자 사령관: 양쪽 낮은 발판, 가운데 높은 발판 둘
plat(g, 13, 3, 8); plat(g, 13, 21, 26); plat(g, 10, 9, 13); plat(g, 10, 16, 20)
put(g, [('B', 15, 13), ('H', 15, 15)])
add('boss3', g, d, 'boss', win=[[9, 1, 12, 4]])


# ---------- 검사 ----------
MARK = 'cdBkmjnrgufhoqHASPbwtypvilxsVL'   # 표시 글자(검사·맵에서는 빈칸)


def check(name, t, crates):
    """crates: True 면 상자를 벽처럼, False 면 다 부순 상태로 검사"""
    G = [[('.' if ch in MARK or (ch == '=' and not crates) else ch) for ch in r] for r in t['map']]
    M = [list(r) for r in t['map']]
    H, W = len(G), len(G[0])
    assert H == t['h'] * RH and all(len(r) == W for r in G) and W == t['w'] * RW, name
    solid = lambda x, y: x < 0 or y < 0 or x >= W or y >= H or G[y][x] in '#=<>'
    stand = lambda x, y: not solid(x, y) and not solid(x, y - 1) and y + 1 < H and G[y + 1][x] in '#-=<>'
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
                # 캐릭터 폭은 한 칸 넘음(10/8): 올라가는 길이 이웃 칸까지 두 칸, 내릴 높이보다 한 칸 더 위까지 비어 있어야(머리 박고 못 넘어감)
                if not any(all(not solid(cx, y - k) for cx in (x, x + o) for k in range(1, up + 3)) for o in (-1, 1)):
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
            for y, row in enumerate(M):
                for x, ch in enumerate(row):
                    if ch in 'HASP' and fall(x, y) not in seen:
                        errs.append('%s에서 %s(%d,%d) 못 닿음' % (k, ch, x, y))
    # 모든 발판에 올라설 수 있어야 함(어느 문으로 들어와서든). 맨 아래 줄 통과 발판은 제외
    reach = set().union(*[bfs(a0) for k in arr for a0 in arr[k]]) if arr else set()
    for y in range(1, H - 1):
        x = 0
        while x < W:
            if G[y][x] == '-':
                x1 = x
                while x1 < W and G[y][x1] == '-': x1 += 1
                if not any((xx, y - 1) in reach for xx in range(x, x1)): errs.append('발판(%d~%d,%d) 못 올라감' % (x, x1 - 1, y))
                x = x1
            else: x += 1
    # 발판 아래 머리 공간: 발판 바로 아래 1~2칸에 서는 자리가 생기면 안 됨(키 2칸 + 여유)
    for y in range(1, H - 3):
        for x in range(W):
            if G[y][x] == '-' and any(G[y + k][x] in '#-=<>' for k in (1, 2)):
                errs.append('발판(%d,%d) 아래 머리 공간 부족' % (x, y))
    for y, row in enumerate(M):
        for x, ch in enumerate(row):
            if ch in 'HASP' and (x % RW) in range(12, 18) and t['kind'] != 'boss':
                errs.append('%s(%d,%d) 통과 발판 위' % (ch, x, y))     # 물건은 문 구멍(13~16열) 위에 두지 않기
            if ch in 'fckqnB':                                          # 땅 몬스터: 문 바로 앞 아님, 설 곳 있음
                if not fall(x, y): errs.append('%s(%d,%d) 설 곳 없음' % (ch, x, y))
                if x < 4 or x > W - 5: errs.append('%s(%d,%d) 문에 너무 가까움' % (ch, x, y))
            if ch == 'V' and (y + 1 >= H or G[y + 1][x] not in '#=<>-'): errs.append('V(%d,%d) 바닥 아님' % (x, y))
            if ch == 'L' and (y == 0 or G[y - 1][x] not in '#-='): errs.append('L(%d,%d) 천장 아님' % (x, y))
            if ch == 'L' and (x % RW) in range(12, 18) and t['h'] == 1 and y < 3: errs.append('L(%d,%d) 천장 구멍 밑' % (x, y))
            if ch in 'hm':                                              # 매달이: 위 10칸 안에 붙을 천장·발판
                if not any(G[yy][x] in '#-=' for yy in range(max(0, y - 10), y)): errs.append('%s(%d,%d) 붙을 곳 없음' % (ch, x, y))
            if ch in 'oj':                                              # 해파리: 궤도(가로 ±4, 세로 ±1) 비어 있고 아래 6칸 안에 설 곳
                f = fall(x, y)
                if not f or f[1] - y > 6: errs.append('%s(%d,%d) 너무 높음' % (ch, x, y))
                if any(solid(xx, yy) for yy in range(y - 1, y + 2) for xx in range(x - 4, x + 5)): errs.append('%s(%d,%d) 궤도 막힘' % (ch, x, y))
    return errs

bad = 0
for k, t in T.items():
    e = sorted(set(check(k, t, True) + ['(상자 부숨) ' + x for x in check(k, t, False)]))
    print('%-10s %gx%d %-6s %-28s %s' % (k, t['w'], t['h'], t['kind'], ','.join(t['doors']), '; '.join(e[:6]) + (' …' if len(e) > 6 else '') if e else 'ok'))
    bad += bool(e)
if bad:
    sys.exit(1)

s = open(SRC).read()
js = 'const TPL = ' + json.dumps(T, ensure_ascii=False, separators=(',', ':')).replace('],"', '],\n"') + ';'
s2, n = re.subn(r'(// ROOM-TEMPLATES-BEGIN\n).*?(// ROOM-TEMPLATES-END)', lambda m: m.group(1) + js + '\n' + m.group(2), s, flags=re.S)
assert n == 1, 'ROOM-TEMPLATES 구간 없음'
open(SRC, 'w').write(s2)
print('src.html 에 방 틀', len(T), '개')
