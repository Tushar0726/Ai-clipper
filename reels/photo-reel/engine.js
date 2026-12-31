// Animates the reference photo: a shader moves the teeth, a 2D canvas draws faces, chain and effects.
// All positions are photo pixels (1152 x 2048). window.frame(t) returns the finished frame at t seconds.
const W = 1080, H = 1920, PW = 1152, PH = 2048;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k;
const ss = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
const pop = (t, d = 0.4) => t <= 0 ? 0 : 1 - Math.exp(-7 * t / d) * Math.cos(9.5 * t / d);
const rand = (i) => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const keys = (t, ks) => { if (t <= ks[0][0]) return ks[0][1]; for (let i = 1; i < ks.length; i++) if (t < ks[i][0]) return lerp(ks[i - 1][1], ks[i][1], ss(ks[i - 1][0], ks[i][0], t)); return ks[ks.length - 1][1]; };
const mix = (a, b, k) => Object.fromEntries(Object.keys(b).map((q) => [q, lerp(a[q], b[q], k)]));

// ---------- the photo ----------
// Teeth: face centre, size, horizontal squeeze, tilt; crown top, gum line, centre and half width; bracket.
const T = [
  { f: [72, 1013], s: 0.72, sx: 0.95, a: 0.2, top: 885, gum: 1230, x: 78, w: 58, b: [46, 1142] },
  { f: [188, 1061], s: 0.66, sx: 0.92, a: 0.22, top: 950, gum: 1290, x: 192, w: 50, b: [152, 1182] },
  { f: [293, 1092], s: 0.68, sx: 1, a: 0.16, top: 985, gum: 1330, x: 302, w: 52, b: [277, 1212] },
  { f: [413, 1103], s: 0.72, sx: 1, a: 0.0, top: 997, gum: 1345, x: 420, w: 56, b: [403, 1234] },
  { f: [561, 1085], s: 1.12, sx: 1, a: -0.04, top: 968, gum: 1348, x: 562, w: 77, b: [568, 1231] },
  { f: [727, 1060], s: 1.07, sx: 1, a: -0.14, top: 946, gum: 1328, x: 723, w: 77, b: [738, 1206] },
  { f: [866, 1041], s: 0.68, sx: 0.95, a: -0.22, top: 937, gum: 1285, x: 852, w: 57, b: [887, 1172] },
  { f: [961, 1007], s: 0.62, sx: 0.88, a: -0.28, top: 903, gum: 1235, x: 950, w: 50, b: [995, 1120] },
  { f: [1048, 959], s: 0.58, sx: 0.78, a: -0.38, top: 858, gum: 1170, x: 1036, w: 42, b: [1078, 1070] },
  { f: [1105, 896], s: 0.56, sx: 0.78, a: -0.42, top: 800, gum: 1110, x: 1108, w: 42, b: [1134, 1012] },
];
const L = 4, R = 5;
// Edges of the gap between the front pair, top to bottom: [y, left tooth's edge, right tooth's edge]
const EDGE = [[700, 330, 960], [860, 380, 900], [925, 560, 720], [948, 608, 668], [962, 613, 654], [972, 617, 649], [985, 624, 646], [1000, 628.5, 645.5], [1050, 633.5, 644.5], [1100, 638, 645.5], [1150, 641, 649], [1200, 641.5, 653], [1250, 637, 660], [1300, 627, 676], [1330, 616, 698], [1355, 595, 725], [1500, 470, 830], [2048, 400, 900]];
const edge = (y, i) => { for (let k = 1; k < EDGE.length; k++) if (y < EDGE[k][0]) { const a = EDGE[k - 1], b = EDGE[k]; return lerp(a[i], b[i], clamp((y - a[0]) / (b[0] - a[0]))); } return EDGE[EDGE.length - 1][i]; };

