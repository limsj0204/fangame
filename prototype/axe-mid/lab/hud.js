const { open } = require('./lab');
(async () => { const L = await open(); await L.start(); await L.tap('Digit3'); await L.step(20); await L.p.screenshot({ path: '/tmp/claude-0/s/911643975442/scratchpad/hud.png', clip: {x:0,y:0,width:700,height:420} }); await L.close(); })();
