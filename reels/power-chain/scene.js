// Deterministic 3D scene: window.renderAt(t) draws the frame at t seconds.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';

const W = 1080, H = 1920;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ss = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
// Overshooting pop from 0 to 1, starting at t=0 and settling around t=d.
const pop = (t, d = 0.5) => t <= 0 ? 0 : 1 - Math.exp(-7 * t / d) * Math.cos(9.5 * t / d);
const rand = (i) => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
// Piecewise interpolation between [time, value] keys.
const keys = (t, ks) => {
  if (t <= ks[0][0]) return ks[0][1];
  for (let i = 1; i < ks.length; i++) if (t < ks[i][0]) return lerp(ks[i - 1][1], ks[i][1], ss(ks[i - 1][0], ks[i][0], t));
  return ks[ks.length - 1][1];
};

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.14;
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(28, W / H, 0.1, 200);

// ---------- background ----------
{
  const c = document.createElement('canvas'); c.width = 540; c.height = 960;
  const g = c.getContext('2d');
  g.fillStyle = '#12060c'; g.fillRect(0, 0, 540, 960);
  const r = g.createRadialGradient(270, 400, 20, 270, 430, 620);
  r.addColorStop(0, '#5a1a2a'); r.addColorStop(0.4, '#34101d'); r.addColorStop(1, '#0d050b');
  g.fillStyle = r; g.fillRect(0, 0, 540, 960);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  scene.background = tex;
}

// ---------- studio lighting ----------
{
  const env = new THREE.Scene();
  env.background = new THREE.Color(0x2a1a1c);
  const box = (x, y, z, w, h, col, k) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h),
      new THREE.MeshBasicMaterial({ color: new THREE.Color(col).multiplyScalar(k), side: THREE.DoubleSide }));
    m.position.set(x, y, z); m.lookAt(0, 0, 0); env.add(m);
  };
  box(-5.5, 3.5, 9, 1.5, 7, 0xfffaf2, 34);
  box(-8.5, 3, 5, 1.0, 8, 0xfff2e4, 10);
  box(7.5, 4, 7, 0.8, 7, 0xeaf4ff, 13);
  box(0, 11, 3, 9, 4, 0xffffff, 4);
  box(0, -9, 5, 14, 5, 0xff8a90, 0.7);
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(env, 0.008).texture;
  scene.environmentIntensity = 0.8;
}
const key = new THREE.DirectionalLight(0xfff3e6, 1.75);
key.position.set(-5, 10, 11); key.castShadow = true;
key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 7; key.shadow.normalBias = 0.09;
Object.assign(key.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 1, far: 40 });
scene.add(key);
for (const [x, i] of [[-8, 2.2], [8, 2.2]]) {
  const l = new THREE.DirectionalLight(0xffc9c0, i * 0.45); l.position.set(x, 4, -7); scene.add(l);
}

// ---------- materials ----------
// Enamel relief: fine horizontal growth lines, faint vertical ridges and slow undulation.
const relief = (() => {
  const n = 512, h = new Float32Array(n * n);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const a = i / n * Math.PI * 2, b = j / n;
    h[j * n + i] = 0.5 + 0.16 * Math.sin(b * 210 + 1.6 * Math.sin(a * 3)) * (0.5 + 0.5 * Math.sin(b * 17 + 2 * Math.sin(a * 2))) + 0.14 * Math.sin(a * 21 + Math.sin(b * 9)) + 0.2 * Math.sin(a * 5 + b * 11) * Math.sin(b * 23 + a * 2);
  }
  return { n, h };
})();
const pixels = (n, fn) => { const c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d'), d = g.createImageData(n, n); for (let k = 0; k < n * n; k++) { const [x, y, z] = fn(k % n, Math.floor(k / n)); d.data.set([x, y, z, 255], k * 4); } g.putImageData(d, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
const enamelBump = pixels(relief.n, (i, j) => { const v = relief.h[j * relief.n + i] * 255; return [v, v, v]; });
const enamelNormal = pixels(relief.n, (i, j) => { const { n, h } = relief, dx = h[j * n + (i + 1) % n] - h[j * n + (i + n - 1) % n], dy = h[((j + 1) % n) * n + i] - h[((j + n - 1) % n) * n + i], l = Math.hypot(dx * 3, dy * 3, 1); return [127.5 - dx * 3 / l * 127.5, 127.5 + dy * 3 / l * 127.5, 127.5 + 127.5 / l]; });
// Gum stippling, like the skin of an orange.
const stipple = pixels(256, (i, j) => { let v = 150; for (let q = 0; q < 5; q++) v += 14 * Math.sin((i * (3 + q * 2) + j * (5 - q * 3)) / 256 * Math.PI * 8 + q) ; return [v, v, v]; });
const phys = (o) => new THREE.MeshPhysicalMaterial(o);
const M = {
  enamel: phys({ color: 0xffffff, roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.05, emissive: 0xfff1e4, emissiveIntensity: 0.1 }),
  crown: phys({ color: 0xffffff, vertexColors: true, roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.03, bumpMap: enamelBump, bumpScale: 1.1, clearcoatNormalMap: enamelNormal, clearcoatNormalScale: new THREE.Vector2(0.14, 0.14) }),
  tongueBack: phys({ color: 0xa83c4e, roughness: 0.5, clearcoat: 0.5, clearcoatRoughness: 0.3 }),
  gum: phys({ color: 0xffffff, vertexColors: true, roughness: 0.42, clearcoat: 1, clearcoatRoughness: 0.12, bumpMap: stipple, bumpScale: 0.8, emissive: 0x8a1c2a, emissiveIntensity: 0.1, side: THREE.DoubleSide }),
  eye: phys({ color: 0xffffff, roughness: 0.12, clearcoat: 1, clearcoatRoughness: 0.03, emissive: 0xffffff, emissiveIntensity: 0.08 }),
  iris: phys({ color: 0x5b2f14, roughness: 0.25, clearcoat: 1, emissive: 0x3a1606, emissiveIntensity: 0.5 }),
  pupil: new THREE.MeshStandardMaterial({ color: 0x080304, roughness: 0.2 }),
  spark: new THREE.MeshBasicMaterial({ color: 0xffffff }),
  brow: phys({ color: 0x3a2320, roughness: 0.55 }),
  mouth: new THREE.MeshStandardMaterial({ color: 0x4d0d1c, roughness: 0.6, side: THREE.DoubleSide }),
  tongue: phys({ color: 0xf2788a, roughness: 0.35, clearcoat: 0.6, side: THREE.DoubleSide }),
  lip: phys({ color: 0xd98f92, roughness: 0.4, clearcoat: 0.4 }),
  metal: new THREE.MeshStandardMaterial({ color: 0xeef3f8, metalness: 0.75, roughness: 0.24, envMapIntensity: 3.2 }),
  socket: phys({ color: 0xb98d84, roughness: 0.6 }),
  tie: phys({ color: 0x8e9aa6, roughness: 0.35, clearcoat: 0.5 }),
  gold: phys({ color: 0xffb62e, roughness: 0.25, clearcoat: 1, emissive: 0xff8a00, emissiveIntensity: 0.25 }),
};
const add = (parent, geo, mat, shadow = true) => {
  const m = new THREE.Mesh(geo, mat); m.castShadow = shadow; m.receiveShadow = true; parent.add(m); return m;
};
const SPH = new THREE.SphereGeometry(1, 40, 28);

// ---------- tooth shape ----------
// Origin is the neck of the tooth; the crown rises to about y=3.3.
const spow = (v, p) => Math.sign(v) * Math.pow(Math.abs(v), p);
// Crown anatomy: narrow neck, broad flat face, thin biting edge.
// round: how far the outer corners are rounded off.
function toothGeometry({ round = 0.16, width = 1.02, height = 3.4 } = {}) {
  const g = new THREE.SphereGeometry(1, 180, 150), p = g.attributes.position, col = new Float32Array(p.count * 3);
  const neckC = new THREE.Color(0xf3dfc0), bodyC = new THREE.Color(0xf6ecd9), highC = new THREE.Color(0xfffaf0), edgeC = new THREE.Color(0xb9c4cc), haloC = new THREE.Color(0xf4f1ea), shadeC = new THREE.Color(0xd98f84), c = new THREE.Color();
  const ridge = (x, at, w) => Math.exp(-(((x - at) / w) ** 2));
  for (let i = 0; i < p.count; i++) {
    const v = Math.asin(clamp(p.getY(i), -1, 1)), u = Math.atan2(p.getZ(i), p.getX(i));
    const cv = spow(Math.cos(v), v > 0 ? 0.26 : 0.6), k = (spow(Math.sin(v), v > 0 ? 0.36 : 0.85) + 1) / 2; // k: 0 root end, 1 edge
    const nx = cv * spow(Math.cos(u), 0.66), nz = cv * spow(Math.sin(u), 0.72), a = Math.abs(nx);
    let y = lerp(-0.75, height, k);
    // Outline: narrow at the neck, flaring to the contact point near the edge, then drawing in slightly.
    const x = nx * width * keys(k, [[0, 0.62], [0.18, 0.66], [0.84, 1.0], [1, 0.96]]);
    // Profile: bulges just above the gum, flat through the middle, thin at the biting edge.
    const face = 0.62 + 0.32 * Math.sin(clamp(k * 1.25 + 0.12) * Math.PI * 0.62) - 0.34 * k * k, half = lerp(0.74, 0.17, ss(0.12, 0.95, k));
    let z = face - half + nz * half;
    const up = ss(0.4, 0.9, k);
    y -= up * round * a ** 4; y += up * 0.022 * Math.cos(nx * 8.4);
    // Three developmental lobes with two shallow grooves between them.
    if (nz > 0) z += nz * (0.05 * (ridge(nx, 0, 0.2) + ridge(nx, 0.68, 0.18) + ridge(nx, -0.68, 0.18)) - 0.055 * (ridge(nx, 0.36, 0.13) + ridge(nx, -0.36, 0.13))) * ss(0.3, 0.62, k) - 0.1 * a * a * nz;
    p.setXYZ(i, x, y, z);
    c.copy(neckC).lerp(bodyC, ss(0.18, 0.5, k)).lerp(highC, 0.8 * ss(0.45, 0.7, k) * (1 - 0.6 * a));
    c.lerp(edgeC, 0.62 * ss(0.83, 0.94, k) * (0.75 + 0.25 * Math.cos(nx * 14))).lerp(haloC, ss(0.965, 0.995, k)); // translucent band, opaque rim
    c.lerp(shadeC, 0.42 * (1 - ss(0.17, 0.27, k)) + 0.4 * ss(0.8, 1, a) * (1 - 0.6 * up)); // occlusion at the gum and between teeth
    c.toArray(col, i * 3);
  }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals();
  return g;
}
const TOOTH = toothGeometry();
const LATERAL = toothGeometry({ width: 0.98, round: 0.3, height: 3.3 });

// Height map of the front face, so facial features sit on the surface.
const N = 110, X0 = -1.3, X1 = 1.3, Y0 = 0, Y1 = 3.4;
// Rasterises the triangles into a depth grid; far quicker than raycasting each cell.
const heightMap = (geo) => {
  const out = new Float32Array(N * N).fill(-9), p = geo.attributes.position, ix = geo.index;
  const gx = (i) => (p.getX(i) - X0) / (X1 - X0) * (N - 1), gy = (i) => (p.getY(i) - Y0) / (Y1 - Y0) * (N - 1);
  for (let q = 0; q < ix.count; q += 3) {
    const a = ix.getX(q), b = ix.getX(q + 1), c = ix.getX(q + 2), ax = gx(a), ay = gy(a), bx = gx(b), by = gy(b), qx = gx(c), qy = gy(c);
    const det = (by - qy) * (ax - qx) + (qx - bx) * (ay - qy); if (Math.abs(det) < 1e-9) continue;
    for (let j = Math.max(0, Math.ceil(Math.min(ay, by, qy))); j <= Math.min(N - 1, Math.max(ay, by, qy)); j++) for (let i = Math.max(0, Math.ceil(Math.min(ax, bx, qx))); i <= Math.min(N - 1, Math.max(ax, bx, qx)); i++) {
      const u = ((by - qy) * (i - qx) + (qx - bx) * (j - qy)) / det, v = ((qy - ay) * (i - qx) + (ax - qx) * (j - qy)) / det, w = 1 - u - v;
      if (u < -1e-6 || v < -1e-6 || w < -1e-6) continue;
      out[j * N + i] = Math.max(out[j * N + i], u * p.getZ(a) + v * p.getZ(b) + w * p.getZ(c));
    }
  }
  return out.map((z) => z < -8 ? 0.3 : z);
};
const MAPS = new Map([TOOTH, LATERAL].map((g) => [g, heightMap(g)]));
let front = MAPS.get(TOOTH); // map of the tooth currently being built or posed
function fz(x, y) {
  const a = clamp((x - X0) / (X1 - X0)) * (N - 1.001), b = clamp((y - Y0) / (Y1 - Y0)) * (N - 1.001);
  const i = Math.floor(a), j = Math.floor(b), f = a - i, g = b - j;
  return lerp(lerp(front[j * N + i], front[j * N + i + 1], f), lerp(front[(j + 1) * N + i], front[(j + 1) * N + i + 1], f), g);
}

const cheekTex = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  const r = g.createRadialGradient(64, 64, 4, 64, 64, 62);
  r.addColorStop(0, 'rgba(255,120,145,.85)'); r.addColorStop(0.5, 'rgba(255,135,155,.55)'); r.addColorStop(1, 'rgba(255,150,165,0)');
  g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
})();
const cheekMat = new THREE.MeshBasicMaterial({ map: cheekTex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
function cheek(parent, cx, cy) {
  const g = new THREE.PlaneGeometry(0.44, 0.3, 14, 10), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i) + cx, y = p.getY(i) + cy; p.setXYZ(i, x, y, fz(x, y) + 0.012); }
  const m = new THREE.Mesh(g, cheekMat); parent.add(m); return m;
}