const glc = document.createElement('canvas'); glc.width = W; glc.height = H;
const gl = glc.getContext('webgl2', { preserveDrawingBuffer: true });
const VS = `#version 300 es
in vec2 p; void main(){ gl_Position = vec4(p, 0., 1.); }`;
const FS = `#version 300 es
precision highp float; precision highp sampler2D;
uniform sampler2D bare, chain, edges; uniform vec4 cam; uniform float rot, gap, sweep, flashAll, glow, rad;
uniform vec4 tA[10]; uniform vec4 tB[10]; uniform vec4 br[10]; uniform vec4 tint[10]; uniform vec4 ext[10]; out vec4 o;
// tA: centre x, half width, top, gum   tB: lean, lift, squash, warmth   br: x, y, chain amount, flash
// tint: ring colour and amount   ext: tea stain, cold
vec4 cubic(sampler2D s, vec2 uv){ // sharp Catmull-Rom filtering, so close-ups stay crisp
  vec2 sz = vec2(textureSize(s, 0)), p = uv * sz, c = floor(p - .5) + .5, f = p - c;
  vec2 w0 = f*(-.5+f*(1.-.5*f)), w1 = 1.+f*f*(-2.5+1.5*f), w2 = f*(.5+f*(2.-1.5*f)), w3 = f*f*(-.5+.5*f), w12 = w1+w2, o12 = w2/w12;
  vec2 t0 = (c-1.)/sz, t3 = (c+2.)/sz, t12 = (c+o12)/sz;
  return texture(s,vec2(t0.x,t0.y))*w0.x*w0.y+texture(s,vec2(t12.x,t0.y))*w12.x*w0.y+texture(s,vec2(t3.x,t0.y))*w3.x*w0.y
   +texture(s,vec2(t0.x,t12.y))*w0.x*w12.y+texture(s,vec2(t12.x,t12.y))*w12.x*w12.y+texture(s,vec2(t3.x,t12.y))*w3.x*w12.y
   +texture(s,vec2(t0.x,t3.y))*w0.x*w3.y+texture(s,vec2(t12.x,t3.y))*w12.x*w3.y+texture(s,vec2(t3.x,t3.y))*w3.x*w3.y; }
float h21(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)))*43758.5453); }
vec3 photo(vec2 q){
  vec2 uv = q / vec2(${PW}., ${PH}.); float k = 0., f = 0.;
  for (int i=0;i<10;i++){ float d = length((q-br[i].xy)*vec2(1.,1.25)); k = max(k, br[i].z*(1.-smoothstep(60.*rad,74.*rad,d))); f += br[i].w*exp(-d*d/2600.); }
  if (br[0].z > 3.) k = br[0].z-3.; else if (br[0].z > 1.5) k = 1.; // the whole second plate; 3 to 4 dissolves into it
  vec3 c = clamp(mix(cubic(bare, uv).rgb, cubic(chain, uv).rgb, k), 0., 1.);
  for (int i=0;i<10;i++) if (tint[i].w > 0.) { float w = tint[i].w*(1.-smoothstep(66.,76.,length((q-br[i].xy)*vec2(1.,1.25))))*smoothstep(.05,.16,c.b-c.g)*smoothstep(.25,.45,c.r); c = mix(c, clamp(tint[i].rgb*(.25+c.r*.82) + smoothstep(.55,.95,c.g)*.55, 0., 1.), w); }
  return c + f*vec3(1.,.55,.8)*.7;
}
void main(){
  vec2 s = vec2(gl_FragCoord.x, ${H}.-gl_FragCoord.y) - vec2(540., 950.);
  float cr = cos(rot), sr = sin(rot); vec2 p = cam.xy + mat2(cr,-sr,sr,cr)*s/cam.z, d = vec2(0.); float warm = 0., tot = 0.; vec2 ex = vec2(0.);
  for (int i=0;i<10;i++){
    vec4 a = tA[i], b = tB[i]; float dx = p.x-a.x, wx = 1.-smoothstep(a.y-3., a.y+16., abs(dx));
    float h = (a.w-p.y)/(a.w-a.z), v = clamp(h,0.,1.)*(1.-smoothstep(1.02,1.42,h)); v = v*v*(3.-2.*v)*.4+v*.6;
    d += wx*vec2(b.x*v + dx*b.z*sin(clamp(h,0.,1.)*3.14159), -b.y*v); warm += wx*b.w*smoothstep(0.,.25,h)*(1.-smoothstep(.72,1.,h)); tot += wx; ex += wx*ext[i].xy*smoothstep(-.12,.02,h)*(1.-smoothstep(1.02,1.06,h));
  }
  d /= max(1., tot); warm /= max(1., tot); // where two teeth touch they share the movement
  vec2 q = p - d; vec4 e = texture(edges, vec2(.5, q.y/${PH}.)); float xl = e.r, xr = e.g;
  float a = xl-gap, b = xr+gap; vec3 c;
  if (q.x <= a) c = photo(vec2(q.x+gap, q.y));
  else if (q.x >= b) c = photo(vec2(q.x-gap, q.y));
  else {
    float t = clamp((q.x-a)/max(b-a,.001), 0., 1.); vec3 st = photo(vec2(mix(xl,xr,t), q.y));
    // What lies behind the gap: dark mouth, then the crest of the gum
    float crest = 1243. + 16.*(1.-pow(abs(t*2.-1.),2.))*0. + 14.*sin(t*3.14159)*-1. ;
    vec3 back = mix(vec3(.40,.105,.115), vec3(.24,.045,.055), smoothstep(960.,1120.,q.y));
    float ling = smoothstep(1130.,1175.,q.y); back = mix(back, vec3(.50,.15,.17), ling*.75);
    vec3 g = mix(vec3(.86,.44,.45), vec3(.76,.29,.31), smoothstep(crest,crest+34.,q.y)); g += .25*exp(-pow((q.y-crest-9.)/4.,2.))*(.4+.6*sin(t*3.14159));
    back = mix(back, g, smoothstep(crest-2.,crest+3.,q.y));
    float w = (b-a), ao = 1.-.5*exp(-(q.x-a)/(5.+w*.06))-.4*exp(-(b-q.x)/(5.+w*.06)); back *= clamp(ao,.25,1.);
    back += (h21(floor(q*1.5))-.5)*.018;
    float useBack = smoothstep(955.,985.,q.y)*(1.-smoothstep(1268.,1300.,q.y)); c = mix(st, back, useBack);
    float px = 1.1; c = mix(photo(vec2(xl,q.y)), c, smoothstep(0.,px,q.x-a)); c = mix(photo(vec2(xr,q.y)), c, smoothstep(0.,px,b-q.x));
  }
  float hi = max(c.r,max(c.g,c.b)), lo = min(c.r,min(c.g,c.b)), en = smoothstep(.46,.66,lo)*(1.-smoothstep(.30,.42,hi-lo));
  ex /= max(1., tot); if (ex.x+ex.y > .001) { float e2 = smoothstep(.30,.50,lo)*(1.-smoothstep(.34,.46,hi-lo))*smoothstep(.02,.10,hi-lo+.06);
    c = mix(c, c*vec3(.90,.70,.36), e2*ex.x*(.72+.28*h21(floor(q/9.))*0.+.28*sin(q.y*.05+q.x*.03))); c = mix(c, c*vec3(.66,.88,1.10)+vec3(0.,.02,.06), e2*ex.y); }
  c += en*warm*vec3(.035,-.075,-.06);
  float sd = (q.x + (q.y-1100.)*.35 - sweep); c += (.10*smoothstep(.2,.45,hi)+en*.36)*exp(-sd*sd/2200.)*vec3(1.,.98,.94) + en*.25*exp(-pow((sd+70.)/18.,2.));
  c *= 1.+glow*.04; c += flashAll;
  c = (c-.5)*1.05+.505;
  vec2 u = s/vec2(540.,1000.); c *= 1.-.42*smoothstep(.75,1.5,length(u));
  o = vec4(c, 1.);
}`;
const prog = gl.createProgram();
for (const [ty, src] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]]) { const s = gl.createShader(ty); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); gl.attachShader(prog, s); }
gl.linkProgram(prog); gl.useProgram(prog);
gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(prog, 0, 'p'); gl.vertexAttribPointer(gl.getAttribLocation(prog, 'p'), 2, gl.FLOAT, false, 0, 0);
const U = (n) => gl.getUniformLocation(prog, n), tex = (unit, name) => { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); gl.uniform1i(U(name), unit); };
tex(2, 'edges'); { const e = new Float32Array(PH * 4); for (let y = 0; y < PH; y++) { e[y * 4] = window.ASSETS.molar ? -5000 : edge(y, 1); e[y * 4 + 1] = window.ASSETS.molar ? -5000 : edge(y, 2); } gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, 1, PH, 0, gl.RGBA, gl.FLOAT, e); }
const load = async (unit, name) => { const im = new Image(); im.src = window.ASSETS[name]; await im.decode(); tex(unit, name); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); return im; };

