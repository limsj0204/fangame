// ======================= 오프닝 컷신 · 배경음악 (build.py 가 src.html 의 /*INTRO*/ 자리에 넣음) =======================
// 컷신: 처음 한 판을 시작할 때(도끼를 고른 뒤) 한 번. 시작 화면 [C] 로 다시 보기
//   Space · Enter · 클릭: 다음(글자가 나오는 중이면 끝까지) · Esc: 건너뛰기
// 배경음악: 칩튠을 WebAudio 로 그때그때 연주(파일 없음). [M] 켜기 · 끄기
const CUT_SRC = __CUTS__;   // 384×216 도트 그림 여섯 장(data URL)
const cutImg = CUT_SRC.map(s => { const i = new Image(); i.src = s; return i; });
const CUTS = [
  {text: '고향 행성이 공격받던 날, 함장 양도끼는 군함 한 척에 몸을 싣고 홀로 탈출했다.', song: 'drift'},
  {text: '목적지는 단 하나. 유일하게 교신이 닿는 행성, 지구.', song: 'drift'},
  {text: '그런데… 연료가 줄어드는 속도가 이상하다.', song: 'uneasy'},
  {text: '[비상 경보] 격납고에 정체불명의 생명체 다수! 연료 셀이 먹히고 있다!', song: 'alarm', red: true},
  {text: '무기고는 텅 비었다. 함장실에 남은 무기는 벽에 걸린 도끼 한 자루뿐.', song: 'resolve'},
  {text: '연료를 되찾아야 지구에 닿는다. 함장 양도끼, 출격한다!', song: 'heroic'},
];
const CUT_FADE = 450, CUT_CPS = 26, CUT_HOLD = 4200;   // 페이드(ms) · 글자 속도(초당) · 다 나온 뒤 저절로 넘어가기까지(ms)
const store = {get: k => { try { return localStorage.getItem(k); } catch (_) { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch (_) {} }};
function startIntro(w) { ui = {k: 'intro', i: 0, t0: performance.now(), w, out: 0}; }
function introNext(skip) {
  const now = performance.now(), el = now - ui.t0, n = [...CUTS[ui.i].text].length, shown = (el - CUT_FADE) / 1000 * CUT_CPS;
  if (ui.out) return;
  if (!skip && shown < n) { ui.t0 = now - CUT_FADE - n / CUT_CPS * 1000; return; }   // 글자 먼저 다 보이기
  ui.out = now; ui.skip = skip;
  if (ui.i === 4) { snd(1800, .12, 'square', .05, 2600); noise(.08, .12, 3000); }   // 도끼를 벽에서 뗌
}
function introEnd() { store.set('axe-intro', '1'); const w = ui.w; ui = null; if (w === -2) return;   // 훈련실 테스트 메뉴에서 본 거면 훈련실로
  if (w === -3) { ui = {k: 'wsel'}; return; }   // 새 게임이면 오프닝 다음에 도끼 고르기
  if (w === undefined || w < 0) { ui = {k: 'title'}; return; } startRun(w); }
function introKey(code) {
  if (code === 'Escape') introNext(true);
  else if (code === 'Space' || code === 'Enter' || code === 'KeyJ' || code === 'KeyX' || code === 'KeyS') introNext(false);
}
function drawIntro() {
  const now = performance.now();
  if (ui.out && now - ui.out > CUT_FADE * .7) {
    if (ui.skip || ui.i === CUTS.length - 1) return introEnd();
    ui.i++; ui.t0 = now; ui.out = 0;
  }
  const C = CUTS[ui.i], el = now - ui.t0, im = cutImg[ui.i], n = [...C.text].length, shown = Math.max(0, (el - CUT_FADE) / 1000 * CUT_CPS);
  if (shown >= n + CUT_HOLD / 1000 * CUT_CPS && !ui.out) introNext(false);
  ctx.fillStyle = '#000'; ctx.fillRect(0, 0, VW, VH);
  let sx = 0, sy = 0;
  if (C.red && el < 900) { const k = (900 - el) / 900 * 3; sx = Math.round((Math.random() - .5) * k * 2) / 2; sy = Math.round((Math.random() - .5) * k * 2) / 2; }
  ctx.save(); ctx.translate(sx, sy); ctx.scale(1.25, 1.25);   // 384×216 → 480×270 (1920×1080 에서 정확히 5배)
  if (im.complete && im.naturalWidth) ctx.drawImage(im, 0, 0);
  introOverlay(ui.i, el);
  ctx.restore();
  if (C.red) { ctx.fillStyle = '#ff2010'; ctx.globalAlpha = .08 + .1 * (Math.sin(el / 1000 * 6.3) * .5 + .5); ctx.fillRect(0, 0, VW, VH); ctx.globalAlpha = 1; }
  // 자막 상자
  ctx.fillStyle = 'rgba(2,4,8,.78)'; ctx.fillRect(0, VH - 50, VW, 50);
  ctx.fillStyle = C.red ? '#ff5233' : '#2f8f7a'; ctx.fillRect(0, VH - 50, VW, 1);
  const vis = [...C.text].slice(0, Math.floor(shown)).join(''), lines = wrap(vis, VW - 56, F9);
  lines.forEach((l, i) => txt(l, 28, VH - 33 + i * 14, C.red ? '#ffb0a0' : '#e8eef0', 'left', F9));
  if (shown >= n && Math.floor(now / 400) % 2) txt('▼', VW - 22, VH - 12, '#ffd34d', 'center', F7);
  txt(isTouch ? '탭: 다음 · 여기를 탭: 건너뛰기' : 'Space 다음 · Esc 건너뛰기', VW - 10, 12, '#56676f', 'right', F7);
  for (let i = 0; i < CUTS.length; i++) { ctx.fillStyle = i === ui.i ? '#ffd34d' : i < ui.i ? '#8a6d1f' : '#2a3439'; ctx.fillRect(10 + i * 7, 8, 5, 2); }
  // 페이드
  const a = ui.out ? Math.min(1, (now - ui.out) / (CUT_FADE * .7)) : Math.max(0, 1 - el / CUT_FADE);
  if (a > 0) { ctx.fillStyle = '#000'; ctx.globalAlpha = a; ctx.fillRect(0, 0, VW, VH); ctx.globalAlpha = 1; }
}
// 그림 위 움직이는 것들(그림 좌표 384×216)
let cutStars = null;
function introOverlay(i, el) {
  const t = el / 1000;
  if (i === 0) {   // 반짝이는 별, 엔진 불빛
    if (!cutStars) { let q = 7; const r = () => (q = q * 16807 % 2147483647) / 2147483647; cutStars = Array.from({length: 26}, () => ({x: Math.floor(r() * 384), y: Math.floor(r() * 216), p: r() * 6, s: .8 + r() * 1.6})); }
    for (const s of cutStars) { const b = Math.sin(t * s.s + s.p); if (b > .6) { ctx.fillStyle = b > .9 ? '#ffffff' : '#9fb8ff'; ctx.fillRect(s.x, s.y, 1, 1); if (b > .93) { ctx.fillRect(s.x - 1, s.y, 3, 1); ctx.fillRect(s.x, s.y - 1, 1, 3); } } }
  } else if (i === 2) {   // 연료 계기: 23% → 3%, 낮아지면 빨갛게 깜빡임
    const f = Math.max(3, 23 - Math.max(0, t - .9) * 7.5), lit = f / 100 * 8, low = f < 12, bl = low && Math.floor(t * 4) % 2;
    ctx.fillStyle = '#012932'; ctx.fillRect(143, 107, 82, 13);
    ctx.fillStyle = '#02b1bc'; ctx.fillRect(143, 107, 82, 1); ctx.fillRect(143, 119, 82, 1); ctx.fillRect(143, 107, 1, 13); ctx.fillRect(224, 107, 1, 13);
    for (let k = 0; k < 8; k++) {
      const x = 146 + k * 9.75 | 0, on = Math.min(1, Math.max(0, lit - k));
      ctx.fillStyle = '#024a52'; ctx.fillRect(x, 110, 8, 7);
      if (on > 0) { ctx.fillStyle = low ? (bl ? '#ff5233' : '#7a1a12') : '#ffb040'; ctx.fillRect(x, 110, Math.max(1, Math.round(8 * on)), 7); }
    }
    ctx.save(); ctx.scale(.8, .8); txt('FUEL ' + Math.round(f) + '%', 184 / .8, 101 / .8, low ? (bl ? '#ff5233' : '#ffb0a0') : '#5ef0c8', 'center', F7); ctx.restore();
    if (low && Math.floor(t * 4) % 2) { ctx.save(); ctx.scale(.8, .8); txt('! 연료 부족', 184 / .8, 128 / .8, '#ff5233', 'center', F7); ctx.restore(); }
    if (!ui.tick || t - ui.tick > .25) { ui.tick = t; if (t > .9 && f > 3) snd(low ? 1200 : 900, .03, 'square', .025, low ? 1000 : 880); }
  } else if (i === 3) {   // 경보 불빛이 돎
    const k = Math.floor(t * 3) % 2;
    ctx.fillStyle = k ? '#ff5233' : '#5a1a12'; ctx.fillRect(36, 0, 10, 3); ctx.fillRect(300, 0, 10, 3);
  } else if (i === 4) {   // 도끼날 반짝
    const q = (t * .7) % 1;
    if (q < .35) { const k = q / .35, x = 276 + k * 18, y = 38 + k * 26; ctx.fillStyle = '#ffffff'; ctx.fillRect(x | 0, y | 0, 1, 1); ctx.fillRect((x | 0) - 2, y | 0, 5, 1); ctx.fillRect(x | 0, (y | 0) - 2, 1, 5); }
  } else if (i === 5) {   // 복도 끝 빨간 불빛이 깜빡임
    if (Math.floor(t * 2.5) % 3 === 0) { ctx.fillStyle = '#ff5233'; ctx.globalAlpha = .35; ctx.fillRect(206, 103, 12, 2); ctx.globalAlpha = 1; }
  }
}

// ---------- 배경음악: 작은 칩튠 연주기 ----------
// 곡: 16분음표 칸 단위. 트랙마다 음 [칸, midi, 길이] 목록. 앞을 미리 0.15초씩 예약해서 연주
const MUS = {on: store.get('axe-bgm') !== 'off', vol: .16, cur: null, want: null, out: null, nb: null};
const NOTE = {c: 0, d: 2, e: 4, f: 5, g: 7, a: 9, b: 11};
const midi = s => { const m = /^([a-g])(#|b)?(-?\d)$/.exec(s); return 12 * (+m[3] + 1) + NOTE[m[1]] + (m[2] === '#' ? 1 : m[2] === 'b' ? -1 : 0); };
const hz = m => 440 * 2 ** ((m - 69) / 12);
// "a4 . c5 - e5" → 칸마다: 음 · '.' 쉼 · '-' 앞 음 이어서
function mel(str) {
  const out = []; let last = null;
  str.trim().split(/\s+/).forEach((tk, i) => { if (tk === '-') { if (last) last[2]++; } else if (tk === '.') last = null; else { last = [i, midi(tk), 1]; out.push(last); } });
  return out;
}
// 화음 진행으로 만들기. chords: 마디마다 [밑음, 구성음(반음)]. pat: 16칸 무늬
//   bass: R 밑음 · O 한 옥타브 위 · F 5도 · '-' 이어서 · '.' 쉼   arp: 숫자 = 구성음 번호   drum: k 킥 · s 스네어 · h 하이햇 · x 킥+햇 · o 열린 햇 · t 탐
function song(bpm, chords, o) {
  const bars = chords.length, len = bars * 16, S = {bpm, len, tr: []};
  const per = (pat, f) => { const r = []; chords.forEach(([root, iv], b) => { let last = null; pat.split(' ').forEach((tk, i) => { if (tk === '-') { if (last) last[2]++; return; } if (tk === '.') { last = null; return; } const m = f(tk, root, iv); if (m === null) { last = null; return; } last = [b * 16 + i, m, 1]; r.push(last); }); }); return r; };
  if (o.bass) S.tr.push({i: 'bass', n: per(o.bass, (tk, r) => tk === 'R' ? r : tk === 'O' ? r + 12 : tk === 'F' ? r + 7 : tk === 'L' ? r - 5 : null)});
  if (o.arp) S.tr.push({i: o.arpI || 'arp', n: per(o.arp, (tk, r, iv) => r + (o.arpUp || 24) + iv[+tk % iv.length] + (+tk >= iv.length ? 12 : 0))});
  if (o.pad) S.tr.push({i: 'pad', n: chords.flatMap(([r, iv], b) => iv.slice(0, 4).map(x => [b * 16, r + 12 + x, 16]))});
  if (o.drum) { const pats = Array.isArray(o.drum) ? o.drum : [o.drum]; const d = []; for (let b = 0; b < bars; b++) pats[b % pats.length].split(' ').forEach((tk, i) => { if (tk !== '.') d.push([b * 16 + i, tk, 1]); }); S.tr.push({i: 'drum', n: d}); }
  if (o.lead) S.tr.push({i: o.leadI || 'lead', n: mel(o.lead)});
  if (o.lead2) S.tr.push({i: 'lead2', n: mel(o.lead2)});
  if (o.siren) S.tr.push({i: 'siren', n: mel(o.siren)});
  return S;
}
const m3 = [0, 3, 7, 10], M3 = [0, 4, 7, 11], m9 = [0, 3, 7, 10, 14], M7 = [0, 4, 7, 11], D7 = [0, 4, 7, 10], sus = [0, 5, 7, 10];
const SONGS = {
  // 컷신 1·2: 별 사이를 떠도는 느린 곡
  drift: song(76, [[45, m9], [41, M7], [48, M7], [43, [0, 4, 7, 14]]], {
    bass: 'R - - - - - - - F - - - - - - -', pad: 1,
    arp: '0 . 1 . 2 . 3 . 4 . 3 . 2 . 1 .', arpI: 'bell', arpUp: 24,
    lead: 'e5 - - - - - d5 - c5 - - - - - - - . . . . . . . . . . . . . . . . a4 - - - - - c5 - e5 - - - - - - - g5 - - - f#5 - d5 - b4 - - - - - - -', leadI: 'soft'}),
  // 3: 이상한 낌새(반음씩 내려가는 베이스, 시계 소리)
  uneasy: song(76, [[45, [0, 3, 7]], [44, [0, 4, 7, 11]], [43, [0, 4, 9]], [42, [0, 3, 6, 9]]], {
    bass: 'R - - - - - - - - - - - - - - -', pad: 1,
    arp: '. . . . 2 . . . . . . . 1 . . .', arpI: 'bell', arpUp: 36,
    drum: '. . . . h . . . . . . . h . . .'}),
  // 4: 비상 경보
  alarm: song(140, [[45, [0, 3, 7]], [45, [0, 3, 7]], [46, [0, 4, 7]], [44, [0, 4, 7]]], {
    bass: 'R R O R R R O R R R O R R R O R', drum: 'x . h . s . h k x . h . s . h h',
    siren: 'e5 - - - - - - - a#4 - - - - - - - e5 - - - - - - - a#4 - - - - - - - e5 - - - - - - - a#4 - - - - - - - e5 - - - - - - - a#4 - - - - - - -'}),
  // 5: 각오(점점 커짐)
  resolve: song(104, [[50, m3], [46, M7], [48, [0, 4, 7]], [52, [0, 4, 7, 10]]], {
    bass: 'R - - R - - R - R - - R - - R -', pad: 1, arp: '0 1 2 3 0 1 2 3 0 1 2 3 0 1 2 3', arpUp: 12,
    drum: ['t . . . . . . . t . . . . . . .', 't . . . t . . . t . . . t . t t', 'k . . . k . . . k . . . k . k .', 'k . k . s . k . k . k . s s s s'],
    lead: 'a4 - - - - - - - - - - - - - - - a#4 - - - - - - - - - - - - - - - c5 - - - - - - - - - - - - - - - b4 - - - - - - - g#4 - - - - - - -'}),
  // 6: 출격(주제 선율)
  heroic: song(132, [[45, m3], [41, M7], [48, M3], [43, [0, 4, 7]]], {
    bass: 'R . R O R . R O R . R O R . F O', drum: 'k . h . s . h . k k h . s . h o', arp: '0 2 1 2 0 2 1 2 0 2 1 2 0 2 1 2', arpUp: 24,
    lead: 'a4 . c5 . e5 - - d5 c5 . d5 . e5 - - - f5 . e5 . c5 - - a4 - - c5 . d5 - - - e5 . g5 . e5 - - c5 - - d5 . e5 - - - d5 - - - b4 - - - g4 . a4 . b4 . d5 .'}),
  // 1챕터 격납고: 어둡고 낮게 깔리는 곡
  ch1: song(112, [[38, m3], [34, M7], [36, [0, 4, 7, 9]], [33, [0, 4, 7, 10]], [38, m3], [34, M7], [41, [0, 4, 7]], [33, [0, 4, 7, 10]]], {
    bass: 'R . . R . . R . R . O . R . F .', drum: ['k . h . s . h . k . h k s . h .', 'k . h . s . h . k . h k s . h h'],
    arp: '0 . 2 . 1 . 3 . 0 . 2 . 1 . 3 .', arpI: 'bell', arpUp: 24,
    lead: '. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . d5 - - f5 - - e5 - d5 - c5 - a4 - - - f4 - - a4 - - c5 - a#4 - a4 - f4 - - - e4 - - - g4 - - - a4 - c#5 - e5 - - - c5 - - - a#4 - - - a4 - - - e4 - - -'}),
  // 2챕터 기관 구역: 쇳소리 나는 공장 박자
  ch2: song(124, [[40, m3], [40, m3], [36, M7], [38, [0, 4, 7]], [40, m3], [40, m3], [36, M7], [35, [0, 4, 7, 10]]], {
    bass: 'R R . R O . R R . R O . R . O R', drum: ['k . h t s . h . k k h . s . t t', 'k . h . s . h k . k h . s h t s'],
    arp: '0 . . 2 . . 1 . . 3 . . 2 . 1 .', arpUp: 24,
    lead: '. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . e5 - g5 - b5 - - - a5 - g5 - f#5 - e5 - d5 - - - e5 - - - b4 - - - . . . . e5 - g5 - b5 - - - c6 - b5 - a5 - g5 - f#5 - - - g5 - a5 - b5 - - - - - - - - - - -'}),
  // 3챕터 함교: 긴장감 있는 단조
  ch3: song(128, [[42, m3], [38, M7], [40, [0, 4, 7]], [37, [0, 4, 7, 10]], [42, m3], [38, M7], [45, [0, 4, 7]], [37, [0, 4, 7, 10]]], {
    bass: 'R . R . R . R O R . R . R . F O', drum: ['k . h h s . h . k . h h s . h h', 'k . h h s . h k k . h h s s h o'], pad: 1,
    arp: '0 1 2 3 2 1 0 1 2 3 2 1 0 1 2 3', arpI: 'bell', arpUp: 24,
    lead: 'f#5 - - - c#6 - - - b5 - a5 - f#5 - - - d5 - - - f#5 - a5 - g#5 - - - e5 - - - e5 - g#5 - b5 - - - a5 - g#5 - e5 - - - c#5 - - - e#5 - - - g#5 - - - b5 - - - f#5 - - - c#6 - - - b5 - a5 - f#5 - - - d5 - f#5 - a5 - - - c#6 - b5 - a5 - g#5 - - - - - - - e#5 - - - c#5 - - -'}),
  // 보스: 빠르고 거센 곡
  boss: song(152, [[45, m3], [45, m3], [41, M7], [43, [0, 4, 7]], [45, m3], [45, m3], [46, [0, 4, 7]], [44, [0, 4, 7, 10]]], {
    bass: 'R R O R R R O R R R O R F F O F', drum: ['x . h k s . h . x k h . s . s h', 'x . h k s . h k x k h . s s s s'],
    arp: '0 1 2 1 0 1 2 1 0 1 2 1 0 1 2 1', arpUp: 24,
    lead: 'a5 - - - e5 - - - a5 - b5 - c6 - b5 - a5 - - - e5 - - - c5 - d5 - e5 - - - f5 - - - c6 - - - a5 - - - f5 - - - g5 - - - b5 - d6 - b5 - g5 - - - a5 - - - e5 - - - a5 - b5 - c6 - d6 - e6 - - - - - - - d6 - c6 - b5 - a5 - a#5 - - - f5 - - - g#5 - - - b5 - - -'}),
};
function musInit() {
  if (!ac || MUS.g) return;
  MUS.g = ac.createGain(); MUS.g.gain.value = MUS.on ? MUS.vol : 0; MUS.g.connect(ac.destination);
  const b = ac.createBuffer(1, ac.sampleRate, ac.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; MUS.nb = b;
  const re = new Float32Array([0, ...Array.from({length: 15}, (_, k) => Math.sin(Math.PI * (k + 1) * .25) * 2 / (Math.PI * (k + 1)))]), im0 = new Float32Array(16);
  MUS.pulse = ac.createPeriodicWave(re, im0);   // 25% 펄스파
}
function musToggle() {
  MUS.on = !MUS.on; store.set('axe-bgm', MUS.on ? 'on' : 'off');
  if (MUS.g) MUS.g.gain.setTargetAtTime(MUS.on ? MUS.vol : 0, ac.currentTime, .05);
  banner = {text: '배경음악 ' + (MUS.on ? '켜짐' : '꺼짐') + ' · [M]', c: '#9aa8ad', t: 80};
}
// 지금 틀 곡
function wantSong() {
  if (ui && ui.k === 'intro') return CUTS[ui.i].song;
  if (ui && ui.k === 'over') return null;
  if ((mode === 'run' && run || tch != null) && ROOMS && ROOMS[cur]) {   // 한 판, 또는 훈련실 시험장
    if (ROOMS[cur].kind === 'boss' && enemies.some(e => e.boss && e.hp > 0)) return 'boss';
    return ['ch1', 'ch2', 'ch3'][chNow()];
  }
  return 'drift';
}
function musTick() {
  if (!ac) return;
  musInit();
  const w = wantSong();
  if ((MUS.cur && MUS.cur.name) !== w) {
    if (MUS.cur) { const g = MUS.cur.g; g.gain.setTargetAtTime(0, ac.currentTime, .25); setTimeout(() => g.disconnect(), 1500); }
    MUS.cur = null;
    if (w) { const g = ac.createGain(); g.gain.value = CUTS.some(c => c.song === w) ? 1.5 : 1;   // 컷신 곡은 조금 크게(효과음이 거의 없음)
      g.connect(MUS.g); MUS.cur = {name: w, s: SONGS[w], step: 0, t: ac.currentTime + .08, g}; }
  }
  const c = MUS.cur; if (!c) return;
  if (c.t < ac.currentTime - .5) c.t = ac.currentTime + .05;   // 탭이 쉬었다 오면 따라잡기
  const dt = 60 / c.s.bpm / 4;
  while (c.t < ac.currentTime + .15) {
    const st = c.step % c.s.len;
    for (const tr of c.s.tr) for (const n of tr.n) if (n[0] === st) playNote(tr.i, n[1], n[2] * dt, c.t, c.g);
    c.step++; c.t += dt;
  }
}
function playNote(ins, m, dur, t, out) {
  const env = (g, a, peak, d, sus, rel) => { g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(peak, t + a); g.gain.setTargetAtTime(peak * sus, t + a, d); g.gain.setTargetAtTime(0, t + Math.max(a, dur - .01), rel); };
  const osc = (type, f) => { const o = ac.createOscillator(); if (type === 'pulse') o.setPeriodicWave(MUS.pulse); else o.type = type; o.frequency.value = f; return o; };
  const end = t + dur + .6;
  if (ins === 'drum') {
    if (m === 'k' || m === 'x') { const o = osc('sine', 140), g = ac.createGain(); o.frequency.setValueAtTime(140, t); o.frequency.exponentialRampToValueAtTime(42, t + .12); g.gain.setValueAtTime(.5, t); g.gain.exponentialRampToValueAtTime(.001, t + .18); o.connect(g).connect(out); o.start(t); o.stop(t + .2); }
    if (m === 't') { const o = osc('triangle', 110), g = ac.createGain(); o.frequency.setValueAtTime(130, t); o.frequency.exponentialRampToValueAtTime(70, t + .2); g.gain.setValueAtTime(.35, t); g.gain.exponentialRampToValueAtTime(.001, t + .25); o.connect(g).connect(out); o.start(t); o.stop(t + .26); }
    if (m === 's' || m === 'h' || m === 'x' || m === 'o') {
      const s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(), sn = m === 's', L = sn ? .14 : m === 'o' ? .16 : .035;
      s.buffer = MUS.nb; f.type = sn ? 'bandpass' : 'highpass'; f.frequency.value = sn ? 1800 : 7000;
      g.gain.setValueAtTime(sn ? .32 : .12, t); g.gain.exponentialRampToValueAtTime(.001, t + L);
      s.connect(f).connect(g).connect(out); s.start(t, Math.random() * .5); s.stop(t + L + .01);
      if (sn) { const o = osc('triangle', 190), g2 = ac.createGain(); g2.gain.setValueAtTime(.18, t); g2.gain.exponentialRampToValueAtTime(.001, t + .08); o.connect(g2).connect(out); o.start(t); o.stop(t + .09); }
    }
    return;
  }
  const f = hz(m), g = ac.createGain();
  if (ins === 'bass') { const o = osc('triangle', f); env(g, .005, .42, .15, .7, .03); o.connect(g).connect(out); o.start(t); o.stop(end); }
  else if (ins === 'arp') { const o = osc('pulse', f); env(g, .003, .07, .06, .3, .02); o.connect(g).connect(out); o.start(t); o.stop(end); }
  else if (ins === 'bell') { const o = osc('sine', f), o2 = osc('sine', f * 2.01), g2 = ac.createGain(); g2.gain.value = .3; env(g, .002, .09, .35, .0, .1); o.connect(g); o2.connect(g2).connect(g); g.connect(out); o.start(t); o2.start(t); o.stop(t + 1.2); o2.stop(t + 1.2); }
  else if (ins === 'pad') {
    const lp = ac.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 900;
    for (const det of [-7, 7]) { const o = osc('sawtooth', f); o.detune.value = det; o.connect(lp); o.start(t); o.stop(end + .6); }
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.022, t + .35); g.gain.setTargetAtTime(0, t + dur - .05, .35); lp.connect(g).connect(out);
  }
  else if (ins === 'lead' || ins === 'lead2' || ins === 'soft') {
    const o = osc(ins === 'soft' ? 'triangle' : 'square', f), lfo = osc('sine', 5.5), lg = ac.createGain();
    lg.gain.setValueAtTime(0, t); lg.gain.linearRampToValueAtTime(f * .012, t + .25); lfo.connect(lg).connect(o.frequency);
    env(g, .01, ins === 'soft' ? .16 : .075, .2, .75, .05); o.connect(g).connect(out); o.start(t); lfo.start(t); o.stop(end); lfo.stop(end);
  }
  else if (ins === 'siren') { const o = osc('square', f), g0 = .06; o.frequency.setValueAtTime(f * .97, t); o.frequency.linearRampToValueAtTime(f, t + .08); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(g0, t + .02); g.gain.setValueAtTime(g0, t + dur - .03); g.gain.linearRampToValueAtTime(0, t + dur); o.connect(g).connect(out); o.start(t); o.stop(t + dur + .05); }
}