const tube = (pts, r, seg = 28) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), seg, r, 12, false);
const V = (x, y, z) => new THREE.Vector3(x, y, z);

const ROOT = new THREE.LatheGeometry([[0, -2.15], [0.1, -2.12], [0.19, -2.0], [0.27, -1.6], [0.36, -0.9], [0.43, -0.2], [0.44, 0.2], [0, 0.25]].map(([x, y]) => new THREE.Vector2(x, y)), 32);
M.root = phys({ color: 0xf1dcb8, roughness: 0.5, clearcoat: 0.3 });

// ---------- character ----------
class Tooth {
  constructor(size = 1, arms = true, geo = TOOTH) {
    front = this.map = MAPS.get(geo);
    this.root = new THREE.Group(); this.root.scale.setScalar(size); scene.add(this.root);
    this.size = size;
    this.body = new THREE.Group(); this.root.add(this.body);
    add(this.body, geo, M.crown);
    this.eyes = [-1, 1].map((s) => {
      const g = new THREE.Group(); g.position.set(s * 0.36, 2.12, fz(s * 0.36, 2.12) - 0.04);
      g.rotation.y = s * 0.12; this.body.add(g);
      const sock = add(g, SPH, M.socket, false); sock.scale.set(0.365, 0.45, 0.135);
      const ball = add(g, SPH, M.eye, false); ball.scale.set(0.33, 0.415, 0.17);
      const pup = new THREE.Group(); g.add(pup);
      const a = add(pup, SPH, M.iris, false); a.scale.set(0.2, 0.24, 0.05);
      const b = add(pup, SPH, M.pupil, false); b.scale.set(0.135, 0.17, 0.05); b.position.z = 0.022;
      const h1 = add(pup, SPH, M.spark, false); h1.scale.set(0.066, 0.076, 0.02); h1.position.set(-0.075, 0.1, 0.066);
      const h2 = add(pup, SPH, M.spark, false); h2.scale.set(0.032, 0.034, 0.015); h2.position.set(0.075, -0.09, 0.066);
      return { g, pup };
    });
    this.brows = [-1, 1].map((s) => add(this.body, new THREE.BufferGeometry(), M.brow, false));
    this.arcs = [-1, 1].map(() => add(this.body, new THREE.BufferGeometry(), M.brow, false));
    this.roots = [-1, 1].map((s) => { const m = add(this.body, ROOT, M.root); m.position.set(s * 0.33, -0.1, 0); m.rotation.z = s * 0.09; return m; });
    const disc = () => { const g = new THREE.CircleGeometry(1, 40); g.userData.src = g.attributes.position.array.slice(); return g; };
    this.mouth = add(this.body, disc(), M.mouth, false);
    this.tongue = add(this.body, disc(), M.tongue, false);
    this.lip = add(this.body, new THREE.BufferGeometry(), M.lip, false);
    cheek(this.body, -0.6, 1.66); cheek(this.body, 0.6, 1.66);
    // bracket
    const br = this.bracket = new THREE.Group(); br.position.set(0, 0.62, fz(0, 0.62) + 0.06); this.body.add(br);
    add(br, new RoundedBoxGeometry(0.66, 0.54, 0.12, 4, 0.05), M.metal); br.scale.setScalar(0.9);
    for (const sx of [-1, 1]) for (const sy of [-1, 1]) {
      const w = add(br, new RoundedBoxGeometry(0.19, 0.17, 0.2, 4, 0.06), M.metal); w.position.set(sx * 0.18, sy * 0.165, 0.12);
    }
    const ring = add(br, new THREE.TorusGeometry(0.235, 0.034, 10, 36), M.tie); ring.position.z = 0.15;
    // arms
    this.arms = arms ? [-1, 1].map((s) => {
      const g = new THREE.Group(); this.root.add(g);
      const limb = add(g, new THREE.BufferGeometry(), M.enamel);
      const hand = new THREE.Group(); g.add(hand);
      const palm = add(hand, SPH, M.enamel); palm.scale.set(0.2, 0.19, 0.14);
      const cuff = add(hand, new THREE.TorusGeometry(0.115, 0.045, 10, 24), M.enamel); cuff.rotation.y = Math.PI / 2; cuff.position.x = -0.17;
      const fingers = [0, 1, 2, 3].map(() => add(hand, new THREE.CapsuleGeometry(0.062, 0.16, 6, 14), M.enamel));
      return { s, limb, hand, fingers };
    }) : [];
  }
  // p: x,y,z,lean,turn,sx,sy  eye,lookX,lookY  browY,browTilt  mw,mh,smile  armL,armR:{x,y,z,ang,point}
  pose(p) {
    front = this.map;
    const r = this.root, k = this.size * (p.scale ?? 1);
    r.position.set(p.x, p.y ?? 0, p.z ?? 0); r.rotation.set(p.nod ?? 0, p.turn ?? 0, p.lean ?? 0);
    r.scale.set(k * (p.sx ?? 1), k * (p.sy ?? 1), k * (p.sx ?? 1));
    this.eyes.forEach(({ g, pup }, i) => {
      const e = Math.max(0.06, p.eye ?? 1); g.scale.set(0.78 * (1 + (1 - Math.min(e, 1)) * 0.08), 0.78 * e, 0.78);
      const x = clamp(p.lookX ?? 0, -1, 1) * 0.13, y = clamp(p.lookY ?? 0, -1, 1) * 0.16;
      pup.position.set(x, y, 0.17 * Math.sqrt(1 - (x / 0.33) ** 2 - (y / 0.415) ** 2));
      pup.rotation.set(-y * 0.8, x * 1.4, 0);
      const s = i ? 1 : -1, b = this.brows[i], by = 2.6 + (p.browY ?? 0) + (i ? (p.browR ?? 0) : 0), tl = p.browTilt ?? 0;
      const pts = [-1, -0.33, 0.33, 1].map((u) => {
        const X = s * 0.36 + u * 0.19, Y = by + 0.055 * (1 - u * u) - u * s * tl;
        return V(X, Y, fz(X, Math.min(Y, 2.95)) + 0.035);
      });
      b.geometry.dispose(); b.geometry = tube(pts, 0.04, 16);
      // arc > 0 draws a happy closed eye, arc < 0 a squeezed one
      const arc = (p.arc ?? 0) + (i ? (p.wink ?? 0) : 0), shut = Math.abs(arc) > 0.5, A = this.arcs[i];
      g.visible = !shut; A.visible = shut;
      if (shut) {
        const q = [-1, -0.5, 0, 0.5, 1].map((u) => { const X = s * 0.36 + u * 0.23, Y = 2.05 + 0.19 * arc * (1 - u * u); return V(X, Y, fz(X, Y) + 0.03); });
        A.geometry.dispose(); A.geometry = tube(q, 0.043, 20);
      }
    });
    const mw = (p.mw ?? 0.24) * 0.82, mh = (p.mh ?? 0.1) * 0.82, sm = (p.smile ?? 0) * 0.82, my = 1.48;
    const at = (u, v, lift) => {
      const X = mw * u, Y = my + mh * v + sm * (u * u - 0.4); return V(X, Y, fz(X, Y) + lift);
    };
    const bend = (mesh, lift, f) => {
      const q = mesh.geometry.attributes.position, src = mesh.geometry.userData.src;
      for (let i = 0; i < q.count; i++) { const [u, v] = f(src[i * 3], src[i * 3 + 1]); const a = at(u, v, lift); q.setXYZ(i, a.x, a.y, a.z); }
      q.needsUpdate = true; mesh.geometry.computeVertexNormals();
    };
    bend(this.mouth, 0.04, (u, v) => [u, v]);
    bend(this.tongue, 0.052, (u, v) => [u * 0.62, -0.5 + v * 0.36]);
    const rim = []; for (let i = 0; i < 28; i++) { const a = i / 28 * Math.PI * 2; rim.push(at(Math.cos(a), Math.sin(a), 0.036)); }
    this.lip.geometry.dispose();
    this.lip.geometry = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(rim, true), 56, 0.022, 8, true);
    for (const A of this.arms) {
      const q = A.s < 0 ? p.armL : p.armR; if (!q) continue;
      const sh = V(A.s * 0.8, 1.3, 0.4), h = V(q.x, q.y, q.z ?? 0.9), ang = q.ang ?? 0;
      const wrist = h.clone().add(V(-Math.cos(ang) * 0.2, -Math.sin(ang) * 0.2, 0));
      const mid = sh.clone().lerp(wrist, 0.5).add(V(A.s * 0.1, -(q.sag ?? 0.22), 0.12));
      A.limb.geometry.dispose(); A.limb.geometry = tube([sh, mid, wrist], 0.075);
      A.hand.position.copy(h); A.hand.rotation.set(0, 0, ang); A.hand.scale.setScalar((q.size ?? 0.95) * 0.86);
      const point = q.point ?? 0, fist = q.fist ?? 0, up = Math.cos(ang) >= 0 ? 1 : -1;
      A.fingers.forEach((f, i) => {
        if (i === 3) { f.position.set(lerp(0.04, 0.0, fist), up * lerp(0.19, 0.28, fist), 0.06); f.rotation.z = up * lerp(-0.5, 0, fist); f.scale.setScalar(lerp(0.95, 1.25, fist)); return; }
        const spread = (1 - i) * 0.32 * up, lead = i === 0;
        const len = (lead ? lerp(1, 1.5, point) : lerp(1, 0.45, point)) * lerp(1, 0.5, fist);
        const reach = (lead ? lerp(0.24, 0.33, point) : lerp(0.24, 0.13, point)) * lerp(1, 0.62, fist);
        const a = lead ? lerp(spread, 0, point) : spread;
        f.position.set(Math.cos(a) * reach, Math.sin(a) * reach * 1.1, lead ? 0.02 : lerp(0.02, 0.09, point));
        f.rotation.z = a - Math.PI / 2; f.scale.set(1, len, 1);
      });
    }
  }
}

