const { open } = require('./lab');
const FLOOR = 216;
const EXP = {
  // 1) 땅에서 1-2 반복
  groundLoop: async L => { await L.spawn('c', 70, FLOOR - 7); await L.place(52, 200); await L.step(2);
    for (let i = 0; i < 90; i++) { if (i % 8 === 0) await L.tap('KeyJ'); else await L.step(1); } },
  // 1b) 1-2 반복하면서 앞으로 계속 걷기
  walkLoop: async L => { await L.spawn('c', 70, FLOOR - 7); await L.place(52, 200); await L.step(2); await L.down('KeyD');
    for (let i = 0; i < 90; i++) { if (i % 8 === 0) await L.tap('KeyJ'); else await L.step(1); } await L.up('KeyD'); },
  // 2) 던지기 → 끌려가기 → 튕겨 오를 때 공중 베기
  throwPullAir: async L => { await L.spawn('c', 120, FLOOR - 7); await L.place(40, 200); await L.step(2);
    await L.aim(125, FLOOR - 4); await L.rclick(); await L.until(s => s.axe !== 'fly'); await L.rclick();
    for (let i = 0; i < 40; i++) { const s = await L.st(); if (!s.P.pull) break; await L.step(1); }
    await L.tap('KeyJ'); await L.step(40); },
  // 3) 2타 띄우기 → 점프 → 공중 1-2
  launchJuggle: async L => { await L.spawn('c', 64, FLOOR - 7); await L.place(52, 200); await L.step(2);
    await L.tap('KeyJ'); await L.step(13); await L.down('Space'); await L.step(4); await L.tap('KeyJ'); await L.step(12); await L.up('Space'); await L.tap('KeyJ'); await L.step(40); },
  // 4) 점프 → 머리 위에서 내려찍기 → 착지 1-2
  slamThenCombo: async L => { await L.spawn('c', 66, FLOOR - 7); await L.place(52, 200); await L.step(2);
    await L.down('Space'); await L.step(14); await L.up('Space'); await L.down('KeyS'); await L.tap('KeyJ'); await L.up('KeyS');
    for (let i = 0; i < 40; i++) { const s = await L.st(); if (s.P.ground) break; await L.step(1); }
    await L.tap('KeyJ'); await L.step(10); await L.tap('KeyJ'); await L.step(30); },
  // 5) 끌려가기 → 튕긴 뒤 공중 점프(코요테) → 내려찍기
  pullJumpSlam: async L => { await L.spawn('c', 120, FLOOR - 7); await L.place(40, 200); await L.step(2);
    await L.aim(125, FLOOR - 4); await L.rclick(); await L.until(s => s.axe !== 'fly'); await L.rclick();
    for (let i = 0; i < 40; i++) { const s = await L.st(); if (!s.P.pull) break; await L.step(1); }
    await L.tap('Space', 6); await L.step(8); await L.down('KeyS'); await L.tap('KeyJ'); await L.up('KeyS'); await L.step(40); },
  // 6) 드론: 던지기 + 끌려가기
  droneThrowPull: async L => { await L.spawn('d', 110, 150); await L.place(40, 200); await L.step(2);
    await L.aim(114, 153); await L.rclick(); await L.until(s => s.axe !== 'fly'); await L.rclick(); await L.step(40); },
  // 7) 공중 1-2 반복으로 떠 있기
  airHover: async L => { await L.spawn('d', 70, 160); await L.place(52, 200); await L.step(2);
    await L.down('Space'); await L.step(12); await L.up('Space');
    for (let i = 0; i < 70; i++) { if (i % 8 === 0) await L.tap('KeyJ'); else await L.step(1); } },
  // 8) 부메랑: 적 뒤 벽에 던져 박고, 회수하면서 지나가며 맞히기
  boomerang: async L => { await L.spawn('c', 100, FLOOR - 7); await L.place(40, 200); await L.step(2);
    await L.aim(150, 150); await L.rclick(); await L.until(s => s.axe !== 'fly'); await L.tap('KeyJ'); await L.step(40); },
  // 9) 내려찍기 충격파로 띄우고 바로 1-2
  slamLaunch: async L => { await L.spawn('c', 76, FLOOR - 7); await L.place(52, 200); await L.step(2);
    await L.down('Space'); await L.step(10); await L.up('Space'); await L.down('KeyS'); await L.tap('KeyJ'); await L.up('KeyS');
    for (let i = 0; i < 40; i++) { const s = await L.st(); if (s.P.ground) break; await L.step(1); }
    await L.tap('KeyJ'); await L.step(10); await L.tap('KeyJ'); await L.step(30); },
};

