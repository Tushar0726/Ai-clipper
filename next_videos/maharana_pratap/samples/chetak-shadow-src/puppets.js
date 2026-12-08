// Jointed hide puppets for "Chetak": horse (Chetak, trunk mask), rider (open-cut face, turban), Mughal elephant with howdah.
import { piece, drawPiece, fill, cut, cutLine, ink, within, smooth, poly, cloud, beads, beadLine, plum, lattice, coin, meander, scalesOpen, DYE } from './carve.js';

// ---------- affine helpers [a,b,c,d,e,f] ----------
export const mul = (A, B) => [A[0] * B[0] + A[2] * B[1], A[1] * B[0] + A[3] * B[1], A[0] * B[2] + A[2] * B[3], A[1] * B[2] + A[3] * B[3], A[0] * B[4] + A[2] * B[5] + A[4], A[1] * B[4] + A[3] * B[5] + A[5]];
export const T = (x, y) => [1, 0, 0, 1, x, y];
export const R = a => [Math.cos(a), Math.sin(a), -Math.sin(a), Math.cos(a), 0, 0];
export const S = (sx, sy = sx) => [sx, 0, 0, sy, 0, 0];
export const ap = (M, x, y) => [M[0] * x + M[2] * y + M[4], M[1] * x + M[3] * y + M[5]];
const put = (g, M, p, o = {}) => { g.save(); g.globalCompositeOperation = 'multiply'; if (o.alpha != null) g.globalAlpha = o.alpha; if (o.blur) g.filter = `blur(${o.blur}px)`; g.setTransform(...M); drawPiece(g, p); g.restore(); };
const pivotDot = (g, M, x, y) => { const [px, py] = ap(M, x, y); g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'multiply'; g.beginPath(); g.arc(px, py, 3.2 * Math.hypot(M[0], M[1]), 0, 7); g.strokeStyle = '#2e1c10'; g.lineWidth = 1.8 * Math.hypot(M[0], M[1]); g.stroke(); g.fillStyle = '#b58a5e'; g.beginPath(); g.arc(px, py, 1.6 * Math.hypot(M[0], M[1]), 0, 7); g.fill(); g.restore(); };

