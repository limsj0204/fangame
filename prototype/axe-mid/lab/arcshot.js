// 휘두름 잔상과 판정 상자를 프레임별로 찍어 확인
const { open } = require('./lab');
const fs = require('fs');
(async () => {
  const L = await open(); await L.start();
  await L.p.evaluate(() => { __G.enemies.find(e => e.k === 'dummy').x = 175; });
  await L.place(60, 200); await L.step(4);
  const out = [];
  await L.down('KeyJ'); await L.step(1); await L.up('KeyJ');
  for (let i = 0; i < 26; i++) {
    const info = await L.p.evaluate(() => ({ P: { x: __G.P.x, y: __G.P.y, w: __G.P.w, h: __G.P.h, face: __G.P.face, atk: __G.P.atk && { s: __G.P.atk.stage, t: __G.P.atk.t } }, cam: { x: __G.cam.x, y: __G.cam.y } }));
    const png = await L.p.evaluate(() => document.querySelector('canvas').toDataURL('image/png'));
    fs.writeFileSync(`/tmp/claude-0/s/911643975442/scratchpad/arc_${i}.png`, Buffer.from(png.split(',')[1], 'base64'));
    out.push(info); await L.step(1);
  }
  fs.writeFileSync('/tmp/claude-0/s/911643975442/scratchpad/arc.json', JSON.stringify(out));
  await L.close();
})();