Object.assign(EXP, {
  // 10) 1-2 → 밀려난 적에게 던지기 → 끌려가기
  comboThrowPull: async L => { await L.spawn('c', 66, FLOOR - 7); await L.place(52, 200); await L.step(2);
    await L.tap('KeyJ'); await L.step(22); const s = await L.st(); const c = s.en.find(e => e.k === 'c');
    await L.aim(c.x + 5, c.y + 3); await L.rclick(); await L.until(s => s.axe !== 'fly'); await L.rclick(); await L.until(s => !s.P.pull); await L.tap('KeyJ'); await L.step(30); },
  // 11) 던져 박고 바로 회수(돌아오는 도끼가 한 번 더 맞힘)
  throwRecall: async L => { await L.spawn('c', 110, FLOOR - 7); await L.place(40, 200); await L.step(2);
    await L.aim(115, FLOOR - 4); await L.rclick(); await L.until(s => s.axe !== 'fly'); await L.tap('KeyJ'); await L.step(40); },
  // 12) 공중의 드론에게 끌려가서 튕긴 뒤 공중 1-2
  dronePullAir: async L => { await L.spawn('d', 110, 150); await L.place(40, 200); await L.step(2);
    await L.aim(114, 153); await L.rclick(); await L.until(s => s.axe !== 'fly'); await L.rclick(); await L.until(s => !s.P.pull); await L.tap('KeyJ'); await L.step(30); },
  // 13) 점프해서 내려오며 공중 1-2 → 착지 1-2
  jumpInCombo: async L => { await L.spawn('c', 76, FLOOR - 7); await L.place(40, 200); await L.step(2);
    await L.down('KeyD'); await L.down('Space'); await L.step(10); await L.up('Space'); await L.step(4); await L.up('KeyD'); await L.tap('KeyJ'); await L.until(s => s.P.ground); await L.tap('KeyJ'); await L.step(30); },
});

const throwAt = async (L, pick) => { const s = await L.st(); const c = s.en.find(pick || (e => e.k !== 'dummy')); await L.aim(c.x + 5, c.y + 3); await L.rclick(); return L.until(s => s.axe !== 'fly'); };
Object.assign(EXP, {
  throwRecall2: async L => { await L.spawn('c', 110, FLOOR - 7); await L.place(40, 200); await L.step(2);
    for (let k = 0; k < 2; k++) { await throwAt(L); await L.tap('KeyJ'); await L.until(s => s.axe === 'hand', 80); } await L.step(5); },
  comboThrowRecall: async L => { await L.spawn('c', 66, FLOOR - 7); await L.place(52, 200); await L.step(2);
    await L.tap('KeyJ'); await L.step(22); await throwAt(L); await L.tap('KeyJ'); await L.until(s => s.axe === 'hand', 80); await L.step(5); },
  dronePull2: async L => { await L.spawn('d', 110, 150); await L.place(40, 200); await L.step(2);
    await throwAt(L); await L.rclick(); await L.until(s => !s.P.pull, 80); await L.step(30); },
  // 벽에 던져 박고 끌려가다 점프로 끊기(새총)
  slingshot: async L => { await L.place(40, 200); await L.step(2); await L.aim(150, 140); await L.rclick(); await L.until(s => s.axe !== 'fly', 80);
    await L.rclick(); await L.step(14); await L.tap('Space', 3); await L.step(50); },
  normalJump: async L => { await L.place(40, 200); await L.step(2); await L.down('KeyD'); await L.tap('Space', 16); await L.step(50); await L.up('KeyD'); },
});
Object.assign(EXP, {
  // 갑각충에게 점프해 공중에서 계속 베기
  airChainCrawler: async L => { await L.spawn('c', 70, FLOOR - 7); await L.place(48, 200); await L.step(2);
    await L.down('Space'); await L.step(8); await L.up('Space');
    for (let i = 0; i < 80; i++) { if (i % 8 === 0) await L.tap('KeyJ'); else await L.step(1); } },
});
Object.assign(EXP, {
  // 땅 1·2타로 띄우고(2타) → 바로 점프해서 공중 1·2타
  launchChase: async L => { await L.spawn('c', 66, FLOOR - 7); await L.place(50, 200); await L.step(2);
    await L.tap('KeyJ'); await L.until(s => s.P.atk && s.P.atk.s === 2 && s.P.atk.t > 9, 40);
    await L.down('KeyD'); await L.tap('Space', 3); await L.step(2); await L.tap('KeyJ'); await L.up('KeyD'); await L.step(40); },
});
(async () => {
  const names = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(EXP);
  for (const n of names) {
    const L = await open(); await L.start();
    await L.p.evaluate(() => { const d = __G.enemies.find(e => e.k === 'dummy'); d.x = 175; });
    await L.dlog();
    let ph = 5, ys = [], xs = [];
    L.onFrame = async () => { const s = await L.st(); ph = s.P.hp; ys.push(s.P.y); xs.push(s.P.x); };
    const f0 = await L.p.evaluate(() => __G.frame);
    await EXP[n](L);
    const log = (await L.dlog()).filter(d => d.k !== 'dummy');
    const kill = log.find(d => d.hp <= 0);
    console.log(n.padEnd(16), log.map(d => `${d.f - f0}f ${d.src} ${d.dmg}→${d.hp}`).join(' | ') || '(no hit)', kill ? `  ★KILL @${kill.f - f0}f` : '', ph < 5 ? `  (피격 ${5 - ph})` : '', '| 높이', (200 - Math.min(...ys)).toFixed(0), 'x', Math.min(...xs).toFixed(0) + '→' + Math.max(...xs).toFixed(0));
    await L.close();
  }
})();
