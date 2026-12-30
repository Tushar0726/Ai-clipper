// Animates the reference photo: a shader moves the teeth, a 2D canvas draws faces, chain and captions.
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
  { f: [561, 1085], s: 1, sx: 1, a: -0.04, top: 968, gum: 1348, x: 562, w: 77, b: [568, 1231] },
  { f: [727, 1060], s: 0.95, sx: 1, a: -0.14, top: 946, gum: 1328, x: 723, w: 77, b: [738, 1206] },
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
uniform sampler2D bare, chain, edges; uniform vec4 cam; uniform float rot, gap, sweep, flashAll, glow;
uniform vec4 tA[10]; uniform vec4 tB[10]; uniform vec4 br[10]; out vec4 o;
// tA: centre x, half width, top, gum   tB: lean, lift, squash, warmth   br: x, y, chain amount, flash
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
  for (int i=0;i<10;i++){ float d = length((q-br[i].xy)*vec2(1.,1.25)); k = max(k, br[i].z*(1.-smoothstep(60.,74.,d))); f += br[i].w*exp(-d*d/2600.); }
  vec3 c = clamp(mix(cubic(bare, uv).rgb, cubic(chain, uv).rgb, k), 0., 1.);
  return c + f*vec3(1.,.55,.8)*.7;
}
void main(){
  vec2 s = vec2(gl_FragCoord.x, ${H}.-gl_FragCoord.y) - vec2(540., 860.);
  float cr = cos(rot), sr = sin(rot); vec2 p = cam.xy + mat2(cr,-sr,sr,cr)*s/cam.z, d = vec2(0.); float warm = 0.;
  for (int i=0;i<10;i++){
    vec4 a = tA[i], b = tB[i]; float dx = p.x-a.x, wx = 1.-smoothstep(a.y-3., a.y+16., abs(dx));
    float h = (a.w-p.y)/(a.w-a.z), v = clamp(h,0.,1.)*(1.-smoothstep(1.02,1.42,h)); v = v*v*(3.-2.*v)*.4+v*.6;
    d += wx*vec2(b.x*v + dx*b.z*sin(clamp(h,0.,1.)*3.14159), -b.y*v); warm += wx*b.w*step(0.,h)*step(h,1.);
  }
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
  c += en*warm*vec3(.05,.005,.012);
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
tex(2, 'edges'); { const e = new Float32Array(PH * 4); for (let y = 0; y < PH; y++) { e[y * 4] = edge(y, 1); e[y * 4 + 1] = edge(y, 2); } gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA32F, 1, PH, 0, gl.RGBA, gl.FLOAT, e); }
const load = async (unit, name) => { const im = new Image(); im.src = window.ASSETS[name]; await im.decode(); tex(unit, name); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); };

