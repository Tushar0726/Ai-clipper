// Chetak — Haldighati, 18 June 1576 — a shadow-puppet tale (TY Chronicles sample)
import { makeGL } from './gl.js';
import { canvas, DYE } from './carve.js';
import { clamp, lerp, seg, ss, eio, eo, ei, vnoise } from '/core/lib.js';
import { drawLand, groundY, buildScenery } from './scenery.js';
import { drawFrame, drawAudience, buildStage } from './stage.js';
import { drawSub } from './hud.js';
import { build, drawHorse, drawRider, drawElephant, rods } from './puppets.js';

const qs = new URLSearchParams(location.search);
const W = 1920, H = 1080, DUR = 24;
const [trc, tr] = canvas(W, H), [frc, fr] = canvas(W, H);
const GL = makeGL(document.getElementById('gl'));
for (const f of ['500', '600', '700']) await document.fonts.load(`${f} 40px "Cormorant Garamond"`);
await document.fonts.load('italic 600 40px "Cormorant Garamond"'); await document.fonts.load('400 24px "Yatra One"', 'कथा मेवाड़');
build(); buildScenery(); const STG = buildStage();

const E = (t, a, b) => ss(seg(t, a, b));
const camM = ([cx, cy, z]) => [z, 0, 0, z, 960 - cx * z, 540 - cy * z];
const T = { match: .5, lampOn: .8, titleIn: 1.4, titleSet: 2.4, titleOut: 4.4, lamps2: 4.6, eleIn: 4.9, gallop0: 5.2, rear0: 7.9, gong: 8.6, throw0: 8.65, hit: 8.95, unfreeze: 9.6, liftAll: 10.0,
  cut2: 10.3, leap0: 12.7, leap1: 13.25, cut3: 15.4, kneel0: 16.6, kneel1: 17.6, lie0: 17.6, lie1: 18.6, dis0: 16.9, dis1: 17.4, stand0: 17.9, snuff1: 19.0, snuff2: 20.0, cut4: 21.0, endIn: 21.2, carry0: 22.6, end: 24 };
const VO = [{ id: 'L1', t: 4.7, text: 'Haldighati  ·  18 June 1576' }, { id: 'L2', t: 16.3, text: 'Kehte hain, Chetak apne swami ke liye aakhri saans tak dauda.' }];
let DURS = {}; try { const r = await fetch('voices/dur.json'); if (r.ok) DURS = await r.json(); } catch (e) { }
const SUBS = VO.map(v => ({ t0: v.t, t1: v.t + (DURS[v.id] || 4) + .5, text: v.text }));

// ---------------- lamps ----------------
const LP = [[700, 250], [1250, 220], [1600, 300]];
function lampI(k, t) {
  const fl = 1 + .06 * (vnoise(t * 7 + k * 13) - .5) * 2 + .03 * Math.sin(t * 23 + k);
  let I;
  if (k === 0) {
    if (t < T.match) return 0;
    if (t < T.lampOn) return .05 * (1 + Math.sin(t * 60));
    const u = t - T.lampOn; I = u < .45 ? lerp(.1, 1, eo(u / .45)) + .35 * Math.sin(u / .45 * Math.PI) : 1;
  } else {
    const on = T.lamps2 + (k - 1) * .25; if (t < on) return 0;
    I = t - on < .3 ? eo((t - on) / .3) + .4 * Math.sin((t - on) / .3 * Math.PI) : 1;
    const sn = k === 2 ? T.snuff1 : T.snuff2; if (t > sn) { const u = (t - sn) / .4; I *= u < 1 ? (1 - u) * (.7 + .3 * Math.sin(u * 40)) : 0; }
    if (t > T.cut4) I = 0;
  }
  if (t > T.gong && t < T.unfreeze) I *= 1 + .25 * Math.exp(-(t - T.gong) * 5);   // gong flare
  return Math.max(0, I * fl);
}
function lamps(t) {
  const L = LP.map(([x, y], k) => [x, y, lampI(k, t), .95]);
  if (t > T.carry0) { const u = ei(seg(t, T.carry0, T.end - .2)); L[0][0] = lerp(700, -500, u); L[0][1] = lerp(250, 380, u); L[0][2] *= 1 - u * .85; }
  return L;
}