// ---------- gum ----------
const gum = add(scene, new THREE.BufferGeometry(), M.gum);
const arch = (x) => -0.075 * x * x, archTurn = (x) => Math.atan(0.15 * x) * 0.8;
const GC = { rim: new THREE.Color(0xe88a88), mid: new THREE.Color(0xd9626a), deep: new THREE.Color(0xa53242) };
// xs: [centre, half width], sorted left to right
function gumGeometry(xs, t, span = 9) {
  const NX = 300, prof = 44, pos = [], col = [], uv = [], idx = [], c = new THREE.Color();
  for (let i = 0; i <= NX; i++) {
    const x = lerp(-span, span, i / NX);
    let far = 1, pap = 0;
    xs.forEach(([tx, hw], j) => {
      far *= 1 - Math.exp(-1.5 * ((x - tx) / hw) ** 4 - 0.35 * ((x - tx) / hw) ** 2);
      if (j) { const [px, pw] = xs[j - 1], open = Math.max(0, tx - hw - px - pw), mid = (tx - hw + px + pw) / 2; pap += 1.0 * Math.exp(-(Math.abs((x - mid) / 0.2) ** 1.25)) * Math.exp(-3.2 * open); }
    });
    const near = 1 - far, h = lerp(0.36, 0.02, near) + pap + 0.01 * Math.sin(t * 5 + x);
    const D = 0.98 - 0.2 * pap, rr = 0.3, z0 = arch(x);
    for (let j = 0; j <= prof; j++) {
      const s = j / prof; let y, z;
      if (s < 0.45) { const k = (s / 0.45) ** 0.6; y = lerp(-9, h - rr, k); z = D + near * (0.2 * ss(-3.2, -0.4, y) + 0.05 * Math.exp(-(((y + 1.3) / 1.2) ** 2))) - 0.1 * Math.exp(-(((y - h + 0.62) / 0.16) ** 2)); }
      else if (s < 0.72) { const a = (s - 0.45) / 0.27 * Math.PI / 2; y = h - rr + rr * Math.sin(a); z = D + 0.2 * near - rr + rr * Math.cos(a); }
      else { const k = (s - 0.72) / 0.28; y = h - 0.9 * k * k; z = lerp(D + 0.2 * near - rr, -1.3, k); }
      pos.push(x, y, z + z0);
      const d = h - y; c.copy(GC.rim).lerp(GC.mid, ss(0.05, 0.75, d)).lerp(GC.deep, 0.75 * ss(1.2, 5, d) + 0.12 * (1 - near) * ss(0.4, 1.2, d) * (1 - ss(1.4, 3.5, d))); col.push(c.r, c.g, c.b); uv.push(x * 0.7, y * 0.7);
    }
  }
  for (let i = 0; i < NX; i++) for (let j = 0; j < prof; j++) { const a = i * (prof + 1) + j, b = a + prof + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
function buildGum(xs, t) { gum.geometry.dispose(); gum.geometry = gumGeometry(xs, t); }

// Tongue behind the teeth, so the scene reads as the inside of a mouth.
{ const tg = add(scene, SPH, M.tongueBack); tg.scale.set(3.9, 2.0, 3.2); tg.position.set(0, 0.35, -5.6); }

// ---------- cast ----------
const hero = new Tooth(1), pal = new Tooth(1);
// Neighbours sit a fixed distance outside the front pair, so the whole row closes up together.
const extras = [[-1, 1.86, 0.9], [1, 1.86, 0.9]].map(([side, off, s]) => ({ side, off, s, tooth: new Tooth(s, false, LATERAL) }));
const wire = add(scene, new THREE.BufferGeometry(), M.metal);
const sweepLight = new THREE.PointLight(0xffffff, 0, 6, 1.2); scene.add(sweepLight);

// ---------- props ----------
const group = () => { const g = new THREE.Group(); g.visible = false; scene.add(g); return g; };
const teal = phys({ color: 0x12c9c0, roughness: 0.22, clearcoat: 1, clearcoatRoughness: 0.06, emissive: 0x00a39c, emissiveIntensity: 0.25 });
const color = (c, e = 0.25, o = {}) => phys({ color: c, roughness: 0.3, clearcoat: 1, emissive: c, emissiveIntensity: e, ...o });
const P = {
  glove: phys({ color: 0x2f86e8, roughness: 0.45, clearcoat: 0.35, emissive: 0x0a3f8f, emissiveIntensity: 0.25 }),
  skin: phys({ color: 0xf3c3a2, roughness: 0.55 }), white: color(0xffffff, 0.12), pink: color(0xff5f86, 0.35),
  dark: color(0x24384a, 0.1), green: color(0x2ecf8f, 0.25), moon: color(0xcfe2ff, 0.45), orange: color(0xff9b2e, 0.55),
  bone: phys({ color: 0xf0ddb4, roughness: 0.85, emissive: 0xb98b4a, emissiveIntensity: 0.12 }),
};
const extrude = (shape, depth = 0.16, bevel = 0.06) => {
  const g = new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: true, bevelSize: bevel, bevelThickness: bevel, bevelSegments: 5, curveSegments: 24 });
  g.translate(0, 0, -depth / 2); return g;
};
const cap = (parent, mat, a, b, r) => { // capsule from a to b
  const d = b.clone().sub(a), m = add(parent, new THREE.CapsuleGeometry(r, d.length(), 10, 20), mat);
  m.position.copy(a).addScaledVector(d, 0.5); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); return m;
};

const question = group();
{
  const pts = []; for (let i = 0; i <= 14; i++) { const a = lerp(Math.PI * 1.02, -Math.PI * 0.42, i / 14); pts.push(V(Math.cos(a) * 0.42, 0.55 + Math.sin(a) * 0.42, 0)); }
  pts.push(V(0.02, -0.02, 0), V(0, -0.28, 0));
  add(question, tube(pts, 0.135, 70), M.gold);
  for (const q of [pts[0], pts[pts.length - 1]]) { const b = add(question, SPH, M.gold); b.position.copy(q); b.scale.setScalar(0.135); }
  const dot = add(question, SPH, M.gold); dot.position.y = -0.68; dot.scale.setScalar(0.17);
}
const arrowShape = (() => { const s = new THREE.Shape(); s.moveTo(-0.6, -0.14); s.lineTo(0.08, -0.14); s.lineTo(0.08, -0.38); s.lineTo(0.62, 0); s.lineTo(0.08, 0.38); s.lineTo(0.08, 0.14); s.lineTo(-0.6, 0.14); s.closePath(); return s; })();
const arrowGeo = extrude(arrowShape);
const arrows = [0, 1].map((i) => { const g = group(), m = add(g, arrowGeo, P.orange, false); m.rotation.z = i ? Math.PI : 0; return g; });
const nextArrow = group(); add(nextArrow, arrowGeo, M.gold);

const clock = group(), clockHands = [];
{
  const f = add(clock, new THREE.CylinderGeometry(0.62, 0.62, 0.14, 48), P.white); f.rotation.x = Math.PI / 2;
  add(clock, new THREE.TorusGeometry(0.63, 0.09, 16, 60), M.gold);
  for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6, d = add(clock, SPH, P.dark, false); d.scale.setScalar(i % 3 ? 0.03 : 0.05); d.position.set(Math.cos(a) * 0.48, Math.sin(a) * 0.48, 0.08); }
  for (const [l, r] of [[0.26, 0.045], [0.4, 0.032]]) { const g = new THREE.Group(); g.position.z = 0.12; clock.add(g); cap(g, P.dark, V(0, 0, 0), V(0, l, 0), r); clockHands.push(g); }
}
const toothShape = (() => {
  const s = new THREE.Shape(); s.moveTo(0, 0.42); s.bezierCurveTo(0.2, 0.58, 0.5, 0.5, 0.46, 0.12); s.bezierCurveTo(0.42, -0.12, 0.36, -0.55, 0.24, -0.55);
  s.bezierCurveTo(0.12, -0.55, 0.14, -0.2, 0, -0.2); s.bezierCurveTo(-0.14, -0.2, -0.12, -0.55, -0.24, -0.55); s.bezierCurveTo(-0.36, -0.55, -0.42, -0.12, -0.46, 0.12); s.bezierCurveTo(-0.5, 0.5, -0.2, 0.58, 0, 0.42); return s;
})();
const card = group();
{ add(card, new RoundedBoxGeometry(1.35, 1.7, 0.08, 4, 0.04), P.white); const i = add(card, extrude(toothShape, 0.04, 0.02), teal); i.position.z = 0.08; i.scale.setScalar(0.95); }
const sky = group(), sun = new THREE.Group(), moon = new THREE.Group(); sky.add(sun, moon);
{
  add(sun, SPH, M.gold).scale.setScalar(0.42);
  for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5; cap(sun, M.gold, V(Math.cos(a) * 0.56, Math.sin(a) * 0.56, 0), V(Math.cos(a) * 0.72, Math.sin(a) * 0.72, 0), 0.055); }
  const s = new THREE.Shape(); s.absarc(0, 0, 0.58, 1.027, Math.PI * 2 - 1.027, false); s.absarc(0.36, 0, 0.5, Math.PI * 2 - 1.691, 1.691, true); add(moon, extrude(s, 0.12), P.moon); moon.rotation.z = -0.4;
}
const shield = group();
{
  const s = new THREE.Shape(); s.moveTo(0, 0.68); s.quadraticCurveTo(0.3, 0.5, 0.56, 0.48); s.bezierCurveTo(0.58, -0.1, 0.4, -0.5, 0, -0.72); s.bezierCurveTo(-0.4, -0.5, -0.58, -0.1, -0.56, 0.48); s.quadraticCurveTo(-0.3, 0.5, 0, 0.68);
  add(shield, extrude(s), P.green); add(shield, tube([V(-0.25, 0, 0.2), V(-0.15, -0.1, 0.2), V(-0.06, -0.2, 0.2), V(0.1, 0.02, 0.2), V(0.28, 0.24, 0.2)], 0.065, 40), P.white);
}
const icons = [group(), group(), group()];
{
  for (let i = -1; i <= 1; i++) { const r = add(icons[0], new THREE.TorusGeometry(0.24, 0.09, 16, 40), teal); r.position.x = i * 0.44; }
  for (const s of [-1, 1]) { const a = add(icons[1], arrowGeo, P.orange); a.scale.setScalar(0.62); a.position.x = s * 0.42; a.rotation.z = s > 0 ? Math.PI : 0; }
  const f = add(icons[2], SPH, M.gold); f.scale.set(0.58, 0.58, 0.2);
  for (const s of [-1, 1]) { const e = add(icons[2], SPH, P.dark); e.scale.set(0.07, 0.1, 0.05); e.position.set(s * 0.2, 0.14, 0.2); }
  add(icons[2], tube([V(-0.28, -0.08, 0.2), V(-0.16, -0.23, 0.21), V(0, -0.29, 0.21), V(0.16, -0.23, 0.21), V(0.28, -0.08, 0.2)], 0.045, 30), P.dark);
}
const heartGeo = (() => { const s = new THREE.Shape(); s.moveTo(0, -0.5); s.bezierCurveTo(-0.75, 0, -0.55, 0.55, -0.25, 0.5); s.bezierCurveTo(-0.08, 0.48, 0, 0.32, 0, 0.25); s.bezierCurveTo(0, 0.32, 0.08, 0.48, 0.25, 0.5); s.bezierCurveTo(0.55, 0.55, 0.75, 0, 0, -0.5); return extrude(s, 0.12, 0.08); })();
const hearts = [0, 1, 2].map(() => { const g = group(); add(g, heartGeo, P.pink); return g; });

