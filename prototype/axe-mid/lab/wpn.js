// 기본 도끼 4종: 허수아비에게 3초 연타 피해(초당) + 크롤러 처치 시간 + 휘두름 장면 캡처
const { open } = require('./lab');
const FLOOR = 216, T = 180, OUT = process.argv[2] || '/tmp';
(async () => {
  const names = ['선원 도끼', '양손도끼', '대도끼', '마법도끼'];
  for (let w = 0; w < 4; w++) {
    const L = await open(); const errs = []; L.p.on('pageerror', e => errs.push(e.message));
    await L.start(); await L.tap('Digit' + (w + 1)); await L.step(2);
    const d = (await L.st()).en.find(e => e.k === 'dummy');
    const dist = w === 3 ? 60 : 12;
    await L.place(d.x - dist, 200); await L.step(2); await L.aim(d.x + 4, d.y + 7); await L.dlog();
    for (let i = 0; i < T; i += 2) { await L.tap('KeyJ'); await L.step(1); }
    const log = (await L.dlog()).filter(x => x.k === 'dummy');
    const dps = log.reduce((a, x) => a + x.dmg, 0) / (T / 60);
    // 크롤러 처치
    await L.tap('KeyR'); await L.step(3); await L.tap('Digit' + (w + 1)); await L.clear();
    await L.spawn('c', 70, FLOOR - 7); await L.place(70 - (w === 3 ? 60 : 16), 200); await L.step(2); await L.aim(75, FLOOR - 4); await L.dlog();
    let kill = -1;
    for (let i = 0; i < 240; i += 2) { await L.aim(...await L.p.evaluate(() => { const e = __G.enemies.find(e => e.k === 'c'); return e ? [e.x + 5, e.y + 3] : [0, 0]; })); await L.tap('KeyJ'); await L.step(1);
      if (!(await L.st()).en.some(e => e.k === 'c')) { kill = i + 2; break; } }
    // 캡처: 허수아비 앞에서 한 번 눌러 판정 순간
    await L.tap('KeyR'); await L.step(3); await L.tap('Digit' + (w + 1)); await L.place(d.x - dist, 200); await L.step(20); await L.aim(d.x + 4, d.y + 7);
    const shots = [];
    await L.tap('KeyJ');
    for (let i = 0; i < 40; i++) { await L.step(1); const s = await L.st(); if (s.P.atk && [3, 6, 12, 15, 17].includes(s.P.atk.t)) shots.push(i); if ([5, 16, 18].includes(i)) await L.p.screenshot({ path: `${OUT}/w${w}_${i}.png`, clip: { x: 0, y: 900 - 672 - 228 + 0, width: 1152, height: 672 } }).catch(() => {}); }
    console.log(names[w].padEnd(6), '허수아비', dps.toFixed(1), '/초', '| 크롤러(8) 처치', kill < 0 ? '실패' : (kill / 60).toFixed(2) + '초', errs.length ? '오류:' + errs.join(';') : '');
    await L.close();
  }
})();
