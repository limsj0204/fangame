const { open } = require('./lab');
(async () => { const L = await open(); await L.start(); await L.place(40, 200); await L.step(10);
  const s = await L.p.evaluate(() => ({ x: (__G.P.x - __G.cam.x) * 6, y: (__G.P.y - __G.cam.y) * 6 }));
  await L.down('KeyD'); await L.tap('ShiftLeft'); await L.step(9); await L.up('KeyD');
  await L.p.screenshot({ path: '/tmp/claude-0/s/911643975442/scratchpad/slide.png', clip: { x: s.x - 60, y: s.y - 100, width: 640, height: 220 } }); await L.close(); })();