const CH = '#3f6f99';    // Chetak: "neela" blue-grey dye
const SAF = '#d9701c';   // saffron
let P = null;
export function build() {
  if (P) return P;
  P = {};
  // ===== HORSE (faces +x), body pivot at (0,0) =====
  const bodyPath = q => smooth(q, [[-150, -30], [-120, -58], [-40, -62], [60, -60], [120, -58], [150, -30], [140, 25], [90, 48], [0, 52], [-90, 50], [-145, 30]]);
  P.body = piece([-160, -70, 160, 60], g => {
    fill(g, CH, bodyPath);
    within(g, bodyPath, () => {
      lattice(g, -150, -10, 150, 60, 16, 3);                       // belly brocade
      for (let x = -130; x <= 130; x += 36) coin(g, x, -36, 7);
    });
    // saddle cloth (red, gold fringe)
    const sad = q => smooth(q, [[-70, -66], [60, -66], [70, 20], [-80, 20]]);
    fill(g, DYE.red, sad); within(g, sad, () => { meander(g, -76, 14, 70, 6, 2); for (let x = -55; x < 60; x += 26) cloud(g, x, -25, 9, x * .1, 2, x % 2 ? 1 : -1); });
    ink(g, 2, sad);
    beadLine(g, -78, 26, 72, 26, 3.4, 12);
    ink(g, 2.4, bodyPath);
  }, { seed: 31 });
  // neck + head with trunk mask (pivot at withers)
  const neck = q => smooth(q, [[-10, 10], [20, -40], [55, -110], [90, -140], [130, -132], [148, -112], [120, -96], [80, -70], [55, -10], [40, 30]]);
  P.head = piece([-30, -175, 175, 40], g => {
    fill(g, CH, neck);
    within(g, neck, () => { scalesOpen(g, 0, -100, 60, 40, 9); cut(g, q => q.arc(108, -122, 7, 0, 7)); cutLine(g, 2, q => { q.moveTo(100, -133); q.lineTo(124, -118); }); });
    // ears
    fill(g, CH, q => poly(q, [[82, -140], [88, -172], [100, -142]])); ink(g, 1.8, q => poly(q, [[82, -140], [88, -172], [100, -142]]));
    // mane (ink) with cut strands
    const mane = q => smooth(q, [[-5, 5], [15, -45], [50, -112], [78, -140], [70, -118], [38, -60], [18, -10]]);
    fill(g, DYE.ink, mane); within(g, mane, () => { for (let k = 0; k < 9; k++) cutLine(g, 1.6, q => { const y = -120 + k * 14; q.moveTo(60 - k * 6, y); q.lineTo(48 - k * 6, y + 10); }); });
    ink(g, 2.4, neck);
    // elephant-trunk mask: red/gold curling piece from the muzzle
    const tr = q => smooth(q, [[128, -128], [158, -112], [168, -80], [160, -48], [140, -30], [148, -52], [150, -82], [136, -104], [118, -112]]);
    fill(g, DYE.red, tr); within(g, tr, () => { for (let y = -110; y < -30; y += 11) cutLine(g, 2.4, q => { q.moveTo(132, y); q.lineTo(160, y + 4); }); });
    ink(g, 2, tr);
    fill(g, DYE.gold, q => q.arc(118, -100, 8, 0, 7)); coin(g, 118, -100, 6);
  }, { seed: 32 });
  // leg segments (pivot at top), upper 74 long, lower 78 incl. hoof
  const seg1 = q => smooth(q, [[-16, -6], [16, -6], [12, 70], [-11, 70]]);
  P.leg1 = piece([-20, -10, 20, 78], g => { fill(g, CH, seg1); within(g, seg1, () => { for (let y = 8; y < 66; y += 12) cutLine(g, 2.2, q => { q.moveTo(-8, y); q.lineTo(8, y + 4); }); }); ink(g, 2, seg1); }, { seed: 33 });
  const seg2 = q => poly(q, [[-9, -4], [9, -4], [8, 62], [14, 78], [-12, 78], [-8, 62]]);
  P.leg2 = piece([-16, -8, 18, 82], g => { fill(g, CH, seg2); fill(g, DYE.ink, q => poly(q, [[-9, 64], [9, 64], [14, 78], [-12, 78]])); within(g, seg2, () => beads(g, [[0, 20], [0, 36]], 3.2)); ink(g, 1.8, seg2); }, { seed: 34 });
  // tail (pivot at root)
  const tl = q => smooth(q, [[0, -6], [10, 4], [-6, 60], [-30, 120], [-24, 70], [-8, 10]]);
  P.tail = piece([-40, -10, 16, 125], g => { fill(g, DYE.ink, tl); within(g, tl, () => { for (let k = 0; k < 7; k++) cutLine(g, 1.6, q => { q.moveTo(-4 - k * 3, 14 + k * 14); q.lineTo(-14 - k * 3, 26 + k * 14); }); }); }, { seed: 35 });

  // ===== RIDER (faces +x), pivot at hip (0,0) =====
  const torso = q => smooth(q, [[-26, 4], [-30, -50], [-22, -100], [0, -112], [24, -100], [30, -50], [26, 4]]);
  P.torso = piece([-40, -120, 40, 12], g => {
    fill(g, SAF, torso);
    within(g, torso, () => { scalesOpen(g, -30, -96, 30, 0, 7); });
    fill(g, DYE.green, q => poly(q, [[-30, -18], [30, -18], [30, -4], [-30, -4]])); for (let x = -22; x <= 22; x += 11) coin(g, x, -11, 4);   // belt
    ink(g, 2.2, torso);
    // cloud collar
    const col = q => smooth(q, [[-24, -100], [0, -118], [24, -100], [10, -84], [-10, -84]]); fill(g, DYE.gold, col); within(g, col, () => cloud(g, 0, -100, 7, 0, 1.6)); ink(g, 1.8, col);
  }, { seed: 41 });
  // head (pivot at neck base), profile facing +x, open-cut face, saffron turban + kalgi plume
  P.headR = piece([-50, -140, 60, 8], g => {
    const face = q => smooth(q, [[-14, 0], [-20, -40], [-14, -66], [10, -70], [24, -58], [30, -46], [38, -40], [30, -34], [32, -24], [26, -16], [28, -8], [14, 2]]);
    fill(g, DYE.skin, face);
    // open-cut face: carve out the face, leave thin strips (eye, brow, moustache)
    cut(g, q => smooth(q, [[-6, -8], [-10, -40], [-4, -60], [10, -62], [20, -52], [24, -44], [18, -30], [14, -14]]));
    ink(g, 2.2, face);
    ink(g, 2, q => { q.moveTo(8, -48); q.quadraticCurveTo(16, -52, 24, -48); });               // brow
    ink(g, 2, q => { q.moveTo(10, -42); q.quadraticCurveTo(15, -45, 20, -42); });              // eye
    fill(g, DYE.ink, q => smooth(q, [[18, -22], [30, -26], [36, -18], [26, -20], [16, -16]])); // moustache
    fill(g, DYE.ink, q => smooth(q, [[-16, -4], [-22, -30], [-12, -10]]));                     // hair/sideburn
    // turban
    const tb = q => smooth(q, [[-26, -50], [-30, -80], [-10, -100], [22, -100], [36, -82], [30, -58], [10, -66], [-12, -62]]);
    fill(g, SAF, tb); within(g, tb, () => { for (let k = 0; k < 4; k++) cutLine(g, 2.6, q => { q.moveTo(-26, -58 - k * 10); q.quadraticCurveTo(4, -72 - k * 10, 32, -64 - k * 9); }); });
    ink(g, 2.2, tb);
    fill(g, DYE.gold, q => q.arc(18, -84, 7, 0, 7)); coin(g, 18, -84, 5.5);
    const kal = q => smooth(q, [[14, -96], [6, -120], [-10, -136], [-2, -116], [10, -96]]); fill(g, DYE.ink, kal); within(g, kal, () => beadLine(g, 8, -102, -4, -126, 2, 7));
  }, { seed: 42 });
  // arm (pivot at shoulder), straight-ish, hand at (0,78)
  const arm = q => smooth(q, [[-10, -6], [10, -6], [9, 60], [12, 80], [-6, 84], [-9, 60]]);
  P.arm = piece([-16, -10, 18, 90], g => { fill(g, DYE.red, arm); within(g, arm, () => { for (let y = 6; y < 56; y += 10) cutLine(g, 2, q => { q.moveTo(-6, y); q.lineTo(6, y + 3); }); }); fill(g, DYE.skin, q => q.arc(2, 78, 8, 0, 7)); ink(g, 1.8, arm); }, { seed: 43 });
  // seated leg (pivot hip): thigh forward, shin down, boot
  const sl = q => smooth(q, [[-14, -8], [40, -6], [56, 12], [50, 84], [66, 96], [30, 98], [32, 30], [-14, 16]]);
  P.seatLeg = piece([-20, -14, 72, 104], g => { fill(g, '#e9d9b0', sl); within(g, sl, () => lattice(g, -14, -8, 56, 70, 12, 2.6)); fill(g, DYE.ink, q => smooth(q, [[32, 80], [52, 80], [68, 96], [30, 98]])); ink(g, 2, sl); }, { seed: 44 });
  // standing lower body (pivot hip): flared jama + boots
  const jm = q => smooth(q, [[-26, -4], [26, -4], [44, 120], [20, 128], [-20, 128], [-44, 120]]);
  P.standLeg = piece([-60, -10, 60, 178], g => {
    fill(g, '#e9d9b0', jm); within(g, jm, () => { for (let x = -36; x <= 36; x += 12) cutLine(g, 2.2, q => { q.moveTo(x * .5, 6); q.lineTo(x, 118); }); meander(g, -40, 116, 40, 5, 1.6); }); ink(g, 2, jm);
    for (const dx of [-14, 12]) { const b = q => smooth(q, [[dx - 8, 126], [dx + 8, 126], [dx + 9, 160], [dx + 26, 170], [dx - 10, 172]]); fill(g, DYE.ink, b); }
  }, { seed: 45 });

  // ===== ELEPHANT (faces -x), body pivot (0,0) =====
  const eb = q => smooth(q, [[-200, -40], [-160, -130], [-40, -170], [100, -160], [200, -110], [230, -20], [200, 60], [80, 90], [-60, 92], [-180, 60]]);
  P.ebody = piece([-215, -185, 240, 100], g => {
    fill(g, '#9a8468', eb);
    within(g, eb, () => { for (let k = 0; k < 8; k++) cutLine(g, 3, q => { q.moveTo(-150 + k * 45, 70); q.quadraticCurveTo(-130 + k * 45, 0, -150 + k * 45, -60); }); });
    const cap = q => smooth(q, [[-120, -150], [140, -150], [170, 40], [-140, 40]]);   // caparison: dark green brocade
    fill(g, DYE.green, cap); within(g, cap, () => { lattice(g, -140, -150, 170, 40, 18, 3); meander(g, -136, 30, 164, 7, 2); }); ink(g, 2.2, cap);
    beadLine(g, -136, 48, 160, 48, 4, 16);
    ink(g, 2.6, eb);
  }, { seed: 51 });
  const eh = q => smooth(q, [[0, -40], [-30, -110], [-90, -130], [-150, -100], [-170, -40], [-160, 20], [-120, 40], [-60, 30], [-10, 30]]);
  P.ehead = piece([-185, -145, 15, 70], g => {
    fill(g, '#9a8468', eh);
    within(g, eh, () => { cut(g, q => q.arc(-118, -64, 7, 0, 7)); for (let k = 0; k < 5; k++) cutLine(g, 2.2, q => { q.moveTo(-150 + k * 10, -110 + k * 4); q.lineTo(-150 + k * 10, -90 + k * 4); }); });
    const fc = q => smooth(q, [[-160, -100], [-120, -128], [-80, -112], [-100, -80], [-150, -70]]); fill(g, DYE.red, fc); within(g, fc, () => cloud(g, -122, -104, 10, 1, 2)); ink(g, 1.8, fc);   // forehead plate
    ink(g, 2.4, eh);
    fill(g, DYE.white, q => smooth(q, [[-140, 20], [-180, 40], [-200, 26], [-178, 30], [-140, 10]]));                   // tusk
  }, { seed: 52 });
  const ear = q => smooth(q, [[0, 0], [40, -40], [70, 0], [60, 70], [20, 90], [-4, 50]]);
  P.ear = piece([-10, -50, 80, 100], g => { fill(g, '#8a7458', ear); within(g, ear, () => { for (let k = 0; k < 4; k++) cutLine(g, 2.4, q => { q.moveTo(10 + k * 12, -10 + k * 6); q.quadraticCurveTo(40 + k * 4, 30, 20 + k * 6, 70); }); }); ink(g, 2, ear); }, { seed: 53 });
  const trk = q => smooth(q, [[-18, 0], [18, 0], [12, 120], [-4, 180], [-26, 200], [-20, 178], [-12, 120]]);
  P.trunk = piece([-34, -6, 24, 206], g => { fill(g, '#9a8468', trk); within(g, trk, () => { for (let y = 12; y < 176; y += 11) cutLine(g, 2, q => { q.moveTo(-12, y); q.lineTo(12, y + 2); }); }); ink(g, 2, trk); }, { seed: 54 });
  const el = q => smooth(q, [[-26, -6], [26, -6], [24, 110], [30, 124], [-30, 124], [-24, 110]]);
  P.eleg = piece([-34, -10, 34, 128], g => { fill(g, '#8a7458', el); within(g, el, () => { for (let y = 10; y < 100; y += 16) cutLine(g, 2.2, q => { q.moveTo(-16, y); q.quadraticCurveTo(0, y + 6, 16, y); }); }); fill(g, DYE.ink, q => poly(q, [[-28, 112], [28, 112], [30, 124], [-30, 124]])); ink(g, 2, el); }, { seed: 55 });
  // howdah (pivot at its base centre) with gold lattice and canopy
  P.howdah = piece([-110, -230, 110, 8], g => {
    const box = q => poly(q, [[-90, 4], [-100, -70], [100, -70], [90, 4]]);
    fill(g, DYE.gold, box); within(g, box, () => { lattice(g, -100, -66, 100, 0, 14, 2.6); }); ink(g, 2.2, box);
    for (const x of [-80, 80]) { fill(g, DYE.ink, q => poly(q, [[x - 4, -70], [x + 4, -70], [x + 4, -170], [x - 4, -170]])); }
    const can = q => smooth(q, [[-104, -168], [-60, -210], [0, -226], [60, -210], [104, -168]]);
    fill(g, DYE.red, can); within(g, can, () => { for (let x = -80; x <= 80; x += 32) plum(g, x, -190, 5); }); ink(g, 2.2, can);
  }, { seed: 56 });
  // Mughal general (solid face, green turban), bust only, faces -x; pivot at bust base
  P.general = piece([-50, -150, 40, 6], g => {
    const b = q => smooth(q, [[-30, 4], [-34, -60], [-20, -80], [20, -80], [30, -40], [28, 4]]); fill(g, DYE.white, b); within(g, b, () => lattice(g, -34, -78, 30, 0, 12, 2.4)); ink(g, 2, b);
    const f = q => smooth(q, [[10, -80], [-6, -84], [-22, -100], [-30, -108], [-22, -112], [-24, -124], [-8, -132], [14, -128], [18, -100]]); fill(g, '#7a4a2a', f); ink(g, 2, f);   // solid face
    const tb = q => smooth(q, [[-20, -122], [-14, -146], [16, -148], [24, -124], [4, -128]]); fill(g, DYE.green, tb); within(g, tb, () => { cutLine(g, 2.4, q => { q.moveTo(-14, -130); q.lineTo(18, -136); }); }); ink(g, 2, tb);
  }, { seed: 57 });
  P.mahout = piece([-30, -90, 30, 6], g => {
    const b = q => smooth(q, [[-16, 4], [-18, -40], [0, -52], [16, -40], [14, 4]]); fill(g, DYE.brown, b); ink(g, 1.8, b);
    const h = q => smooth(q, [[-10, -50], [-18, -66], [-10, -84], [8, -82], [10, -58]]); fill(g, '#7a4a2a', h); ink(g, 1.8, h);
  }, { seed: 58 });
  return P;
}

