import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

// Metres. Fountain is the origin, the photo was taken from +z looking to -z.
const Q = new URLSearchParams(location.search);
const LOW = Q.has('low') || (!Q.has('high') && matchMedia('(pointer:coarse)').matches);
const CAPTURE = Q.has('capture');
let seed = 7;
const rnd = () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const R = (a, b) => a + (b - a) * rnd();
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const { PI, sin, cos, abs, min, max, hypot, floor, round } = Math;
const SUN = V(.78, .52, .42).normalize();

const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: CAPTURE });
renderer.setPixelRatio(CAPTURE ? 1 : min(devicePixelRatio, LOW ? 1.5 : 1.75));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = .92;
const scene = new THREE.Scene();
scene.fog = new THREE.Fog('#eadfcb', 24, 170);
const camera = new THREE.PerspectiveCamera(39.4, 16 / 9, .1, 400);
const time = { value: 0 };

/* ---------- textures drawn in code ---------- */
function cv(w, h, draw, o = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d', { willReadFrequently: true }), w, h);
  const t = new THREE.CanvasTexture(c);
  if (!o.data) t.colorSpace = THREE.SRGBColorSpace;
  if (!o.clamp) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 8; return t;
}
function speckle(g, w, h, n, cols, r0, r1, a) {
  for (let i = 0; i < n; i++) {
    g.globalAlpha = R(a * .3, a); g.fillStyle = cols[floor(rnd() * cols.length)];
    const x = R(0, w), y = R(0, h), r = R(r0, r1), q = R(.4, 1), an = R(0, 3);
    for (const dx of [-w, 0, w]) for (const dy of [-h, 0, h]) {
      if (x + dx < -r || x + dx > w + r || y + dy < -r || y + dy > h + r) continue;
      g.beginPath(); g.ellipse(x + dx, y + dy, r, r * q, an, 0, 7); g.fill();
    }
  }
  g.globalAlpha = 1;
}
const stoneTex = cv(1024, 1024, (g, w, h) => {
  g.fillStyle = '#c4a082'; g.fillRect(0, 0, w, h);
  speckle(g, w, h, 260, ['#d6b797', '#b08a70', '#cba686', '#a5826b', '#dfc3a3'], 30, 130, .16);
  speckle(g, w, h, 5000, ['#8a5f49', '#e3c6a4', '#a9795c'], 1, 4, .28);
  for (let r = 0; r < 8; r++) { // ashlar courses
    const y = r * 128; g.fillStyle = 'rgba(80,45,30,.42)'; g.fillRect(0, y, w, 3); g.fillStyle = 'rgba(255,230,200,.25)'; g.fillRect(0, y + 3, w, 2);
    for (let k = 0; k < 4; k++) { const x = (k * 256 + (r % 2) * 128) % w; g.fillStyle = 'rgba(80,45,30,.36)'; g.fillRect(x, y, 3, 128); g.globalAlpha = R(0, .13); g.fillStyle = rnd() > .5 ? '#7d4d38' : '#f0d0a8'; g.fillRect(x, y, 256, 128); g.globalAlpha = 1; }
  }
  for (let i = 0; i < 70; i++) { const x = R(0, w), y = R(0, h), l = R(60, 320), q = g.createLinearGradient(0, y, 0, y + l); q.addColorStop(0, 'rgba(60,40,32,.17)'); q.addColorStop(1, 'rgba(60,40,32,0)'); g.fillStyle = q; g.fillRect(x, y, R(4, 26), l); }
});
const basinTex = cv(1024, 1024, (g, w, h) => { g.fillStyle = '#b98c72'; g.fillRect(0, 0, w, h); speckle(g, w, h, 240, ['#d3aa8c', '#9a6b55', '#c79a7e', '#8d6350'], 25, 120, .2); speckle(g, w, h, 6000, ['#7f5a49', '#e0c3a6', '#6d5145'], 1, 4, .3); });
const paveCols = ['#bd9279', '#b58a75', '#c6a088', '#ad8270', '#c29a80', '#cba78f', '#b88f7e'];
const slabs = [];
for (let y = 0; y < 8;) { const hh = y > 6 ? 8 - y : [1, 1, 1.5, 2][floor(rnd() * 4)]; const H = min(hh, 8 - y); let x = 0; while (x < 8) { let W = [1.5, 2, 2.5, 3][floor(rnd() * 4)]; if (8 - x - W < 1.2) W = 8 - x; slabs.push([x, y, W, H]); x += W; } y += H; }
const paveTex = cv(2048, 2048, (g, w, h) => {
  const s = w / 8; g.fillStyle = '#6d4a3c'; g.fillRect(0, 0, w, h);
  for (const [x, y, W, H] of slabs) { g.fillStyle = paveCols[floor(rnd() * 7)]; g.fillRect(x * s + 4, y * s + 4, W * s - 8, H * s - 8); }
  speckle(g, w, h, 300, ['#dcb799', '#94604e', '#a87563', '#e3c4a8'], 40, 190, .14);
  speckle(g, w, h, 9000, ['#7c5243', '#e6cbb0', '#9c6f5d'], 1, 5, .3);
  for (const [x, y, W, H] of slabs) { g.strokeStyle = 'rgba(70,42,32,.6)'; g.lineWidth = 7; g.strokeRect(x * s, y * s, W * s, H * s); }
});
const paveBump = cv(1024, 1024, (g, w, h) => {
  const s = w / 8; g.fillStyle = '#333'; g.fillRect(0, 0, w, h);
  for (const [x, y, W, H] of slabs) { const v = floor(R(150, 205)); g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(x * s + 3, y * s + 3, W * s - 6, H * s - 6); }
  speckle(g, w, h, 2500, ['#555', '#fff'], 2, 18, .16);
}, { data: 1 });
const grassTex = cv(1024, 1024, (g, w, h) => {
  g.fillStyle = '#8a9a48'; g.fillRect(0, 0, w, h);
  speckle(g, w, h, 160, ['#93a048', '#64782e', '#a5a558'], 30, 120, .25);
  for (let i = 0; i < 42000; i++) { g.strokeStyle = ['#5c752a', '#8fa247', '#a9b35c', '#4d6424', '#b9b56a'][floor(rnd() * 5)]; g.globalAlpha = .5; const x = R(0, w), y = R(0, h); g.beginPath(); g.moveTo(x, y); g.lineTo(x + R(-5, 5), y - R(4, 13)); g.stroke(); } g.globalAlpha = 1;
});
const jaliTex = cv(256, 256, (g, w) => {
  g.fillStyle = '#c99f7c'; g.fillRect(0, 0, w, w); g.globalCompositeOperation = 'destination-out';
  for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { const X = x * 64 + 32, Y = y * 64 + 32; for (let k = 0; k < 4; k++) { const a = k * PI / 2 + PI / 4; g.beginPath(); g.ellipse(X + cos(a) * 14, Y + sin(a) * 14, 12, 7, a, 0, 7); g.fill(); } g.beginPath(); g.arc(X + 32, Y + 32, 6, 0, 7); g.fill(); }
});

