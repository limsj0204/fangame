# 중간 해상도에서 직접 그리는 달리기 부품: 2칸 굵기 팔다리 + 자동 외곽선
def _line(a, b):
    (x0, y0), (x1, y1) = a, b
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    return [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]

class Layer:
    def __init__(s): s.px = {}
    def put(s, x, y, c): s.px[(x, y)] = c
    def outlined(s):
        out = dict(s.px)
        for (x, y) in s.px:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, y + dy)
                if q not in s.px: out.setdefault(q, 'o')
        # 바닥 아래로는 외곽선 안 그림(신발 밑창이 바닥)
        return {k: v for k, v in out.items() if k[1] <= 41}

def leg(hip, knee, ankle, toe=1):
    """hip→knee 허벅지(살), knee→ankle 정강이(검은 양말 1, 금색 1, 나머지 흰 부츠), 발끝은 toe 방향"""
    L = Layer()
    for j, (x, y) in enumerate(_line(hip, knee)):
        if j == 0: L.put(x, y, 'v'); L.put(x + 1, y, 'W')      # 흰 반바지 끝단
        else: L.put(x, y, 's'); L.put(x + 1, y, 'S')
    sh = _line(knee, ankle)
    for i, (x, y) in enumerate(sh):
        c = ('k', 'k') if i == 0 else ('Y', 'Y') if i == 1 else ('n' if i == 2 else 'v', 'W')
        L.put(x, y, c[0]); L.put(x + 1, y, c[1])
    ax, ay = ankle
    if toe > 0: L.put(ax + 2, ay, 'W'); L.put(ax + 1, ay, 'h')
    else: L.put(ax - 1, ay, 'W'); L.put(ax, ay, 'h')
    sx = ax if toe > 0 else ax - 1
    for i in range(3): L.put(sx + i, ay + 1, 'T')
    return L.outlined()

def arm(shoulder, hand, glove=True):
    """소매(흰) → 손목(연회색) → 장갑"""
    L = Layer(); pts = _line(shoulder, hand)
    for i, (x, y) in enumerate(pts):
        last = i == len(pts) - 1
        c = 'u' if last and glove else 'w' if i == len(pts) - 2 else 'W'
        L.put(x, y, c); L.put(x + 1, y, c if c != 'W' else 'v')
    return L.outlined()

def stamp(g, layer):
    for (x, y), c in layer.items():
        if 0 <= x < 48 and 0 <= y < 47:
            g[(x, y)] = c
