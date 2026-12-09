# 실험용 game.html 만들기: index.html 에 피해 기록(window.__log)과 프레임 번호 창구를 붙인다
import os
H = os.path.dirname(os.path.abspath(__file__))
s = open(os.path.join(H, '..', 'index.html')).read()
a = "function damage(e, dmg, kx, ky, big) {"
s = s.replace(a, a + """
  { const st = new Error().stack; let src = st.includes('updateAxe') ? 'axe-' + axe.st : st.includes('pullHit') ? 'pull' : P.slamRec === 10 ? 'shock' : P.slam ? 'slam' : P.atk ? 'swing' + P.atk.stage + (P.ground ? '' : '-air') : '?';
    if (e.hp > 0) (window.__log = window.__log || []).push({f: frame, k: e.k, dmg, src, hp: e.k === 'dummy' ? 0 : e.hp - dmg}); }""")
s = s.replace("window.__G = {", "window.__G = {get frame() { return frame; }, ")
open(os.path.join(H, 'game.html'), 'w').write(s)