// ---------- faces, drawn in the photo's own style ----------
const out = document.createElement('canvas'); out.width = W; out.height = H; const cx = out.getContext('2d');
const BASE = { eye: 1, lx: 0, ly: 0, by: 0, bt: 0, mw: 17, mh: 0, sm: 7, happy: 0, squeeze: 0, blush: 0.85, tear: 0, puff: 0, wob: 0, grit: 0, crease: 0 };
const F = {
  sad: { by: -5, bt: 0.5, mw: 18, mh: 13, sm: -9, tear: 1, wob: 1, crease: 1 }, look: { eye: 1.12, ly: -0.9, by: -12, mw: 8, mh: 13, sm: 0 }, ooh: { eye: 1.08, by: -10, mw: 7, mh: 11, sm: 0 },
  fear: { eye: 1.05, by: -6, bt: 0.46, mw: 18, mh: 12, sm: -8, wob: 1.5, crease: 1 }, wince: { squeeze: 1, bt: -0.3, by: 4, mw: 19, mh: 11, sm: -2, wob: 2, grit: 1, crease: 1 },
  push: { eye: 0.9, by: 7, bt: -0.52, mw: 20, sm: 8, crease: 0.7, blush: 1 }, strain: { eye: 0.7, by: 9, bt: -0.55, mw: 19, mh: 11, sm: 1, grit: 1, puff: 0.8, blush: 1.3, wob: 2, crease: 1 },
  hope: { by: -5, mw: 19, sm: 8, blush: 1.2 }, smile: { by: -5, mw: 19, mh: 15, sm: 8 }, grin: { eye: 1.04, by: -8, mw: 22, mh: 20, sm: 9, blush: 1.1 }, joy: { happy: 1, by: -9, mw: 23, mh: 21, sm: 9, blush: 1.4 }, hold: { eye: 1.12, by: -8, bt: 0.2, mw: 9, sm: 1, puff: 0.9 },
};
Object.assign(F, { scream: { squeeze: 1, bt: 0.35, by: -3, mw: 21, mh: 27, sm: -4, blush: 1.4, wob: 3, crease: 1 }, relief: { happy: 1, by: -6, bt: 0.2, mw: 13, mh: 6, sm: 6, blush: 1.5 } });
Object.assign(BASE, { tongue: 0 }); Object.assign(F, { yuck: { eye: 0.62, bt: 0.3, by: 1, mw: 17, mh: 13, sm: -7, tongue: 1, crease: 1, wob: 1.5 }, smug: { eye: 0.72, by: -7, mw: 21, sm: 9, blush: 1.1 }, shiver: { eye: 1.1, by: -4, bt: 0.45, mw: 20, mh: 13, sm: -3, grit: 1, wob: 5, crease: 1 } });
const mood = (n, o = {}) => ({ ...BASE, ...F[n], ...o });
const ell = (x, y, a, b) => { cx.beginPath(); cx.ellipse(x, y, Math.max(0.01, a), Math.max(0.01, b), 0, 0, 7); };
const EX = 23.5, RX = 22, RY = 27; // eye spacing and size
function brow(s, m) {
  cx.save(); cx.translate(s * 27, -44 + m.by + (m.squeeze > 0.5 ? 8 : 0)); cx.rotate(s * (m.bt + 0.06)); cx.beginPath(); // thick at the inner end, tapering outwards
  cx.moveTo(-s * 16, 3.5); cx.quadraticCurveTo(-s * 14, -4, -s * 6, -5.5); cx.quadraticCurveTo(s * 8, -7.5, s * 19, 3); cx.quadraticCurveTo(s * 6, -1.5, -s * 5, 1.2); cx.quadraticCurveTo(-s * 12, 3, -s * 16, 3.5);
  cx.lineJoin = 'round'; cx.lineWidth = 1.6; cx.fillStyle = cx.strokeStyle = '#4a251b'; cx.fill(); cx.stroke(); cx.restore();
}
function eye(s, m) {
  cx.save(); cx.translate(s * EX, 0); cx.lineCap = 'round'; cx.lineJoin = 'round'; const shut = m.happy > 0.5 ? 1 : m.squeeze > 0.5 ? -1 : 0;
  if (shut) {
    cx.strokeStyle = '#33190f'; cx.lineWidth = 4.8; cx.beginPath(); if (shut > 0) { cx.moveTo(-18, 7); cx.quadraticCurveTo(0, -19, 18, 7); } else { cx.moveTo(s * 15, -11); cx.lineTo(-s * 11, 1); cx.lineTo(s * 15, 12); } cx.stroke(); cx.restore(); return;
  }
  const big = 1 + 0.5 * Math.max(0, m.eye - 1), rx = RX * big, ry = RY * big, open = clamp(m.eye), low = m.sm > 5 ? 0.1 : 0, up = -ry + 2 * ry * (1 - open) * 0.93, lidY = Math.min(up, ry * 0.86);
  const tilt = s * m.bt * 9, lid = (dy) => { cx.moveTo(-rx - 4, lidY - tilt * (open < 0.97 ? 1 : 0) + dy); cx.quadraticCurveTo(0, lidY - 9 * open + 7 * (1 - open) + dy, rx + 4, lidY + tilt * (open < 0.97 ? 1 : 0) + dy); };
  cx.save(); ell(0, 0, rx, ry); cx.clip(); if (open < 0.99) { cx.beginPath(); lid(0); cx.lineTo(rx + 4, ry + 4); cx.lineTo(-rx - 4, ry + 4); cx.closePath(); cx.clip(); }
  const g = cx.createRadialGradient(-2, 2, 4, 0, 0, 29); g.addColorStop(0, '#ffffff'); g.addColorStop(0.7, '#fbf6f4'); g.addColorStop(1, '#cbb8b2'); cx.fillStyle = g; cx.fillRect(-40, -40, 80, 80);
  const x = m.lx * 8.2 - s * 1.5, y = 1 + m.ly * 10, ir = cx.createRadialGradient(x, y + 8, 1, x, y, 16.5); ir.addColorStop(0, '#a8612f'); ir.addColorStop(0.5, '#653217'); ir.addColorStop(1, '#241008');
  ell(x, y, 13.4, 16.4); cx.fillStyle = ir; cx.fill(); ell(x, y, 8.6, 11); cx.fillStyle = '#0a0403'; cx.fill();
  cx.fillStyle = '#fff'; ell(x + 4.6, y - 6.6, 4.1, 4.9); cx.fill(); cx.globalAlpha = 0.6; ell(x - 5, y + 7.5, 1.9, 2.2); cx.fill();
  cx.globalAlpha = 0.24; cx.strokeStyle = '#3a1a10'; cx.lineWidth = 9; cx.beginPath(); if (open < 0.99) lid(2); else cx.ellipse(0, 1, rx, ry, 0, Math.PI, 0); cx.stroke(); cx.globalAlpha = 1; cx.restore();
  cx.strokeStyle = '#2b130b'; cx.lineWidth = 2.7; cx.beginPath();
  if (open < 0.97) { cx.save(); ell(0, 0, rx + 2.5, ry + 2.5); cx.clip(); cx.beginPath(); lid(0); cx.stroke(); cx.restore(); } else { cx.ellipse(0, 0, rx, ry, 0, Math.PI * 1.1, Math.PI * 1.9); cx.stroke(); }
  if (open > 0.3) { cx.globalAlpha = 0.4; cx.lineWidth = 1.3; cx.beginPath(); cx.ellipse(0, 0, rx, ry, 0, Math.PI * 0.05, Math.PI * 0.95); cx.stroke(); cx.globalAlpha = 1; }
  cx.restore();
}
function drawFace(m, t, seed) {
  for (const s of [-1, 1]) {
    const bx = s * (47 - 2 * m.puff), r = 20 + 1.5 * m.puff, g = cx.createRadialGradient(bx, 38, 1, bx, 38, r); g.addColorStop(0, `rgba(244,96,96,${0.62 * m.blush})`); g.addColorStop(0.55, `rgba(246,120,116,${0.32 * m.blush})`); g.addColorStop(1, 'rgba(246,130,125,0)');
    cx.save(); cx.translate(0, 38 * 0.28); cx.scale(1, 0.72); cx.fillStyle = g; ell(bx, 38, r, r); cx.fill(); cx.restore();
    if (m.puff > 0.3) { cx.globalAlpha = 0.5 * m.puff; cx.fillStyle = '#fff'; ell(bx - 5, 32, 4, 2.4); cx.fill(); cx.globalAlpha = 1; }
    brow(s, m); eye(s, m);
  }
  if (m.crease > 0.2) { cx.globalAlpha = 0.45 * m.crease; cx.strokeStyle = '#a8705c'; cx.lineWidth = 1.8; cx.lineCap = 'round'; for (const s of [-1, 1]) { cx.beginPath(); cx.moveTo(s * 4, -52 + m.by); cx.quadraticCurveTo(s * 2.2, -46 + m.by, s * 4.4, -40 + m.by); cx.stroke(); } cx.globalAlpha = 1; }
  // mouth
  const w = m.mw, h = Math.max(0, m.mh), sm = m.sm, y = 44, wb = m.wob * 0.9 * Math.sin(t * 31 + seed);
  cx.lineCap = 'round'; cx.lineJoin = 'round';
  if (h > 1.5) {
    const p = new Path2D(); p.moveTo(-w, y - sm * 0.55 + wb); p.quadraticCurveTo(0, y + sm * 0.45 - (sm < 1 ? h * 0.9 : 0), w, y - sm * 0.55 - wb); p.bezierCurveTo(w * 0.86, y + sm * 0.4 + h * 1.25, -w * 0.86, y + sm * 0.4 + h * 1.25, -w, y - sm * 0.55 + wb);
    cx.fillStyle = '#571419'; cx.fill(p); cx.save(); cx.clip(p); const top = new Path2D(); top.moveTo(-w, y - sm * 0.55 + wb); top.quadraticCurveTo(0, y + sm * 0.45 - (sm < 1 ? h * 0.9 : 0), w, y - sm * 0.55 - wb);
    if (m.grit > 0.5) { cx.fillStyle = '#fffaf6'; cx.fillRect(-40, y - 30, 80, 70); cx.strokeStyle = 'rgba(120,70,60,.55)'; cx.lineWidth = 1.4; cx.beginPath(); for (let q = -2; q <= 2; q++) { cx.moveTo(q * w * 0.36, y - 20); cx.lineTo(q * w * 0.36, y + 30); } cx.moveTo(-w, y + h * 0.28); cx.lineTo(w, y + h * 0.28); cx.stroke(); }
    else { cx.fillStyle = '#e2504f'; ell(0, y + sm * 0.4 + h * 0.98, w * 0.76, h * 0.5); cx.fill(); cx.fillStyle = 'rgba(255,170,160,.5)'; ell(-w * 0.1, y + sm * 0.4 + h * 0.78, w * 0.4, h * 0.14); cx.fill(); if (w > 11) { cx.strokeStyle = '#fffaf6'; cx.lineWidth = Math.min(11, h * 0.5); cx.stroke(top); } }
    cx.restore(); cx.strokeStyle = '#4a1c14'; cx.lineWidth = 2.6; cx.stroke(p);
  } else {
    cx.strokeStyle = '#5a2519'; cx.lineWidth = 3.6; cx.beginPath(); cx.moveTo(-w, y - sm * 0.6 + wb); cx.quadraticCurveTo(0, y + sm * 1.15, w, y - sm * 0.6 - wb); cx.stroke();
    if (sm > 3) { cx.globalAlpha = 0.5; cx.strokeStyle = '#f0837c'; cx.lineWidth = 3; cx.beginPath(); cx.moveTo(-w * 0.5, y + sm * 0.5 + 2.6); cx.quadraticCurveTo(0, y + sm * 0.95 + 2.6, w * 0.5, y + sm * 0.5 + 2.6); cx.stroke(); cx.globalAlpha = 1; }
  }
  if (m.tongue > 0.2) { cx.save(); cx.translate(3, y + h * 0.3); cx.scale(1, m.tongue); const g = cx.createLinearGradient(0, 0, 0, 24); g.addColorStop(0, '#d64a55'); g.addColorStop(1, '#ff8b8f'); cx.fillStyle = g; cx.strokeStyle = '#8d2430'; cx.lineWidth = 2; cx.beginPath(); cx.moveTo(-9, 0); cx.lineTo(-9, 13); cx.arc(0, 13, 9, Math.PI, 0, true); cx.lineTo(9, 0); cx.fill(); cx.stroke(); cx.beginPath(); cx.moveTo(0, 2); cx.lineTo(0, 13); cx.stroke(); cx.restore(); }
  // tears
  if (m.tear > 0.05) for (const s of [-1, 1]) {
    const v = ((t * 0.75 + seed * 0.31 + (s > 0 ? 0.45 : 0)) % 1), yy = 27 + 60 * v * v, r = 6.2 * m.tear * Math.min(1, v * 6) * (1 - ss(0.85, 1, v));
    cx.fillStyle = 'rgba(190,228,255,.8)'; if (m.squeeze < 0.5) { ell(s * EX, 22, 13 * m.tear, 4); cx.fill(); } if (r < 0.4) continue;
    cx.save(); cx.translate(s * 32, yy); const g = cx.createLinearGradient(-r, -r, r, r); g.addColorStop(0, 'rgba(235,248,255,.95)'); g.addColorStop(1, 'rgba(96,172,232,.9)');
    cx.beginPath(); cx.moveTo(0, -r * 1.9); cx.bezierCurveTo(r * 0.5, -r * 0.9, r, -r * 0.4, r, r * 0.2); cx.arc(0, r * 0.2, r, 0, Math.PI); cx.bezierCurveTo(-r, -r * 0.4, -r * 0.5, -r * 0.9, 0, -r * 1.9); cx.fillStyle = g; cx.fill(); cx.strokeStyle = 'rgba(70,130,190,.45)'; cx.lineWidth = 1; cx.stroke();
    cx.fillStyle = '#fff'; ell(-r * 0.35, 0, r * 0.22, r * 0.34); cx.fill(); cx.restore();
  }
}