/* foliage cards */
const leaf = (g, x, y, a, l, w, c, vein) => { g.save(); g.translate(x, y); g.rotate(a); const q = g.createLinearGradient(0, -w, 0, w); q.addColorStop(0, c[0]); q.addColorStop(.5, c[1]); q.addColorStop(1, c[0]); g.fillStyle = q; g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(l * .5, -w, l, 0); g.quadraticCurveTo(l * .5, w, 0, 0); g.fill(); if (vein) { g.strokeStyle = vein; g.lineWidth = 1.4; g.beginPath(); g.moveTo(0, 0); g.lineTo(l * .92, 0); g.stroke(); } g.restore(); };
const card = d => cv(256, 256, d, { clamp: 1 });
const pick = a => a[floor(rnd() * a.length)];
const G1 = [['#4d6e22', '#7a9c37'], ['#3f5f1d', '#658a2e'], ['#6a8a2f', '#97b349']];
const T = {
  neem: card(g => { for (let b = 0; b < 8; b++) { const a = b / 8 * 6.28 + R(-.3, .3), L = R(85, 122); g.strokeStyle = '#6b7a34'; g.lineWidth = 2; g.beginPath(); g.moveTo(128, 128); g.lineTo(128 + cos(a) * L, 128 + sin(a) * L); g.stroke(); for (let i = 2; i < 10; i++) { const t = i / 10 * L; for (const s of [-1, 1]) leaf(g, 128 + cos(a) * t, 128 + sin(a) * t, a + s * R(.7, 1), R(24, 36), 6.5, pick(G1)); } } }),
  frang: card(g => { for (let r = 0; r < 2; r++) for (let i = 0; i < 9; i++) leaf(g, 128, 128, i / 9 * 6.28 + r * .35, r ? R(65, 88) : R(98, 124), r ? 34 : 42, pick([['#2f5a1e', '#5c8c30'], ['#3c6a22', '#74a03c'], ['#28501c', '#4c7a2a']]), '#b7c979'); }),
  frangF: card(g => { for (let k = 0; k < 7; k++) { const x = 128 + (k ? cos(k) * 58 : 0), y = 128 + (k ? sin(k) * 58 : 0); for (let i = 0; i < 5; i++) { const a = i * 1.2566 + k; g.fillStyle = i % 2 ? '#fffdf2' : '#f4efdf'; g.beginPath(); g.ellipse(x + cos(a) * 24, y + sin(a) * 24, 25, 14, a + .3, 0, 7); g.fill(); } g.fillStyle = '#f6c945'; g.beginPath(); g.arc(x, y, 10, 0, 7); g.fill(); } }),
  hedge: card(g => { for (let i = 0; i < 95; i++) { const a = R(0, 6.28), r = R(0, 92); leaf(g, 128 + cos(a) * r, 128 + sin(a) * r, R(0, 6.28), R(26, 40), 11, pick([['#3f6420', '#6f9634'], ['#54782a', '#8fb044'], ['#2f5019', '#547c28'], ['#6b8f32', '#a9c455']])); } }),
  rose: card(g => { for (let b = 0; b < 7; b++) { const a = -PI / 2 + R(-1.1, 1.1), L = R(90, 190); g.strokeStyle = '#5b6a35'; g.lineWidth = 3; g.beginPath(); g.moveTo(128, 250); g.lineTo(128 + cos(a) * L, 250 + sin(a) * L); g.stroke(); for (let i = 2; i < 9; i++) { const t = i / 9 * L; for (const s of [-1, 1]) leaf(g, 128 + cos(a) * t, 250 + sin(a) * t, a + s * R(.5, 1.3), R(24, 40), 12, pick([['#2f5522', '#577f34'], ['#41682a', '#76993f'], ['#274a1f', '#466e2c']])); } } }),
  bloom: card(g => { for (let r = 5; r > 0; r--) for (let i = 0; i < 7; i++) { const a = i * .9 + r * .5, v = min(255, 105 + r * 20 + floor(R(0, 60))); g.fillStyle = `rgb(${v},${v},${v})`; g.beginPath(); g.ellipse(128 + cos(a) * r * 14, 128 + sin(a) * r * 14, 44, 32, a + 1.57, 0, 7); g.fill(); } }),
  boug: card(g => { for (let i = 0; i < 22; i++) { const a = R(0, 6.28), r = R(0, 100); leaf(g, 128 + cos(a) * r, 128 + sin(a) * r, R(0, 6.28), 32, 12, pick(G1)); } for (let i = 0; i < 60; i++) { const a = R(0, 6.28), r = R(0, 108), x = 128 + cos(a) * r, y = 128 + sin(a) * r, v = floor(R(165, 255)); g.fillStyle = `rgb(${v},${v},${v})`; for (let k = 0; k < 3; k++) { g.beginPath(); g.ellipse(x + cos(k * 2.1 + i) * 8, y + sin(k * 2.1 + i) * 8, 11, 7, k * 2.1 + i, 0, 7); g.fill(); } } }),
  yellow: card(g => { for (let s = 0; s < 9; s++) { const x0 = R(45, 210), L = R(110, 235); for (let i = 0; i < 26; i++) { const t = i / 26, w = 17 * (1 - t) + 4; g.fillStyle = pick(['#f3cf2a', '#ffe35a', '#e0b01a', '#fbd93c']); g.beginPath(); g.arc(x0 + R(-w, w), 8 + t * L, R(4, 9), 0, 7); g.fill(); } } }),
  cyp: card(g => { for (let i = 0; i < 260; i++) { const x = 128 + R(-1, 1) * 70, y = R(30, 250); leaf(g, x, y, -PI / 2 + (x - 128) / 130 + R(-.35, .35), R(28, 55), 5, pick([['#2b4a22', '#4c6f33'], ['#37592a', '#5f8240'], ['#223d1c', '#3d5f2b']])); } }),
};

/* ---------- materials ---------- */
const std = o => new THREE.MeshStandardMaterial({ roughness: .9, ...o });
const M = {
  stone: std({ map: stoneTex, bumpMap: stoneTex, bumpScale: 1.6, color: '#f4e6da' }),
  trim: std({ map: stoneTex, bumpMap: stoneTex, bumpScale: 1, color: '#efdccb' }),
  red: std({ map: stoneTex, bumpMap: stoneTex, bumpScale: 1.5, color: '#d8b3a4' }),
  basin: std({ map: basinTex, bumpMap: basinTex, bumpScale: 1.2, roughness: .75 }),
  inside: std({ map: stoneTex, color: '#b09a88' }),
  shade: std({ map: stoneTex, color: '#7d6858' }),
  dark: std({ color: '#2a1c15' }),
  jali: std({ map: jaliTex, alphaTest: .5, side: THREE.DoubleSide }),
  roof: std({ map: stoneTex, bumpMap: stoneTex, bumpScale: 1.4, color: '#e6d6c8', side: THREE.DoubleSide }),
  bark: std({ color: '#7a6754', map: stoneTex, bumpMap: stoneTex, bumpScale: 3 }),
  core: std({ color: '#33501e', roughness: 1 }),
  soil: std({ color: '#5a3f2e', map: stoneTex, roughness: 1 }),
};
const parts = {}; for (const k in M) parts[k] = [];
let base = new THREE.Matrix4();
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler();
function put(mat, geo, x = 0, y = 0, z = 0, ry = 0, rx = 0, rz = 0) {
  let g = geo.index ? geo.toNonIndexed() : geo.clone();
  for (const n of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(n)) g.deleteAttribute(n);
  _m.compose(V(x, y, z), _q.setFromEuler(_e.set(rx, ry, rz)), V(1, 1, 1));
  g.applyMatrix4(_m); boxUV(g, mat === 'jali' ? .9 : 3.2); g.applyMatrix4(base); parts[mat].push(g);
}
function boxUV(g, s) {
  const p = g.attributes.position, n = g.attributes.normal, u = g.attributes.uv;
  for (let i = 0; i < p.count; i++) { const ax = abs(n.getX(i)), ay = abs(n.getY(i)), az = abs(n.getZ(i)); if (ay > ax && ay > az) u.setXY(i, p.getX(i) / s, p.getZ(i) / s); else if (ax > az) u.setXY(i, p.getZ(i) / s, p.getY(i) / s); else u.setXY(i, p.getX(i) / s, p.getY(i) / s); }
}
const box = (m, w, h, d, x, y, z, ry) => put(m, new THREE.BoxGeometry(w, h, d), x, y + h / 2, z, ry);
const lathe = (pts, seg = 24) => new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p[0], p[1])), seg);

