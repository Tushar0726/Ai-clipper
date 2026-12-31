// Reel 8: dull grey ties are swapped for a rainbow of rings, one snap at a time.
const COL = [[1, .18, .3], [1, .5, .08], [1, .84, .1], [.25, .85, .3], [.1, .78, 1], [1, .25, .68], [.62, .34, 1], [1, .84, .1], [.25, .85, .3], [.1, .78, 1]], css = (c, k = 1) => "#" + c.map((v) => Math.round(clamp(v * k) * 255).toString(16).padStart(2, "0")).join("");
const ON = { 4: 4.6, 5: 5.35, 3: 6.05, 6: 6.65, 2: 7.15, 7: 7.55, 1: 7.9, 8: 8.2, 0: 8.45, 9: 8.65 }, AT = Object.values(ON);
const SCENE = {
  end: 12.7, marks: [2.6, 4.2, 8.9, 11.2],
  cam: { z: [[0, 1.5], [2.4, 1.72], [2.8, 1.4], [4.0, 1.42], [4.5, 2.25], [5.9, 2.2], [6.5, 1.7], [8.0, 1.3], [8.9, 1.08], [10.8, 1.12], [11.3, 1.85], [12.4, 1.95]], x: [[0, 640], [4.0, 640], [4.5, 590], [5.0, 590], [5.4, 720], [6.0, 640], [8.6, 595], [10.8, 595], [11.3, 645]], y: [[0, 1100], [2.8, 1040], [4.5, 1130], [6, 1120], [8.9, 1070], [11.3, 1090]] },
  shake: (t) => 8 * pulses(t, AT, 8),
  feel(t, i) {
    const y = idle(t, i), sd = inward(i), on = ON[i]; let m;
    if (t < 2.6) { const sigh = Math.sin(t * 2.3 + i * 0.5); m = mood('sad', { eye: 0.62, bt: 0.35, tear: 0, mh: 6 + 6 * Math.max(0, sigh), lx: 0.5 * Math.sin(t * 1.4 + i), ly: 0.5, blush: 0 }); y.lift -= 8 + 5 * sigh; y.lean += 3 * Math.sin(t * 1.3 + i); }
    else if (t < 4.2) { m = mood('look', { lx: Math.sin(t * 5 + i * 0.3), ly: -1, eye: 1.2, mh: 14 }); y.lift += 14 * Math.abs(Math.sin(t * 6 + i)); }
    else if (t < 8.9) { const u = t - on; if (u < -0.35) m = mood(isHero(i) ? 'hope' : 'ooh', { lx: sd * 0.6, ly: -0.7 }); else if (u < 0) { m = mood('look', { ly: -0.9, eye: 1.2 }); } else if (u < 0.3) { m = mood('wince', { grit: 1, mw: 25 }); y.sq = -0.08 * Math.exp(-6 * u); y.lean += 6 * Math.sin(u * 50) * Math.exp(-7 * u); } else { m = mood('joy', { happy: Math.sin(t * 3 + i) > 0 ? 1 : 0, ly: 0.6 }); y.lift += 10 * Math.abs(Math.sin(t * 8 + i)); } }
    else if (t < 11.2) { const w = Math.sin(t * 9 - i * 0.7); m = mood('joy', { happy: w > 0 ? 1 : 0 }); y.lift += 34 * Math.max(0, w); y.lean += 11 * Math.sin(t * 9 - i * 0.7 + 1.2); y.sq = 0.03 * w; }
    else return joyHop(t, i);
    return { m, y };
  },
  opts(t) { const dance = ss(9.0, 9.3, t) * (1 - ss(11.0, 11.2, t)); return { ring: (i) => (t >= ON[i] ? 1 : 0), tint: (i) => { const s = dance > 0.5 ? Math.floor((t - 9) * 4.5) : 0, c = COL[(i + s) % 10]; return [...c, t >= ON[i] ? 1 : 0]; }, glint: (i) => 0.8 * pulses(t, [ON[i]], 6), glow: ss(8.6, 9.2, t) }; },
  fx(t) {
    const k = C.z; if (t < 3.2) { cx.save(); cx.globalCompositeOperation = 'saturation'; cx.globalAlpha = 0.62 * (1 - ss(2.5, 3.1, t)); cx.fillStyle = '#888'; cx.fillRect(0, 0, W, H); cx.restore(); cx.save(); cx.globalAlpha = 0.25 * (1 - ss(2.5, 3.1, t)); cx.fillStyle = '#101a2c'; cx.fillRect(0, 0, W, H); cx.restore(); }
    const burst = t - 2.55; if (burst > 0 && burst < 0.7) { rays(t, 540, 560, 210, pop(burst, 0.4) * (1 - ss(0.4, 0.7, burst)) * 1.5); for (let i = 0; i < 14; i++) { const a = i / 14 * 6.283; star(540 + Math.cos(a) * 520 * burst, 560 + Math.sin(a) * 520 * burst, 60 * (1 - burst / 0.7), 1, css(COL[i % 10])); } }
    for (let i = 9; i >= 0; i--) { // rings orbit, then fly on
      const fly = ON[i] - 0.38, a = t * 1.7 + i * 0.6283, ox = 540 + Math.cos(a) * 340, oy = 560 + Math.sin(a) * 165, depth = 0.85 + 0.3 * Math.sin(a), born = pop(t - 2.55 - i * 0.05, 0.5); if (t < 2.55 || t >= ON[i]) continue;
      const u = clamp((t - fly) / 0.38), e = u * u * (3 - 2 * u), [bx, by] = S(...D(i, ...T[i].b)), x = lerp(ox, bx, e), y = lerp(oy, by, e) - 260 * Math.sin(u * 3.14) * 0.5, s = lerp(depth * 1.05, k * 0.62, e) * born * (1 + 1.1 * Math.sin(u * 3.14)); this.ring(x, y, a * 0.6 * (1 - e) - 0.15 * e, s, COL[i], t);
    }
    Object.entries(ON).forEach(([i, p]) => { const u = t - p; if (u < 0 || u > 0.6) return; const [X, Y] = S(...D(+i, ...T[i].b)); cx.save(); cx.globalAlpha = 1 - u / 0.6; cx.strokeStyle = css(COL[i]); cx.lineWidth = 16 * (1 - u / 0.6); ell(X, Y, (60 + 330 * u) * k * 0.6, (50 + 300 * u) * k * 0.6); cx.stroke(); cx.restore(); for (let j = 0; j < 9; j++) { const a = j / 9 * 6.283 + p; star(X + Math.cos(a) * 340 * u, Y + Math.sin(a) * 300 * u, 46 * (1 - u / 0.6), 1, j % 2 ? '#ffffff' : css(COL[i])); } });
    if (t > 8.8 && t < 12.6) for (let i = 0; i < 70; i++) { const u = t - 8.85 - 0.5 * rand(i) - (i % 3) * 0.7; if (u < 0 || u > 2.4) continue; const x = 1080 * rand(i + 4) + 50 * Math.sin(u * 3 + i), y = -60 + 640 * u + 160 * rand(i + 8); at2(x, y, i + u * 5, 1 - ss(2, 2.4, u), () => { cx.scale(1, Math.cos(u * 9 + i)); cx.fillStyle = css(COL[i % 10]); if (i % 4 === 0) { ell(0, 0, 14, 14); cx.fill(); } else cx.fillRect(-14, -8, 28, 16); }); }
    if (t > 11.2) hearts(t, 11.25, 11);
  },
  ring(x, y, a, s, c, t) { at2(x, y, a, s, () => { cx.scale(1, 0.72); shadow(26, 18, 0.55); for (const [col, w, o] of [[css(c, 0.5), 34, 0], [css(c), 27, -2], [css(c.map((v) => v * 0.6 + 0.4)), 10, -7], ['#ffffff', 4, -9]]) { cx.save(); cx.strokeStyle = col; cx.lineWidth = w; if (w < 5) { cx.lineCap = 'round'; cx.beginPath(); cx.ellipse(0, o, 68, 68, 0, 3.6, 5.2); cx.stroke(); } else { ell(0, o, 68, 68); cx.stroke(); } cx.restore(); noShadow(); } }); },
};
function renderAt(t) { scene(t, SCENE); }
