// Reel 1: a power chain closes the gap. Written on a 30 s clock, played in 19 s.
const LOCK = T.map((_, i) => 4.75 + i * 0.2); // the tool seats one ring every 0.2 s

// ---------- choreography ----------
// Half of the extra gap, in photo pixels. Negative closes the sliver left in the photo.
const gapAt = (t) => { const pull = (a, b, g0, g1, n) => { const k = clamp((t - a) / (b - a)) * n, i = Math.floor(k); return lerp(g0, g1, (Math.min(n, i + ss(0.05, 0.6, k - i))) / n); };
  if (t < 7.2) return 43; if (t < 11) return pull(7.2, 11, 43, 24, 5); if (t < 15) return pull(11, 15, 24, 17, 2); if (t < 17.5) return pull(15, 17.5, 17, 5.5, 4); if (t < 17.95) return 5.5; return lerp(5.5, -3.2, clamp(pop(t - 17.95, 0.3), 0, 1.15)); };
// How hard the chain is pulling right now, 0 to 1. Every pull ramps up, holds and lets go.
const pulse = (n) => { const k = ((n % 1) + 1) % 1; return ss(0, 0.32, k) * (1 - ss(0.72, 0.98, k)); };
const tugAt = (t) => t > 7.2 && t < 11 ? (0.75 + 0.25 * (t - 7.2) / 3.8) * pulse((t - 7.2) / 0.76) : t > 15 && t < 17.5 ? (0.85 + 0.15 * (t - 15) / 2.5) * pulse((t - 15) / 0.625) : t >= 17.5 && t < 17.95 ? ss(17.5, 17.65, t) : 0;
const BEATS = [0, 2, 4, 7, 11, 15, 17.95, 19, 23, 27, 30];
function act(b, t, i) { // expression and body of tooth i during beat b
  const tug = tugAt(t), near = 0.74 ** Math.min(Math.abs(i - L), Math.abs(i - R)), front = i === L || i === R, sd = i === L ? 1 : i === R ? -1 : 0, u = t - BEATS[b], bob = (f, a) => a * Math.sin(t * f + i * 0.9);
  const to = front ? sd : i < L ? 1 : -1; let m, y = { lean: bob(2.2, 1.6), lift: bob(3.1, 2), sq: 0, warm: 0 };
  switch (b) {
    case 0: m = front ? mood('sad', { lx: sd * (t % 1.6 < 1.15 ? 0.95 : 0), ly: 0.15, tear: ss(0.25, 0.6, t) }) : mood(i % 2 ? 'fear' : 'ooh', { lx: to * 0.95 }); y.lean -= front ? sd * 4 : 0; y.lift -= 4; break;
    case 1: m = mood('look', { lx: front ? 0 : to * 0.6 }); y.lift += 9 * pop(u - 0.05 * Math.abs(i - 4.5), 0.5); break;
    case 2: { const near = 1 - clamp(Math.abs(t - LOCK[i] - 0.05) / 0.22), done = t > LOCK[i] + 0.3; m = near > 0.15 ? mood('wince') : done ? mood('ooh', { lx: to * 0.8, ly: 0.2 }) : mood('fear', { lx: t < 4.6 ? 0.7 : clamp((LOCK[i] - t) * -3, -1, 1), ly: 0.4 }); y.lean += 1.6 * Math.sin(t * 58 + i) ; y.lift -= 8 * near; y.sq = 0.05 * near; break; }
    case 3: case 5: {
      const last = b === 5 ? ss(15, 17.5, t) : 0, hard = tug > 0.35, max = tug > 0.93 && (t * 1.3 + (i === L ? 0 : 0.5)) % 1 < 0.5;
      m = front ? (t > 17.45 || max ? mood('wince', { mw: 25, mh: 17, puff: 1.3, blush: 1.7, wob: 4 }) : hard ? mood('strain', { lx: sd * 0.95, eye: 0.7, mw: 25, mh: 18, sm: -5, puff: 0.6 + 0.9 * tug, blush: 1.2 + 0.5 * tug, wob: 4 * tug }) : mood('push', { lx: sd * 0.95 }))
        : near > 0.7 && hard ? mood('wince', { mh: 9 }) : mood((i + b) % 3 ? 'ooh' : 'grin', { lx: to * 0.95 });
      const reach = Math.min(38, 7 + gapAt(t) * 0.8), shake = (1.6 + 1.8 * last) * tug * near; // lean as far as the gap allows
      y.lean = to * near * (3 + (reach - 3) * tug) + shake * Math.sin(t * 74 + i * 2); y.lift = near * 44 * tug + shake * 0.7 * Math.sin(t * 91 + i); y.sq = -0.09 * tug * near + 0.05 * (1 - tug) * (front ? 1 : 0); y.warm = near * near * tug * (1 + 0.5 * last); break;
    }
    case 4: m = front ? mood(u > 2.2 ? 'smile' : 'hope', { lx: sd * (u % 2 < 1.5 ? 0.95 : -0.2), blush: 1.2 + 0.25 * Math.sin(t * 4) }) : mood('smile', { lx: to * 0.8 }); y.lean += sd * 5; y.lift += 3 * Math.abs(Math.sin(t * 4)); break;
    case 6: m = front ? mood('grin', { eye: 1.2, lx: sd * 0.95 }) : mood('grin', { lx: to * 0.8 }); y.sq = front ? 0.09 * Math.sin(u * 22) * Math.exp(-4 * u) : 0; y.lift += 14 * Math.exp(-3 * u) * Math.abs(Math.sin(u * 11)); break;
    case 7: m = mood('joy', { lx: to * 0.9, happy: (front ? (u > 1.1 && u < 2.3) : Math.sin(t * 1.7 + i) < 0.2) ? 0 : 1 }); y.lean += sd * 6 + 3 * Math.sin(t * 5.4); y.lift += (front ? 9 : 13) * Math.abs(Math.sin(t * 6.4 + (front ? 0 : i * 0.7))); y.sq = front ? 0.025 * Math.sin(t * 12.8) : 0; y.warm = front ? 0.4 : 0; break;
    case 8: { const w = Math.exp(-(((t - 23.35 - i * 0.17) / 0.16) ** 2)) + Math.exp(-(((t - 25.2 - i * 0.12) / 0.15) ** 2)); m = w > 0.35 ? mood('joy') : mood('grin', { lx: to * (t % 1.8 < 1 ? 0.8 : 0) }); y.lift += 26 * w; y.sq = -0.04 * w; break; }
    default: m = (i === L && u > 0.7 && u < 1.5) || (i === R && u > 1.7 && u < 2.3) ? mood('joy') : mood(u > 2.5 ? 'smile' : 'grin', { ly: front && u < 2.3 ? -0.55 : 0 }); y.lift += 7 * Math.abs(Math.sin(t * 5 + i * 0.6)) * (1 - ss(2.4, 3, u));
  }
  return { m, y };
}
const camera = (t) => {
  const z = keys(t, [[0, 1.5], [0.35, 1.86], [1.9, 1.98], [2.25, 1.5], [4, 1.56], [4.5, 1.3], [6.7, 1.36], [7.2, 1.62], [11, 1.92], [11.4, 1.66], [15, 1.78], [17.8, 2.3], [18.05, 1.75], [19, 1.8], [19.18, 2.02], [19.6, 1.72], [22.8, 1.84], [23.5, 1.0], [26.8, 1.04], [27.3, 1.42], [30, 1.5]]);
  const x = keys(t, [[0, 645], [4, 645], [4.6, 500], [6.6, 760], [7.2, 645], [22.9, 645], [23.5, 592], [26.8, 592], [27.3, 645]]);
  const y = keys(t, [[0, 1120], [2, 1120], [2.3, 1050], [4, 1050], [4.5, 1105], [7.2, 1125], [17.8, 1115], [22.8, 1110], [23.5, 1080], [26.8, 1080], [27.3, 1075]]);
  const hit = (a, k) => t > a ? k * Math.exp(-9 * (t - a)) : 0, sh = hit(0.05, 5) + hit(17.95, 9) + hit(19, 6) + 2.6 * tugAt(t);
  return { x: x + sh * Math.sin(t * 97) + 3 * Math.sin(t * 0.9), y: y + sh * Math.cos(t * 83) + 3 * Math.sin(t * 1.3), z: z * (1 + 0.07 * tugAt(t)), r: 0.012 * Math.sin(t * 0.8) + 0.0008 * sh * Math.sin(t * 71) };
};