// ---------- elastic chain ----------
const rubber = (path, w, k = 1) => { // shaded like the glossy elastic in the photo
  cx.lineCap = 'round'; cx.lineJoin = 'round'; cx.save(); cx.shadowColor = 'rgba(70,10,30,.55)'; cx.shadowBlur = 8; cx.shadowOffsetY = 5; cx.strokeStyle = '#b13468'; cx.lineWidth = w; cx.stroke(path); cx.restore();
  cx.strokeStyle = '#ec5f98'; cx.lineWidth = w * 0.74; cx.stroke(path); cx.save(); cx.translate(0, -w * 0.13); cx.strokeStyle = '#fb8db8'; cx.lineWidth = w * 0.36; cx.stroke(path); cx.translate(0, -w * 0.07); cx.globalAlpha = 0.75 * k; cx.strokeStyle = '#ffd9e8'; cx.lineWidth = w * 0.12; cx.stroke(path); cx.restore();
};
// ---------- shared by every story ----------
let G = 0, C, A, frameNo = 0; // gap, camera and teeth for the frame being drawn
const shift = (i) => (i <= L ? -G : G);
const stage = (gap, cam, teeth) => { G = gap; C = cam; A = teeth; };
const S = (x, y) => { const cr = Math.cos(C.r), sr = Math.sin(C.r), a = (x - C.x) * C.z, b = (y - C.y) * C.z; return [540 + a * cr - b * sr, 950 + a * sr + b * cr]; }; // photo to screen
// Same displacement as the shader, for things attached to tooth i.
const D = (i, x, y) => { const q = T[i], a = A[i].y, h = (q.gum - y) / (q.gum - q.top); let v = clamp(h); v = v * v * (3 - 2 * v) * 0.4 + v * 0.6; return [x + shift(i) + a.lean * v + (x - q.x) * a.sq * Math.sin(clamp(h) * Math.PI), y - a.lift * v]; };
// Draws the photo with its moving teeth, then the faces.
function paint(t, { ring = () => 1, glint = () => 0, sweep = -9999, flash = 0, glow = 0, tint = () => [0, 0, 0, 0], ext = () => [0, 0], rad = 1 }) {
  gl.viewport(0, 0, W, H); gl.uniform4f(U('cam'), C.x, C.y, C.z, 0); gl.uniform1f(U('rot'), C.r); gl.uniform1f(U('gap'), G);
  gl.uniform1f(U('sweep'), sweep); gl.uniform1f(U('flashAll'), flash); gl.uniform1f(U('glow'), glow);
  gl.uniform4fv(U('tA'), T.flatMap((q, i) => [q.x + shift(i), q.w, q.top, q.gum])); gl.uniform4fv(U('tB'), A.flatMap(({ y }) => [y.lean, y.lift, y.sq, y.warm])); gl.uniform4fv(U('br'), T.flatMap((q, i) => [q.b[0], q.b[1], ring(i), glint(i)]));
  gl.uniform1f(U('rad'), rad); gl.uniform4fv(U('tint'), T.flatMap((_, i) => tint(i))); gl.uniform4fv(U('ext'), T.flatMap((_, i) => [...ext(i), 0, 0]));
  gl.drawArrays(gl.TRIANGLES, 0, 3);
  cx.setTransform(1, 0, 0, 1, 0, 0); cx.globalAlpha = 1; cx.drawImage(glc, 0, 0);

  // faces
  T.forEach((q, i) => {
    const [x, y] = D(i, ...q.f), [X, Y] = S(x, y), k = q.s * C.z, h = (q.gum - y) / (q.gum - q.top);
    cx.save(); cx.translate(X, Y); cx.rotate(q.a + C.r + A[i].y.lean / (q.gum - q.top) * 0.9); cx.scale(k * q.sx * (1 + A[i].y.sq * 0.8), k * (1 - A[i].y.sq * 0.8) * (1 + A[i].y.lift / (q.gum - q.top) * 0.9)); cx.translate(0, -8); drawFace(A[i].m, t, i); cx.restore();
  });
}
const flags = ['happy', 'squeeze'];
function actor(t, i) {
  let b = 0; while (b < 9 && t >= BEATS[b + 1]) b++; const cur = act(b, t, i), k = b ? ss(0, 0.22, t - BEATS[b]) : 1;
  if (k < 1) { const pr = act(b - 1, t, i); const m = mix(pr.m, cur.m, k); for (const f of flags) m[f] = k < 0.4 ? pr.m[f] : cur.m[f]; cur.m = m; cur.y = mix(pr.y, cur.y, k); }
  const per = 1.7, n = Math.floor(t / per), at = (n + 0.2 + 0.6 * rand(n * 7 + i)) * per; cur.m.eye *= 1 - 0.95 * Math.max(0, 1 - Math.abs(t - at) / 0.075); 
  // a tooth that makes a sound opens its mouth with it
  const v = (window.ASSETS.mouth?.[frameNo] || [])[i === L ? 0 : i === R ? 1 : 2] || 0; if (v > 0.04 && !cur.m.grit) { cur.m.mh = Math.max(cur.m.mh * 0.55, 0) + 17 * v; cur.m.by -= 3 * v; cur.y.lift += 4 * v; } return cur;
}
const star = (x, y, r, a, col = '#ffffff') => { if (r < 0.5 || a < 0.02) return; cx.save(); cx.globalCompositeOperation = 'lighter'; cx.globalAlpha = Math.min(1, a); cx.translate(x, y); const g = cx.createRadialGradient(0, 0, 0, 0, 0, r); g.addColorStop(0, col); g.addColorStop(0.2, col + '88'); g.addColorStop(1, col + '00'); cx.fillStyle = g; ell(0, 0, r, r); cx.fill(); cx.fillStyle = '#fff'; for (const q of [0, 1]) { cx.rotate(q * Math.PI / 2); cx.beginPath(); cx.moveTo(-r * 1.5, 0); cx.quadraticCurveTo(0, r * 0.07, r * 1.5, 0); cx.quadraticCurveTo(0, -r * 0.07, -r * 1.5, 0); cx.fill(); } cx.restore(); };
const yellow = (path, k) => { cx.save(); cx.globalAlpha = clamp(k); cx.lineJoin = 'round'; cx.shadowColor = 'rgba(60,15,0,.45)'; cx.shadowBlur = 10; cx.shadowOffsetY = 5; cx.strokeStyle = '#fff'; cx.lineWidth = 9 * C.z; cx.stroke(path); cx.shadowColor = 'transparent'; cx.fillStyle = '#ffc91f'; cx.strokeStyle = '#ffc91f'; cx.lineWidth = 3 * C.z; cx.fill(path); cx.stroke(path); cx.restore(); };
// ---------- pop-ups that jump at the camera (screen pixels; k is their size, 0 hides them) ----------
const at2 = (x, y, a, k, fn) => { if (k < 0.01) return; cx.save(); cx.translate(x, y); cx.rotate(a); cx.scale(k, k); fn(); cx.restore(); };
const plastic = (p, light, mid, dark, r) => { // glossy solid with a white rim
  cx.save(); cx.lineJoin = 'round'; cx.shadowColor = 'rgba(30,0,10,.5)'; cx.shadowBlur = 26; cx.shadowOffsetY = 14; cx.strokeStyle = '#fff'; cx.lineWidth = 16; cx.stroke(p); cx.shadowColor = 'transparent';
  const g = cx.createRadialGradient(-r * 0.35, -r * 0.45, r * 0.05, 0, 0, r * 1.25); g.addColorStop(0, light); g.addColorStop(0.45, mid); g.addColorStop(1, dark); cx.fillStyle = g; cx.fill(p); cx.clip(p); cx.globalAlpha = 0.55; cx.fillStyle = '#fff'; cx.rotate(-0.5); ell(-r * 0.2, -r * 0.62, r * 0.34, r * 0.11); cx.fill(); cx.restore();
};
const HEART = new Path2D('M0 62 C-20 44 -72 14 -72 -24 C-72 -50 -52 -64 -34 -64 C-18 -64 -6 -55 0 -42 C6 -55 18 -64 34 -64 C52 -64 72 -50 72 -24 C72 14 20 44 0 62 Z'), BOLT = new Path2D('M14 -86 L-44 12 L-6 12 L-22 86 L46 -20 L8 -20 L30 -86 Z');
const spiky = (n, a, b, seed) => { const p = new Path2D(); for (let i = 0; i < n * 2; i++) { const an = i / n * Math.PI, r = i % 2 ? b : a * (0.8 + 0.35 * rand(i + seed)); p[i ? 'lineTo' : 'moveTo'](Math.cos(an) * r, Math.sin(an) * r); } p.closePath(); return p; };
const heart = (x, y, a, k) => at2(x, y, a, k, () => plastic(HEART, '#ffb3cd', '#ff4f8b', '#c9195a', 70));
const bolt = (x, y, a, k) => at2(x, y, a, k, () => plastic(BOLT, '#fff3a0', '#ffc91f', '#f08a00', 80));
const impact = (x, y, k, seed) => at2(x, y, seed, k, () => { plastic(spiky(11, 118, 62, seed), '#ff9a8a', '#ff3b3b', '#c40d1e', 110); cx.fillStyle = '#ffd34d'; cx.fill(spiky(11, 66, 36, seed + 3)); cx.fillStyle = '#fff'; cx.fill(spiky(9, 32, 17, seed + 5)); });

