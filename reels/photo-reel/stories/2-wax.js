// Reel 2: a wire end pokes the cheek until a ball of wax covers it. 18 s.
T[6].s = 0.82; T[7].s = 0.7; // these two are close to the camera here
const POKES = [0.3, 1.25, 2.6, 3.5, 4.25, 4.85], TIP = [1003, 1168], KNOT = [962, 1166]; // wire tip and middle of the wax, on the photo
const poke = (t) => POKES.reduce((m, p) => Math.max(m, ss(p - 0.14, p, t) * (1 - ss(p + 0.24, p + 0.5, t))), 0);
const hitAt = (t, k = 7) => POKES.reduce((m, p) => (t >= p ? Math.max(m, Math.exp(-k * (t - p))) : m), 0);
// How far the cheek stands off from where it meets the wire.
const cheekOff = (t) => t < 5.6 ? 74 * (1 - poke(t)) - 10 * poke(t) + 3 * Math.sin(t * 5) : t < 11 ? lerp(74, 86, ss(5.6, 6.2, t)) + 4 * Math.sin(t * 2.2) : keys(t, [[11, 86], [11.32, 40], [11.55, 64], [11.85, 44], [12.1, 52], [12.35, 47], [13.7, 47], [14.4, 460]]) + (t > 12.5 && t < 13.9 ? 7 * Math.sin(t * 9) : 0);
const PRESS = [9.15, 9.75, 10.35], press = (t) => PRESS.reduce((m, p) => (t >= p ? Math.max(m, Math.exp(-6 * (t - p)) * Math.cos(17 * (t - p))) : m), 0);

