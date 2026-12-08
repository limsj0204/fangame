# 중간안: 캐릭터 2/3 해상도 손그림 (대기 1프레임 목업)
MID = [
#0         1         2         3
#0123456789012345678901234567890
"..........ooooo...............",  # 0 모자
"........ooWWWWWoo.............",
"......ooWWWWWWkkkoo...........",
".....oWWWWWWWkkYkkWo..........",
"....oWWWWWWWWkYYYkWWo.........",
"....owWWWWWWWWkYkWWWwo........",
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
"......oGGhokkkkkkknohGo.......",  # 20 몸
"......oGGhoWokhhkknkoWo.......",
"......oGGhoWWokkkkkkoWWo......",
"......oGGhoWWovWWWdWoWWwo.....",
"......oGGhoGGoskGWWWoohwo.....",
"......oGGhohvossGWWoowwuo.....",
".....ooGGhowwwooooooouuuo.....",
".....ohGGhouuuoWWooWWo........",  # 27 다리
".....oLhGGo...oSsooSso........",
".....ohhGGo...okkookko........",
"....oLhhGGo...oYYooYYo........",
"....ohhoGGho..oWWooWWo........",
"....ohLhoGhho.ovWoovWo........",
"....ohLhhhLhhoWWhWooWWhWo.....",
"....ooooooooooTTTTooTTTTo.....",
]
AXE = (22, 27, [   # 도끼 (x, y, 그림)
"ono....",
".onooo.",
"..oWWqo",
".oVWGro",
".oVhGro",
".ouVvo.",
"..ooo..",
])
for (dx, dy) in [(0, 0)]:
    ox, oy, g = AXE
    for j, r in enumerate(g):
        row = list(MID[oy + j])
        for i, c in enumerate(r):
            if c != '.': row[ox + i] = c
        MID[oy + j] = ''.join(row)