// Gloved hand holding an instrument. Origin is the instrument tip; the arm leaves to the right.
const docHand = group();
{
  const g = docHand;
  cap(g, M.metal, V(0.12, 0, 0), V(1.3, 0.12, 0), 0.05); cap(g, M.metal, V(0.12, 0.0, 0), V(1.3, 0.3, 0.02), 0.04); cap(g, M.metal, V(1.3, 0.18, 0), V(2.5, 0.42, 0), 0.085);
  const hook = add(g, new THREE.TorusGeometry(0.1, 0.03, 10, 24, Math.PI * 1.4), M.metal); hook.position.set(0.02, 0, 0);
  add(g, SPH, P.glove).scale.set(0.72, 0.62, 0.42); g.children[g.children.length - 1].position.set(2.45, 0.12, 0);
  for (let i = 0; i < 4; i++) { // index to little finger, wrapped over the handle
    const x = 1.78 + i * 0.27, y = 0.5 + 0.05 * i;
    cap(g, P.glove, V(x + 0.32, y + 0.06, 0.1), V(x, y + 0.02, 0.36), 0.15); cap(g, P.glove, V(x, y + 0.02, 0.36), V(x - 0.1, y - 0.36, 0.42), 0.14);
  }
  cap(g, P.glove, V(2.2, -0.25, 0.25), V(1.72, -0.16, 0.38), 0.17); cap(g, P.glove, V(1.72, -0.16, 0.38), V(1.38, 0.02, 0.28), 0.15);
  cap(g, P.glove, V(2.8, 0.05, 0), V(3.5, -0.2, 0), 0.46);
  const cuff = add(g, new THREE.TorusGeometry(0.46, 0.09, 14, 40), P.glove); cuff.position.set(3.75, -0.28, 0); cuff.rotation.set(0, Math.PI / 2, 0); cuff.rotation.z = 0;
  cap(g, P.skin, V(3.7, -0.27, 0), V(16, -4.7, 0), 0.4);
}
// Gloved thumbs-up. Origin is the fist; the arm leaves to the right.
const thumb = group();
{
  const g = thumb; add(g, SPH, P.glove).scale.set(0.62, 0.66, 0.44);
  for (let i = 0; i < 4; i++) { const y = 0.36 - i * 0.27; cap(g, P.glove, V(0.25, y, 0.36), V(-0.36, y, 0.36), 0.15); }
  cap(g, P.glove, V(0.05, 0.42, 0.16), V(-0.02, 0.8, 0.16), 0.19); cap(g, P.glove, V(-0.02, 0.8, 0.16), V(0.06, 1.12, 0.12), 0.165);
  cap(g, P.glove, V(0.4, 0, 0), V(1.0, -0.1, 0), 0.44);
  const cuff = add(g, new THREE.TorusGeometry(0.45, 0.09, 14, 40), P.glove); cuff.position.set(1.3, -0.16, 0); cuff.rotation.y = Math.PI / 2;
  cap(g, P.skin, V(1.3, -0.16, 0), V(5, -0.9, 0), 0.38);
}

// Jawbone shown behind the roots during the cutaway.
const bone = group();
{
  const g = new THREE.BoxGeometry(14, 9, 0.8, 100, 80, 4), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); if (p.getZ(i) > 0.3) p.setZ(i, 0.4 + 0.05 * Math.sin(x * 7 + 2 * Math.sin(y * 3)) * Math.sin(y * 8 + Math.sin(x * 4))); }
  g.computeVertexNormals(); const m = add(bone, g, P.bone); m.position.set(0, -4.62, -0.75);
}

// ---------- power chain ----------
// 13 elastic rings: one on each of four brackets, three between each pair.
const LINKS = 13, chainMat = Array.from({ length: LINKS }, () => teal.clone());
const chain = chainMat.map((m) => add(scene, new THREE.TorusGeometry(0.25, 0.068, 16, 40), m));
const TEAL = new THREE.Color(0x12c9c0), DULL = new THREE.Color(0x6f9c9b);
function drawChain(t, anchors) {
  const on = t >= 5; chain.forEach((r) => { r.visible = on; }); if (!on) return;
  const lockT = (i) => t < 18.32 ? 8.12 + (i / (LINKS - 1)) * 0.72 : 18.42 + (i / (LINKS - 1)) * 0.4;
  const swap = t >= 18.12 && t < 18.32, fresh = t >= 18.32;
  const loose = fresh ? 0 : ss(17.05, 17.4, t), drop = pop(t - 5.05, 0.6);
  const spin = keys(t, [[6, 0], [6.5, 0.5], [7, 0]]), w = keys(t, [[5, 0.42], [6, 0.43], [7, 0.43], [8, 0.52]]);
  const cy = t < 7 ? lerp(8.5, 3.95, drop) + 0.07 * Math.sin(t * 6) : lerp(3.95, 1.25, ss(7, 7.7, t));
  const pts = [], lock = [];
  for (let i = 0; i < LINKS; i++) {
    const c = i - (LINKS - 1) / 2, wob = 0.22 * Math.sin(t * 13 - Math.abs(c) * 0.7) * Math.exp(-3 * Math.max(0, t - 5.25));
    const free = V(c * w * Math.cos(spin), cy + 0.012 * c * c + wob, 1.9 + c * w * Math.sin(spin));
    if (fresh) free.set(c * 0.5, 1.7, 2.6);
    const seg = Math.min(2, Math.floor(i / 4)), f = i / 4 - seg, a = anchors[seg].clone().lerp(anchors[seg + 1], f), mid = Math.sin(f * Math.PI);
    a.y += mid * (-loose * (0.34 + 0.07 * Math.sin(t * 16 + i)) + (t > 9 && t < 11 ? 0.022 * Math.sin(t * 75 + i) : 0.008 * Math.sin(t * 20 + i)));
    a.z += 0.12 * mid;
    const k = clamp(pop(t - lockT(i), 0.22), 0, 1.15);
    const q = free.lerp(a, k); if (swap) { const o = (t - 18.12) / 0.2; q.y -= o * o * 1.5; q.z += o * 1.6; }
    pts.push(q); lock.push(t - lockT(i));
  }
  chain.forEach((r, i) => {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(LINKS - 1, i + 1)], n = i && i < LINKS - 1 ? 2 : 1, d = b.clone().sub(a);
    const len = d.length() / n, onBracket = i % 4 === 0;
    r.position.copy(pts[i]); r.rotation.set(0, -Math.atan2(d.z, d.x), Math.atan2(d.y, Math.hypot(d.x, d.z)), 'YZX');
    const flash = Math.max(0, 1 - Math.abs(lock[i] - 0.05) / 0.12), count = Math.max(0, 1 - Math.abs(t - (6.1 + i * 0.06)) / 0.09);
    const vis = swap ? 1 - (t - 18.12) / 0.2 : fresh ? ss(18.32, 18.4, t) : 1;
    // Rings stretch along the chain and thin out across it, like elastic.
    const sx = clamp(len / 0.55, 0.45, 1.6), sy = (onBracket ? 1.08 : clamp(1.05 - 0.25 * (sx - 0.8), 0.6, 1)) * (0.8 + 0.2 * Math.min(1, sx));
    r.scale.set(sx, sy, 1).multiplyScalar(Math.max(0.001, vis * (1 + 0.35 * count + 0.25 * flash)));
    const m = chainMat[i]; m.color.copy(TEAL).lerp(DULL, loose * 0.8); m.emissiveIntensity = 0.25 * (1 - loose) + 1.3 * count + 1.3 * flash;
  });
}

