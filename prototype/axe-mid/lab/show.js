const { open } = require('./lab');
const FLOOR = 216;
const ex = require('fs').readFileSync('ex.js', 'utf8');
(async () => {
  const L = await open(); await L.start();
  const fs = require('fs'); fs.rmSync(__dirname + '/fr', { recursive: true, force: true }); fs.mkdirSync(__dirname + '/fr');
  let n = 0, caption = '', capOn = false; const caps = [];
  L.onFrame = async () => { if (!capOn) return; const f = await L.p.evaluate(() => __G.frame); if (f % 2) return;
    const d = await L.p.evaluate(() => document.querySelector('canvas').toDataURL('image/png'));
    fs.writeFileSync(`${__dirname}/fr/${String(n).padStart(5, '0')}.png`, Buffer.from(d.split(',')[1], 'base64')); caps.push(caption); n++; };
  const cap = async t => { caption = t; capOn = true; };
  const reset = async () => { capOn = false; await L.tap('KeyR'); await L.step(2); await L.p.evaluate(() => { __G.enemies.find(e => e.k === 'dummy').x = 175; }); };
  const throwAt = async () => { const s = await L.st(); const c = s.en.find(e => e.k !== 'dummy'); await L.aim(c.x + 5, c.y + 3); await L.rclick(); return L.until(s => s.axe !== 'fly'); };
  const f0 = await L.p.evaluate(() => __G.frame), t0 = Date.now();
  // 1
  await reset(); await cap('① 던지기 → 끌려가기 → 튕기며 베기'); await L.spawn('c', 120, FLOOR - 7); await L.place(40, 200); await L.step(40);
  await throwAt(); await L.rclick(); await L.until(s => !s.P.pull, 80); await L.tap('KeyJ'); await L.step(70);
  // 2
  await reset(); await cap('② 1·2타로 밀어내고 → 던져서 끌어치기'); await L.spawn('c', 66, FLOOR - 7); await L.place(52, 200); await L.step(40);
  await L.tap('KeyJ'); await L.step(22); await throwAt(); await L.rclick(); await L.step(70);
  // 3
  await reset(); await cap('③ 점프 → 머리 위 내려찍기 → 착지 1·2타'); await L.spawn('c', 66, FLOOR - 7); await L.place(52, 200); await L.step(40);
  await L.down('Space'); await L.step(14); await L.up('Space'); await L.down('KeyS'); await L.tap('KeyJ'); await L.up('KeyS');
  await L.until(s => s.P.ground); await L.tap('KeyJ'); await L.step(10); await L.tap('KeyJ'); await L.step(70);
  // 4
  await reset(); await cap('④ 드론 낚기: 던지기 → 끌려가기'); await L.spawn('d', 110, 150); await L.place(40, 200); await L.step(40);
  await throwAt(); await L.rclick(); await L.step(80);
  // 5
  await reset(); await cap('⑤ 던지고 바로 회수 ×2 (원거리)'); await L.spawn('c', 120, FLOOR - 7); await L.place(40, 200); await L.step(40);
  for (let k = 0; k < 2; k++) { await throwAt(); await L.tap('KeyJ'); await L.until(s => s.axe === 'hand', 80); await L.step(6); } await L.step(60);
  // 6
  await reset(); await cap('⑥ 새총: 벽에 박고 끌려가다 점프'); await L.place(40, 200); await L.step(40); await L.aim(150, 140); await L.rclick(); await L.until(s => s.axe !== 'fly', 80);
  await L.rclick(); await L.step(14); await L.tap('Space', 3); await L.step(80);
  const frames = (await L.p.evaluate(() => __G.frame)) - f0, secs = (Date.now() - t0) / 1000;
  fs.writeFileSync(__dirname + '/fr/caps.json', JSON.stringify(caps)); await L.close(); console.log(n, frames, secs);
})();