/* ---------- Rajput architecture kit ---------- */
function archPts(a, rise, lobes = 9) { // cusped arch, right to left
  const o = [], N = lobes * 6;
  for (let i = 0; i <= N; i++) { const t = i / N * PI, k = 1 - .17 * (1 - abs(sin(t * lobes / 1))) * (i && i < N ? 1 : 0); const pt = 1 + .16 * Math.pow(max(0, 1 - abs(t - PI / 2) / .5), 1.5); o.push([cos(t) * a * k, sin(t) * rise * k * pt]); }
  return o;
}
const archCache = {};
function archPanel(w, h, a, spring, rise, d = .3) {
  const key = [w, h, a, spring, rise, d].join(); if (archCache[key]) return archCache[key];
  const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.lineTo(-a, 0); s.lineTo(-a, spring);
  for (const [x, y] of archPts(a, rise).reverse()) s.lineTo(x, spring + y);
  s.lineTo(a, spring); s.lineTo(a, 0); s.lineTo(w / 2, 0); s.lineTo(w / 2, h); s.lineTo(-w / 2, h); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: false }); g.translate(0, 0, -d / 2); return archCache[key] = g;
}
function column(m, x, y, z, h, r = .15) {
  put(m, lathe([[0, 0], [r * 1.7, 0], [r * 1.7, h * .05], [r * 1.25, h * .09], [r * 1.45, h * .13], [r, h * .18], [r * .92, h * .5], [r * .82, h * .8], [r * 1.25, h * .84], [r * .95, h * .87], [r * 1.7, h * .95], [r * 1.8, h], [0, h]], 12), x, y, z);
}
function chajja(m, L, out, x, y, z, brackets = 0) { // sloping stone eave
  const s = new THREE.Shape(); s.moveTo(0, 0); s.lineTo(out, -out * .34); s.lineTo(out, -out * .34 + .07); s.lineTo(0, .17); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: L, bevelEnabled: false }); g.rotateY(-PI / 2); g.translate(L / 2, 0, 0); put(m, g, x, y, z);
  for (let i = 0; i < brackets; i++) { const bx = x - L / 2 + (i + .5) * L / brackets; box('trim', .1, .34, .2, bx, y - .42, z + .1); box('trim', .1, .15, out * .62, bx, y - .27, z + out * .3); }
}
function parapet(L, x, y, z, m = 'trim') {
  box(m, L, .16, .36, x, y, z); box(m, L, .5, .2, x, y + .16, z); const n = round(L / .42);
  for (let i = 0; i < n; i++) { const bx = x - L / 2 + (i + .5) * L / n; put(m, new THREE.CylinderGeometry(.17, .17, .16, 10, 1, false, 0, PI), bx, y + .66, z, 0, PI / 2, PI / 2); box('dark', .12, .22, .02, bx, y + .3, z + .1); }
}
const domePts = (r, h) => { const p = [[r * 1.06, -.1], [r * 1.06, 0]]; for (let i = 0; i <= 14; i++) { const t = i / 14 * PI / 2; p.push([max(.03, r * cos(t) * (1 + .09 * sin(t * 2))), h * sin(t)]); } return p; };
const finial = (x, y, z, s = 1) => put('trim', lathe([[0, 0], [.16 * s, 0], [.2 * s, .06 * s], [.07 * s, .14 * s], [.15 * s, .28 * s], [.05 * s, .4 * s], [.09 * s, .5 * s], [.02 * s, .62 * s], [0, 1 * s]], 10), x, y, z);
function ribDome(r, h, x, y, z) { const g = lathe(domePts(r, h), 64), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const X = p.getX(i), Z = p.getZ(i), a = Math.atan2(Z, X), k = 1 - .035 * abs(sin(a * 8)); p.setX(i, X * k); p.setZ(i, Z * k); } g.computeVertexNormals(); put('stone', g, x, y, z); finial(x, y + h - .03, z, .95); }
function chhatri(x, y, z, r = 1.2, h = 2.2) {
  put('trim', new THREE.CylinderGeometry(r * 1.2, r * 1.26, .22, 8), x, y + .11, z);
  for (let i = 0; i < 8; i++) {
    const a = i * PI / 4 + PI / 8, A = i * PI / 4, w = 2 * r * sin(PI / 8), q = r * cos(PI / 8);
    column('trim', x + cos(a) * r, y + .22, z + sin(a) * r, h * .74, .085);
    put('stone', archPanel(+(w).toFixed(3), +(h * .42).toFixed(3), +(w * .36).toFixed(3), .02, +(h * .26).toFixed(3), .1), x + sin(A) * q, y + .22 + h * .58, z + cos(A) * q, A);
    put('jali', new THREE.PlaneGeometry(w, .45), x + sin(A) * q, y + .44, z + cos(A) * q, A);
  }
  put('trim', new THREE.CylinderGeometry(r * 1.0, r * 1.55, .3, 8, 1), x, y + .22 + h + .02, z, 0);
  put('stone', new THREE.CylinderGeometry(r * .98, r * .98, .25, 16), x, y + h + .5, z); ribDome(r * .94, r * .95, x, y + h + .62, z);
}
function bangla(x, y, z, w = 4.2, d = 2.4, h = 2) { // curved Bengal roof pavilion
  box('trim', w + .3, .2, d + .3, x, y, z);
  for (let i = 0; i <= 3; i++) for (const s of [-1, 1]) column('trim', x - w / 2 + i * w / 3, y + .2, z + s * d / 2, h * .7, .1);
  for (let i = 0; i < 3; i++) for (const s of [-1, 1]) { put('stone', archPanel(w / 3, .95, w / 3 * .38, .02, .62, .14), x - w / 2 + (i + .5) * w / 3, y + .2 + h * .6, z + s * d / 2); put('jali', new THREE.PlaneGeometry(w / 3, .5), x - w / 2 + (i + .5) * w / 3, y + .46, z + s * d / 2); }
  for (const s of [-1, 1]) put('stone', archPanel(d, .95, d * .4, .02, .62, .14), x + s * w / 2, y + .2 + h * .6, z, PI / 2);
  const g = new THREE.PlaneGeometry(2, 2, 28, 16), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const u = p.getX(i), v = p.getY(i); p.setXYZ(i, u * (w / 2 + .45), 1.75 - .8 * u * u - 1.0 * Math.pow(abs(v), 2.2), -v * (d / 2 + .4)); }
  g.computeVertexNormals(); put('roof', g, x, y + h + .35, z);
  box('inside', w, .25, d, x, y + h + .3, z); for (const k of [-.9, 0, .9]) finial(x + k * 1.2, y + h + 2.05 - k * k * .27, z, .7);
}
function jharokha(x, y, z) { // hanging balcony window
  box('trim', 1.9, .16, .95, x, y, z + .45); for (const k of [-.7, 0, .7]) box('trim', .14, .5, .5, x + k, y - .5, z + .22);
  box('stone', 1.7, .7, .1, x, y + .16, z + .84); put('jali', new THREE.PlaneGeometry(1.6, .5), x, y + .5, z + .9);
  for (const k of [-.8, 0, .8]) column('trim', x + k, y + .84, z + .82, 1.15, .06); for (const k of [-.4, .4]) put('stone', archPanel(.8, .6, .32, .02, .42, .1), x + k, y + 1.55, z + .82);
  box('dark', 1.5, 1.9, .04, x, y + .2, z + .02); chajja('trim', 2.2, .45, x, y + 2.2, z + .82); box('stone', 1.9, .35, .9, x, y + 2.18, z + .42);
}