// ---------- particles ----------
const canvasTex = (fn) => { const c = document.createElement('canvas'); c.width = c.height = 256; fn(c.getContext('2d')); return new THREE.CanvasTexture(c); };
const glowTex = canvasTex((g) => {
  const r = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.15, 'rgba(255,255,255,.6)'); r.addColorStop(0.45, 'rgba(255,255,255,.12)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 256, 256); g.globalCompositeOperation = 'lighter'; g.fillStyle = 'rgba(255,255,255,.9)';
  for (const a of [0, Math.PI / 2]) { g.save(); g.translate(128, 128); g.rotate(a); g.beginPath(); g.moveTo(-120, 0); g.lineTo(0, 8); g.lineTo(120, 0); g.lineTo(0, -8); g.fill(); g.restore(); }
});
const softTex = canvasTex((g) => { const r = g.createRadialGradient(128, 128, 0, 128, 128, 128); r.addColorStop(0, 'rgba(255,255,255,.9)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 256, 256); });
const ringTex = canvasTex((g) => { const r = g.createRadialGradient(128, 128, 84, 128, 128, 126); r.addColorStop(0, 'rgba(255,255,255,0)'); r.addColorStop(0.6, 'rgba(255,255,255,1)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 256, 256); });
const pool = []; let used = 0;
// Immediate-mode sprite: call every frame it should be visible.
function spr(tex, col, x, y, z, size, op, sy, solid = false) {
  if (op <= 0.01 || size <= 0.005) return;
  let s = pool[used]; if (!s) { s = new THREE.Sprite(new THREE.SpriteMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); scene.add(s); pool.push(s); }
  used++; s.visible = true; if (s.material.map !== tex) { s.material.map = tex; s.material.needsUpdate = true; }
  const bl = solid ? THREE.NormalBlending : THREE.AdditiveBlending; if (s.material.blending !== bl) { s.material.blending = bl; s.material.needsUpdate = true; }
  s.material.color.set(col); s.material.opacity = Math.min(1, op); s.position.set(x, y, z); s.scale.set(size, sy ?? size, 1);
}
function burst(t, at, x, y, z, n, spread, seed, cols = [0xffffff, 0xffd36b, 0x9ff3ff], life = 0.95) {
  const b = t - at; if (b < 0 || b > life) return;
  for (let i = 0; i < n; i++) {
    const a = rand(i + seed) * Math.PI * 2, d = spread * (0.35 + 0.65 * rand(i + seed + 9)) * (1 - Math.exp(-4 * b / life));
    spr(glowTex, cols[i % cols.length], x + Math.cos(a) * d, y + Math.sin(a) * d - 0.6 * b * b, z, (0.25 + 0.4 * rand(i + seed + 30)) * (1 - ss(0.35 * life, life, b)) * Math.min(1, spread / 1.6), 1);
  }
}
const ring = (t, at, x, y, z, size, col, life = 0.5, op = 0.8, solid = false) => { const b = (t - at) / life; if (b >= 0 && b <= 1) spr(ringTex, col, x, y, z, size * (0.2 + 0.8 * (1 - (1 - b) ** 3)), op * (1 - b), undefined, solid); };

// ---------- captions: [Hindi, English], one pair per second ----------
const CAPTIONS = [
  ['Daanto ke beech GAP?!', 'A GAP between teeth?!'], ['Ye band hoga kaise?', 'How will it close?'], ['Do dost, door-door', 'Two friends, so far apart'],
  ['Braces to lage hain', 'Braces are already on'], ['Par gap wahi ka wahi!', 'But the gap is still there!'], ['Phir aaya POWER CHAIN!', 'Then POWER CHAIN arrives!'],
  ['Chhote elastic rings ki chain', 'A chain of tiny elastic rings'], ['Doctor isse brackets par lagata hai', 'The doctor stretches it onto brackets'], ['Ek-ek bracket par lock!', 'Locked on, bracket by bracket!'],
  ['Rubber band jaise kheenchta hai', 'It pulls like a rubber band'], ['Force lagatar lag raha hai!', 'The pull never stops!'], ['Dheere-dheere daant sarakte hain', 'Teeth slowly start sliding'],
  ['Haddi bhi saath badalti hai', 'The bone changes with them'], ['Gap aadha ho gaya!', 'The gap is half closed!'], ['Orthodontist ki planning se hota hai', 'Planned by the orthodontist'],
  ['Halki tightness lagti hai', 'It feels a little tight'], ['2-3 din mein aaram', 'Relief in 2-3 days'], ['Chain dheeli pad jati hai', 'The chain gets loose'],
  ['Isiliye doctor badalta hai', "That's why the doctor replaces it"], ['Khud mat nikalna!', 'Never remove it yourself!'], ['Bas... thoda sa aur...', 'Almost... just a little more...'],
  ['GAP BAND HO GAYA!', 'THE GAP IS CLOSED!'], ['Smile kitni saaf lagti hai!', 'Look at that clean smile!'], ['Result sambhalna bhi zaroori', 'Keeping the result matters too'],
  ['Doctor ki salah follow karo', "Follow your doctor's advice"], ['Chain kheenche, gap band', 'Chain pulls, gap closes'], ['Do dost mil gaye!', 'The two friends finally meet!'],
  ['Follow karo @avyukt.clips', 'Follow @avyukt.clips'], ['Agli video miss mat karna', "Don't miss the next video"], ['Ye sirf jaankari hai, ilaaj nahi', 'Education only, not treatment'],
];
const out = document.createElement('canvas'); out.width = W; out.height = H; document.body.appendChild(out);
const cx = out.getContext('2d');
const bloom = document.createElement('canvas'); bloom.width = 270; bloom.height = 480; const bx = bloom.getContext('2d');
function layout(text, size, max) { // greedy wrap, balanced over at most two lines
  cx.font = `900 ${size}px Poppins`; const words = text.split(' '), w = (a) => cx.measureText(a.join(' ')).width;
  if (w(words) <= max) return [words];
  let best = null; for (let i = 1; i < words.length; i++) { const m = Math.max(w(words.slice(0, i)), w(words.slice(i))); if (!best || m < best.m) best = { m, l: [words.slice(0, i), words.slice(i)] }; }
  return best.l;
}
function captions(t) {
  const i = Math.min(CAPTIONS.length - 1, Math.floor(t)), u = t - i, [hi, en] = CAPTIONS[i];
  cx.textBaseline = 'middle'; cx.textAlign = 'center'; cx.lineJoin = 'round';
  const word = (txt, x, y, size, k) => {
    cx.save(); cx.translate(x, y); cx.scale(k, k); cx.font = `900 ${size}px Poppins`; cx.shadowColor = 'rgba(0,0,0,.55)'; cx.shadowBlur = 16; cx.shadowOffsetY = 6;
    cx.lineWidth = size * 0.24; cx.strokeStyle = '#0a1420'; cx.strokeText(txt, 0, 0); cx.shadowColor = 'transparent'; cx.fillStyle = '#fff'; cx.fillText(txt, 0, 0); cx.restore();
  };
  let y = 1268, n = 0; const size = 92, lines = layout(hi, size, 960);
  if (lines.length === 1) y += 40;
  for (const l of lines) {
    cx.font = `900 ${size}px Poppins`; const sp = 24, ws = l.map((q) => cx.measureText(q).width); let x = W / 2 - (ws.reduce((a, b) => a + b, 0) + sp * (l.length - 1)) / 2;
    l.forEach((q, j) => { const k = 0.55 + 0.45 * pop(u - 0.02 * n + 0.03, 0.22); if (u >= 0.02 * n) word(q, x + ws[j] / 2, y, size, k); x += ws[j] + sp; n++; }); y += 106;
  }
  let es = 50; while (es > 36) { cx.font = `900 ${es}px Poppins`; if (cx.measureText(en).width <= 960) break; es -= 2; }
  if (u >= 0.08) word(en, W / 2, y - 6, es, 0.7 + 0.3 * pop(u - 0.05, 0.22));
}

// ---------- choreography ----------
const HXK = [[0, 1.735], [9, 1.735], [10, 1.695], [11.05, 1.695], [11.25, 1.645], [11.4, 1.645], [11.6, 1.585], [11.7, 1.585], [11.95, 1.525], [12.9, 1.445], [13.2, 1.38], [17, 1.365], [20.05, 1.285], [20.3, 1.205], [20.42, 1.205], [20.65, 1.125], [20.75, 1.125], [20.98, 1.06], [21.12, 1.017]];
const REST = { L: { x: -1.18, y: 0.98, z: 0.95, ang: -1.95 }, R: { x: 1.18, y: 0.98, z: 0.95, ang: -1.2 } };
const arm = (o) => ({ x: 0, y: 1, z: 1, ang: 0, point: 0, fist: 0, sag: 0.22, size: 0.95, ...o });
const BASE = { lean: 0, turn: 0, nod: 0, dx: 0, dy: 0, dz: 0, sq: 0, eye: 1, lookX: 0, lookY: 0, browY: 0, browR: 0, browTilt: 0, mw: 0.24, mh: 0.05, smile: 0.08, arc: 0, wink: 0 };
const face = {
  smile: { mw: 0.27, mh: 0.09, smile: 0.12, browY: 0.04 }, grin: { mw: 0.32, mh: 0.17, smile: 0.14, browY: 0.08 }, joy: { mw: 0.32, mh: 0.18, smile: 0.13, arc: 1, browY: 0.06 },
  wow: { mw: 0.2, mh: 0.2, smile: 0, eye: 1.12, browY: 0.13 }, sad: { mw: 0.18, mh: 0.04, smile: -0.1, browTilt: 0.17, eye: 0.92 },
  effort: { mw: 0.2, mh: 0.035, smile: -0.05, browTilt: -0.12, eye: 0.72 }, wince: { mw: 0.25, mh: 0.05, smile: -0.09, arc: -0.75, browTilt: 0.15 },
  curious: { mw: 0.16, mh: 0.06, smile: 0.02, browR: 0.15, browY: 0.02 }, brave: { mw: 0.22, mh: 0.03, smile: 0.08, browTilt: -0.05 },
};
const person = (f, o = {}, L, R) => ({ ...BASE, ...face[f], ...o, L: arm({ ...REST.L, ...L }), R: arm({ ...REST.R, ...R }) });
const cam = (d, y = 0.45, x = 0, orb = 0) => ({ d: d * 0.86, x: x * 0.86, y: y + 0.12, orb });
const wave = (t, f, a) => a * Math.sin(t * f);
// One entry per second. u = local time, HX = current half-distance between the pair.
const S = [
  (u, t, h) => ({ c: cam(keys(u, [[0, 32], [0.22, 20.6], [0.5, 22], [1, 21.6]]), 0.5, 0, 0.05),
    h: person('wow', { lookX: keys(u, [[0, 0.9], [0.4, 0.9], [0.6, 0.1], [1, 0.3]]), turn: 0.16 }, { ang: 1.9, y: 1.5 }, { x: h - 0.62 + wave(t, 12, 0.05), y: 1.55, ang: 0, point: 1 }),
    p: person('sad', { lookX: -0.9, lookY: -0.3, turn: -0.16, lean: -0.07 }) , e: { f: 'wow' } }),
  (u, t) => ({ c: cam(22 - 1.6 * u, 0.55, -0.25, -0.08), h: person('curious', { dz: 0.7 + wave(t, 12, 0.06) * Math.exp(-3 * u), nod: 0.09, lean: 0.06, lookX: 0.1, lookY: 0.1 }, { x: -1.25, y: 1.75, ang: 1.9 }, { ang: -0.5, point: 1, y: 1.1 }),
    p: person('curious', { lookX: -0.4, lookY: 0.55, lean: -0.05, browR: 0, browTilt: 0.1 }), e: { f: 'curious' } }),
  (u, t, h) => ({ c: cam(keys(u, [[0, 22], [0.35, 29], [1, 28]]), 0.4, 0, 0.03),
    h: person('sad', { lookX: 0.95, lookY: -0.2, turn: 0.28, lean: -0.08 + wave(t, 32, 0.012) }, {}, { x: h - 0.55 + wave(t, 32, 0.03), y: 1.45, z: 0.7, ang: 0.05, sag: 0.05 }),
    p: person('sad', { lookX: -0.95, lookY: -0.2, turn: -0.28, lean: 0.08 - wave(t, 32, 0.012) }, { x: -h + 0.55 - wave(t, 30, 0.03), y: 1.38, z: 0.7, ang: Math.PI - 0.05, sag: 0.05 }), e: { f: 'sad' } }),
  (u, t) => ({ c: cam(24, 0.4, lerp(-0.7, 0.7, ss(0, 1, u)), lerp(-0.07, 0.07, u)),
    h: person('grin', { lookX: 0.1, lookY: -0.1, lean: 0.04 }, { x: -0.55, y: 0.68 + 0.05 * Math.abs(Math.sin(u * 14)), z: 1.32, ang: 0.25, point: 1 }),
    p: person('smile', { nod: wave(t, 14, 0.06), lookX: -0.4 }), e: { f: 'smile' } }),
  (u, t) => ({ c: cam(23.5 - 2 * u, 0.5), h: person('curious', { dy: 0.1 * Math.sin(Math.min(1, u * 2) * Math.PI), browR: 0, browTilt: 0.13, smile: -0.05 }, { x: -1.5, y: 1.6, ang: 2.2 }, { x: 1.4, y: 1.6, ang: 0.9 }),
    p: person('sad', { lookY: -0.8, lookX: -0.3, dy: -0.06 * ss(0.2, 0.7, u), eye: 0.75 }), e: { f: 'sad' } }),
  (u, t) => ({ c: cam(24.5, keys(u, [[0, 1.6], [0.5, 0.75], [1, 0.75]]), 0, 0.03), h: person('wow', { lookX: 0.4, lookY: 0.95, nod: -0.1 }, { x: -1.4, y: 1.8, ang: 1.9 }, { x: 1.35, y: 1.8, ang: 1.2 }),
    p: person('wow', { lookX: -0.4, lookY: 0.95, nod: -0.1 }, { x: -1.35, y: 1.8, ang: 1.95 }, { x: 1.4, y: 1.8, ang: 1.2 }), e: { f: 'wow', lookY: 0.8 } }),
  (u, t) => ({ c: cam(23.2, 0.85, 0, lerp(-0.1, 0.12, u)), h: person('smile', { lookX: lerp(-0.2, 0.7, u), lookY: 0.8 }, {}, { x: 1.25, y: 2.25 + wave(t, 26, 0.05), z: 1.05, ang: 1.35, point: 1 }),
    p: person('curious', { lookX: -0.3, lookY: 0.85, lean: -0.1 }), e: { f: 'smile', lookY: 0.7 } }),
  (u, t) => ({ c: cam(24.5, 0.5, 0.45 * ss(0, 0.6, u), 0.05), h: person('brave', { lookX: 0.7, lookY: -0.1, sq: 0.03 * Math.sin(u * Math.PI) }), p: person('brave', { lookX: 0.8, lookY: 0, browTilt: 0.12, mw: 0.25 }), e: { f: 'curious' } }),
  (u, t) => ({ c: cam(22.5, 0.35, lerp(-0.8, 0.8, u), lerp(-0.06, 0.06, u)), h: person('wow', { lookY: -0.7, lookX: 0.1, eye: 1.05, mh: 0.12 }), p: person('smile', { lookX: -0.4, lookY: -0.7, browTilt: 0.08 }), e: { f: 'smile' } }),
  (u, t) => ({ c: cam(22 - 0.8 * u, 0.55), h: person('effort', { lean: -0.05 + wave(t, 40, 0.008), lookX: 0.5, sq: wave(t, 9, 0.02), dx: 0.03 }), p: person('effort', { lean: 0.05 - wave(t, 40, 0.008), lookX: -0.5, sq: wave(t, 9, 0.02), dx: -0.03 }), e: { f: 'wow' } }),
  (u, t) => ({ c: cam(20.5, 0.55, -0.6, -0.04), h: person('grin', { lean: -0.03, lookX: 0.05 }, { x: -1.3, y: 1.95, ang: 1.9 + wave(t, 17, 0.4) }, { x: 0.95, y: 0.95, z: 1.3, ang: -0.35, point: 1 }), p: person('smile', { lookX: -0.4, browTilt: -0.06, lean: 0.03 }), e: { f: 'smile' } }),
  (u, t) => ({ c: cam(21.8, 0.6), h: person('effort', { lean: -0.06 + wave(t, 46, 0.007), lookX: 0.6, turn: 0.1 }), p: person('effort', { lean: 0.06 - wave(t, 46, 0.007), lookX: -0.6, turn: -0.1 }), e: { f: 'effort' } }),
  (u, t) => ({ c: cam(keys(u, [[0, 21.8], [0.3, 20.5], [0.75, 20.5], [1, 21.5]]), keys(u, [[0, 0.5], [0.25, -0.75], [0.75, -0.75], [1, 0.3]])), h: person('wow', { lookY: -1, lookX: 0.2 }), p: person('wow', { lookY: -1, lookX: -0.2 }), e: { f: 'wow', lookY: -0.8 } }),
  (u, t, h) => ({ c: cam(keys(u, [[0, 23], [0.16, 18.6], [0.4, 20], [1, 19.6]]), 0.65), h: person('grin', { lookX: 0.7, eye: 1.08, dy: 0.06 * Math.abs(Math.sin(t * 9)) }, { x: -1.35, y: 1.7, ang: 1.9 }, { x: h - 0.53, y: 1.45, z: 1.15, ang: 0.02, point: 1 }),
    p: person('grin', { lookX: -0.7, eye: 1.08, dy: 0.06 * Math.abs(Math.cos(t * 9)) }, { x: -h + 0.53, y: 1.45, z: 1.15, ang: Math.PI - 0.02, point: 1 }, { x: 1.35, y: 1.7, ang: 1.2 }), e: { f: 'grin', hop: 1 } }),
  (u, t) => ({ c: cam(22, 0.6, -0.75), h: person('smile', { nod: 0.05 + wave(t, 13, 0.06), lookX: 0.1, browTilt: -0.05 }, { x: -0.95, y: 1.42, z: 1.85, ang: 1.7 }), p: person('smile', { nod: wave(t, 13, 0.06), lookX: -0.6, lookY: 0.1 }), e: { f: 'smile' } }),
  (u, t) => { const q = Math.sin(clamp(u / 0.75) * Math.PI); return { c: cam(20.8 - 0.8 * q, 0.65), h: person(u < 0.72 ? 'wince' : 'sad', { sq: -0.05 * q, dx: wave(t, 70, 0.02) * q, lookX: 0 }, { x: -1.0, y: 1.55, z: 1.25, ang: 0.6 }), p: person(u < 0.72 ? 'wince' : 'sad', { sq: -0.05 * q, dx: -wave(t, 70, 0.02) * q }, {}, { x: 1.0, y: 1.55, z: 1.25, ang: 2.5 }), e: { f: 'curious' } }; },
  (u, t) => ({ c: cam(22.6, 0.65), h: person(u < 0.35 ? 'sad' : 'smile', { lookX: 0.3, lookY: 0.5 * (1 - u) }), p: person(u < 0.45 ? 'sad' : 'smile', { lookX: -0.3, lookY: 0.5 * (1 - u) }), e: { f: 'smile' } }),
  (u, t) => ({ c: cam(21.5 - 1.5 * u, 0.35), h: person('curious', { lookX: 0.45, lookY: -0.9, lean: -0.04 }), p: person('curious', { lookX: -0.45, lookY: -0.9, lean: 0.04 }), e: { f: 'curious' } }),
  (u, t) => ({ c: cam(23, 0.4, lerp(-0.5, 0.6, u), lerp(-0.05, 0.07, u)), h: person('grin', { lookX: 0.4, lookY: -0.4, sq: wave(t, 18, 0.015) }), p: person('grin', { lookX: 0.1, lookY: -0.4, sq: wave(t, 18, 0.015) }), e: { f: 'grin', hop: 1 } }),
  (u, t) => ({ c: cam(20.6, 0.65, -0.65), h: person('brave', { turn: wave(t, 19, 0.16) * ss(0.15, 0.3, u), dz: 0.4, browTilt: -0.16, smile: -0.05, mw: 0.2 }, {}, { x: 0.95, y: 1.55, z: 2.0, ang: 1.5, size: 0.95 + 0.95 * pop(u, 0.35), sag: 0.1 }), p: person('brave', { nod: wave(t, 13, 0.06), browTilt: -0.12, smile: -0.03, lookX: -0.2 }), e: { f: 'brave' } }),
  (u, t) => ({ c: cam(20.5 - 4.5 * ss(0, 1, u), 0.95), h: person('effort', { lookX: 0.95, eye: 1.05, browTilt: 0.05, browY: 0.1, smile: 0.02, lean: -0.03 }), p: person('effort', { lookX: -0.95, eye: 1.05, browTilt: 0.05, browY: 0.1, smile: 0.02, lean: 0.03 }), e: { f: 'wow' } }),
  (u, t, h) => ({ c: cam(keys(u, [[0, 16], [0.2, 22.5], [0.45, 21.6], [1, 21.8]]), 0.6), h: person('joy', { lean: -0.05 + wave(t, 10, 0.02), sq: 0.07 * Math.sin(u * 20) * Math.exp(-4 * u), dy: 0.12 * Math.abs(Math.sin(u * 9)) * (1 - u * 0.5) }, { x: -1.35, y: 2.1, ang: 1.9 }, { x: h - 0.1, y: 1.12, z: 1.4, ang: -0.1, sag: 0.05 }),
    p: person('joy', { lean: 0.05 - wave(t, 10, 0.02), sq: 0.07 * Math.sin(u * 20) * Math.exp(-4 * u), dy: 0.12 * Math.abs(Math.sin(u * 9)) * (1 - u * 0.5) }, { x: -h + 0.1, y: 1.36, z: 1.45, ang: Math.PI + 0.1, sag: 0.05 }, { x: 1.35, y: 2.1, ang: 1.2 }), e: { f: 'joy', hop: 1.6 } }),
  (u, t) => ({ c: cam(keys(u, [[0, 22], [0.5, 29], [1, 28.6]]), 0.35), h: person('grin', { dy: 0.22 * Math.max(0, Math.sin((u * 7 - 1.0))) * ss(0, 0.1, u) * (u < 0.6) }), p: person('grin', { dy: 0.22 * Math.max(0, Math.sin((u * 7 - 1.7))) * (u < 0.7) }), e: { f: 'grin', ripple: 1 } }),
  (u, t) => ({ c: cam(21.8, 0.8, -0.2), h: person('smile', { lookX: 0.4, lookY: 0.3, nod: 0.03 }, {}, { x: 0.85, y: 0.95, z: 1.35, ang: -0.6 + wave(t, 12, 0.1), point: 1 }), p: person('smile', { nod: wave(t, 13, 0.06), lookY: 0.4, lookX: -0.3 }), e: { f: 'smile' } }),
  (u, t) => ({ c: cam(23.6, 0.55, 0.7, lerp(-0.05, 0.06, u)), h: person('grin', { lookX: 0.4 }, { x: -1.15, y: 1.75, z: 1.25, ang: Math.PI - 0.1, fist: 1, size: 1.15 }), p: person('grin', { lookX: 0.6 }, { x: -0.8, y: 1.0, z: 1.4, ang: 0.15, fist: 1, size: 1.15 }), e: { f: 'grin' } }),
  (u, t) => ({ c: cam(24.5, 0.95), h: person('smile', { lookY: 0.85, lookX: keys(u, [[0, -0.5], [0.3, -0.4], [0.5, 0.4], [0.8, 0.9]]) }, { x: -0.9, y: 2.0, z: 1.3, ang: keys(u, [[0, 1.8], [0.5, 1.5], [0.9, 1.1]]), point: 1 }), p: person('smile', { lookY: 0.8, lookX: -0.3 }, {}, { x: 1.2, y: 1.9 + wave(t, 19, 0.06), z: 1.2, ang: 1.4, point: 1 }), e: { f: 'smile', lookY: 0.7 } }),
  (u, t, h) => ({ c: cam(21.4 - 1.4 * u, 0.7), h: person('joy', { lean: -0.075 + wave(t, 5, 0.03), mh: 0.08 }, {}, { x: h - 0.05, y: 1.12, z: 1.4, ang: -0.1, sag: 0.05 }), p: person('joy', { lean: 0.075 + wave(t, 5, 0.03), mh: 0.08 }, { x: -h + 0.05, y: 1.36, z: 1.45, ang: Math.PI + 0.1, sag: 0.05 }), e: { f: 'joy' } }),
  (u, t) => ({ c: cam(22.4 + wave(t, 11, 0.12), 0.5), h: person('grin', { lookX: 0.1, lookY: -0.1 }, {}, { x: 0.7, y: 0.75 + 0.12 * Math.abs(Math.sin(t * 9)), z: 1.45, ang: -1.45, point: 1, size: 1.2 }), p: person('grin', {}, {}, { x: 1.25, y: 2.0, z: 1.1, ang: 1.3 + wave(t, 17, 0.4), size: 1.1 }), e: { f: 'grin' } }),
  (u, t) => ({ c: cam(22.6, 0.65, 0.35 * ss(0, 0.7, u)), h: person('grin', { wink: u > 0.12 && u < 0.7 ? 1 : 0, lean: -0.05, sq: -0.04 * Math.sin(clamp(u * 3) * Math.PI), lookX: 0.1 }), p: person('grin', { lookX: 0.7, eye: 1.08 }, {}, { x: 1.35, y: 1.75, z: 1.1, ang: 0.1 + wave(t, 14, 0.06), point: 1, size: 1.15 }), e: { f: 'grin' } }),
  (u, t) => ({ c: cam(23.6, 0.5), h: person('grin', { sq: 0.05 * Math.sin(u * 18) * Math.exp(-5 * u) }, { x: -1.05, y: 1.75, z: 1.25, ang: Math.PI - 0.1, fist: 1, size: 1.2 }), p: person('grin', { sq: 0.05 * Math.sin(u * 18) * Math.exp(-5 * u) }, {}, { x: 1.05, y: 1.75, z: 1.25, ang: 0.1, fist: 1, size: 1.2 }), e: { f: 'grin' } }),
];
const mix = (a, b, k) => {
  if (typeof a === 'number' && typeof b === 'number') return lerp(a, b, k);
  if (a && b && typeof a === 'object') { const o = {}; for (const q of Object.keys(b)) o[q] = q in a ? mix(a[q], b[q], k) : b[q]; return o; }
  return b;
};
// Expression swaps read as pops, so faces blend faster than bodies.
const BLEND = 0.2;
const blinkAt = (t, seed) => { const p = 1.45, i = Math.floor(t / p), at = (i + 0.2 + 0.6 * rand(i + seed)) * p; return 1 - 0.94 * Math.max(0, 1 - Math.abs(t - at) / 0.07); };

function renderAt(t) {
  used = 0; pool.forEach((s) => { s.visible = false; });
  const i = Math.min(S.length - 1, Math.floor(t + 1e-6)), u = t - i, HX = keys(t, HXK);
  let s = S[i](u, t, HX);
  if (i > 0 && u < BLEND) s = mix(S[i - 1](1, t, HX), s, ss(0, BLEND, u));
  const within = (a, b) => t >= a && t < b;
  const show = (g, a, b, d = 0.4) => { const k = pop(t - a, d) * (1 - ss(b - 0.12, b, t)); g.visible = within(a, b) && k > 0.01; g.scale.setScalar(Math.max(0.001, k)); return k; };

  const land = pop(t, 0.6), intro = Math.exp(-6 * t) * Math.sin(t * 24) * 0.12, inch = within(11, 12) || within(20, 21) ? wave(t, 60, 0.012) : 0;
  [[hero, s.h, -1], [pal, s.p, 1]].forEach(([who, q, side], j) => {
    const b = Math.sin(t * 5.2 + j * 1.3), sq = q.sq + 0.01 * b - intro;
    const L = { ...q.L }, R = { ...q.R };
    // Until the payoff, the inner hands must never reach each other across the gap.
    if (t < 20.98) { if (j) L.x = Math.max(L.x, -(HX - 0.42)); else R.x = Math.min(R.x, HX - 0.42); }
    who.pose({ ...q, x: side * HX + q.dx + inch, y: (land - 1) * 1.6 + 0.025 * b + q.dy, z: arch(HX) + q.dz, scale: lerp(0.65, 1, land),
      lean: q.lean + 0.012 * Math.sin(t * 3 + j), sx: 1 + sq, sy: 1 - sq, eye: q.eye * blinkAt(t, j * 17 + 3), armL: L, armR: R });
  });
  const f = { ...BASE, ...face[s.e.f] };
  extras.forEach(({ side, off, s: size, tooth }, j) => {
    const k = pop(t - 0.06 - 0.04 * j, 0.55), hop = (s.e.hop ?? 0) * 0.13 * Math.abs(Math.sin(t * 9 + j)), order = [0, 3.8][j];
    const rip = s.e.ripple ? 0.22 * Math.max(0, Math.sin(u * 7 - 0.3 - order * 0.55)) * (u < 0.85) : 0;
    tooth.pose({ ...f, x: side * (HX + off), y: (k - 1) * 1.4 + 0.02 * Math.sin(t * 5 + j * 1.7) + hop + rip, z: arch(HX + off), turn: archTurn(side * (HX + off)) * 0.75, lean: 0.02 * Math.sin(t * 3 + j),
      eye: f.eye * blinkAt(t, j * 7 + 40), lookX: -side * 0.8, lookY: s.e.lookY ?? 0 });
  });
  buildGum([[-HX, 0.98], [HX, 0.98], ...extras.map((e) => [e.side * (HX + e.off), e.s * 0.96])].sort((a, b) => a[0] - b[0]), t);

  // brackets and archwire
  const brk = [extras[0].tooth, hero, pal, extras[1].tooth];
  brk.forEach((o, j) => { const g = within(3, 4) ? Math.max(0, 1 - Math.abs(u - 0.12 - j * 0.13) / 0.12) : 0; o.bracket.scale.setScalar(0.9 + 0.12 * g); });
  scene.updateMatrixWorld(true);
  const at = (z) => brk.map((o) => o.bracket.localToWorld(V(0, 0, z))), bw = at(0.13), wp = [];
  // Three points per bracket keep the wire in front of the enamel; the point between brackets can spring.
  brk.forEach((o, j) => {
    if (j) { const w = within(4, 5) ? 0.16 * Math.sin(u * 42) * Math.exp(-3.2 * u) * (j % 2 ? 1 : -1) : 0; wp.push(bw[j - 1].clone().lerp(bw[j], 0.5).add(V(0, w, 0.12))); }
    for (const x of [-0.55, 0, 0.55]) wp.push(o.bracket.localToWorld(V(x, 0, 0.14)));
  });
  wp.unshift(wp[0].clone().add(V(-3, 0, -1.4))); wp.push(wp[wp.length - 1].clone().add(V(3, 0, -1.4)));
  wire.geometry.dispose(); wire.geometry = tube(wp, 0.038, 170);
  drawChain(t, at(0.24));

  // light sweep
  const sw = within(3, 4) ? u : within(22, 23) ? u : -1;
  sweepLight.intensity = sw >= 0 ? 11 * Math.sin(clamp(sw) * Math.PI) : 0; sweepLight.position.set(lerp(-5, 5, clamp(sw)), 2, 3);
  if (sw >= 0) bw.forEach((b, j) => { const g = Math.max(0, 1 - Math.abs(sw - 0.12 - j * 0.14) / 0.13); spr(glowTex, 0xffffff, b.x + 0.2, b.y + 0.2, b.z + 0.4, 1.1 * g, g); });

  // ambient dust
  for (let j = 0; j < 12; j++) spr(softTex, 0xffd9d0, lerp(-4.5, 4.5, rand(j)) + 0.2 * Math.sin(t + j), -0.5 + ((rand(j + 50) * 8 + t * (0.3 + 0.5 * rand(j + 90))) % 8), lerp(-4, 1.4, rand(j + 20)), 0.08 + 0.16 * rand(j + 70), 0.3 + 0.25 * Math.sin(t * 4 + j * 2));

  // --- props by scene ---
  burst(t, 0.14, 0, 1.9, 1.2, 26, 3.4, 0);
  let k = show(question, 1.02, 2.1); question.position.set(0.1, 4.0 + 0.14 * Math.abs(Math.sin((t - 1) * 6.5)), 0.4); question.rotation.set(0, 0.5 * Math.sin(t * 4), 0.12 * Math.sin(t * 6));
  if (within(17.3, 18.1)) { k = show(question, 17.3, 18.1); question.scale.multiplyScalar(0.65); question.position.set(0, 4.0, 0.4); question.rotation.set(0, 0.4 * Math.sin(t * 5), 0); }
  if (within(5, 7)) { spr(ringTex, 0x4ff2e6, 0, 3.95, 1.2, 5.2 * pop(t - 5.2, 0.5), 0.3 * (1 - ss(5.6, 6.1, t)), 2.2); burst(t, 5.22, 0, 3.95, 2.1, 20, 3, 60, [0x7ffcf2, 0xffffff]); }

  // doctor's hand: carries the chain in, follows the locks, returns for the swap
  docHand.visible = within(7, 9.15) || within(18, 19.05);
  if (docHand.visible) {
    const b = bw, follow = (a, e) => { const v = clamp((t - a) / (e - a)) * 3, j = Math.min(2, Math.floor(v)); return b[j].clone().lerp(b[j + 1], v - j); };
    let p;
    if (t < 8) p = V(lerp(8, 1.35, ss(7, 7.45, t)), lerp(3.4, 1.35, ss(7.1, 7.75, t)), 2.35);
    else if (t < 9.15) p = follow(8.12, 8.84).add(V(0.15, 0.1 + 0.12 * Math.abs(Math.sin((t - 8.12) / 0.24 * Math.PI)), 0.75));
    else p = follow(18.42, 18.82).add(V(0.15, 0.12, 0.75));
    const go = t < 10 ? ss(8.9, 9.15, t) : ss(18.86, 19.05, t); p.x += go * 7; if (t > 18) p.x += 7 * (1 - ss(18, 18.16, t));
    docHand.position.copy(p); docHand.rotation.set(0, -0.12, -0.3 + 0.03 * Math.sin(t * 7)); docHand.scale.setScalar(0.82);
  }
  for (const [a, d] of [[8.12, 0.24], [18.42, 0.133]]) for (let j = 0; j < 4; j++) { const b = bw[j]; ring(t, a + j * d, b.x, b.y, b.z + 0.4, 1.7, 0x9ffdf5, 0.35, 1); burst(t, a + j * d, b.x, b.y, b.z + 0.5, 8, 1.0, 90 + j * 13, [0xffffff, 0x7ffcf2], 0.4); }
  if (within(18.12, 18.7)) burst(t, 18.14, 0, 0.7, 2, 18, 2.6, 130, [0x7ffcf2, 0xffffff], 0.55);

  arrows.forEach((g, j) => { const sd = j ? 1 : -1; show(g, 9.05 + 0.05 * j, 10.1); g.position.set(sd * (1.55 - 0.32 * Math.abs(Math.sin(t * 7))), 4.15, 0.6); g.scale.multiplyScalar(0.85); });

  k = show(clock, 11.0, 12.05); clock.position.set(0, 4.15, 0.2); clockHands[0].rotation.z = -t * 5; clockHands[1].rotation.z = -t * 34;
  if (within(20, 21)) { show(clock, 20, 21.02); clock.position.set(0, 3.95, 0.2); clock.scale.multiplyScalar(0.7); }
  if (within(11, 12)) for (const sd of [-1, 1]) for (let j = 0; j < 4; j++) { const v = (t * 3 + j * 0.27) % 1; spr(softTex, 0xd8f6ff, sd * (HX + 1.35 + 0.5 * v), 1.0 + j * 0.62, 1.1, 0.8, 0.55 * (1 - v), 0.055); }
  if (within(11, 12)) for (const sd of [-1, 1]) for (let j = 0; j < 5; j++) spr(glowTex, 0xffffff, sd * HX + (rand(j + 5) - 0.5) * 2, 0.2 + 0.5 * ((t * 1.6 + rand(j)) % 1), 1.3, 0.24, 0.8);

  // bone remodelling: pressure side (towards the gap) dissolves, far side rebuilds
  const cut = ss(12.0, 12.25, t) * (1 - ss(12.75, 12.98, t));
  M.gum.transparent = cut > 0.001; M.gum.opacity = 1 - 0.8 * cut; M.gum.depthWrite = cut < 0.01; gum.castShadow = cut < 0.01; bone.visible = cut > 0.001;
  if (cut > 0.01) for (const sd of [-1, 1]) for (let j = 0; j < 16; j++) {
    const v = (t * 1.5 + rand(j + 3)) % 1, y = -0.4 - 1.7 * rand(j + 31);
    spr(softTex, 0xff6a1f, sd * (HX - 0.85 - 0.35 * v), y + 0.3 * v, 1.5, 0.34 * (1 - v), cut, undefined, true); spr(glowTex, 0xffb060, sd * (HX - 0.85 - 0.35 * v), y + 0.3 * v, 1.55, 0.5 * (1 - v), cut);
    spr(softTex, 0x00b89c, sd * (HX + 0.85 + 0.4 * (1 - v)), y + 0.3 * (1 - v), 1.5, 0.36 * Math.sin(v * Math.PI), cut, undefined, true); spr(glowTex, 0x7dffd8, sd * (HX + 0.85 + 0.4 * (1 - v)), y + 0.3 * (1 - v), 1.55, 0.5 * Math.sin(v * Math.PI), cut);
  }
  if (within(13, 14)) { spr(glowTex, 0xfff0a0, 0, 1.45, 1.6, (0.55 + 0.4 * Math.abs(Math.sin(t * 31))) * ss(13.1, 13.2, t), 1); ring(t, 13.16, 0, 1.45, 1.6, 2.4, 0xffe27a, 0.45); burst(t, 13.16, 0, 1.45, 1.7, 14, 1.7, 160, [0xffe27a, 0xffffff], 0.6); }

  show(card, 14.02, 15.02); card.position.set(-HX - 0.95, 2.15 - 4 * ss(14.86, 15.02, t), 1.45 + 0.9 * Math.exp(-6 * Math.max(0, t - 14.1))); card.rotation.set(-0.05, 0.22 + 0.1 * Math.sin(t * 5), 0.08); card.scale.multiplyScalar(0.82);
  if (within(15, 16)) for (const a of [15.05, 15.25, 15.45]) for (const b of bw.slice(1, 3)) ring(t, a, b.x, b.y, b.z + 0.3, 1.8, 0xff4d68, 0.45, 0.9, true);

  show(sky, 16.02, 17.05); sky.position.set(0, 4.15, 0.3); sky.scale.multiplyScalar(0.95);
  { const day = (t - 16.05) * 2.6, half = Math.floor(day) % 2, turn = clamp((day % 1) / 0.35); sun.visible = !half; moon.visible = !!half; sky.rotation.y = (1 - ss(0, 1, turn)) * Math.PI / 2 * 0.98; }
  burst(t, 16.4, 0, 2, 1.7, 14, 2.6, 190, [0xffffff, 0xb8ffe9], 0.6);

  if (within(19, 20)) { const q = pop(t - 19.02, 0.4) * (1 - ss(19.85, 20, t)), x = -HX + 0.95; spr(softTex, 0xff3b4e, x, 1.95, 1.7, 2.6 * q, 0.3, undefined, true); spr(ringTex, 0xff2a3f, x, 1.95, 1.7, (2.3 + 0.15 * Math.sin(t * 12)) * q, 0.95, undefined, true); }

  if (within(20, 21.1)) { const q = Math.max(0, Math.sin(((t - 20) % 0.5) / 0.22 * Math.PI)) * ((t - 20) % 0.5 < 0.22); spr(softTex, 0xffb3c0, 0, 1.6, 1.0, 0.7 + 0.5 * q, 0.2 + 0.45 * q, 3.4); }
  burst(t, 21.1, 0, 1.8, 1.8, 46, 4.6, 220, [0xffffff, 0xffd36b, 0x7ffcf2, 0xff9fbd], 0.95); ring(t, 21.1, 0, 1.8, 1.5, 8, 0xffffff, 0.6); ring(t, 21.2, 0, 1.8, 1.5, 6, 0x7ffcf2, 0.6);

  show(shield, 23.05, 24.05); shield.position.set(0, 4.1, 0.4); shield.rotation.y = 0.35 * Math.sin(t * 5); if (within(23, 24)) spr(softTex, 0x3dffb0, 0, 4.1, 0, 2.6, 0.35);

  thumb.visible = within(24, 25.1); { const x = lerp(7, HX + 1.35, clamp(pop(t - 24.02, 0.4), 0, 1.1)) + 7 * ss(24.88, 25.08, t); thumb.position.set(x, 1.2 + 0.05 * Math.sin(t * 8), 2.1); thumb.rotation.set(0, 0.1, 0.05 * Math.sin(t * 9)); thumb.scale.setScalar(0.85); }
  burst(t, 24.25, HX + 1.4, 2.3, 2.4, 12, 1.4, 260, undefined, 0.5);

  icons.forEach((g, j) => { const a = 25.05 + 0.27 * j; show(g, a, 26.05); g.position.set((j - 1) * 2.0, 4.15 + 0.06 * Math.sin(t * 7 + j), 0.5); g.scale.multiplyScalar(0.95); g.rotation.y = 0.25 * Math.sin(t * 5 + j); ring(t, a, (j - 1) * 2.0, 4.15, 0.4, 2.2, 0xffffff, 0.35, 0.6); });
  hearts.forEach((g, j) => { const a = 26.08 + 0.2 * j; show(g, a, 27.05); g.position.set([-0.6, 0.65, 0.05][j] + 0.1 * Math.sin(t * 4 + j), 3.7 + 0.75 * (t - a) + [0, 0.1, 0.35][j], 0.7); g.rotation.set(0, 0.5 * Math.sin(t * 4 + j), 0.12 * Math.sin(t * 5 + j)); g.scale.multiplyScalar([0.5, 0.42, 0.6][j]); });
  if (within(27, 28)) for (let j = 0; j < 9; j++) { const v = (t * 1.3 + j / 9) % 1; spr(glowTex, 0xffe27a, -HX + 0.7 + 0.35 * Math.sin(j * 2 + t * 3), 0.4 - 1.5 * v, 1.9, 0.42 * (1 - v), 1); }
  show(nextArrow, 28.08, 29.05); nextArrow.position.set(0.9 + 0.25 * Math.abs(Math.sin(t * 7)), 4.0, 0.6); nextArrow.scale.multiplyScalar(1.15);
  burst(t, 28.15, -HX + 0.5, 2.3, 1.7, 9, 1.2, 300, undefined, 0.5); burst(t, 29.05, 0, 2.2, 1.7, 24, 3.6, 330);

  // camera
  const sh = Math.exp(-9 * Math.abs(t - 0.24)) * 0.07 + (within(21, 21.6) ? 0.06 * Math.exp(-7 * Math.abs(t - 21.12)) : 0), c = s.c;
  const lx = c.x + sh * Math.sin(t * 90), ly = c.y + sh * Math.cos(t * 77);
  camera.position.set(lx + Math.sin(c.orb) * c.d, ly + c.d * 0.055 + 0.05 * Math.sin(t * 1.7), Math.cos(c.orb) * c.d); camera.lookAt(lx, ly, 0);
  renderer.render(scene, camera);

  cx.drawImage(renderer.domElement, 0, 0);
  // bloom: only the brightest highlights, softly
  bx.filter = 'brightness(0.62) contrast(5) blur(5px)'; bx.drawImage(renderer.domElement, 0, 0, bloom.width, bloom.height);
  cx.save(); cx.globalCompositeOperation = 'screen'; cx.globalAlpha = 0.1; cx.drawImage(bloom, 0, 0, W, H);
  // grade: cool shadows above, warm light on the teeth
  cx.globalCompositeOperation = 'soft-light'; cx.globalAlpha = 0.35;
  const gr = cx.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#24406a'); gr.addColorStop(0.4, '#ffe2bd'); gr.addColorStop(0.65, '#ffc9ae'); gr.addColorStop(1, '#3a2450');
  cx.fillStyle = gr; cx.fillRect(0, 0, W, H); cx.restore();
  const vg = cx.createRadialGradient(W / 2, H * 0.45, 500, W / 2, H * 0.48, 1230);
  vg.addColorStop(0, 'rgba(3,8,16,0)'); vg.addColorStop(1, 'rgba(3,8,16,.65)'); cx.fillStyle = vg; cx.fillRect(0, 0, W, H);
  captions(t);
}
window.frame = (t) => { renderAt(t); return out.toDataURL('image/jpeg', 0.96); };
document.fonts.load('900 100px Poppins').then(() => { window.ready = true; });