// ---------- drawing ----------
// Horse pose: {x,y (body centre), rot, neck, legs:[fh,fl,ff, ...] as angles, tail}
// legs order: front-near, front-far, hind-near, hind-far; each [upperAngle, lowerAngle(rel)]
export function drawHorse(g, C, h, opt = {}) {
  const B = buildPart();
  const M = mul(C, mul(T(h.x, h.y), mul(R(h.rot || 0), S(h.s || 1))));
  const o = { alpha: opt.alpha, blur: opt.blur };
  const legAt = [[105, 34], [80, 34], [-110, 34], [-128, 34]];
  const drawLeg = (i, far) => {
    const [ax, ay] = legAt[i], [u, l] = h.legs[i];
    const Mu = mul(M, mul(T(ax, ay), R(u))), Ml = mul(Mu, mul(T(0, 70), R(l)));
    put(g, Ml, B.leg2, { ...o, alpha: (o.alpha ?? 1) * (far ? .8 : 1) }); put(g, Mu, B.leg1, { ...o, alpha: (o.alpha ?? 1) * (far ? .8 : 1) });
    if (!far) { pivotDot(g, Mu, 0, 0); pivotDot(g, Ml, 0, 0); }
  };
  drawLeg(1, true); drawLeg(3, true);
  put(g, mul(M, mul(T(-148, -32), R(h.tail || 0))), B.tail, o);
  put(g, M, B.body, o);
  const Mh = mul(M, mul(T(112, -40), R(h.neck || 0)));
  put(g, Mh, B.head, o); pivotDot(g, Mh, 0, 0);
  drawLeg(0, false); drawLeg(2, false);
  return { M, hoof: ap(mul(mul(M, mul(T(...legAt[0]), R(h.legs[0][0]))), mul(T(0, 70), R(h.legs[0][1]))), 0, 76), saddle: ap(M, -5, -64), withers: ap(Mh, 0, 0), head: ap(Mh, 120, -110) };
}
let PP = null; const buildPart = () => PP || (PP = build());