// ---------- faces, drawn in the photo's own style ----------
const out = document.createElement('canvas'); out.width = W; out.height = H; const cx = out.getContext('2d');
const BASE = { eye: 1, lx: 0, ly: 0, by: 0, bt: 0, mw: 17, mh: 0, sm: 7, happy: 0, squeeze: 0, blush: 0.75, tear: 0, puff: 0, wob: 0 };
const F = {
  sad: { eye: 1.0, by: -3, bt: 0.42, mw: 12, mh: 0, sm: -8, tear: 1, wob: 1 }, look: { eye: 1.2, ly: -1, by: -11, mw: 8, mh: 9, sm: 0 },
  fear: { eye: 1.12, by: -5, bt: 0.38, mw: 14, mh: 4, sm: -5, wob: 1.5 }, wince: { squeeze: 1, bt: 0.3, by: 2, mw: 17, mh: 4, sm: -6, wob: 2 },
  strain: { eye: 0.72, by: 7, bt: -0.32, mw: 9, mh: 0, sm: -3, puff: 1, blush: 1.25, wob: 1 }, hope: { eye: 1.06, by: -5, bt: 0.1, mw: 18, mh: 0, sm: 9, blush: 1.3 },
  smile: { by: -3, mw: 18, mh: 7, sm: 8 }, grin: { eye: 1.04, by: -7, mw: 22, mh: 15, sm: 9, blush: 1.1 }, joy: { happy: 1, by: -8, mw: 24, mh: 18, sm: 9, blush: 1.4 }, hold: { eye: 1.15, by: -7, bt: 0.12, mw: 8, mh: 0, sm: 1, puff: 0.8 },
};
const mood = (n, o = {}) => ({ ...BASE, ...F[n], ...o });
const ell = (x, y, a, b) => { cx.beginPath(); cx.ellipse(x, y, Math.max(0.01, a), Math.max(0.01, b), 0, 0, 7); };
function brow(s, m) {
  cx.save(); cx.translate(s * 33, -52 + m.by + (m.squeeze ? 6 : 0)); cx.rotate(s * (m.bt + 0.08)); cx.beginPath();
  cx.moveTo(-14, 5); cx.quadraticCurveTo(-2, -9, 14, 3); cx.quadraticCurveTo(0, -3.5, -14, 5); cx.lineJoin = 'round'; cx.lineWidth = 2.6; cx.fillStyle = cx.strokeStyle = '#7d4a3a'; cx.fill(); cx.stroke(); cx.restore();
}
function eye(s, m) {
  cx.save(); cx.translate(s * 32, 0);
  const shut = m.happy > 0.5 ? 1 : m.squeeze > 0.5 ? -1 : 0;
  if (shut) {
    cx.strokeStyle = '#33190f'; cx.lineWidth = 4.6; cx.lineCap = 'round'; cx.lineJoin = 'round'; cx.beginPath();
    if (shut > 0) { cx.moveTo(-16, 6); cx.quadraticCurveTo(0, -17, 16, 6); } else { cx.moveTo(s * 14, -9); cx.lineTo(-s * 9, 1); cx.lineTo(s * 14, 10); }
    cx.stroke();
  } else {
    const e = m.eye, ry = 21 * Math.max(0.06, e), rx = 17 * (1 + 0.1 * Math.max(0, e - 1));
    cx.save(); ell(0, 0, rx, ry); const g = cx.createRadialGradient(0, 3, 2, 0, 0, 21); g.addColorStop(0, '#fff'); g.addColorStop(0.72, '#fbf3ee'); g.addColorStop(1, '#cdb3a8'); cx.fillStyle = g; cx.fill(); cx.clip();
    const x = m.lx * 4.6, y = m.ly * 5.5, ir = cx.createRadialGradient(x, y + 9, 1, x, y, 18); ir.addColorStop(0, '#9a5a34'); ir.addColorStop(0.45, '#5b2e1a'); ir.addColorStop(1, '#1d0d08');
    ell(x, y, 13.2, 17); cx.fillStyle = ir; cx.fill(); ell(x, y - 0.5, 7.6, 10.4); cx.fillStyle = '#0b0504'; cx.fill();
    cx.fillStyle = '#fff'; ell(x + 4.4, y - 7.4, 4.2, 5.2); cx.fill(); cx.globalAlpha = 0.75; ell(x - 5, y + 8, 2.1, 2.5); cx.fill(); cx.globalAlpha = 0.28; ell(0, -ry * 0.95, rx, ry * 0.42); cx.fillStyle = '#3a1a10'; cx.fill(); cx.restore();
    cx.strokeStyle = '#2b130b'; cx.lineCap = 'round'; cx.lineWidth = 3.2; cx.beginPath(); cx.ellipse(0, 0, rx, ry, 0, Math.PI * 1.04, Math.PI * 1.96); cx.stroke();
    cx.globalAlpha = 0.35; cx.lineWidth = 1.2; cx.beginPath(); cx.ellipse(0, 0, rx, ry, 0, 0, Math.PI); cx.stroke(); cx.globalAlpha = 1;
    cx.lineWidth = 2; for (const [an, l] of [[-0.18, 9], [-0.5, 9], [-0.84, 7.5]]) { const px = Math.cos(an) * rx, py = Math.sin(an) * ry; cx.beginPath(); cx.moveTo(s * px, py); cx.quadraticCurveTo(s * (px + l * 0.7), py - l * 0.15, s * (px + l), py - l * 0.62); cx.stroke(); }
  }
  cx.restore();
}
function drawFace(m, t, seed) {
  for (const s of [-1, 1]) {
    const bx = s * (47 + 3 * m.puff), r = 22 + 5 * m.puff, g = cx.createRadialGradient(bx, 27, 1, bx, 27, r); g.addColorStop(0, `rgba(244,96,96,${0.62 * m.blush})`); g.addColorStop(0.55, `rgba(246,120,116,${0.32 * m.blush})`); g.addColorStop(1, 'rgba(246,130,125,0)');
    cx.save(); cx.translate(0, 27 * 0.3); cx.scale(1, 0.72); cx.fillStyle = g; ell(bx, 27, r, r); cx.fill(); cx.restore();
    if (m.puff > 0.3) { cx.globalAlpha = 0.5 * m.puff; cx.fillStyle = '#fff'; ell(bx - 5, 19, 4, 2.4); cx.fill(); cx.globalAlpha = 1; }
    brow(s, m); eye(s, m);
  }
  // mouth
  const w = m.mw, h = Math.max(0, m.mh), sm = m.sm, y = 40, wb = m.wob * 0.9 * Math.sin(t * 31 + seed);
  cx.lineCap = 'round'; cx.lineJoin = 'round';
  if (h > 1.5) {
    const p = new Path2D(); p.moveTo(-w, y - sm * 0.55 + wb); p.quadraticCurveTo(0, y + sm * 0.45 - (sm < 1 ? h * 0.9 : 0), w, y - sm * 0.55 - wb); p.bezierCurveTo(w * 0.86, y + sm * 0.4 + h * 1.25, -w * 0.86, y + sm * 0.4 + h * 1.25, -w, y - sm * 0.55 + wb);
    cx.fillStyle = '#571419'; cx.fill(p); cx.save(); cx.clip(p); cx.fillStyle = '#ee6d6a'; ell(0, y + sm * 0.4 + h * 1.02, w * 0.72, h * 0.52); cx.fill(); cx.restore(); cx.strokeStyle = '#4a1c14'; cx.lineWidth = 2.6; cx.stroke(p);
  } else {
    cx.strokeStyle = '#5a2519'; cx.lineWidth = 3.6; cx.beginPath(); cx.moveTo(-w, y - sm * 0.6 + wb); cx.quadraticCurveTo(0, y + sm * 1.15, w, y - sm * 0.6 - wb); cx.stroke();
    if (sm > 3) { cx.globalAlpha = 0.5; cx.strokeStyle = '#f0837c'; cx.lineWidth = 3; cx.beginPath(); cx.moveTo(-w * 0.5, y + sm * 0.5 + 2.6); cx.quadraticCurveTo(0, y + sm * 0.95 + 2.6, w * 0.5, y + sm * 0.5 + 2.6); cx.stroke(); cx.globalAlpha = 1; }
  }
  // tears
  if (m.tear > 0.05) for (const s of [-1, 1]) {
    const v = ((t * 0.75 + seed * 0.31 + (s > 0 ? 0.45 : 0)) % 1), yy = 20 + 62 * v * v, r = 6.2 * m.tear * Math.min(1, v * 6) * (1 - ss(0.85, 1, v));
    cx.fillStyle = 'rgba(190,228,255,.8)'; ell(s * 32, 17, 11 * m.tear, 3.4); cx.fill(); if (r < 0.4) continue;
    cx.save(); cx.translate(s * 36, yy); const g = cx.createLinearGradient(-r, -r, r, r); g.addColorStop(0, 'rgba(235,248,255,.95)'); g.addColorStop(1, 'rgba(96,172,232,.9)');
    cx.beginPath(); cx.moveTo(0, -r * 1.9); cx.bezierCurveTo(r * 0.5, -r * 0.9, r, -r * 0.4, r, r * 0.2); cx.arc(0, r * 0.2, r, 0, Math.PI); cx.bezierCurveTo(-r, -r * 0.4, -r * 0.5, -r * 0.9, 0, -r * 1.9); cx.fillStyle = g; cx.fill(); cx.strokeStyle = 'rgba(70,130,190,.45)'; cx.lineWidth = 1; cx.stroke();
    cx.fillStyle = '#fff'; ell(-r * 0.35, 0, r * 0.22, r * 0.34); cx.fill(); cx.restore();
  }
}