function renderAt(t) {
  stage(gapAt(t), camera(t), T.map((_, i) => actor(t, i)));
  const lock = (i) => clamp((t - LOCK[i]) / 0.08), fl = (i) => (t > LOCK[i] ? Math.exp(-7 * (t - LOCK[i])) : 0);
  const sw = t >= 23.3 && t < 25.4 ? lerp(-150, 1350, (t - 23.3) / 1.9) : t >= 27.2 && t < 28.6 ? lerp(-150, 1350, (t - 27.2) / 1.3) : -9999;
  paint(t, { ring: lock, glint: fl, sweep: sw, flash: t > 17.95 ? 0.28 * Math.exp(-11 * (t - 17.95)) : 0, glow: ss(17.95, 19, t) });

  // wire across the gap, then the chain
  const B = T.map((q, i) => D(i, ...q.b)), zpath = (pts) => { const p = new Path2D(); pts.forEach(([x, y], i) => { const [X, Y] = S(x, y); i ? p.lineTo(X, Y) : p.moveTo(X, Y); }); return p; };
  if (G > -1) { const p = zpath([[639 - G, 1227.5], [655 + G, 1220.5]]); cx.lineCap = 'butt'; for (const [c, w, o] of [['#343033', 11, 0], ['#777578', 7, -1], ['#cfcfd2', 2.6, -2.2]]) { cx.save(); cx.translate(0, o * C.z); cx.strokeStyle = c; cx.lineWidth = w * C.z; cx.stroke(p); cx.restore(); } }
  if (t >= 2.02) {
    const cur = clamp((t - LOCK[0]) / 0.2, -1, 9), carry = ss(4.05, 4.6, t), rise = pop(t - 2.05, 0.75), free = (i) => {
      const c = i - 4.5, wob = 16 * Math.sin(t * 12 - Math.abs(c) * 0.8) * Math.exp(-2.4 * Math.max(0, t - 2.3)) + 5 * Math.sin(t * 3 + i * 0.5);
      const f = [645 + c * 60 * (0.96 + 0.05 * Math.sin(t * 2.4)), lerp(520, 858, rise) + 2.6 * c * c * -1 + wob + 22]; // floats above the teeth in an arc
      const lead = Math.max(0, i - Math.max(0, cur)), k = Math.min(9, Math.max(0, Math.ceil(cur))), tip = B[k], g = [tip[0] + lead * 47, tip[1] - 8 - 46 * Math.min(lead, 1.2) - lead * 46 + 4 * Math.sin(t * 9 + i)];
      return [lerp(f[0], g[0], carry), lerp(f[1], g[1], carry)];
    };
    const pos = T.map((_, i) => { const a = free(i), k = ss(-0.12, 0, t - LOCK[i]); return [lerp(a[0], B[i][0], k), lerp(a[1], B[i][1], k)]; });
    const rx = T.map((q, i) => lerp(26, i === L || i === R ? 63 : i > 6 ? 38 : 46, clamp((t - LOCK[i] + 0.12) / 0.12)));
    const tug = tugAt(t), tight = (0.8 + 6 * tug) * (t > 7 && t < 18 ? Math.sin(t * 88) : 0);
    // links between neighbouring rings
    for (let i = 0; i < 9; i++) {
      const [ax, ay] = pos[i], [bx, by] = pos[i + 1], d = Math.hypot(bx - ax, by - ay) || 1, ux = (bx - ax) / d, uy = (by - ay) / d, a = rx[i] - 1, b = rx[i + 1] - 1; if (d < a + b + 5) continue;
      const m = zpath([[ax + ux * a, ay + uy * a], [(ax + bx) / 2 + ux * (a - b) / 2, (ay + by) / 2 + tight * (i === L ? 1 : i % 2 ? -0.35 : 0.35)], [bx - ux * b, by - uy * b]]), len = d - a - b; rubber(m, clamp(15 - len * 0.05, 9, 15) * (i === L ? 1 - 0.36 * tug : 1 - 0.15 * tug) * C.z);
    }
    T.forEach((_, i) => {
      if (t > LOCK[i] + 0.08) return; const [X, Y] = S(...pos[i]), p = new Path2D(), beat = Math.exp(-(((t - 2.9 - i * 0.07) / 0.06) ** 2)), k = C.z * (1 + 0.28 * beat);
      p.ellipse(X, Y, rx[i] * k, lerp(24, 22, 0) * k, C.r, 0, 7); rubber(p, 12.5 * C.z, 1 + beat);
    });
  }
  // sparkles
  const burst = (at, x, y, n, sp, seed, life = 0.9, cols = ['#ffffff', '#ffd1e4', '#ffe9a8']) => { const u = t - at; if (u < 0 || u > life) return; for (let i = 0; i < n; i++) { const a = rand(i + seed) * 6.283, d = sp * (0.3 + 0.7 * rand(i + seed + 40)) * (1 - Math.exp(-4 * u / life)), [X, Y] = S(x + Math.cos(a) * d, y + Math.sin(a) * d + 30 * u * u); star(X, Y, (9 + 16 * rand(i + seed + 80)) * (1 - ss(0.3 * life, life, u)) * 1.25, 1, cols[i % 3]); } };
  burst(2.12, 645, 880, 26, 260, 1); T.forEach((q, i) => burst(LOCK[i], ...B[i], 7, 62, 20 + i * 9, 0.45)); burst(11.05, 645, 1000, 10, 110, 130); burst(17.95, 645, 1080, 40, 300, 160, 1.0);
  if (t > 11 && t < 15) for (let i = 0; i < 3; i++) { const v = (t * 0.55 + i / 3) % 1, [X, Y] = S(645 + 26 * Math.sin(i * 2.4 + t * 2), 960 - 90 * v); star(X, Y, 15 * Math.sin(v * Math.PI), 0.9, '#ffd1e4'); }
  if (sw > -200) for (let i = 0; i < 10; i++) { const q = T[i], u = (sw - q.x) / 170; if (u > 0 && u < 1) { const [X, Y] = S(...D(i, q.x + q.w * 0.35, q.top + 38)); star(X, Y, 44 * Math.sin(u * Math.PI), 1); } }

  // dentist's instrument, tip on the ring being seated
  if (t > 4.05 && t < 7.05) {
    const c = clamp((t - LOCK[0]) / 0.2 + 0.4, 0, 9), i = Math.min(8, Math.floor(c)), f = ss(0.35, 0.95, c - i), go = ss(6.72, 7.05, t), en = 1 - ss(4.05, 4.6, t);
    const [X, Y] = S(lerp(B[i][0], B[i + 1][0], f) + 12 + 460 * (go + en), lerp(B[i][1], B[i + 1][1], f) - 26 * Math.sin(f * Math.PI) + 330 * (go + en) - 4), k = C.z * 0.92;
    cx.save(); cx.translate(X, Y); cx.rotate(0.78 + 0.03 * Math.sin(t * 9)); cx.scale(k, k); cx.shadowColor = 'rgba(20,5,10,.5)'; cx.shadowBlur = 22; cx.shadowOffsetX = 10; cx.shadowOffsetY = 18;
    const steel = (y0, y1) => { const g = cx.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, '#5d6167'); g.addColorStop(0.18, '#f4f6f8'); g.addColorStop(0.42, '#a9afb6'); g.addColorStop(0.62, '#6d737a'); g.addColorStop(0.85, '#d5dade'); g.addColorStop(1, '#4b4f55'); return g; };
    const poly = (pts, y0, y1) => { cx.beginPath(); pts.forEach((q, j) => (q.length === 2 ? (j ? cx.lineTo(...q) : cx.moveTo(...q)) : cx.bezierCurveTo(...q))); cx.closePath(); cx.fillStyle = steel(y0, y1); cx.fill(); };
    for (const s of [1, -1]) { // handles: rounded steel bars
      const bar = new Path2D(); bar.moveTo(150, 26 * s); bar.bezierCurveTo(240, 62 * s, 340, 92 * s, 2400, 330 * s); cx.lineCap = 'round';
      cx.strokeStyle = '#4b4f55'; cx.lineWidth = 36; cx.stroke(bar); cx.save(); cx.shadowColor = 'transparent';
      for (const [c, w, o] of [['#7d838a', 30, 0], ['#a9afb6', 20, -2], ['#d9dde1', 10, -5], ['#ffffff', 3.5, -7]]) { cx.save(); cx.translate(0, o); cx.strokeStyle = c; cx.lineWidth = w; cx.stroke(bar); cx.restore(); } cx.restore();
    }
    poly([[0, 1], [50, 2, 80, 14, 160, 34], [180, 6], [110, 0, 60, -2, 0, -1]], -2, 34); poly([[0, -2], [50, -4, 80, -16, 160, -34], [180, -4], [110, 0, 60, 2, 0, 1]], -34, 2);
    cx.shadowColor = 'transparent'; const j = cx.createRadialGradient(156, -8, 3, 164, 0, 40); j.addColorStop(0, '#fff'); j.addColorStop(0.4, '#b9bfc5'); j.addColorStop(1, '#565b61'); ell(166, 0, 38, 38); cx.fillStyle = j; cx.fill(); ell(166, 0, 13, 13); cx.fillStyle = '#7b8188'; cx.fill(); cx.strokeStyle = '#3f4348'; cx.lineWidth = 2; cx.stroke(); cx.restore();
  }
  // effort: sweat thrown off the pair, short strain marks beside them
  for (const [a, step, n] of [[7.2, 0.76, 5], [15, 0.625, 4]]) for (let q = 0; q < n; q++) for (let j = 0; j < 8; j++) {
    const at = a + step * (q + 0.22 + 0.5 * rand(q * 9 + j + a)), u = (t - at) / 0.62; if (u < 0 || u > 1) continue;
    const i = j % 2 ? R : L, s = i === L ? -1 : 1, f = D(i, T[i].x + s * (10 + 50 * rand(j * 3 + q)), T[i].top + 8 + 30 * rand(j + q * 2)), [X, Y] = S(f[0] + s * (8 + (30 + 130 * rand(j * 7 + q * 5)) * u), f[1] - (90 + 170 * rand(j * 5 + 3 + q)) * u + 190 * u * u), z = C.z * (6 + 4 * rand(j + q)) * (1 - ss(0.7, 1, u));
    cx.save(); cx.translate(X, Y); cx.rotate(s * (0.9 + 1.4 * u)); const g = cx.createLinearGradient(-z, -z, z, z); g.addColorStop(0, '#f2fbff'); g.addColorStop(1, '#6db7ea'); cx.fillStyle = g; cx.beginPath(); cx.moveTo(0, -z * 2); cx.bezierCurveTo(z * 0.5, -z, z, -z * 0.4, z, z * 0.2); cx.arc(0, z * 0.2, z, 0, Math.PI); cx.bezierCurveTo(-z, -z * 0.4, -z * 0.5, -z, 0, -z * 2); cx.fill(); cx.strokeStyle = 'rgba(50,110,170,.5)'; cx.lineWidth = 1.5; cx.stroke(); cx.fillStyle = '#fff'; ell(-z * 0.35, 0, z * 0.24, z * 0.36); cx.fill(); cx.restore();
  }
  const pull = tugAt(t);
  if (pull > 0.3) { cx.lineCap = 'round'; for (const s of [-1, 1]) for (let j = 0; j < 3; j++) { const i = s < 0 ? L : R, f = D(i, T[i].x + s * (30 - j * 26), T[i].top), [X, Y] = S(f[0], f[1] - 14), an = -Math.PI / 2 + s * (0.75 - j * 0.3), a = (8 + 5 * Math.sin(t * 60 + j)) * C.z, l = 24 * pull * C.z; cx.globalAlpha = 0.9 * ss(0.3, 0.7, pull); cx.strokeStyle = '#fff'; cx.lineWidth = 4.2 * C.z; cx.beginPath(); cx.moveTo(X + Math.cos(an) * a, Y + Math.sin(an) * a); cx.lineTo(X + Math.cos(an) * (a + l), Y + Math.sin(an) * (a + l)); cx.stroke(); } cx.globalAlpha = 1; }
  // pointers: rays over the gap, arrows that nudge the pair together on every pull
  const ray = Math.max(1 - ss(1.75, 2, t), ss(17.95, 18.1, t) * (1 - ss(19, 19.3, t)));
  if (ray > 0.01) for (const s of [-1, 0, 1]) {
    const b = 0.75 + 0.25 * Math.sin(t * 9), [X, Y] = S(645 + s * 30, 905 - (s ? 0 : 14)), p = new Path2D(), k = C.z * b; const m = new DOMMatrix().translate(X, Y).rotate(s * 32 + C.r * 57.3).scale(k * ray);
    const w = new Path2D(); w.moveTo(-5, 0); w.lineTo(-8, -44); w.lineTo(8, -44); w.lineTo(5, 0); w.closePath(); p.addPath(w, m); yellow(p, ray);
  }
  const pullA = ss(7.1, 7.4, t) * (1 - ss(10.8, 11.1, t)), pullB = ss(15, 15.2, t) * (1 - ss(17.3, 17.5, t)), arrow = pullA + pullB;
  if (arrow > 0.01) {
    const n = pullA > 0 ? (t - 7.2) / 0.76 : (t - 15) / 0.625, nudge = ss(0.05, 0.6, ((n % 1) + 1) % 1);
    for (const s of [-1, 1]) {
      const [X, Y] = S(645 + s * (G + 92 - 30 * nudge), 1405), w = new Path2D(), p = new Path2D(); w.moveTo(0, 0); w.lineTo(34, -27); w.lineTo(34, -11); w.lineTo(92, -11); w.lineTo(92, 11); w.lineTo(34, 11); w.lineTo(34, 27); w.closePath();
      p.addPath(w, new DOMMatrix().translate(X, Y).scale(s * C.z * (0.85 + 0.15 * nudge), C.z * (0.85 + 0.15 * nudge))); yellow(p, arrow * (1 - 0.55 * ss(0.85, 1, ((n % 1) + 1) % 1)));
    }
  }
  // confetti
  if (t > 19 && t < 23.4) for (let i = 0; i < 110; i++) {
    const u = t - 19 - 0.12 * rand(i + 5), side = i % 2 ? 1 : -1; if (u < 0) continue; const vx = -side * (260 + 620 * rand(i + 11)), vy = -(1100 + 900 * rand(i + 21)), dr = 1.6;
    const x = 540 + side * 600 + vx * (1 - Math.exp(-dr * u)) / dr * 1.35 + 26 * Math.sin(u * 5 + i), y = 1250 + vy * (1 - Math.exp(-dr * u)) / dr + 210 * u * u * 0.72, sp = u * (5 + 8 * rand(i + 31)) + i, c = [['#ff6fa8', '#c23c76'], ['#ffd257', '#c8912a'], ['#ffffff', '#c9ccd6'], ['#74c7ff', '#3a86c0'], ['#8fe3b4', '#4aa577']][i % 5], f = Math.cos(sp);
    cx.save(); cx.translate(x, y); cx.rotate(sp * 0.6); cx.scale(1, Math.max(0.12, Math.abs(f))); cx.globalAlpha = 1 - ss(3.6, 4.3, u); cx.fillStyle = c[f > 0 ? 0 : 1]; cx.beginPath(); cx.roundRect(-11, -8, 22, 16 + 8 * rand(i + 41), 3); cx.fill(); cx.restore();
  }
  followButton(t - 27.2, t);
}
