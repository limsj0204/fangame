// ======================= 챕터 몬스터 · 보스 · 함정 (build.py 가 src.html 의 /*CHAPTERS*/ 자리에 넣음) =======================
// 몬스터 글자(맵 자리 → spawn)
//   2챕터 기관 구역(연료가 끊겨 폭주한 정비 로봇): b 꼬마 정비봇 · w 용접 로봇 · t 경비 포탑 · y 집게 크레인(천장) · p 수리 도크(정비봇을 내보냄)
//   3챕터 함교 구역(고향을 공격한 침입자): v 침입자 병사 · i 방패병 · l 저격병 · x 그림자 암살자 · s 차원문(병사를 불러냄)
//   보스(맵의 B): Q 철갑 모체(1챕터) · M 폭주 기관 수호기(2챕터) · K 침입자 사령관(3챕터)
// 함정(맵 글자): V 증기 분출구 · L 레이저 격벽 · < > 컨베이어 벨트(바닥 타일). 함정은 방을 정리하면 꺼짐
const BOSS_K = ['Q', 'M', 'K'];
const BOSS_NAME = {Q: '철갑 모체', M: '폭주 기관 수호기', K: '침입자 사령관'};
const MOB_CELLS = {b: 2, w: 4, t: 4, y: 3, p: 5, v: 3, i: 5, l: 4, x: 4, s: 6, Q: 20, M: 20, K: 20, egg: 0, kc: 0};
const NO_KB = new Set(['t', 'p', 's', 'y', 'Q', 'M', 'K', 'egg']);   // 맞아도 안 밀림
const OL = '#0a0c0e';   // 그림 테두리(맞아서 하얗게 번쩍일 때도 남김)
let haz = [];           // 예고 뒤 터지는 공격: beam(사각 빛줄기) · ray(기울어진 빛줄기) · blast(둥근 폭발) · rock(낙석)
let traps = [];         // 맵에 박힌 함정: V 증기 · L 레이저 격벽
const CONV = .55;       // 컨베이어가 미는 속도

// ---------- 도우미 ----------
function pen(x, y, W, flip, over) {   // (px, py): 그림 칸(월드 0.5). flip 이면 좌우 뒤집음
  x = Math.round(x * 2) / 2; y = Math.round(y * 2) / 2;
  return (px, py, w, h, c) => { ctx.fillStyle = over && c !== OL ? over : c; ctx.fillRect(x + (flip ? W - px - w : px) / 2, y + py / 2, w / 2, h / 2); };
}
function ell(cx, cy, rx, ry, c) {   // 도트 타원(0.5 줄 단위)
  ctx.fillStyle = c;
  for (let y = -ry; y < ry; y += .5) { const q = (y + .25) / ry, hw = Math.round(rx * Math.sqrt(Math.max(0, 1 - q * q)) * 2) / 2; if (hw > 0) ctx.fillRect(Math.round((cx - hw) * 2) / 2, Math.round((cy + y) * 2) / 2, hw * 2, .5); }
}
function los(x0, y0, x1, y1) { const n = Math.ceil(Math.hypot(x1 - x0, y1 - y0) / 3); for (let i = 1; i < n; i++) if (solidAt(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n)) return false; return true; }
function rayEnd(x, y, a, max = 400) { const c = Math.cos(a), s = Math.sin(a); let d = 0; while (d < max && !solidAt(x + c * d, y + s * d)) d += 2; return {x: x + c * d, y: y + s * d}; }
function floorBelow(x, y) { for (let yy = y; yy < y + 200; yy += 2) { const c = tile(Math.floor(x / T), Math.floor(yy / T)); if (isSolid(c) || c === '-' && yy % T < 2) return Math.floor(yy / T) * T; } return y + 40; }
const pc = () => ({x: P.x + P.w / 2, y: P.y + P.h / 2});
const hideE = e => { if (!e.hid) { e.hid = true; e.y += 99999; } }, showE = e => { if (e.hid) { e.hid = false; e.y -= 99999; } };
const grav = (e, g = .3) => { e.vy = Math.min(e.vy + g, 5); const r = move(e, false); e.ground = r.ground; if (r.hy) e.vy = 0; return r; };
function kids(e) { return enemies.filter(o => o.par === e && o.hp > 0).length; }
function roomCount() { return enemies.filter(o => o.room === cur && o.hp > 0).length; }
// 서 있을 만한 자리(저격병 순간이동): 바닥·발판 위, 위 2칸 빈 곳
function standSpots(room) {
  const r = ROOMS[room], out = [];
  for (let j = 1; j < r.h * RH - 1; j++) for (let i = 2; i < r.w * RW - 2; i++) {
    const tx = r.gx * RW + i, ty = r.gy * RH + j, b = tile(tx, ty + 1);
    if (!isSolid(tile(tx, ty)) && !isSolid(tile(tx, ty - 1)) && (isSolid(b) || b === '-') && tile(tx, ty) !== 'X' && j < r.h * RH - 2) out.push({x: tx * T + T / 2, y: (ty + 1) * T});
  }
  return out;
}

// ---------- 생성 ----------
function spawnMob(k, b, x, y, D) {
  const rs = Math.random() < .5 ? -1 : 1;
  switch (k) {
    case 'b': return {...b, y: y + T - 8, w: 9, h: 8, dir: rs, t: 40 + Math.random() * 60};
    case 'w': return {...b, y: y + T - 14, w: 12, h: 14, face: rs, st: 'walk', t: 0, cd: 40};
    case 't': return {...b, x: x - 2, y: y + T - 10, w: 12, h: 10, ang: rs > 0 ? 0 : Math.PI, st: 'scan', t: 0, cd: 60};
    case 'y': {   // 천장 레일: 위쪽 천장(또는 발판 밑)에 붙음
      let ty = Math.floor(y / T); const tx = Math.floor((x + 4) / T);
      while (ty > 0 && !'#-='.includes(tile(tx, ty - 1))) ty--;
      const y0 = ty * T;
      return {...b, x: x - 2, y: y0 + 4, y0, w: 12, h: 8, ext: 0, st: 'move', t: 0, cd: 60, dir: rs};
    }
    case 'p': return {...b, x: x - 4, y: y + T - 12, w: 16, h: 12, t: 120, ph: 0};
    case 'v': return {...b, y: y + T - 15, w: 10, h: 15, face: rs, st: 'walk', t: 60 + Math.random() * 60, dir: rs};
    case 'i': return {...b, y: y + T - 16, w: 12, h: 16, face: rs, st: 'walk', t: 0, cd: 60, turn: 0, cracks: 0};
    case 'l': return {...b, y: y + T - 15, w: 10, h: 15, face: rs, st: 'idle', t: 60, ang: 0};
    case 'x': return {...b, y: y + T - 14, w: 10, h: 14, face: rs, st: 'stalk', t: 90 + Math.random() * 60};
    case 's': return {...b, x: x - 3, y: y + T - 18, w: 14, h: 18, t: 90, ph: 0};
    case 'egg': return {...b, w: 7, h: 7, t: 150};
    case 'kc': return {...b, y: y - 22, w: 12, h: 22, st: 'wind', t: 30, life: 520};
    case 'Q': return {...b, x: x - 14, y: y + T - 18, w: 30, h: 18, face: -1, st: 'idle', t: 80, n: 0, boss: true};
    case 'M': return {...b, x: x - 12, y: y + T - 30, w: 26, h: 30, face: -1, st: 'idle', t: 70, n: 0, heat: 0, boss: true};
    case 'K': return {...b, x: x - 6, y: y + T - 22, w: 12, h: 22, face: -1, st: 'idle', t: 70, n: 0, boss: true};
  }
  return null;
}
const MOB_HP = {b: 70, w: 170, t: 150, y: 130, p: 230, v: 120, i: 210, l: 110, x: 120, s: 260, egg: 40, kc: 1, Q: 760, M: 800, K: 820};

// ---------- 피해 · 처치 훅 ----------
// 받는 피해 배수(0이면 막음). front: 앞에서 맞음
function mobGuard(e, kx, big) {
  const front = kx && Math.sign(kx) === -e.face && P.y + P.h > e.y + 3;
  if (e.k === 'i' && e.cracks < 3 && front) {   // 방패: 앞에서 오는 건 다 막음. 큰 타격 세 번이면 방패가 깨짐
    if (big) { e.cracks++; burst(e.x + (e.face > 0 ? e.w : 0), e.y + 6, 10, ['#5ef0c8', '#ffffff'], 1.8); if (e.cracks >= 3) { banner = {text: '방패가 깨졌다!', c: '#5ef0c8', t: 80}; snd(300, .25, 'square', .08, 90); } }
    return 0;
  }
  if (e.k === 'Q') return e.st === 'stun' ? 1.8 : front ? .4 : 1;
  if (e.k === 'M') return e.st === 'heat' ? 2 : .5;
  return 1;
}
function mobHitReact(e, kx) {   // 맞았을 때 행동 끊기
  if (e.k === 't' && e.st !== 'fire') { e.st = 'scan'; e.t = 0; e.cd = 40; }
  if (e.k === 'l' && e.st === 'aim') { e.st = 'idle'; e.t = 50; }
  if (e.k === 'x' && e.st === 'stalk') { e.st = 'exposed'; e.t = 50; }
  if (e.k === 'y' && e.st === 'move') e.cd = Math.max(e.cd, 30);
}
function mobKilled(e) {
  if (e.boss) {   // 보스가 쓰러지면 졸개도 같이 사라짐
    for (const o of enemies) if (o !== e && o.room === e.room && o.hp > 0) { o.hp = 0; o.gone = true; burst(o.x + o.w / 2, o.y + o.h / 2, 10, ['#9aa8ad', '#ffffff'], 1.6); }
    haz = []; ebul = []; shake = 12; hitstop = 12; noise(.6, .4, 80); snd(60, .6, 'square', .12, 30);
    for (let i = 0; i < 4; i++) setTimeout(() => burst(e.x + Math.random() * e.w, e.y + Math.random() * e.h, 26, ['#ffd34d', '#ffffff', '#ff5233'], 3), i * 90);
  }
  if (e.k === 's' || e.k === 'p') for (const o of enemies) if (o.par === e && o.hp > 0) o.par = null;
}
// 몸 닿음: 0 없음 · 1 약하게 · 2 세게
function mobContact(e) {
  switch (e.k) {
    case 't': case 'p': case 's': case 'egg': case 'l': return 0;
    case 'y': return e.st === 'drop' ? 2 : 0;
    case 'x': return 0;
    case 'b': return e.ground ? 1 : 2;
    case 'w': return 1;
    case 'i': return e.st === 'bash' ? 2 : 1;
    case 'v': return 1;
    case 'kc': return e.st === 'dash' ? 2 : 0;
    case 'Q': return e.st === 'stun' ? 0 : e.st === 'charge' || e.st === 'air' ? 2 : 1;
    case 'M': return e.st === 'stomp' ? 2 : 1;
    case 'K': return e.st === 'dash' || e.st === 'plunge' ? 2 : e.hid ? 0 : 1;
  }
  return -1;   // 예전 몬스터: 원래 규칙
}

