// 달리기 감각: 정지에서 D 를 누르고 있을 때 프레임별 속도, 떼고 멈출 때까지 미끄러진 거리
const { open } = require('./lab');
(async () => {
  const L = await open(); await L.start();
  await L.place(30, 200); await L.step(10);
  const vs = []; await L.down('KeyD');
  for (let i = 0; i < 12; i++) { await L.step(1); vs.push((await L.st()).P.vx); }
  await L.step(20); const top = (await L.st()).P.vx; await L.up('KeyD');
  const x0 = (await L.st()).P.x; let n = 0;
  while (Math.abs((await L.st()).P.vx) > .05 && n < 60) { await L.step(1); n++; }
  const slide = (await L.st()).P.x - x0;
  const reach = vs.findIndex(v => v >= top * .95) + 1;
  console.log('최고 속도', top.toFixed(2), '| 최고 속도 95%까지', reach, '프레임 | 멈출 때까지', n, '프레임,', slide.toFixed(1), '미끄러짐 | 속도', vs.map(v => v.toFixed(2)).join(' '));
  await L.close();
})();
