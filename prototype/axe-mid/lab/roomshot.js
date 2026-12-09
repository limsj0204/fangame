const { open } = require('./lab');
(async () => {
  const L = await open(); const errs = []; L.p.on('pageerror', e => errs.push(e.message)); await L.start(); await L.step(5);
  const box = await L.p.evaluate(() => { const r = document.getElementById('cv').getBoundingClientRect(); return { x: r.x, y: r.y, width: r.width, height: r.height }; });
  // [이름, 칸 x, 칸 y(발 아래 칸)] 전역 타일 좌표
  const spots = [['B_left', 30 + 5, 17 + 16], ['B_pillar', 30 + 29, 17 + 7], ['B_right', 30 + 52, 17 + 16], ['C_bottom', 90 + 12, 33], ['C_top', 90 + 24, 16], ['D', 120 + 15, 17]];
  for (const [n, tx, ty] of spots) {
    await L.p.evaluate(([tx, ty]) => { const P = __G.P; P.x = tx * 8; P.y = ty * 8 - 16 - .01; P.vx = P.vy = 0; P.safe = 999; }, [tx, ty]);
    await L.step(60);
    const st = await L.p.evaluate(() => ({ cur: __G.cur, cam: [Math.round(__G.cam.x), Math.round(__G.cam.y)] }));
    await L.p.screenshot({ path: '/tmp/claude-0/s/911643975442/scratchpad/room_' + n + '.png', clip: box });
    console.log(n, JSON.stringify(st));
  }
  console.log(errs.join(';') || '오류 없음');
  await L.close();
})();