// ---------------- horse performance ----------------
const HS = .92, HOOF = 182 * HS;               // body centre sits HOOF above the ground
const gallopLegs = ph => {
  const f = a => [.55 * Math.sin(a), .25 + .55 * Math.max(0, Math.sin(a + 1.2))];
  const h = a => [-.5 * Math.sin(a), -.15 - .5 * Math.max(0, Math.sin(a - .9))];
  return [f(ph), f(ph + .5), h(ph + 2.6), h(ph + 3.1)];
};
const STAND = [[0, 0], [.05, 0], [0, 0], [-.05, 0]];
const lerpLegs = (A, B, u) => A.map((a, i) => [lerp(a[0], B[i][0], u), lerp(a[1], B[i][1], u)]);
function pivotFix(h, px, py) {          // keep local point (px,py) where it would be with rot = 0
  const c = Math.cos(h.rot), s = Math.sin(h.rot), S = h.s;
  h.x += S * (px - (c * px - s * py)); h.y += S * (py - (s * px + c * py));
  return h;
}
function horse(t) {
  const gy = x => groundY(x) - HOOF;
  if (t < T.gallop0) return null;
  if (t < T.cut2) {                                         // DUEL
    const tt = Math.min(t, T.rear0), u = seg(tt, T.gallop0, T.rear0), x = lerp(-260, 860, eo(u) * .25 + u * .75), ph = (tt - T.gallop0) * 11;
    let h = { x, y: gy(x) - Math.abs(Math.sin(ph)) * 10, rot: .04 * Math.sin(ph), s: HS, neck: .1 * Math.sin(ph + .5), tail: -.4 + .15 * Math.sin(ph * 2), legs: gallopLegs(ph) };
    if (t >= T.rear0) {
      const r = eo(seg(t, T.rear0, T.gong)) * (1 - E(t, T.unfreeze, T.liftAll)), sh = t > T.gong && t < T.unfreeze ? 1 : 0;
      const rearL = [[-1.3, 1.1], [-1.0, 1.3], [.35, -.2], [.5, -.25]];
      h = { ...h, x: 860 + r * 30, y: gy(860), rot: -.62 * r + (sh ? .01 * Math.sin(t * 40) : 0), neck: lerp(0, -.35, r), tail: lerp(-.4, .2, r), legs: lerpLegs(gallopLegs(T.rear0 * 11), rearL, r) };
      pivotFix(h, -120, 180);
    }
    return h;
  }
  if (t < T.cut3) {                                         // RUN with a limp, leap the nala
    const x = -260 + (t - T.cut2) * 560, ph = (t - T.cut2) * 10.5, limp = Math.max(0, Math.sin(ph * .5)) ** 6;
    const lp = seg(t, T.leap0, T.leap1), jump = Math.sin(lp * Math.PI) * 120 * (lp > 0 && lp < 1);
    let legs = gallopLegs(ph); if (lp > 0 && lp < 1) legs = lerpLegs(legs, [[-1.2, 1.4], [-1.0, 1.4], [.9, -.3], [.8, -.3]], Math.sin(lp * Math.PI));
    legs[2] = [legs[2][0] * .6, legs[2][1] * .6];            // wounded hind leg drags
    return { x, y: gy(x) - Math.abs(Math.sin(ph)) * 8 + limp * 10 - jump, rot: .05 * Math.sin(ph) + limp * .05 - .25 * Math.sin(lp * Math.PI * 2) * (lp > 0 && lp < 1), s: HS, neck: .12 * Math.sin(ph + .5), tail: -.6 + .2 * Math.sin(ph * 2), legs };
  }
  if (t < T.cut4) {                                         // REST: slow walk, kneel, lie down
    const w = seg(t, T.cut3, T.kneel0), x = lerp(560, 960, eo(w)), ph = (t - T.cut3) * 4;
    const walkL = [[.25 * Math.sin(ph), .1], [-.25 * Math.sin(ph), .1], [-.25 * Math.sin(ph + 1), -.05], [.25 * Math.sin(ph + 1), -.05]];
    const kneelL = [[-.2, 2.4], [-.1, 2.4], [0, 0], [-.05, 0]], lieL = [[-1.3, 2.6], [-1.2, 2.6], [-1.5, 2.6], [-1.4, 2.6]];
    const k = E(t, T.kneel0, T.kneel1), l = E(t, T.lie0, T.lie1);
    let legs = lerpLegs(lerpLegs(w < 1 ? walkL : STAND, kneelL, k), lieL, l);
    const breath = l > .9 ? .02 * Math.sin(t * 3) * (1 - E(t, 19.5, 20.5)) : 0;
    const h = { x, y: gy(x) + k * 60 * (1 - l) + l * 120 - (w < 1 ? Math.abs(Math.sin(ph)) * 3 : 0), rot: .18 * k * (1 - l) + .04 * l, s: HS, neck: k * .35 + l * .45 + breath + E(t, 19.8, 20.6) * .25, tail: -.15 - .1 * l, legs };
    return h;
  }
  return null;
}
const tremor = (h, t, k = 1) => { if (!h) return h; h.x += (vnoise(t * 2.1) - .5) * 3 * k; h.y += (vnoise(t * 2.7 + 9) - .5) * 2.4 * k; h.rot += (vnoise(t * 1.7 + 4) - .5) * .015 * k; return h; };

