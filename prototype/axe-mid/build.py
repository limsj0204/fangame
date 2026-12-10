# src.html + 스프라이트 시트(v11) → index.html (이미지를 data URL로 넣은 단일 파일)
import base64, json, os
here = os.path.dirname(os.path.abspath(__file__))
v11 = os.path.join(here, '..', 'sprite-test', 'v11')
b64 = lambda p: 'data:image/png;base64,' + base64.b64encode(open(p, 'rb').read()).decode()
s = open(os.path.join(here, 'src.html')).read()
meta = json.load(open(os.path.join(v11, 'sheet.json')))
s = s.replace('__META__', json.dumps(meta, separators=(',', ':'))).replace('__SHEET__', b64(os.path.join(v11, 'sheet.png'))).replace('__AXE__', b64(os.path.join(v11, 'axe.png')))
# 챕터 몬스터·보스·함정(chapters.js) 끼워 넣기
s = s.replace('/*CHAPTERS*/', open(os.path.join(here, 'chapters.js')).read())
# 몬스터 그림 아틀라스(assets/mob: GPT 시트 → mobpix.py)
mob = os.path.join(here, 'assets', 'mob')
s = s.replace('__MOBMETA__', open(os.path.join(mob, 'mobs.json')).read()).replace('__MOBS__', b64(os.path.join(mob, 'mobs.png')))
# 오프닝 컷신·배경음악(intro.js) + 컷신 그림(assets/cut/p1~p6)
s = s.replace('/*INTRO*/', open(os.path.join(here, 'intro.js')).read())
cuts = ['p1_ship', 'p2_bridge', 'p3_fuel', 'p4_alarm', 'p5_axe', 'p6_depart']
s = s.replace('__CUTS__', json.dumps([b64(os.path.join(here, 'assets', 'cut', c + '.png')) for c in cuts]))
open(os.path.join(here, 'index.html'), 'w').write(s)
print('index.html', len(s))
