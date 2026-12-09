// 공격하면서 앞으로 걸을 때 평균 속도(무기별), 공격 없이 걸을 때와 비교
const { open } = require('./lab');
(async () => {
  const L = await open(); await L.start();
  for (let w = 0; w < 4; w++) {
    await L.tap('Digit' + (w + 1)); await L.place(20, 200); await L.step(10); await L.clear();
    const x0 = (await L.st()).P.x; await L.down('KeyD');
    for (let i = 0; i < 60; i += 2) { await L.tap('KeyJ'); await L.step(1); }
    await L.up('KeyD'); const x1 = (await L.st()).P.x;
    console.log(['선원', '손', '대', '마법'][w] + '도끼 공격하며 걷기', ((x1 - x0) / 60).toFixed(2), '/프레임 (그냥 걷기 1.70)');
    await L.step(30);
  }
  await L.close();
})();
