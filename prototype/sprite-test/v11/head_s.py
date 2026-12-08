# v11 머리·몸통 손그림 (원본 v10 의 2/3 크기)
HEAD_S = [
"..........ooooo",
"........ooWWWWWoo",
"......ooWWWWWWkYkoo",
".....oWWWWWWWkYYYkWo",
"....oWWWWWWWWkkYkkWWo",
"....owWWWWWWWYkYkYWWwo",
"....ovwWWWWWWWWWWWWWwvo",
".....ovvwwwwwwwwwwwwvvo",
"..oo..oWWWWokkkkkoWWo..oo",
".okdo.oWWokYkkkkkYkko.odko",
".oko.kkoooooooooooooookk.oko",
".odoo.oHHHHLHHHHHHLHHo.oodo",
"okdo..oGhHhHHGHHHGHhGo..odko",
".oko..oGhHGooSSGGoShGo..oko",
".oWWo.oTGhsBWssssBWsGo.oWWo",
".orro.oTGhsbPssssPbsGo.orro",
".oWWo.oTGhsCcssssCcsGo.oWWo",
".oHHo.oTGhppssmsssphGo.oHHo",
".oooo.oTGhoSssssssohGo.oooo",
"......oTGhhooookknoohGo",
]
# 원본 머리 원점(0,0) → 작은 머리 격자: 원본 x 0 ≈ 작은 머리 열 2.2, 행 0.3
HEAD_DX, HEAD_DY = -2, 0
EYES_S = (11, 17)    # 가까운 눈, 먼 눈 열 (2칸 폭)
EYE_Y = 14           # 눈 윗줄
MOUTH_S = 14
TORSO_S = [
"okhhkkkno",
"okkkhhkdo",
"okkkkkkko",
"ovWWWWdWo",
"okkWWWWWo",
"oskkWWWWo",
"ossokWWWo",
]
TORSO_X, TORSO_Y = 9 + 15 - 0, 20 + 7 - 0   # 칸 좌표(bx=by=0)