function feel(t, i) { // tooth i, or the cheek when i is 'cheek'
  const ck = i === 'cheek', at = ck ? 9 : i, near = ck ? 1 : 0.72 ** Math.max(0, 6 - at), hurt = poke(t), look = ck ? -1 : at < 7 ? 1 : -0.6, y = { lean: 1.6 * Math.sin(t * 2.2 + at), lift: 2 * Math.sin(t * 3.1 + at), sq: 0, warm: 0 }; let m;
  if (t < 5.6) {
    const big = near > 0.5 || ck; m = hurt > 0.45 ? mood(big ? 'scream' : 'fear', { tear: ck || i === 6 ? 1 : 0, lx: look }) : mood(big ? 'sad' : 'fear', { tear: t > 0.8 && (ck || i >= 5) ? 1 : 0, lx: look * 0.95, ly: 0.3 });
    const h = hitAt(t, 5); y.lean += near * (-34 * h * Math.cos((t % 10) * 26) * 0.6 + 2.5 * hurt * Math.sin(t * 77 + at)); y.lift += near * 34 * h; y.warm = near * hurt * 0.9; y.sq = -0.05 * h * near;
  } else if (t < 7.1) m = mood('look', { lx: look * (ck ? 0.7 : 0.15), eye: 1.2, mh: 15 }), y.lift += 16 * pop(t - 5.95, 0.5);
  else if (t < 8.75) m = mood((Math.floor(t * 1.6) + at) % 3 ? 'smile' : 'ooh', { lx: look * 0.6, ly: -0.7 });
  else if (t < 10.95) { const p = Math.abs(press(t)); m = i === 6 ? mood(p > 0.3 ? 'joy' : 'hold', { lx: 0.9, ly: 0.8 }) : mood(p > 0.3 ? 'grin' : 'ooh', { lx: look * 0.95, ly: 0.7 }); y.lean += -9 * p * near; y.sq = 0.06 * p * near; }
  else if (t < 11.32) m = mood('wince', { mh: 8, wob: 3 }); // bracing for the next poke
  else if (t < 12.55) { m = mood(t < 11.7 ? 'look' : 'relief', { lx: look * 0.8, ly: 0.2 }); y.lift += 8 * Math.exp(-3 * (t - 11.32)) * Math.sin((t - 11.32) * 14); y.sq = 0.05 * ss(11.8, 12.3, t) * (1 - ss(12.3, 12.6, t)); }
  else if (t < 15.1) { m = mood('joy', { happy: Math.sin(t * 2.1 + at * 1.3) > -0.2 ? 1 : 0, lx: look * 0.6 }); y.lift += 22 * Math.abs(Math.sin(t * 6.2 + at * 0.6)); y.sq = 0.03 * Math.sin(t * 12.4 + at); }
  else { const u = t - 15.1; m = (i === 5 && u > 0.7 && u < 1.5) || (i === 4 && u > 1.7 && u < 2.3) ? mood('joy') : mood('grin', { ly: at > 3 && at < 7 && u < 2 ? -0.5 : 0 }); y.lift += 7 * Math.abs(Math.sin(t * 5 + at * 0.6)) * (1 - ss(2.4, 2.9, u)); }
  return { m, y };
}
const MARKS = [5.6, 7.1, 8.75, 10.95, 11.32, 11.7, 12.55, 15.1];
function live(t, i) { // eases between moods, blinks, and opens the mouth on its own sounds
  const cur = feel(t, i), last = MARKS.filter((x) => x <= t).pop(), n = i === 'cheek' ? 10 : i;
  if (last && t - last < 0.18) { const k = ss(0, 0.18, t - last), pr = feel(last - 0.001, i), m = mix(pr.m, cur.m, k); for (const f of ['happy', 'squeeze', 'grit']) m[f] = k < 0.4 ? pr.m[f] : cur.m[f]; cur.m = m; cur.y = mix(pr.y, cur.y, k); }
  const b = Math.floor(t / 1.7), at = (b + 0.2 + 0.6 * rand(b * 7 + n)) * 1.7; cur.m.eye *= 1 - 0.95 * Math.max(0, 1 - Math.abs(t - at) / 0.075);
  const v = (window.ASSETS.mouth?.[frameNo] || [])[i === 6 ? 0 : i === 5 ? 1 : 2] || 0; if (v > 0.04 && !cur.m.grit && (n === 10 || i === 5 || i === 6)) { cur.m.mh = Math.max(cur.m.mh * 0.55, 0) + 17 * v; cur.m.by -= 3 * v; cur.y.lift += 4 * v; } return cur;
}
const view = (t) => {
  const z = keys(t, [[0, 1.62], [0.3, 2.0], [1.2, 1.85], [2.3, 1.8], [5.2, 2.15], [5.9, 1.5], [8.6, 1.55], [9.1, 1.95], [10.7, 2.05], [11.3, 1.8], [12.5, 1.9], [13.7, 1.65], [14.4, 1.0], [15.0, 1.03], [15.4, 1.42], [18, 1.5]]);
  const x = keys(t, [[0, 866], [5.2, 880], [5.9, 880], [8.6, 880], [9.1, 925], [10.7, 930], [11.3, 868], [13.7, 860], [14.4, 592], [15.0, 592], [15.4, 645]]), y = keys(t, [[0, 1100], [5.2, 1105], [5.9, 1010], [8.6, 1010], [9.1, 1120], [10.7, 1125], [11.3, 1095], [13.7, 1080], [18, 1075]]);
  const h = 13 * hitAt(t, 7) + (t > 9.1 && t < 11 ? 4 * Math.abs(press(t)) : 0) + (t > 5.95 ? 5 * Math.exp(-9 * (t - 5.95)) : 0);
  return { x: x + h * Math.sin(t * 97) + 3 * Math.sin(t * 0.9), y: y + h * Math.cos(t * 83) + 3 * Math.sin(t * 1.3), z: z * (1 + 0.07 * hitAt(t, 9)), r: 0.012 * Math.sin(t * 0.8) + 0.0016 * h * Math.sin(t * 71) };
};

