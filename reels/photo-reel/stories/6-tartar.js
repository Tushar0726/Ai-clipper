// Reel 6: a hard yellow crust grows at the gum line; a scaler chips it off, then polish and shine.
const ORDER = [3, 4, 5, 6], TIMES = { 1: 5.9, 2: 5.9, 3: 5.9, 4: 7.0, 5: 8.5, 6: 9.8, 7: 9.8, 8: 9.8 }, LEN = { 3: 0.95, 4: 1.35, 5: 1.2, 6: 0.85 };
const gumLine = (i, u) => { const q = T[i], a = (u - 0.5) * 2; return [q.x + a * q.w * 0.72, q.gum - 16 - 44 * a * a - (i === L || i === R ? 0 : 0)]; }; // u from 0 to 1 along the bottom of the tooth
const tool = (t) => { for (const i of ORDER) if (t < TIMES[i] + LEN[i] + 0.12) { const v = clamp((t - TIMES[i]) / LEN[i]); return { i, v, p: gumLine(i, 0.02 + 0.96 * v) }; } return { i: 6, v: 1, p: gumLine(6, 1) }; };
const CHIPS = ORDER.flatMap((i) => [0.12, 0.34, 0.56, 0.78, 0.96].map((v) => [i, v, TIMES[i] + LEN[i] * v]));
const SCENE = {
  end: 13.4, marks: [2.5, 4.9, 5.8, 10.8, 12.4],
  cam: { z: [[0, 1.8], [0.3, 2.15], [2.4, 2.25], [2.8, 1.8], [4.8, 1.85], [5.6, 1.95], [6.9, 2.1], [10.6, 2.1], [11.0, 1.6], [13, 1.65]], x: [[0, 645], [4.9, 640], [5.8, 470], [6.9, 555], [8.3, 640], [9.5, 760], [10.6, 830], [11.1, 640]], y: [[0, 1165], [2.6, 1150], [5.8, 1190], [10.6, 1165], [11.1, 1100]] },
  shake: (t) => 6 * pulses(t, CHIPS.map((c) => c[2]), 9) + 5 * pulses(t, [0.3, 0.8, 1.3, 1.8]),
  feel(t, i) {
    const y = idle(t, i), sd = inward(i); let m;
    if (t < 2.5) { const n = pulses(t, [0.3, 0.8, 1.3, 1.8], 5); m = mood(isHero(i) ? 'yuck' : 'fear', { ly: 1, tongue: isHero(i) ? 0.8 : 0.0001 }); y.lift -= 12 * n; y.warm = 0.2; }
    else if (t < 4.9) { m = mood('sad', { tear: isHero(i) ? 1 : 0, ly: 0.9, lx: 0.4 * Math.sin(t * 3 + i) }); y.lean += 1.6 * Math.sin(t * 40 + i); y.warm = 0.25 + 0.2 * Math.sin(t * 6); }
    else if (t < 5.8) { m = mood('look', { lx: 0.6, ly: 0.7 }); }
    else if (t < 10.8) { const q = tool(t), on = q.i === i, done = t > (TIMES[i] || 0) + (LEN[i] || 0.9); m = on ? mood(Math.sin(t * 7) > -0.2 ? 'wince' : 'joy', { grit: Math.sin(t * 7) > -0.2 ? 1 : 0, mw: 23, mh: 16 }) : done ? mood('grin', { lx: Math.sign(q.i - i) * 0.9, ly: 0.4 }) : mood('ooh', { lx: Math.sign(q.i - i) * 0.95, ly: 0.5 }); if (on) { y.lean += 2.4 * Math.sin(t * 85); y.lift += 12 * pulses(t, CHIPS.filter((c) => c[0] === i).map((c) => c[2]), 8); } }
    else if (t < 12.4) { m = mood('joy', { happy: 1 }); y.lean += 3 * Math.sin(t * 40 + i * 2); }
    else return joyHop(t, i);
    return { m, y };
  },
  fx(t) {
    const grow = (i) => clamp(ss(0.05, 1.9, t - 0.05 * Math.abs(i - 4.5))), q = tool(t);
    const g0 = ss(0.8, 2.4, t) * (1 - ss(10.8, 12.6, t)); // sore gum
    for (let i = 1; i < 9; i++) { const [X, Y] = S(...D(i, T[i].x, T[i].gum - 4)); cx.save(); cx.globalAlpha = g0 * (0.55 + 0.2 * Math.sin(t * 6)); const g = cx.createRadialGradient(X, Y, 0, X, Y, 95 * C.z); g.addColorStop(0, 'rgba(220,0,24,.75)'); g.addColorStop(1, 'rgba(220,0,24,0)'); cx.fillStyle = g; cx.fillRect(X - 240, Y - 240, 480, 480); cx.restore(); }
    for (let i = 1; i < 9; i++) for (let layer = 0; layer < 3; layer++) for (let n = 0; n < 26; n++) {
      const u = (n + 0.5 * (layer % 2)) / 26, gone = LEN[i] ? q.i > i && t > 5.9 || (q.i === i && t > TIMES[i] && u < 0.02 + 0.96 * q.v) || t > 10.8 : t > (i < 4 ? 5.9 + 0.3 * u : 10.5 + 0.25 * u); if (gone) continue;
      const s = n + i * 40 + layer * 400, [px, py] = gumLine(i, u), k = grow(i) * (0.7 + 0.5 * rand(s)), r = (layer === 0 ? 13 : layer === 1 ? 10 : 6) * k * (T[i].w / 77) ** 0.4, [X, Y] = S(...D(i, px + 7 * (rand(s + 1) - 0.5), py - layer * 8 * k + 8 * (rand(s + 2) - 0.5))); if (r < 0.8) continue;
      cx.fillStyle = [['#6b4310', '#8a5a18'], ['#b98527', '#c99a3c'], ['#ecd07a', '#dcb552']][layer][n % 2]; ell(X, Y, r * C.z, r * 0.8 * C.z); cx.fill(); if (layer === 2) { cx.fillStyle = 'rgba(255,248,214,.85)'; ell(X - r * 0.6, Y - r * 0.9, r * 0.5 * C.z, r * 0.25 * C.z); cx.fill(); }
    }
    [[L, 0.55, 7.75, 0], [R, 0.5, 9.1, 1], [3, 0.5, 6.4, 2], [6, 0.5, 10.25, 0]].forEach(([i, u, out, h], j) => { const a = t - 1.0 - 0.3 * j; if (a < 0) return; const [px, py] = gumLine(i, u), [X, Y] = S(...D(i, px, py - 34 - 7 * Math.abs(Math.sin(t * 7 + j)))), sc = t > 4.95; if (t < out) germ(X, Y, pop(a, 0.4) * C.z * 0.62, t, sc ? 'panic' : 'evil', h, sc ? 0.14 * Math.sin(t * 50) : 0.18 * Math.sin(t * 8 + j)); else fling(t, out, X, Y, j * 5 + 80, () => germ(0, 0, C.z * 0.7, t, 'panic', h), 1.05, 1.2); });
    CHIPS.forEach(([i, v, at], j) => { const [X, Y] = S(...D(i, ...gumLine(i, v))); for (let c = 0; c < 4; c++) fling(t, at, X, Y, j * 11 + c, () => { cx.scale(C.z * 0.5, C.z * 0.5); shadow(12, 8); cx.fillStyle = lit(44, '#f6dc8c', '#c08a2a', '#6e4410'); cx.fill(spiky(4 + (c % 2), c ? 26 : 50, c ? 23 : 44, j + c)); noShadow(); cx.fillStyle = 'rgba(80,46,8,.35)'; ell(8, 10, c ? 9 : 20, c ? 6 : 12); cx.fill(); cx.fillStyle = 'rgba(255,248,214,.7)'; ell(-10, -14, c ? 6 : 14, c ? 3 : 6); cx.fill(); }, 0.95, c ? 0.8 : 1); if (j % 2) impact(X, Y, pop(t - at, 0.2) * (1 - ss(0.18, 0.32, t - at)) * (t >= at && t < at + 0.4 ? 0.62 : 0), j); });
    if (t > 4.9 && t < 11.1) { const inn = (1 - pop(t - 4.9, 0.5)) + ss(10.75, 11.05, t), hop = ORDER.some((i) => Math.abs(t - TIMES[i] + 0.06) < 0.1 && i > 3) ? 1 : 0, wait = t < 5.9 ? 1 : 0, [X, Y] = S(...D(q.i, q.p[0], q.p[1] + 6 + 26 * hop + 60 * wait * (1 - ss(5.5, 5.9, t)))); const b = t > 5.9 ? 3 * Math.sin(t * 90) : 0; this.scaler(X + b + 700 * inn, Y + b + 800 * inn, C.z * 0.8, t); if (t > 5.9 && t < 10.7) for (let n = 0; n < 16; n++) { const v = (t * 2.6 + rand(n)) % 1, an = rand(n + 7) * 6.283; drop(X + Math.cos(an) * 170 * v, Y + Math.sin(an) * 110 * v + 160 * v * v, 4 + 6 * rand(n + 3), an); } if (t < 5.8) twinkle(t, X + 60, Y + 60, 130, 8); }
    water(t, 11.0, 0.9); if (t > 11.6) for (let i = 1; i < 9; i++) { const v = (t * 0.9 + i * 0.37) % 1, [X, Y] = S(...D(i, T[i].x + 30 * (rand(i) - 0.5), T[i].top + 60)); star(X, Y, 46 * Math.sin(v * Math.PI), 1); } if (t > 12.4) hearts(t, 12.45, 9);
  },
  scaler(x, y, k, t) { handle(x, y, 0.95, k, () => { shadow(12, 8); cx.lineCap = 'round'; cx.lineJoin = 'round'; for (const [c, w, o] of [['#4b5157', 20, 0], ['#a9b0b7', 14, -1], ['#ffffff', 5, -4]]) { cx.strokeStyle = c; cx.lineWidth = w; cx.beginPath(); cx.moveTo(130, o); cx.bezierCurveTo(96, o, 90, -44 + o, 56, -44 + o); cx.bezierCurveTo(26, -44 + o, 18, -20 + o, 12, -8 + o); cx.stroke(); noShadow(); } cx.fillStyle = steel(-14, 6); cx.beginPath(); cx.moveTo(24, -18); cx.quadraticCurveTo(12, -2, -4, 4); cx.quadraticCurveTo(0, -12, 8, -22); cx.fill(); }, 125, '#7a3fd0'); },
};
function renderAt(t) { scene(t, SCENE); }