// ---------- elastic chain ----------
const rubber = (path, w, k = 1) => { // shaded like the glossy elastic in the photo
  cx.lineCap = 'round'; cx.lineJoin = 'round'; cx.save(); cx.shadowColor = 'rgba(70,10,30,.55)'; cx.shadowBlur = 8; cx.shadowOffsetY = 5; cx.strokeStyle = '#b13468'; cx.lineWidth = w; cx.stroke(path); cx.restore();
  cx.strokeStyle = '#ec5f98'; cx.lineWidth = w * 0.74; cx.stroke(path); cx.save(); cx.translate(0, -w * 0.13); cx.strokeStyle = '#fb8db8'; cx.lineWidth = w * 0.36; cx.stroke(path); cx.translate(0, -w * 0.07); cx.globalAlpha = 0.75 * k; cx.strokeStyle = '#ffd9e8'; cx.lineWidth = w * 0.12; cx.stroke(path); cx.restore();
};
const LOCK = T.map((_, i) => 4.75 + i * 0.2); // the tool seats one ring every 0.2 s

// ---------- captions ----------
const CAP = [[0, 'Itna bada gap!', 'Such a big gap!'], [2, 'Ye gulabi chain?', 'This pink chain?'], [4, 'Chain lag gayi!', 'Chain is on!'], [7, 'Kheench rahi hai...', "It's pulling..."], [11, 'Gap kam ho raha hai!', 'Gap is closing!'], [15, 'Bas thoda sa aur...', 'Almost there...'], [19, 'Gap gayab!', 'Gap gone!'], [23, 'Perfect smile!', ''], [27, 'Follow @avyukt.clips', '']];
function captions(t) {
  let i = CAP.length - 1; while (t < CAP[i][0]) i--; const [at, hi, en] = CAP[i], u = t - at;
  cx.textBaseline = 'middle'; cx.textAlign = 'center'; cx.lineJoin = 'round';
  const word = (txt, x, y, size, k) => { cx.save(); cx.translate(x, y); cx.scale(k, k); cx.font = `900 ${size}px Poppins`; cx.lineWidth = size * 0.26; cx.strokeStyle = '#000'; cx.strokeText(txt, 0, 0); cx.fillStyle = '#fff'; cx.fillText(txt, 0, 0); cx.restore(); };
  let size = 104; const ws = hi.split(' '); let w; for (;;) { cx.font = `900 ${size}px Poppins`; w = ws.map((q) => cx.measureText(q).width); if (w.reduce((a, b) => a + b, 0) + size * 0.27 * (ws.length - 1) <= 980) break; size -= 2; }
  const sp = size * 0.27; let x = W / 2 - (w.reduce((a, b) => a + b, 0) + sp * (ws.length - 1)) / 2;
  const breathe = 1 + 0.012 * Math.sin(t * 5);
  ws.forEach((q, j) => { const k = pop(u - 0.07 * j + 0.03, 0.34); if (k > 0.02) word(q, x + w[j] / 2, 1392, size, k * breathe); x += w[j] + sp; });
  if (en) { const k = pop(u - 0.25, 0.34); if (k > 0.02) word(en, W / 2, 1492, 60, k); }
}