// ---------- 행동 ----------
function updateMob(e, dx, dy, d) {
  if (!MOB_HP[e.k]) return false;
  if (e.hp <= 0) return true;   // 이번 프레임에 쓰러짐: 더 움직이지 않음(죽으면서 알·분신을 뱉지 않게)
  const D = DIFF[run ? run.ch : 0], p = pc();
  switch (e.k) {
  case 'b': {   // 꼬마 정비봇: 발판을 오가다 가까우면 깡충 뛰어듦
    if (e.stun) { e.stun--; e.vx *= .9; }
    else if (e.ground) {
      const chase = Math.abs(dx) < 80 && Math.abs(dy) < 24;
      if (chase && Math.abs(dx) > 6) e.dir = Math.sign(dx);
      if (!groundAhead(e, e.dir) && !(chase && Math.abs(dx) < 30)) e.dir = -e.dir;
      e.vx = e.dir * (chase ? .6 : .35);
      if (--e.t <= 0 && chase && Math.abs(dx) < 50 && !P.dead) { e.vy = -2.6; e.vx = e.dir * 1.3; e.t = 70 + Math.random() * 40; snd(900, .06, 'square', .03, 1300); }
    }
    const r = grav(e); if (r.hx) { e.dir = -e.dir; e.vx = -e.vx; }
    e.face = e.dir; return true;
  }
  case 'w': {   // 용접 로봇: 다가와서 앞으로 불꽃(뒤·위는 빈틈)
    if (e.cd > 0) e.cd--;
    if (e.stun) { e.stun--; e.vx *= .85; if (e.st !== 'walk') { e.st = 'walk'; e.cd = 50; } }
    else if (e.st === 'wind') { e.vx = 0; if (frame % 3 === 0) parts.push({x: e.x + (e.face > 0 ? e.w + 3 : -3), y: e.y + 6, vx: (Math.random() - .5), vy: -.5 - Math.random(), life: 10, c: '#ffd34d', g: .05}); if (--e.t <= 0) { e.st = 'flame'; e.t = 42; snd(180, .5, 'sawtooth', .05, 140); } }
    else if (e.st === 'flame') {
      e.vx = 0;
      const fb = {x: e.face > 0 ? e.x + e.w : e.x - 24, y: e.y + 3, w: 24, h: 8};
      if (frame % 2 === 0) parts.push({x: fb.x + (e.face > 0 ? 0 : fb.w) + e.face * Math.random() * 24, y: fb.y + Math.random() * 8, vx: e.face * 1.2, vy: -.3, life: 10, c: ['#ffd34d', '#ff8a3a', '#ffffff'][frame % 3], g: -.02});
      if (!P.dead && overlaps({x: P.x + 2, y: P.y + 3, w: P.w - 4, h: P.h - 4}, fb)) hurt(e.x + e.w / 2, D.dmg);
      if (--e.t <= 0) { e.st = 'walk'; e.cd = 80; }
    } else {
      const near = Math.abs(dx) < 120 && Math.abs(dy) < 24;
      if (near && Math.abs(dx) > 6) e.face = Math.sign(dx);
      let wait = !groundAhead(e, e.face); if (wait && !near) e.face = -e.face;
      e.vx = wait ? 0 : e.face * (near ? .45 : .25);
      if (near && Math.abs(dx) < 30 && Math.abs(dy) < 14 && !e.cd && !P.dead) { e.st = 'wind'; e.t = 28; snd(1400, .3, 'square', .02, 1800); }
    }
    const r = grav(e); if (r.hx && e.st === 'walk') e.face = -e.face; return true;
  }
  case 't': {   // 경비 포탑: 보이면 조준선 → 세 발
    grav(e); e.vx = 0;
    if (e.cd > 0) e.cd--;
    if (e.stun) { e.stun--; return true; }
    const ox = e.x + e.w / 2, oy = e.y + 3, want = Math.atan2(p.y - oy, p.x - ox), see = d < 210 && los(ox, oy, p.x, p.y) && !P.dead;
    const turn = (to, sp) => { let a = to - e.ang; while (a > Math.PI) a -= 6.283; while (a < -Math.PI) a += 6.283; e.ang += Math.max(-sp, Math.min(sp, a)); };
    if (e.st === 'scan') { if (see) { turn(want, .05); if (!e.cd && ++e.t > 30) { e.st = 'aim'; e.t = 50; snd(1200, .4, 'sine', .02, 1250); } } else { e.t = 0; e.ang += Math.sin(frame * .02) * .01; } }
    else if (e.st === 'aim') { if (e.t > 16) turn(want, .035); if (--e.t <= 0) { e.st = 'fire'; e.t = 18; } }
    else if (e.st === 'fire') {
      if (e.t % 6 === 0) { ebul.push({x: ox + Math.cos(e.ang) * 7, y: oy + Math.sin(e.ang) * 7, vx: Math.cos(e.ang) * 2.6, vy: Math.sin(e.ang) * 2.6, life: 160, dmg: D.dmg, bolt: '#ff5233'}); snd(700, .06, 'square', .04, 300); }
      if (--e.t <= 0) { e.st = 'scan'; e.t = 0; e.cd = 90; }
    }
    return true;
  }
  case 'y': {   // 집게 크레인: 천장을 따라 머리 위로 와서 집게를 내리찍음
    if (e.cd > 0) e.cd--;
    const cx = e.x + e.w / 2;
    if (e.stun) e.stun--;
    if (e.st === 'move') {
      e.ext = Math.max(0, e.ext - 1.5);
      const go = Math.abs(dx) > 3 && dy > 0 && dy < 140 ? Math.sign(dx) : 0, nx = e.x + go * .7;
      const railOk = xx => [xx + 1, xx + e.w - 1].every(px => '#-='.includes(tile(Math.floor(px / T), Math.floor((e.y0 - 1) / T))));
      if (go && railOk(nx)) e.x = nx;
      if (Math.abs(dx) < 6 && dy > 0 && dy < 140 && !e.cd && !P.dead && e.ext === 0) { e.st = 'warn'; e.t = 24; snd(500, .2, 'square', .03, 700); }
    } else if (e.st === 'warn') { if (--e.t <= 0) { e.st = 'drop'; e.vy = 3.5; } }
    else if (e.st === 'drop') {
      e.ext += 4; const by = e.y0 + 4 + e.ext + e.h;
      if (isSolid(tile(Math.floor(cx / T), Math.floor(by / T))) || tile(Math.floor(cx / T), Math.floor(by / T)) === '-' && e.ext > 6 || e.ext > 110) {
        e.st = 'stuck'; e.t = 55; shake = Math.max(shake, 3); noise(.12, .2, 300); burst(cx, by, 8, ['#9aa8ad', '#ffd34d'], 1.4, .08);
      }
    } else if (e.st === 'stuck') { if (--e.t <= 0) { e.st = 'up'; } }
    else if (e.st === 'up') { e.ext -= 1.6; if (e.ext <= 0) { e.ext = 0; e.st = 'move'; e.cd = 70; } }
    e.y = e.y0 + 4 + e.ext; e.vx = e.vy = 0;
    return true;
  }
  case 'p': {   // 수리 도크: 4초마다 꼬마 정비봇을 내보냄(둘까지)
    grav(e); e.vx = 0; e.ph += .05;
    if (--e.t <= 0) {
      e.t = 240 + Math.random() * 40;
      if (kids(e) < 2 && roomCount() < 9 && !P.dead) {
        const c = spawn('b', e.x + e.w / 2 - 4, e.y + e.h - T, cur); c.par = e; c.child = true; c.vy = -2; c.vx = (Math.random() < .5 ? -1 : 1) * .9; c.stun = 20;
        e.open = 30; burst(e.x + e.w / 2, e.y + 4, 10, ['#ffd34d', '#5ef0c8', '#ffffff'], 1.4, .05); snd(400, .15, 'square', .04, 800);
      }
    }
    if (e.open) e.open--;
    return true;
  }
  case 'v': {   // 침입자 병사: 거리를 두고 에너지탄
    if (e.stun) { e.stun--; e.vx *= .88; }
    else if (e.st === 'aim') { e.vx = 0; e.face = Math.sign(dx) || e.face; if (--e.t <= 0) {
      const a = Math.atan2(Math.max(-12, Math.min(12, dy)), Math.abs(dx) || 1);
      ebul.push({x: e.x + e.w / 2 + e.face * 6, y: e.y + 6, vx: Math.cos(a) * 2.2 * e.face, vy: Math.sin(a) * 2.2, life: 200, dmg: D.dmg, bolt: '#d06bff'}); snd(520, .08, 'square', .04, 900);
      e.st = 'walk'; e.t = 110 + Math.random() * 50; } }
    else {
      const near = Math.abs(dx) < 160 && Math.abs(dy) < 36 && !P.dead;
      let want = 0;
      if (near) { e.face = Math.sign(dx) || e.face; want = Math.abs(dx) > 85 ? e.face : Math.abs(dx) < 45 ? -e.face : 0; }
      else { if (!groundAhead(e, e.dir)) e.dir = -e.dir; want = e.dir; e.face = e.dir; }
      if (want && !groundAhead(e, want)) want = 0;
      e.vx = want * (near ? .5 : .3);
      if (near && --e.t <= 0) { e.st = 'aim'; e.t = 26; }
    }
    const r = grav(e); if (r.hx) e.dir = -e.dir; return true;
  }
  case 'i': {   // 방패병: 방패를 앞세워 다가와 밀치기. 뒤·위가 빈틈
    if (e.cd > 0) e.cd--;
    if (e.stun) { e.stun--; e.vx *= .85; }
    else if (e.st === 'wind') { e.vx = -e.face * .2; if (--e.t <= 0) { e.st = 'bash'; e.t = 14; snd(160, .15, 'square', .06, 90); } }
    else if (e.st === 'bash') { e.vx = groundAhead(e, e.face) ? e.face * 2.4 : 0; if (--e.t <= 0) { e.st = 'walk'; e.cd = 70; } }
    else {
      const near = Math.abs(dx) < 130 && Math.abs(dy) < 28;
      if (near && Math.abs(dx) > 8 && Math.sign(dx) !== e.face) { if (++e.turn > (e.cracks >= 3 ? 14 : 40)) { e.face = -e.face; e.turn = 0; } } else e.turn = 0;
      let wait = !groundAhead(e, e.face); if (wait && !near) e.face = -e.face;
      e.vx = wait ? 0 : e.face * (near ? (e.cracks >= 3 ? .6 : .32) : .22);
      if (near && Math.sign(dx) === e.face && Math.abs(dx) < 34 && Math.abs(dy) < 14 && !e.cd && !P.dead) { e.st = 'wind'; e.t = 22; }
    }
    const r = grav(e); if (r.hx && e.st === 'walk') e.face = -e.face; return true;
  }
  case 'l': {   // 저격병: 조준선을 따라오다 멈추고 관통 사격 → 다른 자리로 순간이동
    grav(e); e.vx = 0;
    if (e.stun) { e.stun--; return true; }
    const ox = e.x + e.w / 2 + e.face * 5, oy = e.y + 5;
    if (e.st === 'idle') { if (Math.abs(dx) > 4) e.face = Math.sign(dx); if (--e.t <= 0 && d < 280 && !P.dead && los(ox, oy, p.x, p.y)) { e.st = 'aim'; e.t = 80; e.ang = Math.atan2(p.y - oy, p.x - ox); snd(1600, .6, 'sine', .015, 1700); } }
    else if (e.st === 'aim') {
      if (e.t > 22) { let a = Math.atan2(p.y - oy, p.x - ox) - e.ang; while (a > Math.PI) a -= 6.283; while (a < -Math.PI) a += 6.283; e.ang += Math.max(-.03, Math.min(.03, a)); e.face = Math.cos(e.ang) >= 0 ? 1 : -1; }
      if (--e.t <= 0) {
        const end = rayEnd(ox, oy, e.ang);
        haz.push({k: 'ray', x: ox, y: oy, x2: end.x, y2: end.y, warn: 0, act: 8, dmg: Math.round(D.dmg * 1.2), col: '#ff6fc0'});
        snd(1800, .2, 'sawtooth', .05, 200); shake = Math.max(shake, 2);
        e.st = 'warp'; e.t = 45;
      }
    } else if (e.st === 'warp') {
      if (--e.t <= 0) {
        const sp = standSpots(e.room).filter(s => { const q = Math.hypot(s.x - p.x, s.y - p.y); return q > 70 && q < 220; });
        if (sp.length) { const s = sp[Math.floor(Math.random() * sp.length)]; burst(e.x + e.w / 2, e.y + e.h / 2, 12, ['#d06bff', '#ffffff'], 1.6); e.x = s.x - e.w / 2; e.y = s.y - e.h - .01; burst(e.x + e.w / 2, e.y + e.h / 2, 12, ['#d06bff', '#ffffff'], 1.6); snd(900, .15, 'sine', .04, 300); }
        e.st = 'idle'; e.t = 70 + Math.random() * 40;
      }
    }
    return true;
  }
  case 'x': {   // 그림자 암살자: 숨어서 다가오다 등 뒤로 순간이동해 벰 → 잠깐 드러남
    if (e.stun) { e.stun--; e.vx *= .85; }
    else if (e.st === 'stalk') {
      e.face = Math.sign(dx) || e.face; e.vx = groundAhead(e, e.face) && Math.abs(dx) > 30 ? e.face * .4 : 0;
      if (--e.t <= 0 && d < 200 && !P.dead) { e.st = 'vanish'; e.t = 18; burst(e.x + e.w / 2, e.y + e.h / 2, 10, ['#3a2a55', '#d06bff'], 1.2); snd(300, .2, 'sine', .04, 120); }
    } else if (e.st === 'vanish') {
      if (--e.t === 0) {
        const side = -P.face, tx = P.x + P.w / 2 + side * 22 - e.w / 2, ty = P.y + P.h - e.h - .01;
        const ok = P.ground && !overlapSolid({x: tx, y: ty, w: e.w, h: e.h}) && groundAhead({x: tx, y: ty, w: e.w, h: e.h}, 0);
        if (ok) { e.x = tx; e.y = ty; } else { const sp = standSpots(e.room).filter(s => Math.abs(s.x - p.x) < 60 && Math.abs(s.x - p.x) > 16 && Math.abs(s.y - P.y - P.h) < 10); if (sp.length) { const s = sp[0]; e.x = s.x - e.w / 2; e.y = s.y - e.h - .01; } }
        e.vx = e.vy = 0; e.face = Math.sign(p.x - e.x - e.w / 2) || 1; e.st = 'appear'; e.t = 26; snd(1300, .1, 'square', .03, 1900);
      }
    } else if (e.st === 'appear') { e.vx = 0; if (--e.t <= 0) { e.st = 'slash'; e.t = 10; snd(900, .1, 'sawtooth', .05, 300); } }
    else if (e.st === 'slash') {
      e.vx = e.face * 1.6;
      const sb = {x: e.face > 0 ? e.x + e.w - 2 : e.x - 16, y: e.y, w: 18, h: e.h};
      if (!P.dead && overlaps({x: P.x + 2, y: P.y + 3, w: P.w - 4, h: P.h - 4}, sb)) hurt(e.x + e.w / 2, D.dmg);
      if (--e.t <= 0) { e.st = 'exposed'; e.t = 70; }
    } else if (e.st === 'exposed') { e.vx *= .8; if (--e.t <= 0) { e.st = 'stalk'; e.t = 120 + Math.random() * 60; } }
    grav(e); return true;
  }
  case 's': {   // 차원문: 병사를 불러냄(둘까지)
    e.vx = e.vy = 0; e.ph += .08;
    if (--e.t <= 0) {
      e.t = 260 + Math.random() * 40;
      if (kids(e) < 2 && roomCount() < 9 && !P.dead) {
        const c = spawn('v', e.x + e.w / 2 - 5, e.y + e.h - T, cur); c.par = e; c.child = true; c.stun = 30;
        e.flash = 24; burst(e.x + e.w / 2, e.y + e.h / 2, 16, ['#d06bff', '#ff6fc0', '#ffffff'], 1.8); snd(240, .3, 'sine', .05, 600);
      }
    }
    if (e.flash) e.flash--;
    return true;
  }
  case 'egg': {   // 철갑 모체의 알: 2.5초 뒤 유충으로 깨어남(먼저 깨부수면 끝)
    grav(e, .2); if (e.ground) e.vx *= .8;
    if (--e.t <= 0) { const c = spawn('c', e.x - 1, e.y, cur); c.child = true; c.stun = 10; e.hp = 0; e.gone = true; burst(e.x + 3, e.y + 3, 8, ['#e8f0c8', '#8fb83a'], 1.2); }
    return true;
  }
  case 'kc': {   // 사령관의 분신: 돌진만 반복, 한 대 맞으면 사라짐
    if (--e.life <= 0) { e.hp = 0; e.gone = true; burst(e.x + 6, e.y + 11, 10, ['#d06bff'], 1.2); return true; }
    if (e.st === 'wind') { e.vx = 0; e.face = Math.sign(dx) || e.face; if (--e.t <= 0) { e.st = 'dash'; e.t = 20; } }
    else if (e.st === 'dash') { e.vx = e.face * 5; if (frame % 2 === 0) parts.push({x: e.x + 6, y: e.y + 11, vx: 0, vy: 0, life: 10, c: '#6b3aa0', g: 0}); if (--e.t <= 0) { e.st = 'rest'; e.t = 50; } }
    else { e.vx *= .8; if (--e.t <= 0) { e.st = 'wind'; e.t = 30; } }
    const r = grav(e); if (r.hx && e.st === 'dash') { e.st = 'rest'; e.t = 40; }
    return true;
  }
  case 'Q': return updateQueen(e, dx, dy, D);
  case 'M': return updateMech(e, dx, dy, D);
  case 'K': return updateKnight(e, dx, dy, D);
  }
  return false;
}

