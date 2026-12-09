const { open } = require('./lab');
(async () => {
  const L = await open(); await L.start(); await L.tap('Digit4'); await L.step(130);
  const d = (await L.st()).en.find(e => e.k === 'dummy');
  await L.place(d.x - 70, 200); await L.step(5); await L.aim(d.x + 4, d.y + 7);
  await L.tap('KeyJ');
  const s = await L.p.evaluate(() => ({ x: (__G.P.x - __G.cam.x) * 6, y: (__G.P.y - __G.cam.y) * 6 }));
  for (let i = 1; i <= 24; i++) { await L.step(1); if ([5, 8, 12, 16, 20].includes(i)) await L.p.screenshot({ path: '/tmp/claude-0/s/911643975442/scratchpad/wv' + i + '.png', clip: { x: s.x - 120, y: s.y - 160, width: 640, height: 260 } }); }
  await L.close();
})();
