// Shared 3D stage for the reels: dark studio, PBR, shadows, bloom, SDF meshing, particles.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
export { THREE };
export const W = innerWidth, H = innerHeight;
let seed = 5; export const reseed = s => { seed = s; };
export const rnd = () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const R = (a, b) => a + (b - a) * rnd(), V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t;
export const back = x => { x = cl(x) - 1; return 1 + 2.7 * x * x * x + 1.7 * x * x; };
export const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('c'), antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = .82;
export const camera = new THREE.PerspectiveCamera(38, W / H, .05, 120);
// soft-box environment for glossy wet reflections
const env = (() => { const s = new THREE.Scene(), b = (c, i, w, h, p) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), side: 2 })); m.position.set(...p); m.lookAt(0, 0, 0); s.add(m); }; s.background = new THREE.Color('#0b0f1a'); b('#fff0dc', 9, 5, 4, [-6, 6, 5]); b('#8fb8ff', 7, 3, 8, [8, 2, -3]); b('#ff8a66', 3, 3, 6, [-8, -2, -4]); b('#ffffff', 5, 6, 1.2, [1, 9, 0]); return new THREE.PMREMGenerator(renderer).fromScene(s, .03).texture; })();
const bgMat = c => new THREE.ShaderMaterial({ side: 1, depthWrite: false, uniforms: { c: { value: new THREE.Color(c) } }, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform vec3 c;varying vec3 d;void main(){vec3 v=normalize(d);float g=exp(-6.*(v.x*v.x*.5+(v.y+.05)*(v.y+.05)));gl_FragColor=vec4(c*(.16+1.1*g*smoothstep(.3,-.6,v.z)),1.);}' });
export function scene(tint = '#13203c', key = '#ffe6c8', rim = '#6fa8ff') {
  const s = new THREE.Scene(); s.environment = env; s.environmentIntensity = .4; s.add(new THREE.Mesh(new THREE.SphereGeometry(60, 24, 16), bgMat(tint)));
  const k = new THREE.DirectionalLight(key, 2.3); k.position.set(-6, 6.5, 4); k.castShadow = true; k.shadow.mapSize.set(1536, 1536); Object.assign(k.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5, near: 1, far: 22 }); k.shadow.normalBias = .03; k.shadow.radius = 4;
  const r = new THREE.DirectionalLight(rim, 3); r.position.set(6, 3, -5); const f = new THREE.DirectionalLight('#ff7a5a', .9); f.position.set(-6, -3, -3); s.add(k, r, f); s.userData = { k, r, f }; return s;
}
export function dust(s, n = 160, c = '#ffd9a8', box = [5, 7, 4], size = .035) {
  const p = new Float32Array(n * 3), a = Array.from({ length: n }, () => [R(-1, 1), R(-1, 1), R(-1, 1), R(.3, 1)]), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  const cv = document.createElement('canvas'); cv.width = cv.height = 32; const x = cv.getContext('2d'), q = x.createRadialGradient(16, 16, 0, 16, 16, 16); q.addColorStop(0, '#fff'); q.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = q; x.fillRect(0, 0, 32, 32);
  const m = new THREE.Points(g, new THREE.PointsMaterial({ size, map: new THREE.CanvasTexture(cv), color: c, transparent: true, opacity: .55, depthWrite: false, blending: 2 })); m.frustumCulled = false; s.add(m);
  return t => { a.forEach(([u, v, w, k], i) => { p[i * 3] = u * box[0] + Math.sin(t * k + i) * .15; p[i * 3 + 1] = ((v + 1 + t * .05 * k) % 2 - 1) * box[1]; p[i * 3 + 2] = w * box[2]; }); g.attributes.position.needsUpdate = true; };
}
export const phys = o => new THREE.MeshPhysicalMaterial({ roughness: .4, ...o });
export const mesh = (g, m, s, sh = true) => { const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = sh; s?.add(o); return o; };

/* GLSL helpers shared by materials */
export const NOISE = `float h31(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float vn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){return .55*vn(p)+.28*vn(p*2.1)+.17*vn(p*4.3);}`;
/* physical material whose colour/roughness/glow/bump come from GLSL run on the object-space position P */
export function solid(o, uniforms, decl, body) {
  const m = phys(o); m.userData.u = uniforms;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, uniforms);
    s.vertexShader = 'varying vec3 P;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nP=position;');
    s.fragmentShader = 'varying vec3 P;\n' + NOISE + 'float CC=1.;' + decl + '\n' + s.fragmentShader
      .replace('#include <color_fragment>', `#include <color_fragment>\nvec3 C=diffuseColor.rgb,E=vec3(0.);float RO=roughness,B=0.;CC=1.;{${body}}diffuseColor.rgb=C;`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=RO;')
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n{vec3 dx=dFdx(vViewPosition),dy=dFdy(vViewPosition);float bx=dFdx(B),by=dFdy(B);vec3 r1=cross(dy,normal),r2=cross(normal,dx);float det=dot(dx,r1);normal=normalize(abs(det)*normal+sign(det)*(bx*r1+by*r2));}')
      .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n#ifdef USE_CLEARCOAT\nmaterial.clearcoat*=CC;\n#endif')
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=E;{float w=1.-abs(dot(normal,normalize(vViewPosition)));totalEmissiveRadiance+=diffuseColor.rgb*(.02+.13*w*w);}');
  };
  m.customProgramCacheKey = () => decl.length + body; return m;
}
/* surface nets: mesh any signed distance function */
export function net(f, lo, hi, st) {
  const n = [0, 1, 2].map(i => Math.ceil((hi[i] - lo[i]) / st) + 1), [nx, ny, nz] = n, D = new Float32Array(nx * ny * nz), I = (x, y, z) => x + nx * (y + ny * z);
  for (let z = 0; z < nz; z++) for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) D[I(x, y, z)] = f(lo[0] + x * st, lo[1] + y * st, lo[2] + z * st);
  const id = new Int32Array(nx * ny * nz).fill(-1), P = [], X = []; const C = [[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 0, 1], [1, 0, 1], [0, 1, 1], [1, 1, 1]], E = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]];
  for (let z = 0; z < nz - 1; z++) for (let y = 0; y < ny - 1; y++) for (let x = 0; x < nx - 1; x++) {
    let k = 0; const v = C.map(([a, b, c], i) => { const d = D[I(x + a, y + b, z + c)]; if (d < 0) k |= 1 << i; return d; }); if (!k || k === 255) continue;
    let a = 0, b = 0, c = 0, m = 0; for (const [p, q] of E) if ((v[p] < 0) !== (v[q] < 0)) { const t = v[p] / (v[p] - v[q]); a += C[p][0] + (C[q][0] - C[p][0]) * t; b += C[p][1] + (C[q][1] - C[p][1]) * t; c += C[p][2] + (C[q][2] - C[p][2]) * t; m++; }
    id[I(x, y, z)] = P.length / 3; P.push(lo[0] + (x + a / m) * st, lo[1] + (y + b / m) * st, lo[2] + (z + c / m) * st);
  }
  const quad = (a, b, c, d, fl) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; fl ? X.push(a, b, c, a, c, d) : X.push(a, c, b, a, d, c); };
  for (let z = 1; z < nz - 1; z++) for (let y = 1; y < ny - 1; y++) for (let x = 1; x < nx - 1; x++) {
    const s = D[I(x, y, z)] < 0;
    if (s !== D[I(x + 1, y, z)] < 0) quad(id[I(x, y - 1, z - 1)], id[I(x, y, z - 1)], id[I(x, y, z)], id[I(x, y - 1, z)], s);
    if (s !== D[I(x, y + 1, z)] < 0) quad(id[I(x - 1, y, z - 1)], id[I(x - 1, y, z)], id[I(x, y, z)], id[I(x, y, z - 1)], s);
    if (s !== D[I(x, y, z + 1)] < 0) quad(id[I(x - 1, y - 1, z)], id[I(x, y - 1, z)], id[I(x, y, z)], id[I(x - 1, y, z)], s);
  }
  const N = new Float32Array(P.length), e = st * .5; for (let i = 0; i < P.length; i += 3) { const [x, y, z] = [P[i], P[i + 1], P[i + 2]], a = f(x + e, y, z) - f(x - e, y, z), b = f(x, y + e, z) - f(x, y - e, z), c = f(x, y, z + e) - f(x, y, z - e), l = Math.hypot(a, b, c) || 1; N[i] = a / l; N[i + 1] = b / l; N[i + 2] = c / l; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setIndex(X); return g;
}
export const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * .25; };
export const cap = (x, y, z, a, b, r0, r1) => { const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], t = cl(((x - a[0]) * dx + (y - a[1]) * dy + (z - a[2]) * dz) / (dx * dx + dy * dy + dz * dz)); return Math.hypot(x - a[0] - dx * t, y - a[1] - dy * t, z - a[2] - dz * t) - (r0 + (r1 - r0) * t); };
export const rbox = (x, y, z, a, b, c, r) => { const X = Math.max(Math.abs(x) - a, 0), Y = Math.max(Math.abs(y) - b, 0), Z = Math.max(Math.abs(z) - c, 0); return Math.hypot(X, Y, Z) + Math.min(0, Math.max(Math.abs(x) - a, Math.abs(y) - b, Math.abs(z) - c)) - r; };