// ---------- 보스 1: 철갑 모체 ----------
// 돌진(앞 껍질은 피해 25%) → 벽에 박으면 낙석 + 기절(껍질이 열려 피해 160%) · 알 뱉기(깨어나면 유충) · 체력 절반부터 벽에 한 번 튕겨 되돌진 · 덮치기
function rocks(n, dmg) {
  const o = roomOrigin(cur), w = roomSize(cur).w;
  for (let i = 0; i < n; i++) { const x = i === 0 && !P.dead ? P.x + P.w / 2 + (Math.random() - .5) * 20 : o.x + T * 2 + Math.random() * (w - T * 4); haz.push({k: 'rock', x, y: o.y + T + 2, warn: 40 + i * 7, dmg}); }
}
function updateQueen(e, dx, dy, D) {
  const ph2 = e.hp < e.max * .5;
  if (ph2 && !e.ph2) { e.ph2 = true; e.st = 'roar'; e.t = 50; banner = {text: '철갑 모체의 껍질이 갈라졌다! 더 사나워진다', c: '#ff5233', t: 120}; shake = 8; snd(90, .5, 'sawtooth', .1, 50); }
  const r = grav(e, .25);
  switch (e.st) {
  case 'idle':
    e.face = Math.sign(dx) || e.face; e.vx = Math.abs(dx) > 40 ? e.face * .35 : 0;
    if (--e.t <= 0 && !P.dead) {
      const n = e.n++ % 3;
      if (n === 1 && enemies.filter(o => o.room === cur && o.hp > 0 && o !== e).length < 4) { e.st = 'spit'; e.t = 36; snd(300, .3, 'sine', .05, 160); }
      else if (n === 2 && e.ph2) { e.st = 'crouch'; e.t = 24; }
      else { e.st = 'wind'; e.t = e.ph2 ? 32 : 42; e.face = Math.sign(dx) || e.face; snd(110, .4, 'sawtooth', .07, 70); }
    }
    break;
  case 'wind':
    e.vx = -e.face * .15;
    if (frame % 3 === 0) parts.push({x: e.x + e.w / 2 - e.face * 12, y: e.y + e.h, vx: -e.face * .8, vy: -.5, life: 14, c: '#6b7c84', g: .05});
    if (--e.t <= 0) { e.st = 'charge'; e.t = 160; e.bounce = e.ph2 ? 1 : 0; }
    break;
  case 'charge':
    e.vx = e.face * (e.ph2 ? 3.4 : 2.9);
    if (frame % 2 === 0) parts.push({x: e.x + e.w / 2 - e.face * 14, y: e.y + e.h, vx: -e.face, vy: -.6, life: 12, c: '#9aa8ad', g: .06});
    if (r.hx) {
      if (e.bounce > 0) { e.bounce--; e.face = -e.face; shake = Math.max(shake, 5); noise(.15, .25, 200); rocks(2, D.dmg - 2); }
      else { e.st = 'stun'; e.t = e.ph2 ? 125 : 150; e.vx = 0; shake = 10; hitstop = 6; noise(.35, .35, 90); snd(70, .4, 'square', .12, 40); burst(e.x + (e.face > 0 ? e.w : 0), e.y + e.h / 2, 20, ['#c8a05a', '#ffffff', '#9aa8ad'], 2.6); rocks(e.ph2 ? 6 : 4, D.dmg - 2);
        banner = banner || {text: '껍질이 열렸다! 지금 공격!', c: '#ffd34d', t: 70}; }
    } else if (--e.t <= 0) { e.st = 'idle'; e.t = 40; }
    break;
  case 'stun': e.vx *= .8; if (--e.t <= 0) { e.st = 'idle'; e.t = 50; } break;
  case 'spit':
    e.vx = 0; e.face = Math.sign(dx) || e.face;
    if (--e.t <= 0) {
      const k = e.ph2 ? 3 : 2;
      for (let i = 0; i < k; i++) { const g = spawn('egg', e.x + e.w / 2 + e.face * 12, e.y + 2, cur); g.vx = e.face * (.8 + i * .7) + (Math.random() - .5) * .3; g.vy = -3 - Math.random(); }
      snd(250, .2, 'square', .05, 500); e.st = 'idle'; e.t = 70;
    }
    break;
  case 'crouch': e.vx = 0; if (--e.t <= 0) { e.st = 'air'; e.vy = -5; e.vx = Math.max(-2.4, Math.min(2.4, dx / 45)); snd(120, .3, 'square', .08, 60); } break;
  case 'air':
    if (r.ground && e.vy >= 0) { e.st = 'idle'; e.t = 60; e.vx = 0; shake = 8; noise(.3, .3, 90);
      for (const s of [-1, 1]) ebul.push({x: e.x + e.w / 2 + s * 16, y: e.y + e.h - 3, vx: s * 1.9, vy: 0, life: 100, dmg: D.dmg, wave: true});
      burst(e.x + e.w / 2, e.y + e.h, 18, ['#9aa8ad', '#3f8f7a'], 2.4, .1); rocks(2, D.dmg - 2); }
    break;
  case 'roar': e.vx = 0; if (frame % 6 === 0) shake = Math.max(shake, 3); if (--e.t <= 0) { e.st = 'idle'; e.t = 30; } break;
  }
  return true;
}

