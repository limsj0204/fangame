# 중간안 v2: 원본을 2/3로 정확히 줄인 밑그림(auto23.py)에서 부위 위치를 그대로 따와 손으로 다시 그림
exec(open('mid.py').read())
HEAD = [('.' + r)[:30] for r in MID[:20]]          # 손그림 머리(0~19행), 오른쪽으로 1칸
W, H = 30, 36
G = [['.'] * W for _ in range(H)]
def seg(y, x, t):
    for i, c in enumerate(t):
        if c != '.': G[y][x + i] = c
def stamp(x0, y0, rows):
    for j, r in enumerate(rows): seg(y0 + j, x0, r)
# 1) 뒷머리(왼쪽 긴 머리) + 망토
for y in range(20, 28): seg(y, 5, 'oGGh' if y > 21 else '.oGh')
for y, (x, t) in zip(range(28, 36), [(4, 'ohGGh'), (4, 'oLhGGho'), (3, 'ohhGGhhoo'), (3, 'oLhhGGhoo'), (3, 'ohLhoGGo'),
                                      (2, 'ohhLhhoGo'), (2, 'ohLhhLhho'), (2, 'oooooooooo')]): seg(y, x, t)
# 2) 다리: 먼 다리(오른쪽) 먼저, 가까운 다리(왼쪽, 허벅지 끈) 위에. 가까운 발은 1칸 왼쪽으로 벌림
stamp(16, 28, ['osSo', 'osSo', 'okko', 'oYYo', 'oWno', 'oWWo', 'oWhWo', 'oTTTo'])
stamp(12, 28, ['oksо'.replace('о', 'o'), 'osSo', 'okko', 'oYYo'])
stamp(11, 32, ['onWo', 'ovWo', 'oWhWo', 'oTTTo'])
# 3) 먼 팔(도끼 든 팔, 몸 뒤) + 도끼
stamp(20, 22, ['oWWo', 'oWWo', 'oWwo', 'ohho', 'owwo', 'ouuo', '.oo.'])
stamp(22, 28, ['ono....', '.onooo.', '..oWWqo', '.oVWGro', '.oVhGro', '.ouVvo.', '..ooo..'])
# 4) 몸통: 검정 크롭탑(민트 가슴끈) → 흰 바디슈트(단추) → 골반 맨살 + 검정 옆 패널
stamp(12, 21, ['okhhkkkno',
               'okkkhhkdo',
               'okkkkkkko',
               'ovWWWWdWo',
               'okkWWWWWo',
               'oskkWWWWo',
               'ossokWWWo'])
# 5) 가까운 팔(몸 앞, 빈손): 어깨 고리 → 흰 소매 → 민트 커프 → 흰 장갑
stamp(9, 21, ['oWho', 'ohWo', 'oWWo', 'oWWo', 'ovWo', 'ohho', 'owwo', 'ouuo', '.oo.'])
# 6) 머리
for y, r in enumerate(HEAD):
    for x, c in enumerate(r):
        if c != '.': G[y + 1][x] = c
seg(21, 21, 'hGo')            # 오른쪽 머리 끝
MID2 = [''.join(r) for r in G]
if __name__ == '__main__':
    print('   ' + ''.join(str(i % 10) for i in range(W)))
    for i, r in enumerate(MID2): print('%2d %s' % (i, r))