// ---------- choreography ----------
// Half of the extra gap, in photo pixels. Negative closes the sliver left in the photo.
const gapAt = (t) => { const pull = (a, b, g0, g1, n) => { const k = clamp((t - a) / (b - a)) * n, i = Math.floor(k); return lerp(g0, g1, (Math.min(n, i + ss(0.05, 0.6, k - i))) / n); };
  if (t < 7.2) return 43; if (t < 11) return pull(7.2, 11, 43, 24, 5); if (t < 15) return pull(11, 15, 24, 17, 2); if (t < 17.5) return pull(15, 17.5, 17, 5.5, 4); if (t < 17.95) return 5.5; return lerp(5.5, -3.2, clamp(pop(t - 17.95, 0.3), 0, 1.15)); };
const BEATS = [0, 2, 4, 7, 11, 15, 17.95, 19, 23, 27, 30];
function act(b, t, i) { // expression and body of tooth i during beat b
  const front = i === L || i === R, sd = i === L ? 1 : i === R ? -1 : 0, u = t - BEATS[b], bob = (f, a) => a * Math.sin(t * f + i * 0.9);
  const to = front ? sd : i < L ? 1 : -1; let m, y = { lean: bob(2.2, 1.6), lift: bob(3.1, 2), sq: 0, warm: 0 };
  switch (b) {
    case 0: m = front ? mood('sad', { lx: sd * 0.9, ly: 0.15 }) : mood('sad', { tear: 0, lx: to * 0.9, mw: 11 }); y.lean -= front ? sd * 4 : 0; y.lift -= 4; break;
    case 1: m = mood('look', { lx: front ? 0 : to * 0.6 }); y.lift += 9 * pop(u - 0.05 * Math.abs(i - 4.5), 0.5); break;
    case 2: { const near = 1 - clamp(Math.abs(t - LOCK[i] - 0.05) / 0.22), done = t > LOCK[i] + 0.3; m = near > 0.15 ? mood('wince') : done ? mood('fear', { eye: 1, lx: to * 0.3 }) : mood('fear', { lx: t < 4.6 ? 0.7 : clamp((LOCK[i] - t) * -3, -1, 1), ly: 0.4 }); y.lean += 1.6 * Math.sin(t * 58 + i) ; y.lift -= 8 * near; y.sq = 0.05 * near; break; }
    case 3: { const tug = Math.abs(Math.sin((t - 7.2) / 3.8 * 5 * Math.PI)); m = front ? mood(tug > 0.8 && i === R ? 'wince' : 'strain', { lx: sd * 0.7, puff: 0.5 + 0.7 * tug }) : mood('fear', { tear: 0, lx: to * 0.9, mh: 6 }); y.lean += front ? sd * (7 + 6 * tug) + 1.4 * Math.sin(t * 62) : to * 2; y.lift -= front ? 7 * tug : 0; y.sq = front ? 0.055 * tug : 0; y.warm = front ? tug : 0; break; }
    case 4: m = front ? mood('hope', { lx: sd * (u % 2 < 1.4 ? 0.95 : 0.1), blush: 1.2 + 0.25 * Math.sin(t * 4) }) : mood('smile', { lx: to * 0.8 }); y.lean += sd * 5; y.lift += 3 * Math.abs(Math.sin(t * 4)); break;
    case 5: { const k = ss(15, 17.5, t); m = front ? (t > 17.45 ? mood('wince', { wob: 3 }) : mood('hold', { lx: sd * 0.95, eye: 1.05 + 0.15 * k, puff: k })) : mood('look', { ly: 0.1, lx: to * 0.95, mh: 6 }); y.lean += front ? sd * 8 * k + (1 + 3 * k) * Math.sin(t * 66 + i) : 0; y.sq = front ? 0.05 * k : 0; y.warm = k * 0.8 * (front ? 1 : 0); break; }
    case 6: m = front ? mood('grin', { eye: 1.22, lx: sd * 0.9, mw: 17, mh: 19, sm: 3 }) : mood('grin', { lx: to * 0.8 }); y.sq = front ? 0.09 * Math.sin(u * 22) * Math.exp(-4 * u) : 0; y.lift += 14 * Math.exp(-3 * u) * Math.abs(Math.sin(u * 11)); break;
    case 7: m = mood('joy', front ? {} : { happy: Math.sin(t * 1.7 + i) > 0 ? 1 : 0 }); y.lean += sd * 6 + 3 * Math.sin(t * 5.4); y.lift += (front ? 9 : 13) * Math.abs(Math.sin(t * 6.4 + (front ? 0 : i * 0.7))); y.sq = front ? 0.025 * Math.sin(t * 12.8) : 0; y.warm = front ? 0.4 : 0; break;
    case 8: { const w = Math.exp(-(((t - 23.35 - i * 0.17) / 0.16) ** 2)) + Math.exp(-(((t - 25.2 - i * 0.12) / 0.15) ** 2)); m = w > 0.35 ? mood('joy') : mood('grin', { ly: -0.1 }); y.lift += 26 * w; y.sq = -0.04 * w; break; }
    default: m = (i === L && u > 0.7 && u < 1.5) || (i === R && u > 1.7 && u < 2.3) ? mood('joy') : mood(u > 2.5 ? 'smile' : 'grin', { ly: front && u < 2.3 ? -0.55 : 0 }); y.lift += 7 * Math.abs(Math.sin(t * 5 + i * 0.6)) * (1 - ss(2.4, 3, u));
  }
  return { m, y };
}
const flags = ['happy', 'squeeze'];
function actor(t, i) {
  let b = 0; while (b < 9 && t >= BEATS[b + 1]) b++; const cur = act(b, t, i), k = b ? ss(0, 0.22, t - BEATS[b]) : 1;
  if (k < 1) { const pr = act(b - 1, t, i); const m = mix(pr.m, cur.m, k); for (const f of flags) m[f] = k < 0.4 ? pr.m[f] : cur.m[f]; cur.m = m; cur.y = mix(pr.y, cur.y, k); }
  const per = 1.7, n = Math.floor(t / per), at = (n + 0.2 + 0.6 * rand(n * 7 + i)) * per; cur.m.eye *= 1 - 0.95 * Math.max(0, 1 - Math.abs(t - at) / 0.075); return cur;
}
const camera = (t) => {
  const z = keys(t, [[0, 1.5], [0.35, 1.86], [1.9, 1.98], [2.25, 1.5], [4, 1.56], [4.5, 1.3], [6.7, 1.36], [7.2, 1.62], [11, 1.92], [11.4, 1.66], [15, 1.78], [17.8, 2.3], [18.05, 1.75], [19, 1.8], [19.18, 2.02], [19.6, 1.72], [22.8, 1.84], [23.5, 1.0], [26.8, 1.04], [27.3, 1.42], [30, 1.5]]);
  const x = keys(t, [[0, 645], [4, 645], [4.6, 500], [6.6, 760], [7.2, 645], [22.9, 645], [23.5, 592], [26.8, 592], [27.3, 645]]);
  const y = keys(t, [[0, 1120], [2, 1120], [2.3, 1050], [4, 1050], [4.5, 1105], [7.2, 1125], [17.8, 1115], [22.8, 1110], [23.5, 1080], [26.8, 1080], [27.3, 1075]]);
  const hit = (a, k) => t > a ? k * Math.exp(-9 * (t - a)) : 0, sh = hit(0.05, 5) + hit(17.95, 9) + hit(19, 6) + (t > 17.4 && t < 17.95 ? 1.6 : 0);
  return { x: x + sh * Math.sin(t * 97) + 3 * Math.sin(t * 0.9), y: y + sh * Math.cos(t * 83) + 3 * Math.sin(t * 1.3), z, r: 0.012 * Math.sin(t * 0.8) + 0.0008 * sh * Math.sin(t * 71) };
};