/* Main haveli: local +x runs along the facade, +z faces the garden */
base = new THREE.Matrix4().makeRotationY(PI / 4).setPosition(-27, 0, -10.5);
{
  const B = 2.95, N = 15, L = B * N, X0 = 0, DEP = 8;
  box('stone', L, 4.2, .5, X0 + L / 2, 0, -2.6); box('red', L + .4, .7, 1.4, X0 + L / 2, 0, -.7 + .15);
  for (let i = 0; i < N; i++) { // ground floor
    const x = X0 + (i + .5) * B; put('stone', archPanel(B, 4.2, .82, 1.75, 1.05, .45), x, 0, 0);
    box('dark', 1.7, 2.9, .05, x, 0, -.32); if (i % 3 !== 1) { put('jali', new THREE.PlaneGeometry(1.7, 2.9), x, 1.45, -.2); }
    box('trim', .34, 4.2, .12, x - B / 2, 0, .26);
  }
  box('trim', L, .28, 1.0, X0 + L / 2, 4.2, .1); box('inside', L, .15, 2.6, X0 + L / 2, 4.3, -1.3);
  box('inside', L, 3.8, .3, X0 + L / 2, 4.45, -2.6); // first floor loggia
  for (let i = 0; i < N; i++) {
    const x = X0 + (i + .5) * B; put('stone', archPanel(B, 3.7, 1.1, 1.75, 1.05, .32), x, 4.48, .1);
    column('trim', x - B / 2, 4.48, .33, 1.95, .17); put('jali', new THREE.PlaneGeometry(2.2, .8), x, 4.9, .1); box('trim', 2.3, .1, .2, x, 5.28, .1);
    box('dark', 1.0, 2.2, .04, x, 4.48, -2.43); box('trim', 1.35, .12, .1, x, 6.7, -2.4);
  }
  chajja('trim', L, 1.15, X0 + L / 2, 8.15, .22, N * 3);
  box('stone', L, .9, .5, X0 + L / 2, 8.1, 0); parapet(L, X0 + L / 2, 8.95, .1); box('inside', L, .3, DEP, X0 + L / 2, 8.5, -DEP / 2);
  box('stone', L, 9, .4, X0 + L / 2, 0, -DEP); for (const e of [X0, X0 + L]) box('stone', .4, 9, DEP, e, 0, -DEP / 2);
  // tall left block
  const lw = 15.2, lx = lw / 2; box('stone', lw, 5.4, 6.4, lx, 9.1, -3.7);
  for (let i = 0; i < 5; i++) { const x = 1.6 + i * 3; if (i % 2 === 0) jharokha(x, 10.2, -.5); else { put('trim', archPanel(1.7, 2.5, .55, 1.1, .8, .2), x, 10.2, -.46); box('dark', 1.2, 2, .04, x, 10.2, -.47); } }
  chajja('trim', lw + .6, .8, lx, 14.2, -.5, 14); parapet(lw + .2, lx, 14.5, -.5); chhatri(lw - 1.6, 14.9, -2, 1.25); chhatri(2, 14.9, -2, 1.25);
  chhatri(18.2, 9.4, -1.6, 1.0, 1.75);
  // upper right range, curved pavilion, tower
  box('stone', 9, 1.3, 4, 32.5, 8.9, -3); parapet(9, 32.5, 10.1, -1.1); bangla(30.6, 9.55, -.5);
  const tx = 38.2; put('stone', new THREE.CylinderGeometry(2.05, 2.15, 9.6, 8), tx, 4.8, .4, PI / 8); put('trim', new THREE.CylinderGeometry(2.7, 2.1, .5, 8), tx, 8.7, .4, PI / 8); put('trim', new THREE.CylinderGeometry(2.72, 2.72, .16, 8), tx, 9.0, .4, PI / 8);
  for (let i = 0; i < 8; i++) { const a = i * PI / 4, q = 2.62 * cos(PI / 8); put('jali', new THREE.PlaneGeometry(2.0, .7), tx + sin(a) * q, 9.42, .4 + cos(a) * q, a); put('trim', new THREE.BoxGeometry(2.03, .1, .12), tx + sin(a) * q, 9.8, .4 + cos(a) * q, a); put('trim', archPanel(1.3, 2.2, .4, .95, .6, .12), tx + sin(a) * 1.97, 5.4, .4 + cos(a) * 1.97, a); put('dark', new THREE.PlaneGeometry(.9, 1.6), tx + sin(a) * 1.96, 6.2, .4 + cos(a) * 1.96, a); }
  chhatri(tx, 9.1, .4, 1.6, 2.3);
}
/* long arcaded pavilions */
function pavilion(L, n, h, depth, m = 'stone') {
  const B = L / n; box('red', L + 1.2, .22, depth + 2, L / 2, 0, -depth / 2 + .5); box('red', L + .7, .22, depth + 1.3, L / 2, .22, -depth / 2 + .45);
  for (let i = 0; i < n; i++) {
    const x = (i + .5) * B; put(m, archPanel(B, h - .9, B * .41, h * .36, B * .46, .34), x, .44, 0);
    column('trim', x - B / 2, .44, .2, h * .38, .15);
    box('dark', 1, 2, .05, x, .44, -depth + .22); box('trim', 1.5, .14, .14, x, 2.5, -depth + .24);
  }
  column('trim', L, .44, .2, h * .38, .15);
  box('shade', L, h - .5, .3, L / 2, .44, -depth); for (const e of [0, L]) box(m, .4, h - .5, depth, e, .44, -depth / 2);
  chajja('trim', L + 1.6, 1.25, L / 2, h - .55, .1, n * 3); box(m, L + .4, .75, depth + .4, L / 2, h - .55, -depth / 2);
  parapet(L + .5, L / 2, h + .2, .15);
}
base = new THREE.Matrix4().makeRotationY(-.5).setPosition(12.6, 0, -25.8); pavilion(20, 8, 5.4, 4.5);
base = new THREE.Matrix4().setPosition(4.5, 0, -43); pavilion(19, 9, 5, 4);
base = new THREE.Matrix4();

/* pergola */
const PA = V(-9.4, 0, -11), PB = V(5.4, 0, -32.4);
{
  const L = PA.distanceTo(PB), ry = Math.atan2(-(PB.z - PA.z), PB.x - PA.x); base = new THREE.Matrix4().makeRotationY(ry).setPosition(PA);
  const n = 10;
  for (const z of [0, -2.3]) { for (let i = 0; i <= n; i++) { const x = i * L / n; box('red', .42, .3, .42, x, 0, z); box('red', .25, 1.75, .25, x, .3, z); box('red', .33, .1, .33, x, 1.0, z); box('red', .46, .16, .46, x, 2.05, z); box('red', .8, .14, .26, x, 2.2, z); } box('red', L + .8, .24, .26, L / 2, 2.34, z); }
  for (let i = 0; i < 46; i++) box('red', .1, .14, 3.1, i * L / 45, 2.58, -1.15);
  box('red', L + 1, .12, 3.2, L / 2, 0, -1.15); base = new THREE.Matrix4();
}

/* fountain */
put('basin', lathe([[1.5, 0], [2.02, 0], [2.04, .09], [1.95, .15], [1.88, .2], [1.84, .36], [1.88, .43], [1.97, .47], [1.98, .57], [1.93, .61], [1.6, .61], [1.56, .57], [1.55, .1], [0, .1]], 80));
put('basin', lathe([[0, .1], [.27, .1], [.27, .3], [.21, .35], [.25, .42], [.17, .48], [.13, .56], [.16, .66], [.21, .8], [.2, .92], [.13, 1.03], [.18, 1.1], [.12, 1.14]], 28));
{
  const g = lathe([[.1, 1.12], [.24, 1.17], [.4, 1.27], [.5, 1.38], [.52, 1.42], [.47, 1.42], [.4, 1.37], [0, 1.33]], 96), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), r = hypot(x, z); if (r > .2) { const k = 1 + .07 * (abs(cos(Math.atan2(z, x) * 8)) - .5) * (r / .5); p.setX(i, x * k); p.setZ(i, z * k); } } g.computeVertexNormals(); put('basin', g);
  put('basin', lathe([[.09, 1.33], [.1, 1.42], [.06, 1.46], [.13, 1.53], [.1, 1.62], [.04, 1.68], [0, 1.7]], 18));
}

/* ---------- planting ---------- */
const cardGeo = new THREE.PlaneGeometry(1, 1);
const bush = {}; // kind -> list of [pos, normal, size, color, upright]
const add = (k, p, n, s, c, up) => (bush[k] ??= []).push([p, n, s, c, up]);
const dens = LOW ? .55 : 1, bigger = LOW ? 1.25 : 1;
const cnt = n => max(1, round(n * dens));
const inPoly = (x, z, P) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > z) !== (P[j][1] > z) && x < (P[j][0] - P[i][0]) * (z - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) c = !c; return c; };
const grey = (v, t = 1) => new THREE.Color(v * t, v, v * t * .95);