function cheek(t, me) { // soft inner cheek, textured with the photo's own tissue
  const off = cheekOff(t), sore = t < 11.3 ? ss(0.2, 0.5, t) : 1 - ss(11.4, 12.4, t), touch = t > 11.2 && t < 14 ? 1 : 0; if (off > 430) return;
  const edge = (y) => 948 + ((y - 1130) / 480) ** 2 * 190 + off + 7 * Math.sin(y / 63 + t * 1.7) + 16 * touch * Math.exp(-(((y - 1166) / 75) ** 2)), p = new Path2D(); let first = true;
  for (let y = 420; y <= 1900; y += 14) { const [X, Y] = S(edge(y), y); first ? p.moveTo(X, Y) : p.lineTo(X, Y); first = false; } const [rx, ry] = S(2100, 1900), [qx, qy] = S(2100, 420); p.lineTo(rx, ry); p.lineTo(qx, qy); p.closePath();
  cx.save(); cx.shadowColor = 'rgba(40,0,6,.75)'; cx.shadowBlur = 46; cx.shadowOffsetX = -16; cx.fillStyle = '#c9474d'; cx.fill(p); cx.restore(); cx.save(); cx.clip(p);
  const k = C.z, [ox, oy] = S(880 + off, 420), [ex] = S(edge(1130), 1130); cx.imageSmoothingQuality = 'high'; cx.drawImage(window.TISSUE, 680, 1360, 420, 340, ox, oy, 1230 * k, 1500 * k);
  const g = cx.createLinearGradient(ex - 10 * k, 0, ex + 300 * k, 0); for (const [o, c] of [[0, 'rgba(118,16,28,.8)'], [0.05, 'rgba(176,44,54,.62)'], [0.16, 'rgba(244,128,124,.66)'], [0.42, 'rgba(255,160,152,.7)'], [0.75, 'rgba(232,112,112,.6)'], [1, 'rgba(170,48,58,.6)']]) g.addColorStop(o, c); cx.fillStyle = g; cx.fillRect(0, 0, W, H);
  const [, vy] = S(0, 1090), v = cx.createRadialGradient(ex + 150 * k, vy, 60 * k, ex + 150 * k, vy, 520 * k); v.addColorStop(0, 'rgba(255,190,180,.16)'); v.addColorStop(0.5, 'rgba(190,50,60,.08)'); v.addColorStop(1, 'rgba(70,4,16,.72)'); cx.fillStyle = v; cx.fillRect(0, 0, W, H);
  const wet = (y0, y1, inset, w, a, b) => { const h = new Path2D(); for (let y = y0; y <= y1; y += 6) { const [X, Y] = S(edge(y) + inset + 4 * Math.sin(y / 23 + inset), y); y === y0 ? h.moveTo(X, Y) : h.lineTo(X, Y); } cx.save(); cx.lineCap = 'round'; cx.filter = `blur(${b * k}px)`; cx.globalAlpha = a; cx.strokeStyle = '#fff1ee'; cx.lineWidth = w * k; cx.stroke(h); cx.restore(); };
  wet(700, 1420, 34, 30, 0.3, 13);
  for (const [c, h, n, sd] of [[905, 80, 30, 0], [1300, 95, 34, 60], [1010, 40, 9, 130]]) for (let i = 0; i < n; i++) { const u = (rand(i + sd) + rand(i + sd + 200) - 1), y = c + u * h, [X, Y] = S(edge(y) + 20 + 26 * rand(i + sd + 50), y); cx.globalAlpha = 0.25 + 0.6 * rand(i + sd + 90); cx.fillStyle = '#fff4f1'; cx.beginPath(); cx.ellipse(X, Y, (1.2 + 2.6 * rand(i + sd + 110)) * k, (2 + 7 * rand(i + sd + 140) ** 2) * k, 0.5 * (rand(i + sd + 170) - 0.5) + (y - 1130) * -0.0012, 0, 7); cx.fill(); } cx.globalAlpha = 1; // wet glints, like on the gum
  if (sore > 0.01) { const [X, Y] = S(TIP[0] + Math.max(0, off) + 4, TIP[1]), r = (62 + 9 * Math.sin(t * 9)) * k, s = cx.createRadialGradient(X, Y, 2, X, Y, r); s.addColorStop(0, `rgba(150,0,16,${0.95 * sore})`); s.addColorStop(0.28, `rgba(226,14,34,${0.8 * sore})`); s.addColorStop(1, 'rgba(236,20,40,0)'); cx.fillStyle = s; ell(X, Y, r, r); cx.fill(); cx.strokeStyle = `rgba(255,190,180,${0.6 * sore})`; cx.lineWidth = 2.4 * k; cx.beginPath(); cx.ellipse(X, Y, 15 * k, 11 * k, 0, 0.3, 2.9); cx.stroke(); }
  cx.restore();
  const [X, Y] = S(1050 + off, 1012 - me.y.lift * 0.6), f = C.z * 0.98; cx.save(); cx.translate(X, Y); cx.rotate(0.03 * Math.sin(t * 3) + me.y.lean * 0.004); cx.scale(f, f); drawFace({ ...me.m, blush: me.m.blush * 1.1 }, t, 11); cx.restore();
}
function metal(p, thick = 1) {
  cx.lineCap = 'butt'; cx.save(); cx.shadowColor = 'rgba(30,0,5,.6)'; cx.shadowBlur = 10; cx.shadowOffsetY = 7;
  for (const [c, w, o] of [['#2f2c2f', 12, 0], ['#77757a', 8.4, -0.8], ['#b9b9bf', 4.6, -1.8], ['#ffffff', 1.7, -2.6]]) { cx.save(); cx.translate(0, o * C.z); cx.strokeStyle = c; cx.lineWidth = w * thick * C.z; cx.stroke(p); cx.restore(); cx.shadowColor = 'transparent'; } cx.restore();
}
function looseWire() { // the cut end that sticks out of the bracket
  const pts = [[916, 1163], [946, 1176], [976, 1180], TIP].map(([x, y]) => S(...D(6, x, y))), p = new Path2D(); p.moveTo(...pts[0]); p.bezierCurveTo(...pts[1], ...pts[2], ...pts[3]); metal(p);
  const [X, Y] = pts[3]; at2(X, Y, -0.45, C.z, () => { cx.fillStyle = '#e9e9ee'; ell(0, 0, 3, 6); cx.fill(); cx.strokeStyle = '#2f2c2f'; cx.lineWidth = 1.2; cx.stroke(); });
}
function wax(x, y, rx, ry, a, seed, t) { // milky, slightly see-through lump, x y on screen
  cx.save(); cx.translate(x, y); cx.rotate(a); const p = new Path2D(); for (let i = 0; i <= 40; i++) { const n = i / 40 * Math.PI * 2, r = 1 + 0.035 * Math.sin(n * 3 + seed) + 0.025 * Math.sin(n * 5 + seed * 2 + t); p[i ? 'lineTo' : 'moveTo'](Math.cos(n) * rx * r, Math.sin(n) * ry * r); } p.closePath();
  cx.shadowColor = 'rgba(50,0,12,.55)'; cx.shadowBlur = 24; cx.shadowOffsetY = 12; const g = cx.createRadialGradient(-rx * 0.35, -ry * 0.45, 2, 0, 0, Math.max(rx, ry) * 1.15); g.addColorStop(0, '#ffffff'); g.addColorStop(0.42, '#fdf3ee'); g.addColorStop(0.78, '#f3d6d0'); g.addColorStop(1, '#d9a49f'); cx.fillStyle = g; cx.globalAlpha = 0.97; cx.fill(p); cx.shadowColor = 'transparent'; cx.clip(p);
  const e = cx.createRadialGradient(rx * 0.25, ry * 0.95, 1, rx * 0.25, ry * 0.95, rx * 0.8); e.addColorStop(0, 'rgba(255,205,196,.75)'); e.addColorStop(1, 'rgba(255,205,196,0)'); cx.fillStyle = e; cx.fillRect(-rx * 1.3, -ry * 1.3, rx * 2.6, ry * 2.6); // light glowing through the lower rim
  cx.filter = `blur(${rx * 0.05}px)`; cx.fillStyle = 'rgba(255,255,255,.95)'; cx.rotate(-0.35); ell(-rx * 0.28, -ry * 0.5, rx * 0.32, ry * 0.13); cx.fill(); cx.restore();
}