// ---------------- draw ----------------
function plaqueAt(C, P, y, sc = 1, alpha = 1, blur = 0) {
  tr.save(); tr.globalCompositeOperation = 'multiply'; tr.globalAlpha = alpha; if (blur) tr.filter = `blur(${blur}px)`;
  tr.setTransform(C[0] * sc, 0, 0, C[3] * sc, C[0] * 960 + C[4], C[3] * y + C[5]); tr.drawImage(P.c, P.x0, P.y0, P.w, P.h); tr.restore();
  if (alpha > .7) rods(tr, [[C[0] * 510 + C[4], C[3] * (y + 170) + C[5]], [C[0] * 1410 + C[4], C[3] * (y + 170) + C[5]]], C[0], .55);
}
function drawScreen(t, C) {
  tr.setTransform(1, 0, 0, 1, 0, 0); tr.filter = 'none'; tr.globalAlpha = 1; tr.fillStyle = '#fff'; tr.fillRect(0, 0, W, H);
  const k = C[0];
  const landOn = t < T.cut2 ? E(t, 4.6, 5.2) : 1;
  if (landOn > 0 && t < T.cut4) { tr.save(); tr.globalAlpha = landOn; drawLand(tr, C, { t, river: t >= T.cut2 && t < T.cut3 ? 1 : 0, canopy: 1 }); tr.restore(); }
  // title plaque
  if (t >= T.titleIn && t < T.titleOut + .9) {
    const up = eo(seg(t, T.titleIn, T.titleSet)), off = seg(t, T.titleOut, T.titleOut + .8);
    plaqueAt(C, STG.title, lerp(1300, 500, up) - off * 30, 1.1 * (1 + ei(off) * .7), 1 - ei(off), off * 30 * k);
  }
  if (t >= T.endIn) plaqueAt(C, STG.end, lerp(1250, 500, eo(seg(t, T.endIn, T.endIn + 1))), 1);
  // elephant
  if (t >= T.eleIn && t < T.liftAll + .8) {
    const on = eo(seg(t, T.eleIn, T.eleIn + .5)), off = seg(t, T.liftAll, T.liftAll + .7), fz = t > T.gong && t < T.unfreeze;
    const hitU = seg(t, T.hit, T.hit + .5);
    const e = { x: 1400 + (1 - on) * 200, y: groundY(1400) - 184, s: 1, rot: (fz ? 0 : .015 * Math.sin(t * 2)) + E(t, T.rear0, T.gong) * .04, trunk: .25 * Math.sin(t * 1.6) - E(t, T.unfreeze, T.unfreeze + .3) * .6 * (1 - E(t, T.unfreeze + .3, T.liftAll)),
      ear: .15 * Math.sin(t * 2.3), legPh: t * 2, duck: E(t, T.rear0 + .3, T.gong), mahout: 1 - ei(hitU), mahoutRot: hitU * 1.2, mahoutBlur: hitU * 20 };
    const r = drawElephant(tr, C, e, { alpha: (1 - ei(off)) * lerp(.2, 1, on), blur: (off + (1 - on)) * 26 * k });
    if (off < .2) rods(tr, [[C[0] * 1300 + C[4], C[3] * 700 + C[5], -40], [C[0] * 1520 + C[4], C[3] * 760 + C[5], -40]], k, .55);
    ELE = r;
  } else ELE = null;
  // horse + rider
  let h = horse(t);
  const hz = t > T.gong && t < T.unfreeze;
  if (h) {
    h = tremor(h, t, hz ? .3 : 1);
    const inF = t < T.cut2 ? eo(seg(t, T.gallop0, T.gallop0 + .25)) : 1, liftOff = t < T.cut2 ? seg(t, T.liftAll, T.liftAll + .3) : 0;
    const o = { alpha: (1 - ei(liftOff)), blur: liftOff * 24 * k };
    const R = drawHorse(tr, C, h, o);
    // rider
    const mounted = t < T.dis0, sx = R.saddle;
    if (mounted || t < T.dis1) {
      const dl = seg(t, T.dis0, T.dis1);
      let arm = -.5 + .15 * Math.sin(t * 9), head = 0;
      if (t > T.rear0 && t < T.cut2) { arm = lerp(-.5, -2.7, E(t, T.rear0, T.throw0 - .05)); if (t > T.throw0) arm = lerp(-2.7, -1.45, eo(seg(t, T.throw0, T.throw0 + .12))); }
      if (t > T.cut3) { arm = -.2; head = .25; }
      const C0 = [1, 0, 0, 1, 0, 0];
      const Ci = [C[0], 0, 0, C[3], C[4], C[5]];
      // hip in world coords: invert camera on saddle point
      const hx = (sx[0] - C[4]) / C[0], hy = (sx[1] - C[5]) / C[3];
      tr.save(); if (dl > 0) { tr.globalAlpha = 1 - ei(dl); tr.filter = `blur(${dl * 22 * k}px)`; }
      const rr = drawRider(tr, Ci, { x: hx, y: hy + 6, rot: h.rot * .9 + (t > T.rear0 && t < T.cut2 ? .2 * E(t, T.rear0, T.gong) : 0), s: .82, head, arm, mounted: true }, o);
      tr.restore();
      HAND = rr.hand.map((v, i) => i ? (v - C[5]) / C[3] : (v - C[4]) / C[0]);
      // spear held
      if (t < T.throw0 + .05 && t < T.cut3) spear(C, HAND, t > T.rear0 ? (ELE ? toWorld(C, ELE.howdah) : [1400, 420]) : [HAND[0] + 200, HAND[1] - 30], 1, o.alpha);
      const rodsP = [[R.saddle[0] - 20 * k, R.saddle[1] + 60 * k, -50], [rr.hand[0], rr.hand[1], -90]];
      if (liftOff < .2) rods(tr, rodsP, k, .6 * (1 - dl));
    }
    if (liftOff < .2) rods(tr, [[R.withers[0], R.withers[1], -70], [(R.M[4] + R.M[0] * -110), R.M[5] + R.M[1] * -110 + 40 * k, -40]], k, .6);
  }
  // spear in flight / stuck
  if (t >= T.throw0 && t < T.liftAll + .5 && HAND0) {
    const tgt = [1440, 470], u = seg(t, T.throw0, T.hit);
    const p = [lerp(HAND0[0], tgt[0], u), lerp(HAND0[1], tgt[1], u) - Math.sin(u * Math.PI) * 40];
    const dir = [tgt[0] - HAND0[0], tgt[1] - HAND0[1]];
    spear(C, [p[0] - dir[0] * .3, p[1] - dir[1] * .3], [p[0] + dir[0], p[1] + dir[1]], u, 1 - seg(t, T.liftAll, T.liftAll + .5), true);
  }
  // rider standing beside Chetak
  if (t >= T.stand0 && t < T.cut4) {
    const on = eo(seg(t, T.stand0, T.stand0 + .5)), x = 1240;
    const r = drawRider(tr, C, { x, y: groundY(x) - 172 * .82, s: .82, flip: -1, head: lerp(0, .45, E(t, 18.4, 19.4)), arm: -.15 + .05 * Math.sin(t), mounted: false }, { alpha: lerp(.2, 1, on), blur: (1 - on) * 20 * k });
    rods(tr, [[r.neck[0], r.neck[1] + 120 * k, 50], [r.hand[0], r.hand[1], 70]], k, .55 * on);
  }
}
let ELE = null, HAND = null, HAND0 = null;
const toWorld = (C, p) => [(p[0] - C[4]) / C[0], (p[1] - C[5]) / C[3]];
function spear(C, a, b, len = 1, alpha = 1, flying = false) {
  const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy), ux = dx / L, uy = dy / L;
  const s0 = flying ? [a[0], a[1]] : [a[0] - ux * 110, a[1] - uy * 110], s1 = flying ? [b[0] - ux * (L - 260), b[1] - uy * (L - 260)] : [a[0] + ux * 150, a[1] + uy * 150];
  tr.save(); tr.globalCompositeOperation = 'multiply'; tr.globalAlpha = alpha; tr.setTransform(...C);
  tr.strokeStyle = '#3a2010'; tr.lineWidth = 4; tr.beginPath(); tr.moveTo(...s0); tr.lineTo(...s1); tr.stroke();
  const a2 = Math.atan2(uy, ux); tr.translate(...s1); tr.rotate(a2); tr.fillStyle = DYE.ink; tr.beginPath(); tr.moveTo(26, 0); tr.lineTo(0, -7); tr.lineTo(-6, 0); tr.lineTo(0, 7); tr.closePath(); tr.fill();
  tr.fillStyle = DYE.red; tr.beginPath(); tr.arc(-10, 0, 5, 0, 7); tr.fill();
  tr.restore();
}