// ---------- 보스 2: 폭주 기관 수호기 ----------
// 미사일(바닥에 표시된 자리로 떨어짐) · 레이저(낮으면 뛰어넘고, 높으면 그대로 서 있기) · 가까우면 짓밟기 → 공격 세 번마다 과열(장갑이 열려 피해 200%, 평소엔 50%)
function updateMech(e, dx, dy, D) {
  const ph2 = e.hp < e.max * .5, fy = e.y + e.h;
  if (ph2 && !e.ph2) { e.ph2 = true; banner = {text: '수호기 출력 과부하! 공격이 빨라진다', c: '#ff5233', t: 120}; shake = 6; snd(200, .5, 'sawtooth', .08, 400); }
  grav(e, .3);
  const beam = (low) => { const o = roomOrigin(cur), w = roomSize(cur).w, gy = o.y + roomSize(cur).h - T, y = low ? gy - 6 : gy - 23, h = low ? 5 : 6;
    haz.push({k: 'beam', x: o.x + T, y, w: w - T * 2, h, warn: 44, act: 26, dmg: D.dmg + 4, col: '#ff5233', src: {x: e.x + e.w / 2 + e.face * 10, y: y + h / 2}}); };
  switch (e.st) {
  case 'idle':
    e.face = Math.sign(dx) || e.face; e.vx = Math.abs(dx) > 50 ? e.face * .28 : 0;
    if (frame % 24 === 0) { shake = Math.max(shake, 1); noise(.05, .08, 120); }
    if (--e.t <= 0 && !P.dead) {
      if (e.heat >= (e.ph2 ? 4 : 3)) { e.st = 'heat'; e.t = e.ph2 ? 140 : 170; e.heat = 0; snd(150, .8, 'sawtooth', .06, 60); banner = banner || {text: '수호기 과열! 장갑이 열렸다', c: '#ffd34d', t: 80};
        if (e.ph2 && enemies.filter(o => o.room === cur && o.hp > 0).length < 4) for (const s of [-1, 1]) { const c = spawn('b', e.x + e.w / 2 + s * 20, e.y + e.h - T, cur); c.vy = -2; c.child = true; } break; }
      e.heat++;
      if (Math.abs(dx) < 42 && Math.abs(dy) < 30) { e.st = 'lift'; e.t = 22; }
      else if (e.n++ % 2 === 0) { e.st = 'pods'; e.t = 32; snd(600, .3, 'square', .03, 900); }
      else { e.st = 'aim'; e.t = 20; e.low = Math.random() < .5; beam(e.low); if (e.ph2) e.two = true; snd(300, .7, 'sine', .04, 1200); }
    }
    break;
  case 'pods':
    e.vx = 0;
    if (--e.t <= 0) {
      const k = e.ph2 ? 5 : 3, p = pc();
      for (let i = 0; i < k; i++) { const x = i === 0 ? p.x : p.x + (Math.random() - .5) * 120, y = floorBelow(x, i === 0 ? P.y + P.h - 4 : e.y + 4);
        haz.push({k: 'blast', x, y, r: 13, warn: 62 + i * 9, dmg: D.dmg, col: '#ff8a3a', missile: true}); }
      for (let i = 0; i < k; i++) parts.push({x: e.x + e.w / 2 + (i % 2 ? 8 : -8), y: e.y + 2, vx: (Math.random() - .5) * .6, vy: -3, life: 22, c: '#ffd34d', g: 0});
      noise(.2, .2, 600); e.st = 'idle'; e.t = e.ph2 ? 50 : 70;
    }
    break;
  case 'aim':
    e.vx = 0;
    if (--e.t <= 0) { if (e.two) { e.two = false; e.low = !e.low; beam(e.low); e.t = 46; } else { e.st = 'idle'; e.t = e.ph2 ? 60 : 80; } }
    break;
  case 'lift': e.vx = 0; if (--e.t <= 0) { e.st = 'stomp'; e.t = 12; shake = 9; noise(.3, .35, 80); snd(60, .3, 'square', .12, 35);
      for (const s of [-1, 1]) ebul.push({x: e.x + e.w / 2 + s * 14, y: fy - 3, vx: s * 2, vy: 0, life: 90, dmg: D.dmg, wave: true});
      burst(e.x + e.w / 2, fy, 18, ['#9aa8ad', '#ffd34d'], 2.6, .1); } break;
  case 'stomp': if (--e.t <= 0) { e.st = 'idle'; e.t = 45; } break;
  case 'heat':
    e.vx = 0;
    if (frame % 3 === 0) parts.push({x: e.x + e.w / 2 + (Math.random() - .5) * 16, y: e.y + 4, vx: (Math.random() - .5) * .8, vy: -1 - Math.random(), life: 22, c: frame % 2 ? '#e8eef0' : '#9aa8ad', g: -.02});
    if (--e.t <= 0) { e.st = 'idle'; e.t = 30; snd(400, .3, 'square', .05, 200); }
    break;
  }
  return true;
}

// ---------- 보스 3: 침입자 사령관 ----------
// 돌진 베기 · 순간이동 내려찍기(바닥 표시) · 에너지 부채꼴 → 60% 분신 둘 → 25% 함교 불이 꺼지고 방 전체 베기(낮으면 뛰고, 높으면 서 있기)
function updateKnight(e, dx, dy, D) {
  const r60 = e.hp < e.max * .6, r25 = e.hp < e.max * .25;
  if (r60 && !e.ph2) { e.ph2 = true; e.st = 'call'; e.t = 40; banner = {text: '사령관이 분신을 불러냈다! 분신은 한 대면 사라진다', c: '#d06bff', t: 140}; }
  if (r25 && !e.ph3) { e.ph3 = true; e.st = 'call3'; e.t = 50; banner = {text: '함교의 불이 꺼졌다…', c: '#ff5233', t: 140}; snd(80, 1, 'sawtooth', .08, 40); }
  if (!e.hid) { const r = grav(e, .3); if (e.st === 'dash' && r.hx) { e.st = 'rest'; e.t = 36; shake = 4; } if (e.st === 'plunge' && r.ground) { e.st = 'rest'; e.t = 40; shake = 7; noise(.25, .3, 120);
      for (const s of [-1, 1]) ebul.push({x: e.x + e.w / 2 + s * 8, y: e.y + e.h - 3, vx: s * 2.1, vy: 0, life: 70, dmg: D.dmg, wave: true, col: '#d06bff'}); } }
  const p = pc();
  switch (e.st) {
  case 'idle': {
    e.face = Math.sign(dx) || e.face;
    const want = Math.abs(dx) > 90 ? e.face : Math.abs(dx) < 50 ? -e.face : 0;
    e.vx = want && groundAhead(e, want) ? want * .7 : 0;
    if (--e.t <= 0 && !P.dead) {
      const opts = ['dash', 'blink', 'fan']; if (e.ph3) opts.push('sweep', 'sweep');
      const k = opts[(e.n++ + Math.floor(Math.random() * 2)) % opts.length];
      if (k === 'dash') { e.st = 'wind'; e.t = 26; e.face = Math.sign(dx) || e.face; snd(1500, .15, 'square', .03, 2000); }
      else if (k === 'blink') { e.st = 'vanish'; e.t = 16; snd(300, .25, 'sine', .05, 100); }
      else if (k === 'fan') { e.st = 'raise'; e.t = 24; e.volley = e.ph2 ? 2 : 1; }
      else { e.st = 'sweepW'; e.t = 46; const low = Math.random() < .5, o = roomOrigin(cur), w = roomSize(cur).w, fy = o.y + roomSize(cur).h - T;   // 방 바닥 기준
        haz.push({k: 'beam', x: o.x + T, y: low ? fy - 6 : fy - 24, w: w - T * 2, h: low ? 5 : 7, warn: 46, act: 16, dmg: D.dmg + 6, col: '#d06bff'}); snd(200, .8, 'sawtooth', .04, 800); }
    }
    break; }
  case 'wind': e.vx = 0; if (--e.t <= 0) { e.st = 'dash'; e.t = 24; snd(900, .15, 'sawtooth', .06, 200); } break;
  case 'dash': e.vx = e.face * 6.2; if (frame % 2 === 0) parts.push({x: e.x + 6, y: e.y + 4 + Math.random() * 14, vx: 0, vy: 0, life: 12, c: '#d06bff', g: 0}); if (--e.t <= 0) { e.st = 'rest'; e.t = 36; } break;
  case 'rest': e.vx *= .8; if (--e.t <= 0) { e.st = 'idle'; e.t = e.ph3 ? 30 : e.ph2 ? 40 : 55; } break;
  case 'vanish':
    e.vx = 0;
    if (--e.t <= 0) { hideE(e); e.st = 'mark'; e.t = 36; e.mx = p.x; e.my = floorBelow(p.x, P.y + P.h - 4); haz.push({k: 'blast', x: e.mx, y: e.my, r: 12, warn: 36, dmg: 0, col: '#d06bff', mark: true}); }
    break;
  case 'mark':
    if (--e.t <= 0) { showE(e); e.x = e.mx - e.w / 2; e.y = e.my - 70; e.vx = 0; e.vy = 7; while (overlapSolid(e) && e.y < e.my - e.h) e.y += 4; e.st = 'plunge'; snd(700, .2, 'sawtooth', .06, 100); }
    break;
  case 'plunge': e.vx = 0; e.vy = 7; break;
  case 'raise':
    e.vx = 0; e.face = Math.sign(dx) || e.face;
    if (--e.t <= 0) {
      const ox = e.x + e.w / 2, oy = e.y + 8, a0 = Math.atan2(p.y - oy, p.x - ox);
      for (let i = -2; i <= 2; i++) { const a = a0 + i * .22; ebul.push({x: ox, y: oy, vx: Math.cos(a) * 2.1, vy: Math.sin(a) * 2.1, life: 220, dmg: D.dmg, crescent: true, ang: a}); }
      snd(600, .2, 'sawtooth', .05, 1200);
      if (--e.volley > 0) e.t = 22; else { e.st = 'rest'; e.t = 40; }
    }
    break;
  case 'sweepW': e.vx = 0; if (--e.t <= 0) { e.st = 'rest'; e.t = 40; shake = 5; } break;
  case 'call': case 'call3':
    e.vx = 0;
    if (--e.t <= 0) {
      if (e.st === 'call' || enemies.filter(o => o.k === 'kc' && o.hp > 0).length < 2) for (const s of [-1, 1]) {
        const c = spawn('kc', Math.max(roomOrigin(cur).x + T * 3, Math.min(roomOrigin(cur).x + roomSize(cur).w - T * 4, e.x + s * 40)), e.y + e.h, cur); c.hp = c.max = 1; c.face = -s; c.t = 40 + (s > 0 ? 30 : 0);
        burst(c.x + 6, c.y + 11, 14, ['#d06bff', '#3a2a55'], 1.8); }
      e.st = 'idle'; e.t = 30;
    }
    break;
  }
  return true;
}