function renderAt(t) {
  const me = live(t, 'cheek'); stage(-3.2, view(t), T.map((_, i) => live(t, i)));
  const sweep = t > 14.3 && t < 15.5 ? lerp(-150, 1350, (t - 14.3) / 1.1) : -9999; paint(t, { ring: () => 2, sweep, glow: ss(11.4, 12.6, t) });
  { const p = new Path2D(); p.moveTo(...S(...D(4, 632, 1227))); p.lineTo(...S(...D(5, 662, 1220))); metal(p, 0.78); }
  if (t < 13.0) looseWire(); cheek(t, me); if (poke(t) > 0.02 || (t < 9.2 && cheekOff(t) < 60)) looseWire(); // over the cheek while it is pressed against the wire
  // wax: pops in, is kneaded, flies over and is pressed on
  if (t > 5.95) {
    const knead = ss(7.0, 7.2, t) * (1 - ss(8.45, 8.6, t)), w = Math.sin((t - 7) * 13), fly = ss(8.62, 9.15, t), pr = press(t), on = t >= 9.15, big = pop(t - 5.95, 0.6);
    const a = [540, 470 + 10 * Math.sin(t * 3)], b = S(...D(6, ...KNOT)), x = lerp(a[0], b[0], fly), y = lerp(a[1], b[1], fly) - 190 * Math.sin(fly * Math.PI), r = lerp(132, 47 * C.z, fly) * big;
    if (!on && fly < 0.05) { cx.save(); cx.translate(x, y); cx.rotate(t * 0.5); for (let i = 0; i < 12; i++) { cx.rotate(Math.PI / 6); const g = cx.createLinearGradient(0, -110, 0, -330 * big); g.addColorStop(0, 'rgba(255,240,190,.55)'); g.addColorStop(1, 'rgba(255,240,190,0)'); cx.fillStyle = g; cx.beginPath(); cx.moveTo(-10, -110); cx.lineTo(-34, -330 * big); cx.lineTo(34, -330 * big); cx.lineTo(10, -110); cx.fill(); } cx.restore(); }
    if (on) { const flat = ss(9.15, 10.5, t), bump = t > 11.3 && t < 12.6 ? 0.08 * Math.exp(-4 * (t - 11.32)) * Math.sin((t - 11.32) * 20) : 0; wax(b[0], b[1], C.z * (50 + 16 * flat) * (1 + 0.26 * pr - bump), C.z * (46 - 6 * flat) * (1 - 0.3 * pr + bump), 0.08, 2, 0); }
    else wax(x, y, r * (1 + 0.2 * w * knead + 0.12 * Math.sin(fly * Math.PI)), r * (1 - 0.2 * w * knead), 0.35 * w * knead + fly * 5, 2, t * 2 * knead);
    if (t < 8.6) for (let i = 0; i < 9; i++) { const n = i * 0.7 + t * 0.9, v = (t * 0.9 + i / 9) % 1; star(x + Math.cos(n) * (170 + 60 * v), y + Math.sin(n) * (150 + 60 * v), 40 * Math.sin(v * Math.PI) * big, 1, i % 2 ? '#ffe9a8' : '#ffffff'); }
  }
  // pain pop-ups
  POKES.forEach((p, j) => { const u = t - p; if (u < 0 || u > 0.62) return; const [X, Y] = S(...TIP), out = 1 - ss(0.4, 0.62, u); impact(X, Y + 8, pop(u, 0.28) * out * C.z * (0.3 + 0.035 * j), j + 1);
    for (let i = 0; i < 3 + (j > 2); i++) { const a = -2.75 + i * 0.62 + 0.2 * rand(j + i), d = 330 * (1 - Math.exp(-6 * u)); bolt(X + Math.cos(a) * d * 1.1, Y + Math.sin(a) * d, a + 1.57 + 0.3 * Math.sin(u * 30), pop(u, 0.3) * out * (0.62 + 0.3 * rand(i * 3 + j) + 0.5 * u)); } });
  PRESS.forEach((p, j) => { const u = t - p; if (u < 0 || u > 0.5) return; const [X, Y] = S(...KNOT); for (let i = 0; i < 9; i++) { const a = i / 9 * 6.28 + j; star(X + Math.cos(a) * (110 + 260 * u), Y + Math.sin(a) * (80 + 220 * u), 30 * (1 - u / 0.5), 1, '#ffe9d8'); } });
  // relief and joy
  if (t > 11.6 && t < 12.8) for (let i = 0; i < 5; i++) { const u = (t - 11.6 - i * 0.12) / 0.8; if (u > 0 && u < 1) { const [X, Y] = S(1035 + 20 * i, 1165 - 40 * i); star(X - 60, Y - 50 * u, 44 * Math.sin(u * Math.PI), 1); } }
  for (let i = 0; i < 11; i++) { const p = 12.55 + i * 0.13, u = t - p; if (u < 0 || u > 1.5) continue; const X = 540 + (rand(i + 3) - 0.5) * 860, Y = 1330 - 160 * rand(i + 8) - 620 * u; heart(X + 34 * Math.sin(u * 5 + i), Y, 0.28 * Math.sin(u * 6 + i), pop(u, 0.4) * (0.65 + 0.75 * rand(i + 14) + 0.35 * u) * (1 - ss(1.2, 1.5, u))); }
  if (sweep > -200) for (let i = 0; i < 10; i++) { const q = T[i], u = (sweep - q.x) / 170; if (u > 0 && u < 1) star(...S(...D(i, q.x + q.w * 0.35, q.top + 38)), 44 * Math.sin(u * Math.PI), 1); }
  followButton(t - 15.2, t);
}
