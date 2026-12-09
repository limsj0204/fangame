// 미끄러지기 확인: 거리, 크롤러 통과(무적), 미끄러져 점프 거리, 미끄러지다 공격
const { open } = require('./lab');
const FLOOR = 216;
const runs = {
  거리: async L => { await L.place(30, 200); await L.step(10); const x0 = (await L.st()).P.x; await L.tap('ShiftLeft'); let n = 0; while (await L.p.evaluate(() => !!__G.P.slide) && n < 60) { await L.step(1); n++; } const s = await L.st(); return `미끄러진 거리 ${(s.P.x - x0).toFixed(0)} (${n}프레임), 끝난 뒤 키 ${await L.p.evaluate(() => __G.P.h)}`; },
  달리기비교: async L => { await L.place(30, 200); await L.step(10); const x0 = (await L.st()).P.x; await L.down('KeyD'); await L.step(24); await L.up('KeyD'); await L.step(5); return `같은 시간 달리기 ${((await L.st()).P.x - x0).toFixed(0)}`; },
  크롤러통과: async L => { await L.clear(); await L.spawn('c', 62, FLOOR - 7); await L.p.evaluate(() => { const e = __G.enemies.find(e => e.k === 'c'); e.vx = -.3; }); await L.place(40, 200); await L.step(5);
    await L.down('KeyD'); await L.tap('ShiftLeft'); await L.step(30); await L.up('KeyD'); const s = await L.st(); const c = s.en.find(e => e.k === 'c'); return `체력 ${s.P.hp}/5, 플레이어 x ${s.P.x.toFixed(0)} 크롤러 x ${c && c.x.toFixed(0)}`; },
  미끄러져점프: async L => { await L.place(30, 200); await L.step(10); const x0 = (await L.st()).P.x; await L.down('KeyD'); await L.tap('ShiftLeft'); await L.step(4); await L.down('Space'); await L.until(s => s.P.ground && s.P.vy === 0 && s.P.y < 199.9 === false, 3); await L.step(3);
    await L.until(s => s.P.ground, 90); await L.up('Space'); await L.up('KeyD'); return `미끄러져 점프 착지 x +${((await L.st()).P.x - x0).toFixed(0)}`; },
  그냥점프: async L => { await L.place(30, 200); await L.step(10); const x0 = (await L.st()).P.x; await L.down('KeyD'); await L.step(4); await L.down('Space'); await L.step(3); await L.until(s => s.P.ground, 90); await L.up('Space'); await L.up('KeyD'); return `달려서 점프 착지 x +${((await L.st()).P.x - x0).toFixed(0)}`; },
  미끄러져공격: async L => { await L.clear(); await L.spawn('c', 80, FLOOR - 7); await L.place(40, 200); await L.step(5); await L.dlog(); await L.tap('ShiftLeft'); await L.step(5); await L.tap('KeyJ'); await L.step(30);
    return (await L.dlog()).filter(d => d.k === 'c').map(d => `${d.src} ${d.dmg}→${d.hp}`).join(', ') || '안 맞음'; },
  S점프: async L => { await L.place(30, 200); await L.step(10); await L.down('KeyS'); await L.tap('Space'); await L.step(2); const s = await L.st(); await L.up('KeyS'); return `땅에서 S+점프 → 미끄러지기 ${!!(await L.p.evaluate(() => __G.P.slide))}, vy ${s.P.vy}`; },
};
(async () => {
  for (const [k, f] of Object.entries(runs)) { const L = await open(); const errs = []; L.p.on('pageerror', e => errs.push(e.message)); await L.start(); console.log(k.padEnd(8), await f(L), errs.join(';')); await L.close(); }
})();