function followButton(u, t) {
  // follow button: plus turns into a tick, no lettering
  if (u > -0.05) {
    const k = pop(u, 0.5) * (1 + 0.035 * Math.sin(t * 7)), tap = u > 1.2 ? 1 - 0.14 * Math.exp(-(((u - 1.28) / 0.07) ** 2)) : 1, on = ss(1.28, 1.42, u);
    cx.save(); cx.translate(540, 545); cx.scale(k * tap, k * tap); cx.shadowColor = 'rgba(0,0,0,.45)'; cx.shadowBlur = 30; cx.shadowOffsetY = 14; const g = cx.createLinearGradient(0, -75, 0, 75); g.addColorStop(0, on > 0.5 ? '#57d79a' : '#ff7fb1'); g.addColorStop(1, on > 0.5 ? '#25a56c' : '#e23c80'); cx.fillStyle = g; cx.beginPath(); cx.roundRect(-190, -76, 380, 152, 76); cx.fill(); cx.shadowColor = 'transparent';
    cx.strokeStyle = 'rgba(255,255,255,.55)'; cx.lineWidth = 5; cx.stroke(); cx.fillStyle = '#fff'; ell(-72, -22, 25, 25); cx.fill(); cx.beginPath(); cx.ellipse(-72, 48, 46, 38, 0, Math.PI, 0); cx.fill();
    cx.strokeStyle = '#fff'; cx.lineWidth = 16; cx.lineCap = 'round'; cx.lineJoin = 'round'; cx.beginPath(); if (on < 0.5) { cx.moveTo(38, 0); cx.lineTo(112, 0); cx.moveTo(75, -37); cx.lineTo(75, 37); } else { cx.moveTo(38, 4); cx.lineTo(64, 30); cx.lineTo(114, -28); } cx.stroke(); cx.restore();
    const w = u - 1.3; if (w > 0 && w < 0.7) for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283; star(540 + Math.cos(a) * (190 + 150 * w), 545 + Math.sin(a) * (90 + 130 * w), 20 * (1 - w / 0.7), 1, '#ffe9a8'); }
  }
}
// t is reel time; the story runs on its own 30 s clock (see audio.py)
window.frame = (t) => { const c = window.ASSETS.clock; frameNo = Math.min(c.length - 1, Math.round(t * 60)); renderAt(c[frameNo]); return out.toDataURL('image/jpeg', 0.96); };
Promise.all([load(0, 'bare'), load(1, 'chain').then((im) => { window.TISSUE = im; })]).then(() => { window.ready = true; });