// ---------- 예고 공격 · 함정 ----------
function updateHaz() {
  const pb = {x: P.x + 2, y: P.y + 3, w: P.w - 4, h: P.h - 4}, p = pc();
  for (const h of haz) {
    if (h.w0 === undefined) h.w0 = h.warn;
    if (h.warn > 0) { h.warn--; if (h.warn === 0) {
      if (h.k === 'blast') { if (!h.mark) { burst(h.x, h.y - 3, 24, ['#ffd34d', '#ff8a3a', '#ffffff'], 2.6); shake = Math.max(shake, 5); noise(.25, .3, 150);
        if (!P.dead && Math.hypot(p.x - h.x, P.y + P.h - 4 - h.y) < h.r + 5) hurt(h.x, h.dmg); } h.done = true; }
      else if (h.k === 'rock') { ebul.push({x: h.x, y: h.y, vx: 0, vy: 1, g: .18, life: 220, dmg: h.dmg, rock: true, fy: floorBelow(h.x, h.y + 4)}); h.done = true; }
      else if (h.k === 'beam' || h.k === 'ray') { shake = Math.max(shake, 3); snd(160, .3, 'sawtooth', .07, 90); }
    } continue; }
    if (h.k === 'beam') { if (!P.dead && overlaps(pb, h)) hurt(h.x + h.w / 2 < P.x ? P.x - 4 : P.x + P.w + 4, h.dmg); }
    else if (h.k === 'ray') { const vx = h.x2 - h.x, vy = h.y2 - h.y, L = vx * vx + vy * vy || 1, t = Math.max(0, Math.min(1, ((p.x - h.x) * vx + (p.y - h.y) * vy) / L));
      if (!P.dead && Math.hypot(h.x + vx * t - p.x, h.y + vy * t - p.y) < 6) hurt(h.x, h.dmg); }
    if (--h.act <= 0) h.done = true;
  }
  haz = haz.filter(h => !h.done);
  // 맵 함정: 방을 정리하기 전까지만
  if (mode !== 'run') return;
  for (const t of traps) {
    if (t.room !== cur || cleared.has(cur)) continue;
    const q = (frame + t.ph) % (t.k === 'V' ? 210 : 180);
    if (t.k === 'V') {   // 증기: 130 쉼 · 35 예고(쉭쉭) · 45 분출(4칸 높이)
      if (q >= 130 && q < 165 && frame % 4 === 0) parts.push({x: t.x + 2 + Math.random() * 4, y: t.y + T - 1, vx: (Math.random() - .5) * .4, vy: -.6, life: 12, c: '#c8d2d6', g: 0});
      if (q === 130) snd(2000, .5, 'sine', .01, 2400);
      if (q >= 165) {
        for (let i = 0; i < 2; i++) parts.push({x: t.x + 1 + Math.random() * 6, y: t.y + T - 1, vx: (Math.random() - .5) * .6, vy: -2.2 - Math.random() * 1.2, life: 16, c: i ? '#e8eef0' : '#9aa8ad', g: .02});
        if (q === 165) noise(.5, .12, 1500);
        const box = {x: t.x, y: t.y + T - 34, w: T, h: 34};
        if (!P.dead && overlaps(pb, box)) { hurt(t.x + T / 2, Math.round((mode === 'run' ? DIFF[run.ch].dmg : 12) * .7)); P.vy = Math.min(P.vy, -2.8); }
      }
    } else if (t.k === 'L') {   // 레이저 격벽: 80 켜짐 · 70 꺼짐 · 30 깜빡임(곧 켜짐)
      if (t.y1 === undefined) { let yy = t.y + T; while (yy < t.y + 300 && !isSolid(tile(Math.floor((t.x + 4) / T), Math.floor(yy / T)))) yy += 2; t.y1 = yy; }
      if (q === 0) snd(1000, .1, 'square', .02, 1400);
      if (q < 80 && !P.dead && overlaps(pb, {x: t.x + 2.5, y: t.y + 3, w: 3, h: t.y1 - t.y - 3})) hurt(t.x + 4 < p.x ? t.x : t.x + 8, Math.round((mode === 'run' ? DIFF[run.ch].dmg : 12) * .8));
    }
  }
}
function drawHaz() {
  for (const h of haz) {
    const on = h.warn <= 0, fl = frame % 6 < 3;
    if (h.k === 'beam') {
      if (!on) { const q = 1 - h.warn / (h.w0 || 46); ctx.fillStyle = fl ? h.col : '#ffffff'; ctx.globalAlpha = .45 + .45 * q; ctx.fillRect(h.x, Math.round((h.y + h.h / 2) * 2) / 2 - .5, h.w, 1);
        ctx.globalAlpha = .18 + .2 * q; ctx.fillStyle = h.col; ctx.fillRect(h.x, h.y, h.w, h.h); ctx.globalAlpha = 1;
        if (h.src) { ctx.fillStyle = fl ? '#ffffff' : h.col; ctx.fillRect(h.src.x - 1.5, h.src.y - 1.5, 3, 3); } }
      else { ctx.fillStyle = h.col; ctx.fillRect(h.x, h.y, h.w, h.h); ctx.fillStyle = '#ffffff'; ctx.fillRect(h.x, h.y + h.h / 2 - .75, h.w, 1.5); }
    } else if (h.k === 'ray') {
      const n = Math.ceil(Math.hypot(h.x2 - h.x, h.y2 - h.y) / .5);
      ctx.fillStyle = frame % 2 ? '#ffffff' : h.col;
      for (let i = 0; i < n; i += 1) { const x = h.x + (h.x2 - h.x) * i / n, y = h.y + (h.y2 - h.y) * i / n; ctx.fillRect(Math.round(x * 2) / 2 - .5, Math.round(y * 2) / 2 - .5, 1.5, 1.5); }
    } else if (h.k === 'blast') {
      const q = Math.max(0, Math.min(1, 1 - h.warn / (h.w0 || 60)));
      ctx.strokeStyle = fl ? h.col : '#ffffff'; ctx.lineWidth = .5; ctx.beginPath(); ctx.ellipse(h.x, h.y - .5, h.r, h.r * .35, 0, 0, 6.29); ctx.stroke();
      ctx.fillStyle = h.col; ctx.globalAlpha = .25; ctx.beginPath(); ctx.ellipse(h.x, h.y - .5, h.r * Math.min(1, q), h.r * .35 * Math.min(1, q), 0, 0, 6.29); ctx.fill(); ctx.globalAlpha = 1;
      if (h.missile && h.warn < 16) { const y = h.y - h.warn * 6; ctx.fillStyle = OL; ctx.fillRect(h.x - 1.5, y - 6, 3, 7); ctx.fillStyle = '#c8d2d6'; ctx.fillRect(h.x - 1, y - 5.5, 2, 5); ctx.fillStyle = '#ff5233'; ctx.fillRect(h.x - 1, y - .5, 2, 1.5); }
    } else if (h.k === 'rock') {
      if (h.fy === undefined) h.fy = floorBelow(h.x, h.y + 4);
      ctx.fillStyle = '#000'; ctx.globalAlpha = .25 + .2 * (1 - h.warn / (h.w0 || 40)); ctx.fillRect(h.x - 2.5, h.fy - 1, 5, 1); ctx.globalAlpha = 1;   // 떨어질 자리 그림자
      if (frame % 3 === 0) parts.push({x: h.x + (Math.random() - .5) * 4, y: h.y + 1, vx: 0, vy: .8, life: 14, c: '#9aa8ad', g: .05});
      ctx.fillStyle = fl ? '#ff5233' : '#ffd34d'; ctx.fillRect(h.x - 3, h.y - 1, 6, 1);
    }
  }
  if (mode !== 'run') return;
  for (const t of traps) {
    if (t.room !== cur && !(trans && t.room === trans.prev)) continue;
    const off = cleared.has(t.room), q = (frame + t.ph) % (t.k === 'V' ? 210 : 180);
    if (t.k === 'V') {   // 분출구: 바닥에 붙은 격자
      const y = t.y + T;
      ctx.fillStyle = OL; ctx.fillRect(t.x, y - 2.5, T, 2.5);
      ctx.fillStyle = off ? '#4a4038' : q >= 130 ? (frame % 4 < 2 ? '#ff8a3a' : '#ffd34d') : '#8a6a40'; ctx.fillRect(t.x + .5, y - 2, T - 1, 1.5);
      ctx.fillStyle = OL; for (let i = 1; i < 8; i += 2) ctx.fillRect(t.x + i, y - 2, .5, 1.5);
      if (!off && q >= 165) { ctx.globalAlpha = .55; ctx.fillStyle = '#e8eef0'; ctx.fillRect(t.x + 1, y - 34, T - 2, 32); ctx.globalAlpha = .3; ctx.fillRect(t.x - 1, y - 30, T + 2, 28); ctx.globalAlpha = 1; }
    } else if (t.k === 'L') {   // 격벽 발사기(위) + 빛줄기
      ctx.fillStyle = OL; ctx.fillRect(t.x + .5, t.y, 7, 3.5); ctx.fillStyle = '#7a8c9a'; ctx.fillRect(t.x + 1, t.y, 6, 3); ctx.fillStyle = off ? '#3a4650' : q < 80 ? '#ff5233' : '#5ef0c8'; ctx.fillRect(t.x + 3, t.y + 2, 2, 1.5);
      if (!off && t.y1) {
        if (q < 80) { ctx.fillStyle = '#ff5233'; ctx.fillRect(t.x + 2.5, t.y + 3.5, 3, t.y1 - t.y - 3.5); ctx.fillStyle = '#ffd0c4'; ctx.fillRect(t.x + 3.5, t.y + 3.5, 1, t.y1 - t.y - 3.5); }
        else if (q >= 150 && frame % 4 < 2) { ctx.fillStyle = '#ff5233'; ctx.globalAlpha = .5; ctx.fillRect(t.x + 3.75, t.y + 3.5, .5, t.y1 - t.y - 3.5); ctx.globalAlpha = 1; }
      }
    }
  }
}
// 컨베이어: 위에 선 것을 밀어 줌
function convPush(e) {
  const ty = Math.floor((e.y + e.h + 1) / T), c = tile(Math.floor((e.x + e.w / 2) / T), ty);
  if (c !== '<' && c !== '>') return;
  const v = c === '>' ? CONV : -CONV; e.x += v; if (overlapSolid(e)) e.x -= v;
}

// ---------- 그리기 ----------
const ROBOT_FX = ['#9aa8ad', '#e0a030', '#ffd34d', '#4a5560'], ALIEN_FX = ['#d06bff', '#5a3a85', '#ff6fc0', '#ffffff'];
const MOB_FX = {b: ROBOT_FX, w: ROBOT_FX, t: ROBOT_FX, y: ROBOT_FX, p: ROBOT_FX, M: ROBOT_FX, v: ALIEN_FX, i: ALIEN_FX, l: ALIEN_FX, x: ALIEN_FX, s: ALIEN_FX, K: ALIEN_FX, kc: ALIEN_FX,
  Q: ['#c8a05a', '#3f8f7a', '#ffd34d', '#8fb83a'], egg: ['#e8f0c8', '#8fb83a']};
