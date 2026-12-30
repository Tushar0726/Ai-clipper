// Shared scene helpers: labels, lights, and the "talk to the doctor" scene.
import { THREE, dust, phys, mesh, V, R, cl, ss, mix, back, reseed, W, H } from '/engine.js';
import { dark, table } from '/engine3.js';
import { x, Z, pr, T, line, tag } from '/gfx2d.js';
import { check, burst } from '/ov3.js';
import { L2, cam, D3, wp, canT, rrect, redX, glassM, pose, man } from '/kit3.js';
const { sin, cos, PI } = Math;
export const say = (s, X, Y, u, a, c = '#ff4a34', z = 25) => tag(s, X, Y, back((u - a) / .25), { st: c, z });
export const ptr = (s, X, Y, p, u, a, c = '#ff4a34') => { line([[X, Y + (p[1] > Y ? 20 : -20) * Z], p], (u - a - .1) / .2, c, 2.4); say(s, X, Y, u, a, c); };
export const lit = (s, k = 2.2) => { const q = s.userData; q.k.position.set(-2, 6, 8); q.k.intensity = k; q.f.intensity = .7; s.environmentIntensity = .5; return s; };
/* sheet of paper with a drawing. draw(ctx 700x900) */
export const sheet = (par, draw) => { const g = new THREE.Group(); par.add(g); const tx = canT(700, 900, c => { c.fillStyle = '#f5f2ea'; c.fillRect(0, 0, 700, 900); draw(c); }); mesh(new THREE.BoxGeometry(1.4, 1.8, .015), [0, 1, 2, 3, 4, 5].map(i => phys(i === 4 ? { map: tx, roughness: .6 } : { color: '#efece4', roughness: .7 })), g); return g; };
export const reportPic = (draw) => c => { c.fillStyle = '#1b1e24'; c.font = '64px Anton'; c.fillText('REPORT', 50, 100); c.fillStyle = '#c03a2a'; c.fillRect(50, 120, 600, 6); c.fillStyle = '#b8b4a8'; for (let i = 0; i < 7; i++) c.fillRect(50, 560 + i * 44, 380 + (i * 97) % 220, 14); draw(c); };
/* patient hands a sheet to the doctor */
export const visit = ({ text, col = '#4be08f', draw, tint = '#14261f' }) => () => { reseed(166); const s = lit(dark('#fff0de', '#8fc0ff', tint)), d = dust(s, 120, '#c8ffe0', [5, 5, 3], .025); table(s, -1.74); const A = man(s, glassM([.26, .55, .95], 1.2)), B = man(s, glassM([.35, .85, .65], 1.2), { coat: 1 }), cr = redX(s, .16), sh = sheet(s, draw), st = mesh(new THREE.TorusGeometry(.17, .022, 12, 50, PI * 1.15), phys({ color: '#20262e', roughness: .3 }), s); return (u, t) => { d(t); const k = ss(.4, 1.4, u), nd = .10 * sin(t * 4) * (u > 1.6); A.set(pose({ hR: [-.30, .55, mix(.55, .75, k)], hL: [.40, -.1, .2] })); A.o.position.set(-.78, 0, 0); A.o.rotation.y = 1.15; B.set(pose({ hL: [.26, .58, .62], nod: .18 + nd })); B.o.position.set(.80, 0, -.05); B.o.rotation.y = -1.0; st.position.set(.68, 1.0, .06); st.rotation.set(-.35, -1.0, PI * .92); cr.position.set(.62, .62, .28); cr.rotation.y = -1.0; sh.position.set(mix(-.18, .10, k), .82, .62); sh.rotation.set(-.12, mix(.25, -.12, k), .03 * sin(t * 2)); sh.scale.setScalar(.50); const c = cam(u, 4, [-1.1, .8, 6.3, 0, .35, 0, 38, .03], [1.0, .6, 5.8, 0, .35, 0, 38, -.03]); D3(s, t, c, { floor: -1.74, refl: .7, ap: 2 }); return () => { say(text, W / 2, H * .06, u, .5, col, 30); check(W * .84, H * .17, 26 * Z, u, 1.8, 14); }; }; };