function hedge(P, closed, w = .62, h = .5) {
  const n = closed ? P.length : P.length - 1;
  for (let i = 0; i < n; i++) {
    const [ax, az] = P[i], [bx, bz] = P[(i + 1) % P.length], L = hypot(bx - ax, bz - az), dx = (bx - ax) / L, dz = (bz - az) / L;
    box('core', L + w * .75, h - .1, w - .16, (ax + bx) / 2, 0, (az + bz) / 2, Math.atan2(-dz, dx));
    const mid = hypot((ax + bx) / 2, (az + bz) / 2 - 8), D = mid > 26 ? 60 : mid > 17 ? 130 : 230;
    for (let k = cnt(L * D * (w + 2 * h) * .8); k--;) {
      const t = R(-w * .4, L + w * .4), s = rnd() * (w + 2 * h); let o, y, no;
      if (s < w) { o = s - w / 2; y = h + R(-.05, .035); no = V(R(-.4, .4), 1, R(-.4, .4)); } else { const sd = s < w + h ? 1 : -1; o = sd * (w / 2 + R(-.05, .03)); y = (s - w) % h; no = V(-dz * sd, .35, dx * sd); }
      const v = .5 + .6 * min(1, y / h); add('hedge', V(ax + dx * t - dz * o, y, az + dz * t + dx * o), no.normalize(), R(.085, .15) * bigger * (D < 61 ? 1.9 : D < 131 ? 1.35 : 1), new THREE.Color(v * R(.85, 1.15), v * R(.9, 1.1), v * .85));
    }
  }
}
const beds = {
  left: [[-3.5, -2.6], [-6.2, 2.6], [-17, 4.5], [-17, -9], [-9.6, -9.2]],
  right: [[3.7, -2.7], [6.0, 2.2], [17, 4.5], [20, -14], [10.6, -11.6]],
  back: [[1.3, -5.4], [-5.9, -8.7], [-3.2, -14.6], [2.5, -23.5], [9.5, -20.5], [6.4, -10]],
  far: [[8.6, -14.5], [13.6, -14.6], [16.5, -19.5], [11.2, -21.5]],
  front: [[-4.6, 4.15], [0, 3.35], [5.4, 4.25], [5, 7.2], [-4.4, 7.2]],
};
const grassMat = std({ map: grassTex, roughness: 1 });
for (const k in beds) {
  const P = beds[k], s = new THREE.Shape(P.map(p => new THREE.Vector2(p[0], -p[1]))), g = new THREE.ShapeGeometry(s); g.rotateX(-PI / 2);
  const u = g.attributes.uv, p = g.attributes.position; for (let i = 0; i < u.count; i++) u.setXY(i, p.getX(i) / 2.6, p.getZ(i) / 2.6);
  const m = new THREE.Mesh(g, k === 'front' ? M.soil : grassMat); m.position.y = .035; m.receiveShadow = true; scene.add(m);
  if (k !== 'front') hedge(P, true, k === 'far' ? .55 : .64, .5);
}
hedge([[-5, 4.2], [0, 3.5], [5.8, 4.3]], false, .7, .46);
hedge([[-6.6, -15.6], [-.6, -24.4]], false, .8, .75); hedge([[-13, -13], [-10.5, -15.4]], false, 1, .9);

function roseBush(x, z, h, col, nf = 5) {
  const c = V(x, h * .45, z);
  for (let i = cnt(15); i--;) { const a = R(0, 6.28), r = R(0, h * .42), y = R(.15, .85) * h, p = V(x + cos(a) * r, y, z + sin(a) * r), v = .55 + .55 * y / h; add('rose', p, p.clone().sub(c).add(V(0, .3, 0)).normalize(), h * R(.45, .7) * bigger, grey(v), 1); }
  for (let i = 0; i < nf; i++) { const a = R(0, 6.28), r = h * R(.15, .5), y = h * R(.6, 1.12); add('bloom', V(x + cos(a) * r, y, z + sin(a) * r), V(cos(a) * .5, .75, sin(a) * .5 + .4).normalize(), R(.1, .15), new THREE.Color(col).multiplyScalar(R(.85, 1.1))); }
}
const inset = (P, d) => { const cx = P.reduce((a, p) => a + p[0], 0) / P.length, cz = P.reduce((a, p) => a + p[1], 0) / P.length; return P.map(([x, z]) => { const l = hypot(x - cx, z - cz); return [x - (x - cx) / l * d, z - (z - cz) / l * d]; }); };
function edgeRoses(P, i, cols, rows, h, gap) { const I = inset(P, 1.15), [ax, az] = I[i], [bx, bz] = I[(i + 1) % P.length], L = hypot(bx - ax, bz - az), nx = -(bz - az) / L, nz = (bx - ax) / L, sg = inPoly((ax + bx) / 2 + nx, (az + bz) / 2 + nz, P) ? 1 : -1; for (let r = 0; r < rows; r++) for (let t = R(0, gap); t < L; t += gap * R(.75, 1.3)) { const x = ax + (bx - ax) * t / L + sg * nx * (r * .7 + R(-.2, .2)), z = az + (bz - az) * t / L + sg * nz * (r * .7 + R(-.2, .2)); if (inPoly(x, z, P)) roseBush(x, z, h * R(.75, 1.25), pick(cols)); } }
const W = ['#fff6e6', '#fff6e6', '#fbe3df', '#f6d763'], P_ = ['#f29bb0', '#fbd9d6', '#e77896', '#fff0e8'], RR = ['#c8172c', '#d92a3a', '#b01226', '#f0657a'], O = ['#f28a1f', '#f6b32a', '#d9401f'];
edgeRoses(beds.left, 0, W, 2, .85, .62); edgeRoses(beds.left, 4, W, 2, .85, .62);
edgeRoses(beds.right, 0, [...O, ...RR], 2, .85, .6); edgeRoses(beds.right, 4, RR, 2, .95, .6); edgeRoses(beds.right, 3, O, 1, .8, .9);
edgeRoses(beds.back, 0, P_, 1, .85, .62); edgeRoses(beds.back, 5, RR, 2, .95, .6); edgeRoses(beds.back, 4, [...RR, ...W], 1, 1, .8);
edgeRoses(beds.far, 0, W, 2, .9, .7); edgeRoses(beds.far, 3, P_, 1, .9, .7);
for (let x = -4.4; x < 5; x += .5) if (rnd() > .25) roseBush(x, 4.75 - (1 - abs(x) / 5) * .75 + R(-.1, .2), R(.5, .8), pick(W), 0);

