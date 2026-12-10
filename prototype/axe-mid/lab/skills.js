// 도끼별 우클릭: 크롤러에게 써서 피해·이동·무적·쿨타임 확인
const { open } = require('./lab');
const FLOOR = 216;
(async () => {
  const cases = [
    ['손도끼 질주 베기', 2, async L => { await L.aim(140, FLOOR - 8); await L.rclick(); await L.step(30); }],
    ['대도끼 땅 내려찍기', 3, async L => { await L.aim(140, FLOOR - 8); await L.rclick(); await L.step(60); }],
    ['대도끼 공중 내려찍기', 3, async L => { await L.down('Space'); await L.step(12); await L.up('Space'); await L.rclick(); await L.step(50); }],
    ['마법도끼 점멸', 4, async L => { await L.aim(97, FLOOR - 8); await L.rclick(); await L.step(30); }],
  ];
  for (const [name, w, act] of cases) {
    const L = await open(); const errs = []; L.p.on('pageerror', e => errs.push(e.message));
    await L.start(); await L.tap('Digit' + w); await L.clear();
    await L.spawn('c', 90, FLOOR - 7); await L.p.evaluate(() => { const e = __G.enemies.find(e => e.k === 'c'); e.vx = 0; e.stun = 999; });
    await L.place(60, 200); await L.step(3); await L.dlog();
    const x0 = (await L.st()).P.x;
    await act(L);
    const s = await L.st(); const cd0 = await L.p.evaluate(() => __G.P.skCd);
    const log = (await L.dlog()).filter(d => d.k === 'c').map(d => `${d.src} ${d.dmg}`);
    // 쿨타임 중 다시 누르면 안 나가야 함
    await L.rclick(); const again = await L.p.evaluate(() => !!(__G.P.dash || __G.P.slam || __G.P.slamHop));
    console.log(name.padEnd(10), '피해', log.join(', ') || '없음', '| 이동', (s.P.x - x0).toFixed(0), '| 체력', s.P.hp, '| 남은 쿨', cd0, '| 쿨 중 재사용', again ? '나감(문제)' : '안 나감', errs.join(';'));
    await L.close();
  }
})();