// 적 탄: 에너지탄(bolt) · 낙석(rock) · 초승달 칼날(crescent) · 바닥 충격파(wave)
function drawBul(b, bx, by) {
  if (b.bolt) {
    const a = Math.atan2(b.vy, b.vx), c = Math.cos(a), s = Math.sin(a);
    ctx.fillStyle = OL; ctx.fillRect(bx - 1.5, by - 1.5, 3, 3);
    for (let i = 0; i < 4; i++) { ctx.fillStyle = i ? b.bolt : '#ffffff'; ctx.globalAlpha = 1 - i * .2; ctx.fillRect(Math.round((bx - c * i * 1.2) * 2) / 2 - .5, Math.round((by - s * i * 1.2) * 2) / 2 - .5, 1.5 - i * .25, 1.5 - i * .25); }
    ctx.globalAlpha = 1; return true;
  }
  if (b.rock) {
    if (b.fy) { const k = Math.max(.3, 1 - (b.fy - by) / 120); ctx.fillStyle = '#000'; ctx.globalAlpha = .45; ctx.fillRect(Math.round((bx - 3 * k) * 2) / 2, b.fy - 1, Math.round(6 * k * 2) / 2, 1); ctx.globalAlpha = 1; }
    ctx.fillStyle = OL; ctx.fillRect(bx - 2.5, by - 2, 5, 4); ctx.fillRect(bx - 2, by - 2.5, 4, 5);
    ctx.fillStyle = '#8a8070'; ctx.fillRect(bx - 2, by - 2, 4, 4); ctx.fillStyle = '#b8b0a0'; ctx.fillRect(bx - 1.5, by - 2, 2, 1); ctx.fillStyle = '#5a5048'; ctx.fillRect(bx, by + .5, 2, 1.5);
    return true;
  }
  if (b.crescent) {
    const a = b.ang, c = Math.cos(a), s = Math.sin(a);
    for (let i = -3; i <= 3; i++) { const k = Math.abs(i), x = bx + (-s * i - c * k * k * .25) , y = by + (c * i - s * k * k * .25);
      ctx.fillStyle = OL; ctx.fillRect(Math.round(x * 2) / 2 - .5, Math.round(y * 2) / 2 - .5, 1.5, 1.5); }
    for (let i = -3; i <= 3; i++) { const k = Math.abs(i), x = bx + (-s * i - c * k * k * .25), y = by + (c * i - s * k * k * .25);
      ctx.fillStyle = k < 2 ? '#ffffff' : '#d06bff'; ctx.fillRect(Math.round(x * 2) / 2 - .25, Math.round(y * 2) / 2 - .25, 1, 1); }
    return true;
  }
  if (b.wave) {
    const col = b.col || '#ffd34d', dir = Math.sign(b.vx) || 1;
    for (let i = 0; i < 4; i++) { const h = 4 - i, x = bx - dir * i * 1.5; ctx.fillStyle = OL; ctx.fillRect(x - .75, by + 3 - h - .5, 1.5, h + .5); ctx.fillStyle = i === 0 ? '#ffffff' : col; ctx.fillRect(x - .25, by + 3 - h, .5 + (i ? .5 : 0), h); }
    return true;
  }
  return false;
}
function drawMob(e, fl, jx) {
  const f = e.face < 0, X = e.x + jx;
  switch (e.k) {
  case 'b': {
    const d = pen(X, e.y, 18, f, fl), hop = !e.ground, step = Math.floor(frame / 6 + e.x) % 2;
    d(3, 1, 12, 11, OL); d(4, 2, 10, 9, '#d8a838'); d(4, 2, 10, 2, '#f0c858'); d(4, 9, 10, 1, '#8a6420');
    d(9, 4, 5, 4, OL); d(10, 5, 3, 2, hop ? '#ff5233' : '#5ef0c8'); d(11, 5, 1, 1, '#ffffff');
    d(6, 0, 1, 2, '#9aa8ad'); d(5, -1, 3, 1, frame % 30 < 15 ? '#ff5233' : '#6b7c84');
    for (const [lx, o] of [[5, step], [11, 1 - step]]) { d(lx, 11, 3, 5 - (hop ? 1 : o), OL); d(lx + .5 | 0, 11, 2, 3 - (hop ? 1 : o), '#6b7c84'); }
    break; }
  case 'w': {
    const d = pen(X, e.y, 24, f, fl), wind = e.st === 'wind', fire = e.st === 'flame', roll = Math.floor(frame / 4 + e.x) % 2;
    d(2, 21, 18, 7, OL); d(3, 22, 16, 5, '#3a4048'); for (let i = 0; i < 4; i++) d(4 + i * 4 + roll, 23, 2, 2, '#6b7c84');
    d(4, 8, 14, 14, OL); d(5, 9, 12, 12, '#7a8a96'); d(5, 9, 12, 2, '#a8b8c4'); d(5, 17, 12, 2, '#e0a030'); d(7, 17, 2, 2, OL); d(11, 17, 2, 2, OL); d(15, 17, 2, 2, OL);
    d(6, 2, 11, 7, OL); d(7, 3, 9, 5, '#5a6872'); d(11, 4, 5, 2, fire ? '#ffffff' : wind ? (frame % 4 < 2 ? '#ffd34d' : '#ff8a3a') : '#ffb040');
    d(16, 11, 5, 4, OL); d(17, 12, 4, 2, '#9aa8ad'); d(20, 9, 4, 7, OL); d(21, 10, 2, 5, '#c8d2d6'); d(21, 9, 2, 1, wind || fire ? '#ffd34d' : '#ff8a3a');
    if (fire) { const x0 = e.face > 0 ? X + e.w : X - 24; for (let i = 0; i < 24; i += 1.5) { const k = e.face > 0 ? i : 24 - i, w = 2 + i / 6; ctx.fillStyle = ['#ffffff', '#ffd34d', '#ff8a3a'][Math.floor((i + frame) / 2) % 3]; ctx.fillRect(Math.round((x0 + k) * 2) / 2, Math.round((e.y + 7 - w / 2 + Math.sin(frame + i) * .5) * 2) / 2, 1.5, Math.round(w * 2) / 2); } }
    break; }
  case 't': {
    const d = pen(X, e.y, 24, false, fl), aim = e.st === 'aim', cx = X + e.w / 2, cy = e.y + 3;
    if (aim) { const end = rayEnd(cx, cy, e.ang, 260), n = Math.ceil(Math.hypot(end.x - cx, end.y - cy) / 1.5); ctx.fillStyle = e.t < 16 ? (frame % 4 < 2 ? '#ffffff' : '#ff5233') : '#ff5233'; ctx.globalAlpha = e.t < 16 ? .9 : .5;
      for (let i = 2; i < n; i += 2) ctx.fillRect(Math.round((cx + (end.x - cx) * i / n) * 2) / 2, Math.round((cy + (end.y - cy) * i / n) * 2) / 2, .5, .5); ctx.globalAlpha = 1; }
    ctx.fillStyle = OL; for (let i = 0; i <= 8; i += .5) ctx.fillRect(Math.round((cx + Math.cos(e.ang) * i) * 2) / 2 - .5, Math.round((cy + Math.sin(e.ang) * i) * 2) / 2 - .5, 1.5, 1.5);
    ctx.fillStyle = fl || '#9aa8ad'; for (let i = 0; i <= 7.5; i += .5) ctx.fillRect(Math.round((cx + Math.cos(e.ang) * i) * 2) / 2 - .25, Math.round((cy + Math.sin(e.ang) * i) * 2) / 2 - .25, .5, .5);
    d(1, 12, 22, 8, OL); d(2, 13, 20, 6, '#4a5560'); d(2, 13, 20, 1, '#6b7c84'); d(4, 16, 16, 1, '#e0a030');
    ell(cx, cy + 2, 6, 4.5, fl || OL); ell(cx, cy + 2, 5, 3.5, fl || '#7a8a96'); ell(cx - 1, cy + .5, 2.5, 1.5, fl || '#a8b8c4');
    ctx.fillStyle = aim || e.st === 'fire' ? (frame % 4 < 2 ? '#ff5233' : '#ffd34d') : '#5ef0c8'; ctx.fillRect(Math.round(cx * 2) / 2 - .5, cy + 2, 1, 1);
    break; }
  case 'y': {
    const tx = X - 1, ty = e.y0, cx = X + e.w / 2;
    ctx.fillStyle = OL; ctx.fillRect(tx, ty, e.w + 2, 4.5); ctx.fillStyle = fl || '#5a6872'; ctx.fillRect(tx + .5, ty, e.w + 1, 4); ctx.fillStyle = '#e0a030'; for (let i = 0; i < e.w; i += 2) ctx.fillRect(tx + 1 + i, ty + 2.5, 1, 1);
    ctx.fillStyle = e.st === 'warn' ? (frame % 4 < 2 ? '#ff5233' : '#ffffff') : '#ff5233'; ctx.fillRect(cx - .5, ty + 1, 1, 1);
    ctx.fillStyle = '#9aa8ad'; for (let y = ty + 4.5; y < e.y; y += 1) ctx.fillRect(cx - .25, Math.round(y * 2) / 2, .5, .5);
    const d = pen(X, e.y, 24, false, fl), open = e.st === 'warn' || e.st === 'drop' ? 3 : 0;
    d(7, 0, 10, 6, OL); d(8, 1, 8, 4, '#7a8a96'); d(8, 1, 8, 1, '#a8b8c4');
    d(3 - open, 4, 5, 10, OL); d(4 - open, 5, 3, 8, '#c8d2d6'); d(5 - open, 12, 3, 3, OL);
    d(16 + open, 4, 5, 10, OL); d(17 + open, 5, 3, 8, '#c8d2d6'); d(16 + open, 12, 3, 3, OL);
    break; }
  case 'p': {
    const d = pen(X, e.y, 32, false, fl), op = e.open ? 1 : 0;
    d(0, 2, 32, 22, OL); d(1, 3, 30, 20, '#4a5560'); d(1, 3, 30, 2, '#6b7c84');
    for (let i = 0; i < 30; i += 4) d(1 + i, 19, 2, 3, '#e0a030');
    d(9, 7, 14, 12, OL); d(10, 8, 12, 10, op ? '#ffd34d' : '#1d272d'); if (!op) { d(15, 8, 2, 10, '#3a4650'); d(10, 12, 12, 1, '#3a4650'); }
    d(14, -2, 4, 4, OL); d(15, -1, 2, 2, Math.sin(e.ph * 3) > 0 ? '#5ef0c8' : '#2f8f7a');
    d(3, 6, 3, 3, frame % 40 < 20 ? '#ff5233' : '#5a1a12'); d(26, 6, 3, 3, frame % 40 >= 20 ? '#ff5233' : '#5a1a12');
    break; }
  case 'v': drawTrooper(e, X, f, fl); break;
  case 'i': {
    const d = pen(X, e.y, 24, f, fl), bash = e.st === 'bash' || e.st === 'wind', step = e.vx ? Math.floor(frame / 7) % 2 : 0;
    d(5, 22, 4, 10 - step, OL); d(6, 23, 2, 8 - step, '#3a2a55'); d(11, 22, 4, 9 + step, OL); d(12, 23, 2, 7 + step, '#3a2a55');
    d(3, 9, 13, 14, OL); d(4, 10, 11, 12, '#5a3a85'); d(4, 10, 11, 2, '#7a55aa'); d(6, 15, 7, 2, '#2a1a40');
    d(4, 1, 11, 9, OL); d(5, 2, 9, 7, '#4a2a70'); d(9, 4, 5, 2, '#ff6fc0'); d(6, 0, 7, 2, '#7a55aa');
    if (e.cracks < 3) { const sx = bash ? 17 : 15; d(sx, 4, 7, 24, OL); d(sx + 1, 5, 5, 22, '#2a4a5a'); d(sx + 5, 5, 1, 22, frame % 20 < 10 ? '#5ef0c8' : '#9ffff0'); d(sx + 1, 5, 5, 1, '#5ef0c8');
      for (let c = 0; c < e.cracks; c++) d(sx + 2 + c, 9 + c * 6, 2, 3, '#ffffff'); }
    else { d(15, 13, 6, 3, OL); d(16, 14, 4, 1, '#7a55aa'); }
    break; }
  case 'l': {
    const d = pen(X, e.y, 20, f, fl), aim = e.st === 'aim';
    if (aim) { const ox = e.x + e.w / 2 + e.face * 5, oy = e.y + 5, end = rayEnd(ox, oy, e.ang, 300), n = Math.ceil(Math.hypot(end.x - ox, end.y - oy) / 1.5), lock = e.t <= 22;
      ctx.fillStyle = lock ? (frame % 4 < 2 ? '#ffffff' : '#ff6fc0') : '#ff6fc0'; ctx.globalAlpha = lock ? .95 : .45;
      for (let i = 1; i < n; i += lock ? 1 : 2) ctx.fillRect(Math.round((ox + (end.x - ox) * i / n) * 2) / 2, Math.round((oy + (end.y - oy) * i / n) * 2) / 2, .5, .5); ctx.globalAlpha = 1; }
    d(6, 20, 3, 10, OL); d(7, 21, 1, 8, '#2a1a40'); d(11, 20, 3, 10, OL); d(12, 21, 1, 8, '#2a1a40');
    d(4, 8, 11, 13, OL); d(5, 9, 9, 11, '#3a2a55'); d(4, 14, 11, 7, OL); d(5, 15, 9, 5, '#2a1a40');
    d(5, 0, 10, 9, OL); d(6, 1, 8, 7, '#2a1a40'); d(5, 0, 10, 3, '#3a2a55'); d(10, 4, 3, 2, aim ? '#ffffff' : '#ff6fc0');
    d(10, 9, 10, 3, OL); d(11, 10, 9, 1, '#9aa8ad'); d(17, 8, 2, 2, '#ff6fc0');
    break; }
  case 'x': {
    const vis = e.st === 'appear' || e.st === 'slash' || e.st === 'exposed' || e.stun;
    ctx.globalAlpha = vis ? 1 : e.st === 'vanish' ? .1 : .18 + Math.sin(frame * .2) * .06;
    const d = pen(X, e.y, 20, f, fl);
    d(4, 4, 12, 22, OL); d(5, 5, 10, 20, '#1a1426'); d(5, 5, 10, 3, '#3a2a55'); d(3, 18, 14, 10, OL); d(4, 19, 12, 8, '#1a1426');
    ctx.globalAlpha = 1;
    if (vis || frame % 40 < 4) { d(10, 8, 2, 1, '#ff3a5a'); d(13, 8, 2, 1, '#ff3a5a'); }
    if (e.st === 'appear' && frame % 4 < 2) { d(15, 10, 6, 1, '#ffffff'); }
    if (e.st === 'slash') { ctx.fillStyle = '#ff6fc0'; for (let i = 0; i < 16; i++) { const a = -1 + i / 8, r = 12; ctx.fillRect(Math.round((X + e.w / 2 + e.face * Math.cos(a) * r) * 2) / 2, Math.round((e.y + 7 + Math.sin(a) * r) * 2) / 2, 1, 1); } }
    if (e.st === 'exposed' && e.t > 30) for (let i = 0; i < 2; i++) { const a = frame * .14 + i * 3.1; ctx.fillStyle = '#ffd34d'; ctx.fillRect(Math.round((X + e.w / 2 + Math.cos(a) * 4) * 2) / 2, Math.round((e.y - 2 + Math.sin(a)) * 2) / 2, 1, 1); }
    break; }
  case 's': {
    const cx = X + e.w / 2, cy = e.y + e.h / 2, pul = Math.sin(e.ph) * .5;
    ell(cx, cy, 7.5 + pul, 9.5 + pul, fl || OL); ell(cx, cy, 6.5 + pul, 8.5 + pul, fl || (e.flash ? '#ffffff' : '#d06bff')); ell(cx, cy, 5, 7, fl || '#3a1a55'); ell(cx, cy, 3, 5, fl || '#1a0a2a');
    for (let i = 0; i < 6; i++) { const a = e.ph * 1.5 + i * 1.05, r = 2 + (i % 3) * 1.3; ctx.fillStyle = i % 2 ? '#ff6fc0' : '#d06bff'; ctx.fillRect(Math.round((cx + Math.cos(a) * r) * 2) / 2, Math.round((cy + Math.sin(a) * r * 1.4) * 2) / 2, .5, .5); }
    ctx.fillStyle = OL; ctx.fillRect(cx - 6, e.y + e.h - 1.5, 12, 2); ctx.fillStyle = '#6b7c84'; ctx.fillRect(cx - 5.5, e.y + e.h - 1, 11, 1);
    break; }
  case 'egg': {
    const w = e.t < 50 ? Math.sin(frame * .6) * .5 : 0;
    ell(X + 3.5 + w, e.y + 3.5, 3.5, 4, fl || OL); ell(X + 3.5 + w, e.y + 3.5, 2.5, 3, fl || (e.t < 50 && frame % 8 < 4 ? '#ffffff' : '#e8f0c8')); ctx.fillStyle = '#8fb83a'; ctx.fillRect(X + 2.5 + w, e.y + 2, 1, 1); ctx.fillRect(X + 4 + w, e.y + 4.5, 1, .5);
    break; }
  case 'kc': ctx.globalAlpha = .7; drawKnight(e, X, f, fl || null, true); ctx.globalAlpha = 1; break;
  case 'Q': drawQueen(e, X, f, fl); break;
  case 'M': drawMech(e, X, f, fl); break;
  case 'K': drawKnight(e, X, f, fl, false); break;
  default: return false;
  }
  return true;
}
function drawTrooper(e, X, f, fl) {
  const d = pen(X, e.y, 20, f, fl), aim = e.st === 'aim', step = e.vx ? Math.floor(frame / 7 + e.x) % 2 : 0;
  d(5, 20, 4, 10 - step, OL); d(6, 21, 2, 8 - step, '#2a1a40'); d(11, 20, 4, 9 + step, OL); d(12, 21, 2, 7 + step, '#2a1a40');
  d(4, 9, 11, 12, OL); d(5, 10, 9, 10, '#5a3a85'); d(5, 10, 9, 2, '#7a55aa'); d(5, 16, 9, 1, '#ff6fc0');
  d(4, 1, 11, 9, OL); d(5, 2, 9, 7, '#4a2a70'); d(5, 2, 9, 2, '#6a4a95'); d(9, 4, 5, 2, '#ff6fc0');
  d(11, 11, 9, 4, OL); d(12, 12, 7, 2, '#9aa8ad'); d(18, 12, 2, 2, aim ? (frame % 4 < 2 ? '#ffffff' : '#d06bff') : '#d06bff');
}
function drawQueen(e, X, f, fl) {
  // 몸 길이 30 × 높이 18(월드). 등껍질(돔) + 앞머리(턱·눈) + 다리 여섯
  const st = e.st, open = st === 'stun', wind = st === 'wind' || st === 'crouch', cx = X + e.w / 2, by = e.y + e.h, s = f ? -1 : 1;
  const rear = wind ? Math.sin(frame * .8) * .5 : 0, step = st === 'charge' ? Math.floor(frame / 2) % 2 : Math.floor(frame / 8) % 2;
  // 다리
  for (let i = 0; i < 3; i++) { const lx = cx + s * (-9 + i * 8), up = (i + step) % 2 ? 1 : 0;
    ctx.fillStyle = OL; ctx.fillRect(Math.round(lx * 2) / 2 - 1, by - 5 - up, 2, 5 + up); ctx.fillStyle = fl || '#3a2a14'; ctx.fillRect(Math.round(lx * 2) / 2 - .5, by - 4.5 - up, 1, 4 + up); }
  // 몸통(배)
  ell(cx, by - 6, 13, 3.5, fl || OL); ell(cx, by - 6, 12, 2.5, fl || '#3f8f7a');
  // 등껍질
  const sy = by - 10 - (open ? 3 : 0) + rear;
  ell(cx - s * 2, sy, 13.5, 8, fl || OL); ell(cx - s * 2, sy, 12.5, 7, fl || (e.ph2 ? '#7a5a2a' : '#8a6a32')); ell(cx - s * 3, sy - 2.5, 9, 3.5, fl || '#c8a05a'); ell(cx - s * 4, sy - 3.5, 4, 1.5, fl || '#e8c888');
  ctx.fillStyle = fl || '#5a4422'; for (let k = -1; k <= 1; k++) ctx.fillRect(Math.round((cx - s * 2 + k * 6) * 2) / 2, sy - 6, .5, 12);
  if (open) { ell(cx - s * 2, sy + 4, 9, 2.5, fl || '#ff8ab0'); ell(cx - s * 2, sy + 4, 6, 1.5, fl || (frame % 10 < 5 ? '#ffd0e0' : '#ff6fc0')); }
  if (e.ph2) { ctx.fillStyle = OL; for (const [ox, oy] of [[-6, -4], [-5, -3], [-4, -3], [3, -5], [4, -4], [4, -3], [5, -2]]) ctx.fillRect(Math.round((cx - s * 2 + s * ox) * 2) / 2, sy + oy, .5, .5); }
  // 포자 혹
  for (const [ox, r] of [[-8, 2], [-2, 2.5], [5, 1.5]]) { ell(cx - s * 2 + s * ox, sy - 6.5, r + .5, r * .8 + .5, fl || OL); ell(cx - s * 2 + s * ox, sy - 6.5, r, r * .8, fl || '#8fb83a'); ctx.fillStyle = fl || '#d8f07a'; ctx.fillRect(Math.round((cx - s * 2 + s * ox) * 2) / 2, sy - 7.5, .5, .5); }
  // 머리
  const hx = cx + s * 11, hy = by - 8 + rear;
  ell(hx, hy, 5.5, 4.5, fl || OL); ell(hx, hy, 4.5, 3.5, fl || '#3f8f7a'); ell(hx - s, hy - 1.5, 3, 1.5, fl || '#6fc2a8');
  const eye = wind || st === 'charge' ? (frame % 4 < 2 ? '#ff5233' : '#ffffff') : open ? '#9aa8ad' : '#ffd34d';
  ctx.fillStyle = OL; ctx.fillRect(Math.round((hx + s * 1.5) * 2) / 2 - .5, hy - 2, 2, 2); ctx.fillStyle = fl || eye; ctx.fillRect(Math.round((hx + s * 1.5) * 2) / 2, hy - 1.5, 1, 1);
  // 턱
  const jaw = st === 'spit' && e.t < 18 ? 1.5 : wind ? 1 : 0;
  ctx.fillStyle = OL; ctx.fillRect(Math.round((hx + s * 4) * 2) / 2 - 1, hy - 1 - jaw, 3, 1.5); ctx.fillRect(Math.round((hx + s * 4) * 2) / 2 - 1, hy + 1.5 + jaw, 3, 1.5);
  ctx.fillStyle = fl || '#c8a05a'; ctx.fillRect(Math.round((hx + s * 4) * 2) / 2 - .5, hy - .5 - jaw, 2, .5); ctx.fillRect(Math.round((hx + s * 4) * 2) / 2 - .5, hy + 2 + jaw, 2, .5);
  if (st === 'spit' && e.t < 18) ell(hx + s * 5, hy + .5, 1.5, 1.5, '#d8f07a');
  if (open) for (let i = 0; i < 3; i++) { const a = frame * .12 + i * 2.1; ctx.fillStyle = '#ffd34d'; ctx.fillRect(Math.round((hx + Math.cos(a) * 6) * 2) / 2, Math.round((hy - 7 + Math.sin(a) * 1.5) * 2) / 2, 1, 1); }
}
function drawMech(e, X, f, fl) {
  // 키 30 × 너비 26: 두 다리, 상자 몸통(가운데 노심), 머리 외눈, 어깨 미사일 통
  const s = f ? -1 : 1, cx = X + e.w / 2, by = e.y + e.h, heat = e.st === 'heat', lift = e.st === 'lift' ? Math.min(6, (22 - e.t) / 2) : 0;
  const walk = e.vx ? Math.floor(frame / 10) % 2 : 0;
  const R = (x, y, w, h, c) => { ctx.fillStyle = fl && c !== OL ? fl : c; ctx.fillRect(Math.round(x * 2) / 2, Math.round(y * 2) / 2, w, h); };
  // 다리
  for (const [k, ox] of [[0, -7], [1, 3]]) { const up = k === 0 ? lift + (walk ? 1 : 0) : (walk ? 0 : 1) * (e.vx ? 1 : 0);
    R(cx + ox - .5, by - 13 - up, 5, 13, OL); R(cx + ox, by - 12.5 - up, 4, 8, '#5a5048'); R(cx + ox - 1.5, by - 4 - up, 7, 4, OL); R(cx + ox - 1, by - 3.5 - up, 6, 3, '#c8a040'); R(cx + ox - 1, by - 3.5 - up, 6, 1, '#e8c860'); }
  // 몸통
  R(cx - 11, by - 26, 22, 14, OL); R(cx - 10.5, by - 25.5, 21, 13, '#c8a040'); R(cx - 10.5, by - 25.5, 21, 2, '#e8c860'); R(cx - 10.5, by - 15, 21, 2.5, '#4a4038');
  for (let i = 0; i < 21; i += 3) R(cx - 10.5 + i, by - 15, 1.5, 2.5, '#e0a030');
  // 노심
  const core = heat ? (frame % 6 < 3 ? '#ffffff' : '#ffd34d') : '#7a2a1a';
  R(cx - 4, by - 23, 8, 7, OL); R(cx - 3.5, by - 22.5, 7, 6, heat ? '#ff8a3a' : '#3a1a10'); R(cx - 2, by - 21.5, 4, 4, core);
  if (!heat) { R(cx - 3.5, by - 22.5, 7, 1, '#9aa8ad'); R(cx - 3.5, by - 20, 7, 1, '#9aa8ad'); R(cx - 3.5, by - 17.5, 7, 1, '#9aa8ad'); }
  // 어깨 미사일 통
  const pod = e.st === 'pods';
  for (const sd of [-1, 1]) { const px = cx + sd * 12 - 3.5; R(px, by - 30, 7, 7, OL); R(px + .5, by - 29.5, 6, 6, '#7a6a48'); for (let k = 0; k < 2; k++) for (let j = 0; j < 2; j++) R(px + 1 + k * 3, by - 29 + j * 3, 2, 2, pod ? (frame % 4 < 2 ? '#ff5233' : '#ffd34d') : '#2a2420'); }
  // 머리
  R(cx - 5, by - 31, 10, 6, OL); R(cx - 4.5, by - 30.5, 9, 5, '#8a8070');
  const aim = e.st === 'aim', eye = aim ? (frame % 4 < 2 ? '#ffffff' : '#ff5233') : heat ? '#56676f' : '#ff5233';
  R(cx + s * 1 - 1.5, by - 29, 3, 2, OL); R(cx + s * 1 - 1, by - 28.5, 2, 1, eye);
  // 팔 대포
  R(cx + s * 11 - (s > 0 ? 0 : 7), by - 22, 7, 4, OL); R(cx + s * 11 - (s > 0 ? -.5 : 6.5), by - 21.5, 6, 3, '#5a5048'); R(cx + s * 17 - (s > 0 ? 0 : 2), by - 21, 2, 2, aim ? '#ff5233' : '#2a2420');
  if (heat) for (let i = 0; i < 3; i++) { const a = frame * .12 + i * 2.1; R(cx + Math.cos(a) * 8, by - 34 + Math.sin(a) * 1.5, 1, 1, '#ffd34d'); }
}
function drawKnight(e, X, f, fl, clone) {
  if (e.hid) return;
  const s = f ? -1 : 1, cx = X + e.w / 2, by = e.y + e.h, st = e.st, step = Math.abs(e.vx) > .2 && st === 'idle' ? Math.floor(frame / 6) % 2 : 0;
  const R = (x, y, w, h, c) => { ctx.fillStyle = fl && c !== OL ? fl : c; ctx.fillRect(Math.round(x * 2) / 2, Math.round(y * 2) / 2, w, h); };
  const body = clone ? '#4a2a70' : '#2a1a40', trim = clone ? '#d06bff' : '#ffd34d', cape = clone ? '#3a1a55' : '#7a1a2a';
  // 망토
  R(cx - s * 5 - (s > 0 ? 0 : 3), by - 19, 4, 16, OL); R(cx - s * 5 - (s > 0 ? -.5 : 2.5), by - 18.5, 3, 15, cape);
  // 다리
  R(cx - 3.5, by - 8, 3, 8 - step, OL); R(cx - 3, by - 7.5, 2, 7 - step, body); R(cx + .5, by - 8, 3, 7 + step, OL); R(cx + 1, by - 7.5, 2, 6.5 + step, body);
  // 몸통 · 머리(뿔 투구)
  R(cx - 4.5, by - 17, 9, 10, OL); R(cx - 4, by - 16.5, 8, 9, body); R(cx - 4, by - 16.5, 8, 1, trim); R(cx - 1, by - 13, 2, 2, trim);
  R(cx - 3.5, by - 22, 7, 6, OL); R(cx - 3, by - 21.5, 6, 5, body); R(cx + s * .5 - 1, by - 20, 3, 1, clone ? '#ff6fc0' : '#ff3a5a');
  R(cx - 4.5, by - 24, 1.5, 3, OL); R(cx + 3, by - 24, 1.5, 3, OL);
  // 칼
  const wind = st === 'wind' || st === 'raise', glow = wind ? (frame % 4 < 2 ? '#ffffff' : '#d06bff') : '#d06bff';
  if (st === 'raise') { R(cx + s * 3 - .5, by - 34, 1.5, 14, OL); R(cx + s * 3 - .25, by - 33.5, 1, 13, glow); }
  else if (st === 'dash' || st === 'plunge') { for (let i = 0; i < 14; i++) R(cx + s * (4 + i), by - 12 + (st === 'plunge' ? i * .3 : 0), 1, 1, i < 2 ? OL : glow); }
  else { for (let i = 0; i < 12; i++) R(cx + s * (3 + i * .7), by - 9 - i * .6, 1, 1, i < 2 ? OL : glow); }
  if (st === 'rest' && !clone) for (let i = 0; i < 2; i++) { const a = frame * .14 + i * 3.1; R(cx + Math.cos(a) * 5, by - 27 + Math.sin(a), 1, 1, '#ffd34d'); }
}
// 3챕터 보스 마지막: 어둠(캐릭터와 보스 둘레만 보임)
let darkCv = null;
function drawDark() {
  const K = enemies.find(e => e.k === 'K' && e.room === cur && e.hp > 0 && e.ph3);
  if (!K) return;
  const p = pc(), tr = ctx.getTransform();
  if (!darkCv) darkCv = document.createElement('canvas');
  if (darkCv.width !== cv.width || darkCv.height !== cv.height) { darkCv.width = cv.width; darkCv.height = cv.height; }
  const d = darkCv.getContext('2d');
  d.setTransform(1, 0, 0, 1, 0, 0); d.globalCompositeOperation = 'source-over'; d.globalAlpha = 1;
  d.clearRect(0, 0, darkCv.width, darkCv.height); d.fillStyle = 'rgba(2,3,6,.86)'; d.fillRect(0, 0, darkCv.width, darkCv.height);
  d.setTransform(tr); d.globalCompositeOperation = 'destination-out'; d.fillStyle = '#000';
  const hole = (x, y, r) => { for (const [rr, a] of [[r, .3], [r * .86, .6], [r * .72, 1]]) { d.globalAlpha = a; d.beginPath(); d.arc(x, y, rr, 0, 6.29); d.fill(); } };
  hole(p.x, p.y, 48); if (!K.hid) hole(K.x + K.w / 2, K.y + 11, 24);
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.imageSmoothingEnabled = false; ctx.drawImage(darkCv, 0, 0); ctx.restore();
  // 어둠 속에서도 보여야 하는 것: 예고 공격 · 탄 · 분신의 눈
  drawHaz();
  for (const b of ebul) drawBul(b, Math.round(b.x * 2) / 2, Math.round(b.y * 2) / 2);
  for (const e of enemies) if (e.k === 'kc' && e.room === cur && e.hp > 0) { ctx.fillStyle = e.st === 'wind' && frame % 4 < 2 ? '#ffffff' : '#ff6fc0'; ctx.fillRect(Math.round((e.x + e.w / 2 + (e.face < 0 ? -1 : 0)) * 2) / 2 - .5, e.y + 2, 1.5, .5); }
}

