// 허수아비(안 움직임)에게 3초 동안 넣는 피해: 던지기+회수 반복 vs 근접 1·2타
const { open } = require('./lab');
const T = 180;
(async () => {
  const cfgs = [['없음', null], ['던진 뒤 0.5초', { mode: 'throw', f: 30 }], ['던진 뒤 0.75초', { mode: 'throw', f: 45 }], ['던진 뒤 1초', { mode: 'throw', f: 60 }],
    ['돌아온 뒤 0.25초', { mode: 'catch', f: 15 }], ['돌아온 뒤 0.5초', { mode: 'catch', f: 30 }], ['돌아온 뒤 0.75초', { mode: 'catch', f: 45 }]];
  const run = async (cd, dist, melee) => {
    const L = await open({ page: 'game_cd.html' }); await L.start();
    await L.p.evaluate(cd => { window.__CD = cd; }, cd);
    const d = (await L.st()).en.find(e => e.k === 'dummy');
    await L.place(d.x - dist, 200); await L.step(2); await L.dlog();
    for (let i = 0; i < T; ) {
      const s = await L.st();
      if (melee) { await L.tap('KeyJ'); await L.step(7); i += 8; continue; }
      if (s.axe === 'hand') { await L.aim(d.x + 4, d.y + 6); await L.p.mouse.down({ button: 'right' }); await L.step(1); await L.p.mouse.up({ button: 'right' }); }
      else if (s.axe === 'stuckE') await L.tap('KeyJ');
      else await L.step(1);
      i++;
    }
    const log = (await L.dlog()).filter(x => x.k === 'dummy');
    await L.close();
    return log.reduce((a, x) => a + x.dmg, 0) / (T / 60);
  };
  console.log('근접 1·2타 반복         ', (await run(null, 12, true)).toFixed(1), '/초');
  for (const [name, cd] of cfgs) {
    const r = []; for (const dist of [30, 60, 100]) r.push((await run(cd, dist)).toFixed(1));
    console.log(('던지기+회수, ' + name).padEnd(22), '거리30/60/100 →', r.join(' / '), '/초');
  }
})();
