// 두 해상도에서 같은 장면(훈련실 시작, 화물칸 진입) 캡처
const { open } = require('./lab');
(async () => {
  for (const [q, tag] of [['', '384'], ['?res=480', '480']]) {
    const L = await open({ page: 'game.html' + q }); await L.start(); await L.step(20);
    const box = await L.p.evaluate(() => { const r = document.getElementById('cv').getBoundingClientRect(); return { x: r.x, y: r.y, width: r.width, height: r.height }; });
    await L.p.screenshot({ path: '/tmp/claude-0/s/911643975442/scratchpad/res' + tag + '_A.png', clip: box });
    await L.down('KeyD'); await L.step(150); await L.up('KeyD'); await L.step(40);
    await L.p.screenshot({ path: '/tmp/claude-0/s/911643975442/scratchpad/res' + tag + '_B.png', clip: box });
    console.log(tag, box.width + 'x' + box.height, await L.p.evaluate(() => __G.cur));
    await L.close();
  }
})();