const rp = new RenderPass(new THREE.Scene(), camera), comp = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }));
comp.addPass(rp); const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), .12, .55, 1); comp.addPass(bloom); comp.addPass(new OutputPass());
export const grade = new ShaderPass({ uniforms: { tDiffuse: { value: null }, t: { value: 0 }, red: { value: 0 }, flash: { value: 0 }, uSat: { value: 1 } }, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `uniform sampler2D tDiffuse;uniform float t,red,flash,uSat;varying vec2 v;void main(){vec2 c=v-.5;vec2 o=c*dot(c,c)*.008;vec3 k=vec3(texture2D(tDiffuse,v+o).r,texture2D(tDiffuse,v).g,texture2D(tDiffuse,v-o).b);float l=dot(k,vec3(.3,.6,.1));k=max(mix(vec3(l),k,uSat),0.);k=mix(k,k*vec3(.93,.99,1.09),1.-smoothstep(0.,.5,l));k=mix(k,k*vec3(1.05,1.01,.95),smoothstep(.4,1.,l));float d=dot(c*vec2(1.1,.95),c*vec2(1.1,.95));k*=1.-1.15*d;k+=vec3(.6,.03,.02)*red*smoothstep(.12,.5,d*1.6);k+=flash;k+=(fract(sin(dot(gl_FragCoord.xy+t*61.,vec2(12.9,78.2)))*43758.5)-.5)*.022;gl_FragColor=vec4(k,1.);}` });
comp.addPass(grade);
export function draw(s, { t = 0, red = 0, flash = 0, glow = .42, sat = 1 } = {}) { grade.uniforms.uSat.value = sat; rp.scene = s; grade.uniforms.t.value = t % 7; grade.uniforms.red.value = red; grade.uniforms.flash.value = flash; bloom.strength = glow * .3; comp.render(); }
export const look = (p, q, fov = 38, roll = 0) => { camera.position.set(...p); camera.up.set(Math.sin(roll), Math.cos(roll), 0); camera.lookAt(...q); camera.fov = 2 * Math.atan(Math.tan(fov * Math.PI / 360) * 1.27) * 180 / Math.PI; camera.updateProjectionMatrix(); };
