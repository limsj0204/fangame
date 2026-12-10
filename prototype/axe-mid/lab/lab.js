// 프레임 단위 조작 실험실: 가짜 시계로 60fps 를 한 프레임씩 돌린다
const { chromium } = require('playwright');
const FR = 1000 / 60;
async function open(opts = {}) {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1152, height: 672 }, ...(opts.video ? { recordVideo: { dir: opts.video, size: { width: 1152, height: 672 } } } : {}) });
  const p = await ctx.newPage();
  await p.clock.install();
  await p.goto('file://' + __dirname + '/' + (opts.page || 'game.html') + (opts.run ? '' : '?train'));
  await p.addStyleTag({ content: 'h1,.sub,.tune,.info,.note,.pad{display:none!important}.wrap{padding:0!important;max-width:none!important}.screen{padding:0!important;border:0!important;box-shadow:none!important}canvas{width:1152px!important;height:auto!important}body{overflow:hidden}' });
  await p.clock.runFor(500);
  await p.evaluate(() => { const s = document.getElementById('spd'); });
  const L = { b, ctx, p, log: [] };
  // 실험 좌표는 예전 방(훈련실 바닥 y=216) 기준. 방이 커져 바닥이 내려간 만큼 DY 를 더하고 빼서 그대로 씀
  L.DY = await p.evaluate(() => (__G.RH + __G.RH - 1) * __G.T - 216);
  const DY = L.DY;
  L.step = async (n = 1) => { for (let i = 0; i < n; i++) {
    const f0 = await p.evaluate(() => __G.frame); let k = 0;
    while ((await p.evaluate(() => __G.frame)) === f0 && k++ < 40) await p.clock.runFor(4);
    if (L.onFrame) await L.onFrame(); } };
  L.down = k => p.keyboard.down(k); L.up = k => p.keyboard.up(k);
  L.tap = async (k, hold = 1) => { await p.keyboard.down(k); await L.step(hold); await p.keyboard.up(k); };
  L.st = () => p.evaluate(DY => { const g = __G; return { P: { x: +g.P.x.toFixed(1), y: +(g.P.y - DY).toFixed(1), vx: +g.P.vx.toFixed(2), vy: +g.P.vy.toFixed(2), ground: g.P.ground, face: g.P.face, atk: g.P.atk && { s: g.P.atk.stage, t: g.P.atk.t }, slam: g.P.slam, pull: !!g.P.pull, safe: g.P.safe, inv: g.P.inv, hp: g.P.hp, coyote: g.P.coyote }, axe: g.axe.st, cur: g.cur, en: g.enemies.filter(e => e.room === g.cur).map(e => ({ k: e.k, x: +e.x.toFixed(1), y: +(e.y - DY).toFixed(1), hp: e.k === 'dummy' ? e.total : e.hp, stun: e.stun })) }; }, DY);
  // 화면 좌표로 마우스 이동(월드 좌표)
  L.aim = async (wx, wy) => { const s = await p.evaluate(([wx, wy]) => { const k = __G.Z * 1152 / __G.VW; return { x: (wx - __G.cam.x) * k, y: (wy - __G.cam.y) * k }; }, [wx, wy + DY]); await p.mouse.move(s.x, s.y); };
  L.rclick = async () => { await p.mouse.down({ button: 'right' }); await L.step(1); await p.mouse.up({ button: 'right' }); };
  L.start = async () => { await p.mouse.move(1000, 80); await L.tap('KeyX'); await L.step(30); };
  // 테스트용: 현재 방에 적 배치 / 플레이어 위치
  L.spawn = (k, x, y) => p.evaluate(([k, x, y]) => { const g = __G, room = g.cur; g.enemies.push(k === 'c' ? { k, room, x, y, w: 10, h: 7, vx: .5, vy: 0, hp: 80, hit: 0, stun: 0, face: 1 } : { k, room, x, y, w: 9, h: 7, vx: 0, vy: 0, hp: 60, hit: 0, stun: 0, t: 999, ph: 0 }); }, [k, x, y + DY]);
  L.place = (x, y) => p.evaluate(([x, y]) => { __G.P.x = x; __G.P.y = y; __G.P.vx = 0; __G.P.vy = 0; }, [x, y + DY]);
  L.clear = () => p.evaluate(() => { const g = __G; g.enemies.splice(0, g.enemies.length, ...g.enemies.filter(e => e.k === 'dummy')); });
  L.axe = () => p.evaluate(() => __G.axe.st);
  L.until = async (fn, max = 60) => { for (let i = 0; i < max; i++) { if (await fn(await L.st())) return i; await L.step(1); } return -1; };
  L.dlog = () => p.evaluate(() => (window.__log || []).splice(0));
  L.rclick = async () => { await p.mouse.down({ button: 'right' }); await L.step(3); await p.mouse.up({ button: 'right' }); };
  L.close = async () => { const v = L.p.video(); await L.ctx.close(); await L.b.close(); return v && v.path(); };
  return L;
}
module.exports = { open };