// ---------------- camera ----------------
function camAt(t) {
  if (t < T.gallop0) return [960, 560, lerp(.8, .86, E(t, 0, T.gallop0))];
  if (t < T.cut2) {
    if (t < T.gong) return [lerp(900, 1000, E(t, T.gallop0, T.rear0)), 560, lerp(.95, 1.02, E(t, T.gallop0, T.rear0))];
    const c = ei(seg(t, T.gong, T.gong + .18)), back = E(t, T.unfreeze, T.liftAll + .2);
    return [lerp(1000, 1160, c * (1 - back)), lerp(560, 540, c * (1 - back)), lerp(1.02, 1.45, c * (1 - back))];
  }
  if (t < T.cut3) { const h = horse(t), x = h ? h.x : 960; return [clamp(lerp(x, 1100, .2), 840, 1080), 600, 1.12]; }
  if (t < T.cut4) return [lerp(1000, 1080, seg(t, T.cut3, T.cut4)), lerp(600, 640, seg(t, T.cut3, T.cut4)), lerp(1.1, 1.22, E(t, T.cut3, T.cut4))];
  return [960, 560, lerp(.86, .82, seg(t, T.cut4, T.end))];
}

function render(t) {
  fr.setTransform(1, 0, 0, 1, 0, 0); fr.clearRect(0, 0, W, H); fr.globalAlpha = 1; fr.filter = 'none';
  // freeze frame: during the gong the stage holds (puppets do not move)
  const tp = t > T.gong + .02 && t < T.unfreeze ? T.gong + .02 : t;
  if (t >= T.throw0 && !HAND0) HAND0 = null;
  // remember the throwing hand at release (deterministic: compute from pose at throw0)
  if (!HAND0) { const C = camM(camAt(T.throw0)); drawScreenProbe(T.throw0, C); HAND0 = HAND; }
  const cam = camAt(t), C = camM(cam);
  const L = lamps(t), n = L.reduce((a, l) => a + l[2], 0);
  drawScreen(t >= T.throw0 && t < T.unfreeze ? Math.max(tp, Math.min(t, T.hit + .1)) : tp, C);
  if (cam[2] < 1.0) drawFrame(fr, C, clamp(n, 0, 3) / 1.5);
  if (t < T.gallop0) drawAudience(fr, 1 - E(t, 4.4, 5.2), t);
  if (t >= T.cut4) drawAudience(fr, E(t, 21.4, 22.6) * .9, t);
  drawSubs(t);
  const haze = t > T.eleIn && t < T.cut3 ? 1.6 : 0;
  const o = { lamps: L, cam, expo: 1.75 / Math.sqrt(Math.max(1, n)), sigB: 700, sigC: 120, amb: .3, haze, time: t, vign: .45 + (t > T.cut3 ? .15 : 0), sat: 1.1, contrast: .15, bloom: t < T.lampOn + .3 ? .5 : .3,
    fade: E(t, T.end - 1.4, T.end - .05), fadeCol: [0, 0, 0] };
  if (t > T.gong && t < T.unfreeze) o.bloom = .3 + .35 * Math.exp(-(t - T.gong) * 4);
  GL.render(trc, frc, o);
}
function drawScreenProbe(t, C) { drawScreen(t - .001, C); }
function drawSubs(t) {
  if (qs.get('nosub')) return;
  for (const s of SUBS) if (t >= s.t0 && t < s.t1) { const a = Math.min(E(t, s.t0, s.t0 + .2), 1 - E(t, s.t1 - .25, s.t1)); drawSub(fr, s.text, a, 1 - eo(seg(t, s.t0, s.t0 + .22))); }
}