function renderAt(t) {
  const G = gapAt(t), C = camera(t), A = T.map((_, i) => actor(t, i)), shift = (i) => (i <= L ? -G : G);
  const cr = Math.cos(C.r), sr = Math.sin(C.r);
  const S = (x, y) => { const a = (x - C.x) * C.z, b = (y - C.y) * C.z; return [540 + a * cr - b * sr, 860 + a * sr + b * cr]; };
  // Same displacement as the shader, for things attached to tooth i.
  const D = (i, x, y) => { const q = T[i], a = A[i].y, h = (q.gum - y) / (q.gum - q.top); let v = clamp(h); v = v * v * (3 - 2 * v) * 0.4 + v * 0.6; return [x + shift(i) + a.lean * v + (x - q.x) * a.sq * Math.sin(clamp(h) * Math.PI), y - a.lift * v]; };
  const lock = (i) => clamp((t - LOCK[i]) / 0.08), fl = (i) => (t > LOCK[i] ? Math.exp(-7 * (t - LOCK[i])) : 0);
  gl.viewport(0, 0, W, H);
  gl.uniform4f(U('cam'), C.x, C.y, C.z, 0); gl.uniform1f(U('rot'), C.r); gl.uniform1f(U('gap'), G);
  const sw = t >= 23.3 && t < 25.4 ? lerp(-150, 1350, (t - 23.3) / 1.9) : t >= 27.2 && t < 28.6 ? lerp(-150, 1350, (t - 27.2) / 1.3) : -9999;
  gl.uniform1f(U('sweep'), sw); gl.uniform1f(U('flashAll'), (t > 17.95 ? 0.28 * Math.exp(-11 * (t - 17.95)) : 0)); gl.uniform1f(U('glow'), ss(17.95, 19, t));
  gl.uniform4fv(U('tA'), T.flatMap((q, i) => [q.x + shift(i), q.w, q.top, q.gum])); gl.uniform4fv(U('tB'), A.flatMap(({ y }) => [y.lean, y.lift, y.sq, y.warm])); gl.uniform4fv(U('br'), T.flatMap((q, i) => [q.b[0], q.b[1], lock(i), fl(i)]));
  gl.drawArrays(gl.TRIANGLES, 0, 3);
  cx.setTransform(1, 0, 0, 1, 0, 0); cx.globalAlpha = 1; cx.drawImage(glc, 0, 0);

  // faces
  T.forEach((q, i) => {
    const [x, y] = D(i, ...q.f), [X, Y] = S(x, y), k = q.s * C.z, h = (q.gum - y) / (q.gum - q.top);
    cx.save(); cx.translate(X, Y); cx.rotate(q.a + C.r + A[i].y.lean / (q.gum - q.top) * 0.9); cx.scale(k * q.sx * (1 + A[i].y.sq * 0.8), k * (1 - A[i].y.sq * 0.8)); cx.translate(0, -8); drawFace(A[i].m, t, i); cx.restore();
  });

  // wire across the gap, then the chain
  const B = T.map((q, i) => D(i, ...q.b)), zpath = (pts) => { const p = new Path2D(); pts.forEach(([x, y], i) => { const [X, Y] = S(x, y); i ? p.lineTo(X, Y) : p.moveTo(X, Y); }); return p; };
  if (G > -1) { const p = zpath([[639 - G, 1227.5], [655 + G, 1220.5]]); cx.lineCap = 'butt'; for (const [c, w, o] of [['#343033', 11, 0], ['#777578', 7, -1], ['#cfcfd2', 2.6, -2.2]]) { cx.save(); cx.translate(0, o * C.z); cx.strokeStyle = c; cx.lineWidth = w * C.z; cx.stroke(p); cx.restore(); } }
  if (t >= 2.02) {
    const cur = clamp((t - LOCK[0]) / 0.2, -1, 9), carry = ss(4.05, 4.6, t), rise = pop(t - 2.05, 0.75), free = (i) => {
      const c = i - 4.5, wob = 16 * Math.sin(t * 12 - Math.abs(c) * 0.8) * Math.exp(-2.4 * Math.max(0, t - 2.3)) + 5 * Math.sin(t * 3 + i * 0.5);
      const f = [645 + c * 60 * (0.96 + 0.05 * Math.sin(t * 2.4)), lerp(520, 858, rise) + 2.6 * c * c * -1 + wob + 22]; // floats above the teeth in an arc
      const lead = Math.max(0, i - Math.max(0, cur)), k = Math.min(9, Math.max(0, Math.ceil(cur))), tip = B[k], g = [tip[0] + lead * 47, tip[1] - 8 - 46 * Math.min(lead, 1.2) - lead * 46 + 4 * Math.sin(t * 9 + i)];
      return [lerp(f[0], g[0], carry), lerp(f[1], g[1], carry)];
    };
    const pos = T.map((_, i) => { const a = free(i), k = ss(-0.12, 0, t - LOCK[i]); return [lerp(a[0], B[i][0], k), lerp(a[1], B[i][1], k)]; });
    const rx = T.map((q, i) => lerp(26, i === L || i === R ? 63 : i > 6 ? 38 : 46, clamp((t - LOCK[i] + 0.12) / 0.12)));
    const tight = t > 7 && t < 18 ? Math.sin(t * 80) * 0.9 : 0;
    // links between neighbouring rings
    for (let i = 0; i < 9; i++) {
      const [ax, ay] = pos[i], [bx, by] = pos[i + 1], d = Math.hypot(bx - ax, by - ay) || 1, ux = (bx - ax) / d, uy = (by - ay) / d, a = rx[i] - 1, b = rx[i + 1] - 1; if (d < a + b + 5) continue;
      const m = zpath([[ax + ux * a, ay + uy * a], [(ax + bx) / 2 + ux * (a - b) / 2, (ay + by) / 2 + tight], [bx - ux * b, by - uy * b]]), len = d - a - b; rubber(m, clamp(15 - len * 0.05, 9, 15) * C.z);
    }
    T.forEach((_, i) => {
      if (t > LOCK[i] + 0.08) return; const [X, Y] = S(...pos[i]), p = new Path2D(), beat = Math.exp(-(((t - 2.9 - i * 0.07) / 0.06) ** 2)), k = C.z * (1 + 0.28 * beat);
      p.ellipse(X, Y, rx[i] * k, lerp(24, 22, 0) * k, C.r, 0, 7); rubber(p, 12.5 * C.z, 1 + beat);
    });
  }
  // sparkles
  const star = (x, y, r, a, col = '#ffffff') => { if (r < 0.5 || a < 0.02) return; cx.save(); cx.globalCompositeOperation = 'lighter'; cx.globalAlpha = Math.min(1, a); cx.translate(x, y); const g = cx.createRadialGradient(0, 0, 0, 0, 0, r); g.addColorStop(0, col); g.addColorStop(0.2, col + '88'); g.addColorStop(1, col + '00'); cx.fillStyle = g; ell(0, 0, r, r); cx.fill(); cx.fillStyle = '#fff'; for (const q of [0, 1]) { cx.rotate(q * Math.PI / 2); cx.beginPath(); cx.moveTo(-r * 1.5, 0); cx.quadraticCurveTo(0, r * 0.07, r * 1.5, 0); cx.quadraticCurveTo(0, -r * 0.07, -r * 1.5, 0); cx.fill(); } cx.restore(); };
  const burst = (at, x, y, n, sp, seed, life = 0.9, cols = ['#ffffff', '#ffd1e4', '#ffe9a8']) => { const u = t - at; if (u < 0 || u > life) return; for (let i = 0; i < n; i++) { const a = rand(i + seed) * 6.283, d = sp * (0.3 + 0.7 * rand(i + seed + 40)) * (1 - Math.exp(-4 * u / life)), [X, Y] = S(x + Math.cos(a) * d, y + Math.sin(a) * d + 30 * u * u); star(X, Y, (9 + 16 * rand(i + seed + 80)) * (1 - ss(0.3 * life, life, u)) * 1.25, 1, cols[i % 3]); } };
  burst(2.12, 645, 880, 26, 260, 1); T.forEach((q, i) => burst(LOCK[i], ...B[i], 7, 62, 20 + i * 9, 0.45)); burst(11.05, 645, 1000, 10, 110, 130); burst(17.95, 645, 1080, 40, 300, 160, 1.0);
  if (t > 11 && t < 15) for (let i = 0; i < 3; i++) { const v = (t * 0.55 + i / 3) % 1, [X, Y] = S(645 + 26 * Math.sin(i * 2.4 + t * 2), 960 - 90 * v); star(X, Y, 15 * Math.sin(v * Math.PI), 0.9, '#ffd1e4'); }
  if (sw > -200) for (let i = 0; i < 10; i++) { const q = T[i], u = (sw - q.x) / 170; if (u > 0 && u < 1) { const [X, Y] = S(...D(i, q.x + q.w * 0.35, q.top + 38)); star(X, Y, 44 * Math.sin(u * Math.PI), 1); } }

  // dentist's instrument, tip on the ring being seated
  if (t > 4.05 && t < 7.05) {
    const c = clamp((t - LOCK[0]) / 0.2 + 0.4, 0, 9), i = Math.min(8, Math.floor(c)), f = ss(0.35, 0.95, c - i), go = ss(6.72, 7.05, t), en = 1 - ss(4.05, 4.6, t);
    const [X, Y] = S(lerp(B[i][0], B[i + 1][0], f) + 12 + 460 * (go + en), lerp(B[i][1], B[i + 1][1], f) - 26 * Math.sin(f * Math.PI) + 330 * (go + en) - 4), k = C.z * 0.92;
    cx.save(); cx.translate(X, Y); cx.rotate(0.78 + 0.03 * Math.sin(t * 9)); cx.scale(k, k); cx.shadowColor = 'rgba(20,5,10,.5)'; cx.shadowBlur = 22; cx.shadowOffsetX = 10; cx.shadowOffsetY = 18;
    const steel = (y0, y1) => { const g = cx.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, '#5d6167'); g.addColorStop(0.18, '#f4f6f8'); g.addColorStop(0.42, '#a9afb6'); g.addColorStop(0.62, '#6d737a'); g.addColorStop(0.85, '#d5dade'); g.addColorStop(1, '#4b4f55'); return g; };
    const poly = (pts, y0, y1) => { cx.beginPath(); pts.forEach((q, j) => (q.length === 2 ? (j ? cx.lineTo(...q) : cx.moveTo(...q)) : cx.bezierCurveTo(...q))); cx.closePath(); cx.fillStyle = steel(y0, y1); cx.fill(); };
    for (const s of [1, -1]) { // handles: rounded steel bars
      const bar = new Path2D(); bar.moveTo(150, 26 * s); bar.bezierCurveTo(240, 62 * s, 340, 92 * s, 2400, 330 * s); cx.lineCap = 'round';
      cx.strokeStyle = '#4b4f55'; cx.lineWidth = 36; cx.stroke(bar); cx.save(); cx.shadowColor = 'transparent';
      for (const [c, w, o] of [['#7d838a', 30, 0], ['#a9afb6', 20, -2], ['#d9dde1', 10, -5], ['#ffffff', 3.5, -7]]) { cx.save(); cx.translate(0, o); cx.strokeStyle = c; cx.lineWidth = w; cx.stroke(bar); cx.restore(); } cx.restore();
    }
    poly([[0, 1], [50, 2, 80, 14, 160, 34], [180, 6], [110, 0, 60, -2, 0, -1]], -2, 34); poly([[0, -2], [50, -4, 80, -16, 160, -34], [180, -4], [110, 0, 60, 2, 0, 1]], -34, 2);
    cx.shadowColor = 'transparent'; const j = cx.createRadialGradient(156, -8, 3, 164, 0, 40); j.addColorStop(0, '#fff'); j.addColorStop(0.4, '#b9bfc5'); j.addColorStop(1, '#565b61'); ell(166, 0, 38, 38); cx.fillStyle = j; cx.fill(); ell(166, 0, 13, 13); cx.fillStyle = '#7b8188'; cx.fill(); cx.strokeStyle = '#3f4348'; cx.lineWidth = 2; cx.stroke(); cx.restore();
  }
  // confetti
  if (t > 19 && t < 23.4) for (let i = 0; i < 110; i++) {
    const u = t - 19 - 0.12 * rand(i + 5), side = i % 2 ? 1 : -1; if (u < 0) continue; const vx = -side * (260 + 620 * rand(i + 11)), vy = -(1100 + 900 * rand(i + 21)), dr = 1.6;
    const x = 540 + side * 600 + vx * (1 - Math.exp(-dr * u)) / dr * 1.35 + 26 * Math.sin(u * 5 + i), y = 1250 + vy * (1 - Math.exp(-dr * u)) / dr + 210 * u * u * 0.72, sp = u * (5 + 8 * rand(i + 31)) + i, c = [['#ff6fa8', '#c23c76'], ['#ffd257', '#c8912a'], ['#ffffff', '#c9ccd6'], ['#74c7ff', '#3a86c0'], ['#8fe3b4', '#4aa577']][i % 5], f = Math.cos(sp);
    cx.save(); cx.translate(x, y); cx.rotate(sp * 0.6); cx.scale(1, Math.max(0.12, Math.abs(f))); cx.globalAlpha = 1 - ss(3.6, 4.3, u); cx.fillStyle = c[f > 0 ? 0 : 1]; cx.beginPath(); cx.roundRect(-11, -8, 22, 16 + 8 * rand(i + 41), 3); cx.fill(); cx.restore();
  }
  // follow button: plus turns into a tick, no lettering
  if (t > 27.15) {
    const k = pop(t - 27.2, 0.5) * (1 + 0.035 * Math.sin(t * 7)), tap = t > 28.4 ? 1 - 0.14 * Math.exp(-(((t - 28.48) / 0.07) ** 2)) : 1, on = ss(28.48, 28.62, t);
    cx.save(); cx.translate(540, 455); cx.scale(k * tap, k * tap); cx.shadowColor = 'rgba(0,0,0,.45)'; cx.shadowBlur = 30; cx.shadowOffsetY = 14; const g = cx.createLinearGradient(0, -75, 0, 75); g.addColorStop(0, on > 0.5 ? '#57d79a' : '#ff7fb1'); g.addColorStop(1, on > 0.5 ? '#25a56c' : '#e23c80'); cx.fillStyle = g; cx.beginPath(); cx.roundRect(-190, -76, 380, 152, 76); cx.fill(); cx.shadowColor = 'transparent';
    cx.strokeStyle = 'rgba(255,255,255,.55)'; cx.lineWidth = 5; cx.stroke(); cx.fillStyle = '#fff'; ell(-72, -22, 25, 25); cx.fill(); cx.beginPath(); cx.ellipse(-72, 48, 46, 38, 0, Math.PI, 0); cx.fill();
    cx.strokeStyle = '#fff'; cx.lineWidth = 16; cx.lineCap = 'round'; cx.lineJoin = 'round'; cx.beginPath(); if (on < 0.5) { cx.moveTo(38, 0); cx.lineTo(112, 0); cx.moveTo(75, -37); cx.lineTo(75, 37); } else { cx.moveTo(38, 4); cx.lineTo(64, 30); cx.lineTo(114, -28); } cx.stroke(); cx.restore();
    const u = t - 28.5; if (u > 0 && u < 0.7) for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283; star(540 + Math.cos(a) * (190 + 150 * u), 455 + Math.sin(a) * (90 + 130 * u), 20 * (1 - u / 0.7), 1, '#ffe9a8'); }
  }
  captions(t);
}
window.frame = (t) => { renderAt(t); return out.toDataURL('image/jpeg', 0.96); };
Promise.all([load(0, 'bare'), load(1, 'chain'), document.fonts.load('900 100px Poppins')]).then(() => { window.ready = true; });