function limb(a, b, r0, r1) { const d = b.clone().sub(a), g = new THREE.CylinderGeometry(r1, r0, d.length(), 7, 1, true); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), d.clone().normalize())); const m = a.clone().add(b).multiplyScalar(.5); put('bark', g, m.x, m.y, m.z); }
function tree(x, z, o) { // clumped crown: branches reach every clump, cards sit on clump surfaces
  const { h, r, ry = r * .75, trunk, tr = .16, kind, n, clumps = 16, size, tint = [1, 1, 1], extra } = o, C = V(x, h - ry, z);
  const fork = V(x + R(-.15, .15), trunk, z + R(-.15, .15)); limb(V(x, 0, z), fork, tr * 1.35, tr);
  for (let i = 0; i < clumps; i++) {
    const y = 1 - 2 * (i + .5) / clumps, q = Math.sqrt(1 - y * y), a = i * 2.39996, k = clumps > 25 ? R(.5, .9) : R(.5, .74), cr = r * (clumps > 25 ? R(.24, .36) : R(.34, .48));
    const c = V(C.x + cos(a) * q * r * k, C.y + (y * .9 + .06) * ry * k, C.z + sin(a) * q * r * k);
    const mid = fork.clone().lerp(c, .5).add(V(0, -.08 * r, 0)); limb(fork, mid, tr * .62, tr * .38); limb(mid, c, tr * .38, tr * .12);
    for (let j = cnt(n / clumps); j--;) {
      const d = V(R(-1, 1), R(-.75, 1), R(-1, 1)).normalize(), p = c.clone().addScaledVector(d, cr * R(.55, 1.05)), e = p.clone().sub(C); e.y /= ry / r;
      const no = d.multiplyScalar(.75).add(e.clone().normalize()).normalize(), v = min(1.12, .32 + .62 * e.length() / r + .16 * no.y);
      add(kind, p, no, size * R(.75, 1.2) * bigger, new THREE.Color(v * tint[0], v * tint[1], v * tint[2]));
      if (extra && rnd() < extra[1]) add(extra[0], p.clone().addScaledVector(no, size * .22), no, extra[2] * R(.8, 1.2), new THREE.Color(1, 1, 1));
    }
  }
}
const fr = (x, z, h, r, n = 520, tr = .1) => tree(x, z, { h, r, ry: r * .7, trunk: h * .36, tr, kind: 'frang', n, clumps: 15, size: .6, extra: ['frangF', .13, .27] });
fr(-8.7, -5.7, 4.25, 2.15, 650, .13); fr(-1.9, -12.2, 4.15, 2.3, 700, .12); fr(6, -20.5, 3.4, 1.6, 330);
fr(-13.6, 0, 3.8, 1.9, 420); fr(14.5, .5, 3.9, 2, 420);
tree(-8.6, -20.6, { h: 11, r: 4.7, ry: 3.6, trunk: 4, tr: .24, kind: 'neem', n: 1700, clumps: 30, size: .95, tint: [1.05, 1.06, .9] });
tree(11.5, -51, { h: 15.5, r: 7, ry: 5.6, trunk: 5, tr: .4, kind: 'neem', n: 2600, clumps: 26, size: 1.6, tint: [.85, .9, .85] });
tree(22, -54, { h: 12, r: 6.5, ry: 4.4, trunk: 4, tr: .35, kind: 'neem', n: 1500, clumps: 20, size: 1.8, tint: [.85, .92, .9] });
tree(1, -60, { h: 14, r: 7, ry: 5, trunk: 4, tr: .35, kind: 'neem', n: 1300, clumps: 18, size: 2, tint: [.85, .92, .9] });
tree(38, -46, { h: 14, r: 8, ry: 5, trunk: 4, tr: .35, kind: 'neem', n: 1300, clumps: 18, size: 2.1, tint: [.8, .9, .9] });
tree(9.9, 4.2, { h: 7.6, r: 4.4, ry: 2.5, trunk: 3.3, tr: .22, kind: 'neem', n: 2300, clumps: 24, size: .62, tint: [.95, 1, .85] });
{ const a = V(9.4, 4.4, 3.6), tips = [[2.9, 4.25, 2.6], [3.5, 3.75, 2.2], [4.3, 3.5, 2.3], [3.9, 4.35, 3], [4.9, 4.0, 2.8], [5.4, 3.5, 2.2], [2.5, 4.6, 3.1], [5.9, 4.3, 3]]; for (const t of tips) { const b = V(...t), m = V(6.6, 4.75, 3).lerp(b, .3); limb(a, m, .06, .03); limb(m, b, .025, .008); for (let i = cnt(34); i--;) { const p = b.clone().add(V(R(-.5, .6), R(-.42, .3), R(-.4, .4))); add('neem', p, V(R(-.3, .8), .6, R(-.2, .6)).normalize(), R(.26, .44), grey(R(.62, .95))); } } }
tree(-15, 9, { h: 8, r: 4.4, ry: 3, trunk: 3, tr: .24, kind: 'neem', n: 1400, clumps: 20, size: 1 });
tree(6.2, -36, { h: 7.8, r: 3.5, ry: 2, trunk: 3, tr: .2, kind: 'neem', n: 650, clumps: 16, size: .9, extra: ['boug', .85, .8] });
const orange = new THREE.Color('#ff6a2c'), pink = new THREE.Color('#e0609a');
bush.boug?.forEach(b => b[3] = orange.clone().multiplyScalar(R(.75, 1.05)));
tree(10.4, -30, { h: 7.2, r: 2.9, ry: 2.3, trunk: 2.4, tr: .13, kind: 'neem', n: 420, clumps: 14, size: .8, tint: [1.2, 1.15, .7], extra: ['yellow', 1.6, 1.05] });
for (const b of bush.yellow) { b[4] = 2; }
function creeper(t, col, n, len) { const c = PA.clone().lerp(PB, t); for (let i = 0; i < cnt(n); i++) { const a = R(0, 6.28), q = Math.sqrt(rnd()), p = V(c.x + cos(a) * q * len, 2.75 + R(0, 1.25) * (1 - q * .7) - (rnd() < .3 ? R(0, 1.3) : 0), c.z + sin(a) * q * len * 1.05), no = V(cos(a) * q, .7, sin(a) * q + .25).normalize(), v = .6 + .4 * min(1, (p.y - 1.4) / 2); if (rnd() < .5) add('hedge', p, no, .4, grey(v)); add('boug', p.clone().addScaledVector(no, .07), no, R(.35, .55), col.clone().multiplyScalar(v * R(.8, 1.1))); } for (let i = 0; i < 5; i++) limb(V(c.x + R(-.2, .2), 0, c.z + .25), V(c.x + R(-.7, .7), 2.7, c.z + R(-.3, .5)), .045, .03); }
creeper(.1, pink, 620, 1.75); creeper(.83, orange, 560, 2.3); creeper(.48, pink, 130, 1.1);
for (let t = 0; t < 1; t += .012) { const c = PA.clone().lerp(PB, t); for (let i = 0; i < 2; i++) add('hedge', V(c.x + R(-1, .6), 2.75 + R(0, .28), c.z + R(-1, .3)), V(0, 1, .5).normalize(), R(.3, .5), grey(R(.8, 1.1))); }
function cypress(x, z, h, r) { limb(V(x, 0, z), V(x, h * .7, z), .06, .03); for (let i = cnt(230); i--;) { const t = rnd(), y = .12 + t * (h - .3), rr = r * Math.pow(sin(PI * min(1, .16 + t * .84)), .75), a = R(0, 6.28), n = V(cos(a), .3, sin(a)).normalize(); add('cyp', V(x + cos(a) * rr * .8, y, z + sin(a) * rr * .8), n, R(.38, .55) * bigger, grey(R(.8, 1.1)), 1); } }
cypress(6, -11.4, 2.9, .3); cypress(8.9, -7.4, 2.95, .3); cypress(13, -18.8, 3, .32); cypress(17.2, -17.6, 3, .32); cypress(-10.4, -8.3, 2.6, .28);
for (let i = 0; i < 9; i++) { const c = V(-12 + i * 2.6, .5, -21 - i * 2.35); for (let j = cnt(60); j--;) { const d = V(R(-1, 1), R(-.4, 1), R(-1, 1)).normalize(); add('hedge', c.clone().addScaledVector(d, .8), d, .42, grey(.75 + .3 * d.y)); } }