function events() {
  const ev = [], add = (type, t, o = {}) => ev.push({ type, t: +t.toFixed(3), ...o });
  add('clap', .15); add('match', T.match); add('ignite', T.lampOn);
  add('rodtap', T.titleIn + .1); add('rodtap', T.titleSet, { v: .6 }); add('liftoff', T.titleOut);
  add('ignite', T.lamps2, { v: .5 }); add('ignite', T.lamps2 + .25, { v: .5 });
  add('rodtap', T.eleIn + .3); add('trumpet', T.eleIn + .6);
  for (let k = 0; k < 18; k++) add('step', T.gallop0 + .15 + k * .15, { v: .5 + .3 * (k % 2) });
  add('neigh', T.rear0 + .1); add('gong', T.gong); add('whoosh', T.throw0); add('hit', T.hit); add('trumpet', T.unfreeze + .1, { v: .7 });
  add('liftoff', T.liftAll); add('whoosh', T.cut2 - .1, { v: .8 });
  for (let k = 0; k < 16; k++) { const tt = T.cut2 + .2 + k * .3; if (tt < T.leap0 - .05 || tt > T.leap1) add('step', tt, { v: .45 + .25 * (k % 2) }); }
  add('whoosh', T.leap0, { v: .6 }); add('splash', T.leap0 + .25); add('land', T.leap1);
  add('liftoff', T.cut3 - .1, { v: .5 });
  for (let k = 0; k < 4; k++) add('step', T.cut3 + .3 + k * .32, { v: .25 });
  add('thud', T.kneel1 - .1, { v: .6 }); add('thud', T.lie1 - .1, { v: .8 }); add('liftoff', T.dis0, { v: .4 }); add('rodtap', T.stand0, { v: .5 });
  add('snuff', T.snuff1); add('snuff', T.snuff2); add('rodtap', T.endIn + .1, { v: .6 }); add('clap', T.end - 1.6, { v: .7 });
  for (const v of VO) add('vo', v.t, { id: v.id });
  return ev.sort((a, b) => a.t - b.t);
}
window.EV = events(); window.T = T;
window.render = render; window.DUR = DUR;
render(parseFloat(qs.get('t') ?? '8.8'));
window.READY = true;