// ---------- 2·3챕터 맵 꾸미기 ----------
// 벽·발판 색(챕터별). 1챕터 격납고: 강철 + 포자 · 2챕터 기관 구역: 녹슨 주황 철판 + 경고 줄무늬 + 배관 · 3챕터 함교: 흰 판넬 + 청록 불빛
const CH_TILE = [
  {base: '#26323a', hi: '#34444c', dark: '#1d272d', rivet: '#56676f', top: '#56676f', top2: '#8a989e', groove: '#1f2a30', plat: ['#8a989e', '#c7d0d3', '#56676f', '#2b3840', '#ffd34d'], bg: '#12181c', grid: '#161e23'},
  {base: '#3a2c22', hi: '#4c3a2c', dark: '#241a14', rivet: '#8a6a48', top: '#8a6a40', top2: '#c89a58', groove: '#2a2018', plat: ['#8a6a48', '#c89a58', '#5a4430', '#2a2018', '#ff8a3a'], bg: '#15100c', grid: '#1d1611'},
  {base: '#4a5866', hi: '#62727f', dark: '#323e48', rivet: '#9ab0c0', top: '#a8bccb', top2: '#e2eef5', groove: '#3c4955', plat: ['#b8c8d4', '#eef6fa', '#6b7c88', '#2b3840', '#5ef0c8'], bg: '#0d141b', grid: '#13202b'},
];
function drawConv(c, x, y, tx, ty, r) {
  r(0, 0, 16, 16, '#2a2420'); r(0, 0, 16, 4, OL);
  const off = Math.floor(frame / 3) % 4 * (c === '>' ? 1 : -1);
  for (let i = -4; i < 20; i += 4) { const k = ((i + off) % 16 + 16) % 16; r(k, 1, 2, 2, '#c8a040'); }
  r(0, 4, 16, 1, '#6b5a40'); r(2, 7, 3, 3, '#4a4038'); r(11, 7, 3, 3, '#4a4038'); r(3, 8, 1, 1, '#9aa8ad'); r(12, 8, 1, 1, '#9aa8ad');
  r(0, 15, 16, 1, '#15100c');
}
function drawChapterDeco(ch, c, top, tx, ty, r) {
  const hs = (tx * 7349 + ty * 1931) % 13;
  if (ch === 1) {   // 기관 구역: 윗면 경고 줄무늬, 천장 밑 배관과 김
    if (top && hs < 4) for (let k = 0; k < 16; k += 4) r(k, 0, 2, 2, '#e0a030');
    if (hs > 9 && !isSolid(tile(tx, ty + 1)) && tile(tx, ty + 1) !== '-') { r(0, 16, 16, 3, '#5a4430'); r(0, 16, 16, 1, '#8a6a48'); if (hs === 12) { r(7, 19, 2, 2, '#5a4430'); if (frame % 90 < 20) r(7.5, 21 + (frame % 20) / 2, 1, 1, '#c8d2d6'); } }
  } else if (ch === 2) {   // 함교: 윗면 청록 불빛 줄, 벽면 화면
    if (top && hs < 5) { r(2, 1, 12, 1, frame % 120 < 60 || hs % 2 ? '#5ef0c8' : '#2f8f7a'); }
    if (!top && hs === 7 && isSolid(tile(tx, ty - 1))) { r(3, 4, 10, 7, '#0d141b'); r(4, 5, 8, 5, '#12303a'); r(5, 7, 2, 2, '#5ef0c8'); r(8, 6, 3, 1, '#2f8f7a'); r(8, 8, 2, 1, '#2f8f7a'); }
  }
}
