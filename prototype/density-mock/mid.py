# 중간안: 캐릭터 2/3 해상도 손그림 (대기 1프레임 목업)
MID = [
#0         1         2         3
#0123456789012345678901234567890
"..........ooooo...............",  # 0 모자
"........ooWWWWWoo.............",
"......ooWWWWWWkYkoo...........",
".....oWWWWWWWkYYYkWo..........",
"....oWWWWWWWWkkYkkWWo.........",
"....owWWWWWWWYkYkYWWwo........",
"....ovwWWWWWWWWWWWWWwvo.......",
".....ovvwwwwwwwwwwwwvvo.......",
"..oo..oWWWWokkkkkoWWo..oo.....",  # 8 모자 띠
".okdo.oWWokYkkkkkYkko.odko....",
".oko.kkoooooooooooooookk.oko..",
".odoo.oHHHHLHHHHHHLHHo.oodo...",  # 11 앞머리
"okdo..oGhHhHHGHHHGHhGo..odko..",
".oko..oGhHGooSSGGoShGo..oko...",
".oWWo.oTGhsBWssssBWsGo.oWWo...",  # 14 얼굴
".orro.oTGhsbPssssPbsGo.orro...",
".oWWo.oTGhsCcssssCcsGo.oWWo...",
".oHHo.oTGhppssmsssphGo.oHHo...",
".oooo.oTGhoSssssssohGo.oooo...",
"......oTGhhooookknoohGo.......",  # 19 깃
]
# 20행부터: 뒷머리·망토(왼쪽 긴 머리) 위에 부위를 겹쳐 그림
BACK = [
"......oGGho........hGo........",  # 20
"......oGGho........Go.........",
"......oGGho...................",
"......oGGho...................",
"......oGGho...................",
".....ooGGho...................",
".....ohGGho...................",
".....ohGGho...................",
".....oLhGGo...................",
".....ohhGGo...................",
"....oLhhGGo...................",
"....ohhoGGho..................",
"....ohLhoGhho.................",
"....ohLhhhLhho................",
"....oooooooooo................",  # 34
]
MID += BACK
def stamp(x0, y0, g):
    for j, r in enumerate(g):
        row = list(MID[y0 + j])
        for i, c in enumerate(r):
            if c != '.' and 0 <= x0 + i < len(row): row[x0 + i] = c
        MID[y0 + j] = ''.join(row)
LEG_N = ["oWWo", "oksо".replace('о', 'o'), "osSo", "okko", "oYYo", "oWWo", "onWo", ".oWWhWo"[1:], "oTTTTo"]
LEG_F = ["oWWo", "osSo", "osSo", "okko", "oYYo", "oWWo", "oWno", "oWWhWo", "oTTTTo"]
TORSO = [
"okkkkkknko",   # 20 검정 크롭탑 + 민트 가슴끈
"odkhhkknho",
".okkkhhkko",
"..ovWWWdWo",   # 23 흰 바디슈트(단추)
".okkWWWWWo",   # 검정 옆 패널
".oskkWWWWo",   # 골반 맨살
".ossoWWWo.",
"...ooooo..",
]
ARM_N = ["oWWo", "ohWo", "oWWo", "ovWo", "ohho", "owwo", "ouuo", ".oo."]       # 21~28
ARM_F = ["oWWo.", "oWWwo", ".ohwo", ".owwo", ".ouuo", "..oo."]                 # 22~27
AXE = [   # 손잡이 → 도끼 머리 (27~33)
"ono....",
".onooo.",
"..oWWqo",
".oVWGro",
".oVhGro",
".ouVvo.",
"..ooo..",
]
stamp(16, 26, LEG_F[:7]); stamp(16, 33, ["oWWhWo", "oTTTTo"])
stamp(11, 26, LEG_N[:4]); stamp(10, 30, LEG_N[4:7]); stamp(9, 33, ["oWWhWo", "oTTTTo"])
stamp(18, 22, ARM_F)
stamp(20, 27, AXE)
stamp(9, 20, TORSO)
stamp(8, 21, ARM_N)