/* wind + soft crown normals, shared by every foliage card */
function foliage(kind, list) {
  const mat = new THREE.MeshStandardMaterial({ map: T[kind], alphaTest: .42, side: THREE.DoubleSide, roughness: .72, envMapIntensity: .7 });
  mat.onBeforeCompile = s => {
    s.uniforms.uT = time;
    s.vertexShader = 'attribute vec3 aN;uniform float uT;varying float vBack;\n' + s.vertexShader
      .replace('#include <defaultnormal_vertex>', 'vec3 transformedNormal=normalize(normalMatrix*aN);')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        vec3 ip=instanceMatrix[3].xyz;float g=sin(uT*.6+ip.x*.12+ip.z*.1)*.5+.7;
        transformed.x+=(sin(uT*1.9+ip.x*2.1+ip.y*1.7)*.045+sin(uT*4.3+ip.z*5.+position.x*3.)*.018)*g*${kind === 'hedge' ? '.45' : '1.'};
        transformed.y+=sin(uT*2.3+ip.z*2.7+ip.x)*.03*g*${kind === 'hedge' ? '.4' : '1.'};
        vBack=max(0.,dot(normalize((modelMatrix*vec4(ip,1.)).xyz-cameraPosition),vec3(${SUN.toArray().map(v => v.toFixed(4))})));`);
    s.fragmentShader = 'varying float vBack;\n' + s.fragmentShader
      .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal=normalize(vNormal);')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.95,.6)*(.07+.5*vBack*vBack);');
  };
  const m = new THREE.InstancedMesh(cardGeo, mat, list.length), aN = new Float32Array(list.length * 3), z = V(0, 0, 1), q = new THREE.Quaternion(), q2 = new THREE.Quaternion();
  list.forEach(([p, n, s, c, up], i) => {
    if (up) q.setFromAxisAngle(V(0, 1, 0), R(0, 6.28));
    else { q.setFromUnitVectors(z, V(n.x + R(-.75, .75), n.y + R(-.6, .6), n.z + R(-.75, .75)).normalize()); q.multiply(q2.setFromAxisAngle(z, R(0, 6.28))); }
    m.setMatrixAt(i, _m.compose(p, q, V(s, up === 2 ? s * 1.25 : s, s))); m.setColorAt(i, c); n.toArray(aN, i * 3);
  });
  m.geometry = cardGeo.clone(); m.geometry.setAttribute('aN', new THREE.InstancedBufferAttribute(aN, 3));
  m.castShadow = kind !== 'bloom'; m.receiveShadow = true; m.frustumCulled = false; scene.add(m);
}
for (const k in bush) foliage(k, bush[k]);
for (const k in parts) if (parts[k].length) { const m = new THREE.Mesh(mergeGeometries(parts[k]), M[k]); m.castShadow = k !== 'dark'; m.receiveShadow = true; scene.add(m); }

/* grass tufts near the camera */
{
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-.007, 0, 0, .007, 0, 0, .012, .075, .01], 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute([0, 1, 0, 0, 1, 0, 0, 1, 0], 3));
  const n = LOW ? 9000 : 34000, m = new THREE.InstancedMesh(g, std({ side: THREE.DoubleSide }), n); let i = 0, c = new THREE.Color();
  const zones = [beds.left, beds.right, beds.back]; while (i < n) { const P = zones[i % 3], x = R(-15, 16), z = R(-18, 4); if (!inPoly(x, z, P)) continue; m.setMatrixAt(i, _m.compose(V(x, .03, z), _q.setFromEuler(_e.set(R(-.4, .4), R(0, 6.28), 0)), V(1, R(.5, 1.2), 1))); m.setColorAt(i, c.setHSL(R(.19, .24), R(.35, .5), R(.28, .44))); i++; } m.receiveShadow = true; m.frustumCulled = false; scene.add(m);
}

/* ground, damp stone around the basin, fallen petals */
{
  const g = new THREE.PlaneGeometry(260, 260); g.rotateX(-PI / 2); const u = g.attributes.uv, p = g.attributes.position; for (let i = 0; i < u.count; i++) { const x = p.getX(i), z = p.getZ(i), a = .5; u.setXY(i, (x * cos(a) - z * sin(a)) / 4.1, (x * sin(a) + z * cos(a)) / 4.1); }
  const m = new THREE.Mesh(g, std({ map: paveTex, bumpMap: paveBump, bumpScale: 2.2, roughness: .82 })); m.receiveShadow = true; scene.add(m);
  const wet = cv(512, 512, (g) => { for (let i = 0; i < 90; i++) { const a = R(0, 6.28), r = R(150, 205) + (rnd() < .3 ? 25 : 0), x = 256 + cos(a) * r, y = 256 + sin(a) * r, s = R(14, 42), q = g.createRadialGradient(x, y, 0, x, y, s); q.addColorStop(0, 'rgba(52,28,20,.33)'); q.addColorStop(1, 'rgba(52,28,20,0)'); g.fillStyle = q; g.fillRect(x - s, y - s, 2 * s, 2 * s); } }, { clamp: 1 });
  const w = new THREE.Mesh(new THREE.PlaneGeometry(5.8, 5.8).rotateX(-PI / 2), std({ map: wet, transparent: true, roughness: .16, depthWrite: false })); w.position.y = .012; w.receiveShadow = true; scene.add(w);
  const n = 420, pet = new THREE.InstancedMesh(new THREE.CircleGeometry(.03, 6).scale(1, .65, 1), std({ side: THREE.DoubleSide }), n), cs = ['#f7eee0', '#e0558f', '#f7eee0', '#e88a3a'];
  for (let i = 0; i < n; i++) { const o = i % 3 ? [R(-9, 9), R(-9, 4)] : [-8 + R(-2, 2), -10.5 + R(-1.5, 2)]; pet.setMatrixAt(i, _m.compose(V(o[0], .05, o[1]), _q.setFromEuler(_e.set(-PI / 2 + R(-.3, .3), 0, R(0, 6))), V(1, 1, 1))); pet.setColorAt(i, new THREE.Color(i % 3 ? pick(cs) : '#e0558f')); } pet.receiveShadow = true; scene.add(pet);
}

/* ---------- water ---------- */
const water = new Reflector(new THREE.CircleGeometry(1.57, 64), {
  textureWidth: LOW ? 384 : 768, textureHeight: LOW ? 384 : 768, clipBias: .003,
  shader: {
    name: 'Pond', uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, uT: { value: 0 } },
    vertexShader: 'uniform mat4 textureMatrix;varying vec4 vUv;varying vec3 vP;void main(){vUv=textureMatrix*vec4(position,1.);vP=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `uniform sampler2D tDiffuse;uniform float uT;varying vec4 vUv;varying vec3 vP;
    float H(vec2 p){float h=0.;for(int i=0;i<16;i++){float a=float(i)*.3927;vec2 c=vec2(cos(a),sin(a))*.56;float d=length(p-c);h+=sin(d*34.-uT*8.+float(i)*2.4)*exp(-d*4.2)*.5;}
      h+=.35*sin(p.x*9.+uT*1.3+sin(p.y*7.))+.3*sin(p.y*12.-uT*1.7+p.x*4.);return h;}
    void main(){vec2 p=vP.xz;float e=.012;float h=H(p);vec3 n=normalize(vec3((h-H(p+vec2(e,0.)))*.055/e*.35,1.,(h-H(p+vec2(0.,e)))*.055/e*.35));
      vec3 v=normalize(cameraPosition-vP);float f=.05+.95*pow(1.-max(dot(n,v),0.),4.);
      vec4 u=vUv;u.xy+=n.xz*.22*u.w;vec3 r=texture2DProj(tDiffuse,u).rgb;
      float k=length(p)/1.57;vec3 deep=mix(vec3(.055,.075,.03),vec3(.15,.13,.065),smoothstep(.6,1.,k));
      float s=pow(max(dot(reflect(-vec3(${SUN.toArray().map(x => x.toFixed(4))}),n),v),0.),160.);
      vec3 c=mix(deep,r,clamp(f+.16,0.,.85))+vec3(1.,.85,.6)*s*1.6;
      float ring=smoothstep(.09,.0,abs(length(p)-.57));c+=ring*.10*(.5+.5*sin(uT*17.+atan(p.y,p.x)*48.));
      gl_FragColor=vec4(c,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`
  }
});
water.rotation.x = -PI / 2; water.position.y = .5; scene.add(water);
{ // falling strands, splashes and centre jet: one instanced draw
  const n = LOW ? 1500 : 3400, g = new THREE.InstancedBufferGeometry(); g.index = cardGeo.index; g.setAttribute('position', cardGeo.attributes.position); const a = new Float32Array(n * 4);
  for (let i = 0; i < n; i++) { const k = i / n; a[i * 4] = k < .55 ? 0 : k < .8 ? 1 : 2; a[i * 4 + 1] = a[i * 4] === 0 ? floor(rnd() * 16) / 16 * 2 * PI + R(-.025, .025) : R(0, 6.28); a[i * 4 + 2] = rnd(); a[i * 4 + 3] = rnd(); }
  g.setAttribute('a', new THREE.InstancedBufferAttribute(a, 4)); g.instanceCount = n;
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uT: time }, vertexShader: `attribute vec4 a;uniform float uT;varying float o;varying vec2 q;void main(){q=position.xy*2.;vec3 p;float l,w;vec2 d=vec2(cos(a.y),sin(a.y));
    if(a.x<.5){float t=fract(uT*1.9+a.z)*.45;p=vec3(d*(.51+t*.16+a.w*.012),0.).xzy;p.y=1.41-4.9*t*t;l=.02+t*.12;w=.003+.003*a.w;o=.34;}
    else if(a.x<1.5){float t=fract(uT*2.4+a.z)*.3;vec2 c=vec2(cos(floor(a.w*16.)*.3927),sin(floor(a.w*16.)*.3927))*.58;p=vec3(c.x,.5,c.y)+vec3(d.x*.32,1.15,d.y*.32)*t*(.5+a.z);p.y-=4.9*t*t;l=.014;w=.010;o=.6*step(.5,p.y);}
    else{float t=fract(uT*1.5+a.z)*.52;float s=.02+.11*a.w;p=vec3(d.x*s*t*1.7,1.69+1.9*t*(.85+.15*a.w)-4.9*t*t,d.y*s*t*1.7);l=.022;w=.008;o=.45*step(1.36,p.y);}
    vec4 m=modelViewMatrix*vec4(p,1.);m.xy+=position.xy*vec2(w,l)*2.;gl_Position=projectionMatrix*m;}`, fragmentShader: `varying float o;varying vec2 q;void main(){float f=1.-smoothstep(.2,1.,length(q));gl_FragColor=vec4(vec3(1.,.97,.9),f*o);
    #include <colorspace_fragment>
    }` })); m.frustumCulled = false; scene.add(m);
}

/* ---------- sky, light, birds, drifting petals ---------- */
const sky = new THREE.Mesh(new THREE.SphereGeometry(300, 32, 20), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { s: { value: SUN } }, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `uniform vec3 s;varying vec3 d;void main(){vec3 v=normalize(d);float h=max(v.y,0.);vec3 c=mix(vec3(.93,.83,.68),vec3(.62,.75,.86),smoothstep(0.,.42,h));c=mix(c,vec3(.36,.55,.78),smoothstep(.3,1.,h));float k=max(dot(v,s),0.);c+=vec3(1.,.72,.4)*(pow(k,7.)*.28+pow(k,900.)*9.);gl_FragColor=vec4(c,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  }` }));
{ const e = new THREE.Scene(); e.add(sky.clone()); const f = new THREE.Mesh(new THREE.CircleGeometry(280, 24).rotateX(-PI / 2), new THREE.MeshBasicMaterial({ color: '#8a7050' })); f.position.y = -4; e.add(f); const pm = new THREE.PMREMGenerator(renderer), tm = renderer.toneMapping; renderer.toneMapping = THREE.NoToneMapping; scene.environment = pm.fromScene(e, .02, .1, 400).texture; renderer.toneMapping = tm; scene.environmentIntensity = .85; }
scene.add(sky);
const sun = new THREE.DirectionalLight('#ffdfb4', 3.5); sun.position.copy(SUN).multiplyScalar(90).add(V(0, 0, -16)); sun.target.position.set(0, 0, -16); scene.add(sun, sun.target);
sun.castShadow = true; sun.shadow.mapSize.setScalar(LOW ? 2048 : 4096); Object.assign(sun.shadow.camera, { left: -36, right: 36, top: 30, bottom: -30, near: 10, far: 180 }); sun.shadow.bias = -.0004; sun.shadow.normalBias = .035; sun.shadow.radius = 2;
renderer.shadowMap.autoUpdate = false; renderer.shadowMap.needsUpdate = true; // sun is fixed: draw shadows once
const birds = [];
{ const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, -.16, 0, 0, .16, .42, 0, .05], 3)); g.computeVertexNormals(); const m = new THREE.MeshBasicMaterial({ color: '#4b4038', side: THREE.DoubleSide }); for (let i = 0; i < 11; i++) { const b = new THREE.Group(), l = new THREE.Mesh(g, m), r = new THREE.Mesh(g, m); r.scale.x = -1; b.add(l, r); b.userData = { p: R(0, 1), r: R(13, 21), h: R(13, 17.5), s: R(.16, .2), f: R(9, 12) }; birds.push(b); scene.add(b); } }
const NP = 90, fall = new THREE.InstancedMesh(new THREE.CircleGeometry(.02, 6).scale(1, .6, 1), std({ side: THREE.DoubleSide, color: '#ffe9e2' }), NP), fp = Array.from({ length: NP }, () => [R(-10, 7), R(0, 5), R(-14, 1), R(.2, .45), R(0, 6)]); fall.frustumCulled = false; scene.add(fall);

/* ---------- camera ---------- */
const HOME = [V(0, 2.25, 8.6), V(0, 2.25 - .392, 0)];
const ctl = new OrbitControls(camera, canvas); ctl.enableDamping = true; ctl.minDistance = 2.6; ctl.maxDistance = 17; ctl.maxPolarAngle = 1.54; ctl.minPolarAngle = .5; ctl.enablePan = false; ctl.zoomSpeed = .6; ctl.rotateSpeed = .5;
const goHome = () => { camera.position.copy(HOME[0]); ctl.target.copy(HOME[1]); ctl.update(); };
// tour keys: position, look-at
const K = [[[0, 2.25, 8.6], [0, 1.86, 0]], [[-1.4, 1.75, 5], [.2, 1.3, -1]], [[-2.9, 1.35, 1.2], [.6, 1.35, -3.2]], [[-1.6, 1.5, -3.6], [-3.5, 2.3, -13]], [[2.4, 2.4, -6.4], [-4, 5, -24]], [[6.6, 5.2, -6.5], [-6, 5.4, -24]], [[7.4, 8.6, 3.5], [-2.5, 2.8, -13]], [[2.6, 5, 10.4], [0, 2, -5]], [[0, 2.25, 8.6], [0, 1.86, 0]]];
const cp = new THREE.CatmullRomCurve3(K.map(k => V(...k[0])), false, 'centripetal'), ct = new THREE.CatmullRomCurve3(K.map(k => V(...k[1])), false, 'centripetal'); const TOUR = 34;
let touring = false, t0 = 0; const _l = V();
function tourAt(u) { // ease in and out over the first and last 6%
  u = min(1, max(0, u)); const e = u < .06 ? u * u / .12 : u > .94 ? .94 - (1 - u) ** 2 / .12 : u - .03, w = min(1, e / .94);
  cp.getPoint(w, camera.position); ct.getPoint(w, _l); ctl.target.copy(_l); camera.lookAt(_l);
}

/* ---------- render ---------- */
let composer = null;
if (!LOW) {
  composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 })); composer.addPass(new RenderPass(scene, camera));
  composer.addPass(new UnrealBloomPass(new THREE.Vector2(4, 4), .16, .6, .92)); composer.addPass(new OutputPass());
}
function size() { const w = innerWidth, h = innerHeight; renderer.setSize(w, h, false); composer?.setPixelRatio(renderer.getPixelRatio()); composer?.setSize(w, h); camera.aspect = w / h; camera.fov = w / h > 16 / 9 ? 2 * Math.atan(Math.tan(.3438) * (16 / 9) / (w / h)) * 180 / PI : 39.4 + (w / h < 1 ? 8 : 0); camera.updateProjectionMatrix(); }
addEventListener('resize', size); size(); goHome();
function animate(t) {
  time.value = t; water.material.uniforms.uT.value = t;
  for (const b of birds) { const u = b.userData, a = u.p * 1.6 + t * u.s; b.position.set(cos(a) * u.r - 2, u.h + sin(t * .5 + u.p * 9) * .6, -32 + sin(a) * u.r); b.rotation.y = -a + PI; const f = sin(t * u.f + u.p * 20) * (.25 + .45 * max(0, sin(t * .7 + u.p * 12))); b.children[0].rotation.z = f; b.children[1].rotation.z = -f; }
  fp.forEach(([x, y, z, s, k], i) => { const Y = 5 - (y + t * s) % 5; fall.setMatrixAt(i, _m.compose(V(x + sin(t * .8 + k) * .5 - (5 - Y) * .25, Y + .02, z + cos(t * .6 + k) * .4), _q.setFromEuler(_e.set(t * 1.5 + k, t + k, k)), V(1, 1, 1))); }); fall.instanceMatrix.needsUpdate = true;
}
const draw = () => composer ? composer.render() : renderer.render(scene, camera);
const $ = i => document.getElementById(i), photo = $('photo');
const setTour = v => { touring = v; t0 = performance.now(); ctl.enabled = !v; $('tour').setAttribute('aria-pressed', v); $('tour').textContent = v ? 'Tour roko' : 'Cinematic tour'; if (!v && camera.position.z < -1) goHome(); };
const setPhoto = v => { photo.classList.toggle('on', v); $('cmp').setAttribute('aria-pressed', v); $('cmp').textContent = v ? '3D dikhao' : 'Asli photo'; };
$('tour').onclick = () => { setPhoto(false); setTour(!touring); };
$('home').onclick = () => { setTour(false); setPhoto(false); goHome(); };
$('cmp').onclick = () => { const v = !photo.classList.contains('on'); if (v) { setTour(false); goHome(); } setPhoto(v); };
window.shot = (t, u, cam, fov) => { animate(t); if (fov) { camera.fov = fov; camera.updateProjectionMatrix(); } if (cam) { camera.position.set(...cam[0]); camera.lookAt(...cam[1]); } else if (u != null) tourAt(u); draw(); return renderer.info.render.triangles; };
if (CAPTURE) { document.body.classList.add('clean'); $('load').remove(); window.ready = true; }
else {
  renderer.setAnimationLoop(now => { animate(now / 1000); if (touring) { const u = (now - t0) / 1000 / TOUR; tourAt(u); if (u >= 1) setTour(false); } else { ctl.update(); if (camera.position.y < .45) camera.position.y = .45; } draw(); if (!window.ready) { window.ready = true; $('load').classList.add('off'); } });
}