// Rider pose: {x,y (hip, screen coords via C), rot, head, arm (angle), mounted: bool, s}
export function drawRider(g, C, r, opt = {}) {
  const B = buildPart(), o = { alpha: opt.alpha, blur: opt.blur };
  const M = mul(C, mul(T(r.x, r.y), mul(R(r.rot || 0), S((r.s || 1) * (r.flip || 1), r.s || 1))));
  const Ma = mul(M, mul(T(4, -96), R(r.arm ?? -.3)));
  if (r.mounted) put(g, M, B.seatLeg, o); else put(g, M, B.standLeg, o);
  put(g, M, B.torso, o);
  put(g, mul(M, mul(T(2, -108), R(r.head || 0))), B.headR, o);
  put(g, Ma, B.arm, o); pivotDot(g, Ma, 0, 0);
  const hand = ap(Ma, 2, 78);
  return { M, hand, neck: ap(M, 0, -100) };
}

// Elephant pose: {x,y, rot, trunk, ear, legPh, s, howdahDuck, mahout(alpha)}
export function drawElephant(g, C, e, opt = {}) {
  const B = buildPart(), o = { alpha: opt.alpha, blur: opt.blur };
  const M = mul(C, mul(T(e.x, e.y), mul(R(e.rot || 0), S(e.s || 1))));
  const legs = [[-120, 60, 1], [140, 60, 1], [-90, 60, 0], [170, 60, 0]];
  for (const [lx, ly, far] of legs) if (far) put(g, mul(M, mul(T(lx, ly), R(Math.sin(e.legPh || 0) * .1 * (lx < 0 ? 1 : -1)))), B.eleg, { ...o, alpha: (o.alpha ?? 1) * .85 });
  const Mt = mul(M, mul(T(-318, -50), R((e.trunk || 0) + .12)));
  put(g, M, B.ebody, o);
  put(g, mul(M, T(-170, -30)), B.ehead, o);
  put(g, mul(M, mul(T(-175, -120), R(e.ear || 0))), B.ear, o);
  put(g, Mt, B.trunk, o);
  for (const [lx, ly, far] of legs) if (!far) put(g, mul(M, mul(T(lx, ly), R(-Math.sin(e.legPh || 0) * .1 * (lx < 0 ? 1 : -1)))), B.eleg, o);
  const Mhw = mul(M, T(40, -158));
  put(g, mul(Mhw, T(0, 18 + (e.duck || 0) * 40)), B.general, o);
  put(g, Mhw, B.howdah, o);
  if ((e.mahout ?? 1) > 0) put(g, mul(M, mul(T(-150, -150), mul(R(e.mahoutRot || 0), T(0, 0)))), B.mahout, { ...o, alpha: (o.alpha ?? 1) * e.mahout, blur: (o.blur || 0) + (e.mahoutBlur || 0) });
  return { M, forehead: ap(M, -310, -130), howdah: ap(Mhw, 0, -60), trunkTip: ap(Mt, -20, 196) };
}

export function rods(g, pts, k = 1, alpha = .6) {
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'multiply'; g.globalAlpha = alpha; g.filter = `blur(${2.4 * k}px)`; g.strokeStyle = '#2a1a10'; g.lineWidth = 3 * k;
  for (const [x, y, dx] of pts) { g.beginPath(); g.moveTo(x, y); g.lineTo(x + (dx ?? -60) * k, y + 900 * k); g.stroke(); }
  g.restore();
}
