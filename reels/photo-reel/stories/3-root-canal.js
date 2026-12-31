// Reel 3: an inflamed nerve is taken out and the canal is filled. A lens shows the inside of the tooth.
const THROB = [0.25, 0.9, 1.55, 2.2, 3.0, 3.6, 4.2, 4.8, 5.4, 5.9], TUG = [7.5, 8.1, 8.65, 9.15], OUT_AT = 9.5;
const lens = (t) => pop(t - 2.4, 0.5) * (1 - ss(12.2, 12.5, t));
const SCENE = {
  end: 13.3, marks: [2.4, 6.3, 7.4, 9.5, 10.3, 12.0],
  cam: { z: [[0, 1.75], [0.25, 2.15], [2.3, 2.25], [2.8, 1.62], [6.2, 1.7], [9.4, 1.78], [9.6, 1.55], [12.1, 1.55], [12.6, 1.9]], x: [[0, 600], [2.3, 590], [2.8, 620], [12.1, 620], [12.6, 610]], y: [[0, 1100], [2.3, 1100], [2.8, 1335], [12.1, 1335], [12.6, 1090]] },
  shake: (t) => (t < 6.3 ? 11 * pulses(t, THROB) : 9 * pulses(t, TUG) + 14 * pulses(t, [OUT_AT], 5)),
  feel(t, i) {
    const y = idle(t, i), n = off(i), hero = i === L, look = i < L ? 1 : -1; let m;
    if (t < 6.3) { const h = pulses(t, THROB, 5); m = hero ? mood(h > 0.3 ? 'scream' : 'sad', { tear: 1, ly: t > 2.4 ? 0.8 : 0 }) : mood(h > 0.5 && n > 0.6 ? 'fear' : 'ooh', { lx: look * 0.95 }); y.lift += 30 * h * (hero ? 1 : 0.25 * n); y.lean += hero ? 3 * Math.sin(t * 71) * h : -look * 9 * h * n; y.warm = hero ? 0.35 + 0.9 * h : 0; y.sq = hero ? -0.05 * h : 0; }
    else if (t < 7.4) { m = mood('look', { ly: hero ? -1 : -0.2, lx: hero ? 0.2 : look * 0.8 }); y.lift += 8; }
    else if (t < OUT_AT) { const h = pulses(t, TUG, 5); m = hero ? mood('wince', { mh: 14 + 8 * h, tear: 0 }) : mood(i % 2 ? 'ooh' : 'fear', { lx: look * 0.95 }); y.lift += hero ? 42 * h : 0; y.sq = hero ? -0.06 * h : 0; y.lean += hero ? 2 * Math.sin(t * 77) : 0; y.warm = hero ? 0.4 : 0; }
    else if (t < 10.3) { m = mood(hero ? 'grin' : 'look', { eye: 1.2, ly: -0.7, mh: 18, lx: hero ? 0 : look * 0.5 }); y.lift += 18 * Math.exp(-3 * (t - OUT_AT)) * Math.abs(Math.sin((t - OUT_AT) * 12)); }
    else if (t < 12) { m = hero ? mood('hope', { ly: 0.8, blush: 1.3 }) : mood('smile', { lx: look * 0.95 }); }
    else { m = mood(hero ? 'relief' : 'grin', { lx: look * 0.9 }); y.sq = hero ? 0.05 * Math.sin(ss(12, 13, t) * 3.14) : 0; }
    return { m, y };
  },
  fx(t) {
    THROB.filter((p) => p < 2.4).forEach((p, j) => { const [X, Y] = crown(L, 0, 60); bolts(t, p, X, Y - 60, 5, 1.05, j); impact(...crown(L, 62, 150), pop(t - p, 0.28) * (1 - ss(0.35, 0.55, t - p)) * (t >= p && t < p + 0.6 ? 0.8 : 0), j + 2); });
    const k = lens(t); if (k > 0.01) this.lens(t, k);
    if (t > 12.1) hearts(t, 12.15, 7);
  },
  lens(t, k) {
    const X = 540, Y = 1330, Rr = 330, [tx, ty] = S(...D(L, 561, 1300));
    cx.save(); cx.globalAlpha = 0.9 * k; const p = new Path2D(); p.moveTo(tx - 26, ty); p.lineTo(X - 190, Y - 250); p.lineTo(X + 190, Y - 250); p.lineTo(tx + 26, ty); p.closePath(); const lg = cx.createLinearGradient(0, ty, 0, Y - 250); lg.addColorStop(0, 'rgba(255,255,255,.75)'); lg.addColorStop(1, 'rgba(255,255,255,.12)'); cx.fillStyle = lg; cx.fill(p); cx.restore();
    at2(X, Y, 0, k, () => {
      cx.save(); shadow(50, 26, 0.7); cx.fillStyle = '#e9b981'; ell(0, 0, Rr, Rr); cx.fill(); cx.restore(); cx.save(); ell(0, 0, Rr, Rr); cx.clip();
      // dentine with fine tubules running into the canal
      const d = cx.createLinearGradient(-Rr, 0, Rr, 0); for (const [o, c] of [[0, '#f7ead2'], [0.1, '#fff8ea'], [0.17, '#f0cf98'], [0.38, '#e2b06c'], [0.62, '#e2b06c'], [0.83, '#f0cf98'], [0.9, '#fff8ea'], [1, '#f0e2c8']]) d.addColorStop(o, c); cx.fillStyle = d; cx.fillRect(-Rr, -Rr, Rr * 2, Rr * 2);
      cx.lineWidth = 2; for (let i = 0; i < 74; i++) { const y0 = -Rr + i * 9.2, s = i % 2 ? 1 : -1; cx.strokeStyle = `rgba(150,92,40,${0.1 + 0.14 * rand(i)})`; cx.beginPath(); cx.moveTo(s * 250, y0 - 36); cx.quadraticCurveTo(s * 160, y0 + 8, s * 84, y0 + 4); cx.stroke(); }
      const wall = (y) => 92 - 26 * ss(-330, 330, y) + 5 * Math.sin(y / 41), canal = new Path2D(); for (let y = -340; y <= 340; y += 10) canal[y === -340 ? 'moveTo' : 'lineTo'](-wall(y), y); for (let y = 340; y >= -340; y -= 10) canal.lineTo(wall(y), y); canal.closePath();
      const sore = t < OUT_AT ? 1 : 1 - ss(9.6, 10.4, t), beat = pulses(t, THROB, 5); cx.save(); cx.shadowColor = `rgba(230,20,30,${0.9 * sore})`; cx.shadowBlur = 60 + 50 * beat; cx.fillStyle = sore > 0.5 ? '#8a1220' : '#5a2f1c'; cx.fill(canal); cx.fill(canal); cx.restore();
      cx.save(); cx.clip(canal); const cg = cx.createLinearGradient(-95, 0, 95, 0); cg.addColorStop(0, sore > 0.5 ? '#4d0812' : '#4a2413'); cg.addColorStop(0.5, sore > 0.5 ? '#b32434' : '#8b5433'); cg.addColorStop(1, sore > 0.5 ? '#4d0812' : '#4a2413'); cx.fillStyle = cg; cx.fillRect(-100, -340, 200, 680);
      if (t > 9.75 && t < 11) for (let i = 0; i < 34; i++) { const v = (t * 1.5 + rand(i)) % 1, a = ss(9.75, 9.95, t) * (1 - ss(10.6, 10.95, t)); bubble((rand(i + 4) - 0.5) * 130, 340 - 700 * v, 7 + 13 * rand(i + 8), a); }
      if (t > 10.7) { const top = lerp(345, -345, ss(10.8, 11.9, t)), f = cx.createLinearGradient(-90, 0, 90, 0); f.addColorStop(0, '#d9603f'); f.addColorStop(0.35, '#ffb294'); f.addColorStop(0.6, '#fb8a68'); f.addColorStop(1, '#c04c31'); cx.fillStyle = f; cx.beginPath(); cx.moveTo(-100, 350); cx.lineTo(-100, top); cx.quadraticCurveTo(0, top - 34 + 10 * Math.sin(t * 30), 100, top); cx.lineTo(100, 350); cx.fill(); cx.globalAlpha = 0.5; cx.fillStyle = '#fff'; cx.fillRect(-46, top + 10, 13, 700); cx.globalAlpha = 1; }
      cx.restore();
      if (t < OUT_AT) this.nerve(0, 30 + (t > 7.4 ? -50 * pulses(t, TUG, 6) : 0), 1 + 0.13 * beat, t);
      if (t > 6.4) { // endodontic file, turning
        const down = t < OUT_AT ? lerp(-760, -150, ss(6.45, 7.4, t)) - 58 * pulses(t, TUG, 6) : lerp(-150, -900, ss(OUT_AT, OUT_AT + 0.18, t)); cx.save(); cx.translate(5 * Math.sin(t * 40), down); const s = cx.createLinearGradient(-16, 0, 16, 0); s.addColorStop(0, '#5a6067'); s.addColorStop(0.35, '#ffffff'); s.addColorStop(0.7, '#9aa1a9'); s.addColorStop(1, '#474c52'); cx.fillStyle = s; shadow(14, 6); cx.beginPath(); cx.moveTo(-17, -600); cx.lineTo(17, -600); cx.lineTo(4, 170); cx.lineTo(0, 184); cx.lineTo(-4, 170); cx.fill(); noShadow(); cx.strokeStyle = 'rgba(50,56,62,.75)'; cx.lineWidth = 4; for (let i = 0; i < 26; i++) { const y = -600 + ((i * 30 + t * 160) % 760), w = lerp(17, 5, (y + 600) / 770); cx.beginPath(); cx.moveTo(-w, y + 9); cx.lineTo(w, y - 9); cx.stroke(); } cx.restore();
      }
      const v = cx.createRadialGradient(0, 0, Rr * 0.62, 0, 0, Rr); v.addColorStop(0, 'rgba(60,10,0,0)'); v.addColorStop(1, 'rgba(60,10,0,.45)'); cx.fillStyle = v; cx.fillRect(-Rr, -Rr, Rr * 2, Rr * 2); cx.globalAlpha = 0.35; cx.fillStyle = '#fff'; cx.rotate(-0.6); ell(-30, -262, 170, 30); cx.fill(); cx.restore();
      for (const [c, w] of [['#8d949c', 34], ['#f2f5f8', 22], ['#b4bbc3', 9]]) { cx.strokeStyle = c; cx.lineWidth = w; ell(0, 0, Rr + 8, Rr + 8); cx.stroke(); }
    });
    if (t < 6.3) THROB.filter((p) => p > 2.4).forEach((p, j) => { bolts(t, p, X + (j % 2 ? 190 : -190), Y - 60, 3, 0.95, j + 8); });
    if (t >= OUT_AT) { const u = t - OUT_AT; if (u < 1.15) { this.nerve(540 + 330 * u, 1330 - 1500 * u + 1050 * u * u, 1 + 1.3 * u, t, u * 7, true); impact(540, 1000, pop(u, 0.3) * (1 - ss(0.35, 0.6, u)) * 1.7, 5); } }
    if (t > 11.9) twinkle(t, X, Y, 250 * k, 10);
  },
  nerve(x, y, k, t, a = 0, free = false) { // the sore nerve, with roots that wriggle
    at2(x, y, a, k, () => {
      const scared = t > 6.6, wr = (s, l, w, ph) => { cx.lineWidth = w; cx.beginPath(); cx.moveTo(s * 14, 40); for (let i = 1; i <= 8; i++) cx.lineTo(s * (14 + 9 * i * 0.4) + (6 + i * 1.4) * Math.sin(t * 9 + i * 0.9 + ph), 40 + l * i / 8); cx.stroke(); }; cx.lineCap = cx.lineJoin = 'round'; cx.save(); cx.shadowColor = 'rgba(255,40,50,.95)'; cx.shadowBlur = 34;
      for (const [c, d] of [['#8f0f1f', 0], ['#ff5a62', -5]]) { cx.strokeStyle = c; for (const [s, l, w, ph] of [[-1, 190, 17, 0], [1, 200, 17, 2], [0, 235, 19, 4]]) wr(s, l, w + d * 1.6, ph); if (!free) { cx.lineWidth = 26 + d * 2; cx.beginPath(); cx.moveTo(0, -40); cx.quadraticCurveTo(14 * Math.sin(t * 8), -170, 0, -330); cx.stroke(); } } cx.restore();
      shadow(20, 8); cx.fillStyle = lit(66, '#ffb0a8', '#f7424f', '#a80f24'); cx.beginPath(); for (let i = 0; i <= 40; i++) { const n = i / 40 * 6.283, r = 62 + 3.5 * Math.sin(n * 5 + t * 7); cx.lineTo(Math.cos(n) * r, Math.sin(n) * r * 1.08); } cx.fill(); noShadow(); cx.save(); cx.translate(0, -4); cx.scale(0.86, 0.86); drawFace(scared ? mood('fear', { tear: 1, mh: 20, eye: 1.2, wob: 5 }) : mood('push', { mh: 15, mw: 18, sm: -4, grit: 1, wob: 4, bt: -0.6 }), t, 4); cx.restore();
    });
  },
};
function renderAt(t) { scene(t, SCENE); }
