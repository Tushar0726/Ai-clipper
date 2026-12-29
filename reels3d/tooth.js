import { THREE, mesh, solid, net, smin, cap, rbox, cl, ss, mix } from '/engine.js';
const { sin, cos, exp, abs, max, min, hypot, PI } = Math;
/* ---------- the molar: one distance function for the mesh, the same layers in GLSL for colour ---------- */
const ROOTS = [[[-.42, .1, .1], [-.66, -1.1, .12], [-.5, -2.35, .05]], [[.42, .1, .1], [.66, -1.1, .12], [.52, -2.3, .05]], [[0, .1, -.4], [.02, -1.2, -.62], [0, -2.1, -.5]]];
export function tooth(x, y, z) {
  let d = rbox(x * (1 - .1 * (y - .7)), (y - .62), z * (1 - .08 * (y - .7)), .52, .2, .44, .46);
  for (const a of [-1, 1]) for (const b of [-1, 1]) d = smin(d, hypot(x - a * .5, (y - 1.08) * 1.05, z - b * .42) - .34, .24);
  const w = ss(.85, 1.25, y); if (w > 0) d += w * (.15 * exp(-55 * (x + .07 * sin(6 * z)) ** 2) + .13 * exp(-55 * (z + .06 * sin(5 * x)) ** 2) + .1 * exp(-4 * (x * x + z * z)));
  let r = 9; for (const [a, b, c] of ROOTS) r = min(r, smin(cap(x, y, z, a, b, .42, .29), cap(x, y, z, b, c, .29, .1), .08));
  return smin(d, r, .32);
}
const CAV = (x, y, z, g) => { // decay: pinhole in enamel, wide tunnel in dentin
  if (g <= 0) return 9; const dep = mix(1.3, .52, g), n = .035 * sin(13 * x + 4 * y) * sin(11 * y) + .03 * sin(17 * z + 9 * x);
  let d = cap(x, y, z, [.06, 1.5, .02], [.06, max(dep, .98), .02], .05 + .07 * g, .06 + .06 * g);
  if (g > .22) { const k = ss(.22, 1, g); d = smin(d, cap(x, y, z, [.06, .92, .02], [.1, mix(.9, .55, k), .02], .1 + .3 * k, .06 + .16 * k), .1); } return d + n;
};
const LAY = `uniform float uCut,uG,uPain,uNumb,uSpot,uFH,uTH,uRed;uniform float uT;
float capg(vec3 p,vec3 a,vec3 b,float r0,float r1){vec3 d=b-a;float t=clamp(dot(p-a,d)/dot(d,d),0.,1.);return length(p-a-d*t)-mix(r0,r1,t);}
float smn(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
float crownIn(vec3 p){vec3 q=abs(vec3(p.x*(1.-.1*(p.y-.7)),p.y-.62,p.z*(1.-.08*(p.y-.7))))-vec3(.52,.2,.44);float d=length(max(q,0.))+min(0.,max(q.x,max(q.y,q.z)))-.46;
 vec3 c=vec3(abs(p.x)-.5,(p.y-1.08)*1.05,abs(p.z)-.42);return smn(d,length(c)-.34,.24);}
float pulp(vec3 p){vec3 q=abs(p-vec3(0.,.42,.0))-vec3(.3,.08,.26);float d=length(max(q,0.))+min(0.,max(q.x,max(q.y,q.z)))-.1;
 d=smn(d,length(p-vec3(.34,.62,0.))-.09,.2);d=smn(d,length(p-vec3(-.34,.62,0.))-.09,.2);
 d=smn(d,min(capg(p,vec3(-.32,.35,.06),vec3(-.62,-1.1,.02),.12,.06),capg(p,vec3(-.62,-1.1,.02),vec3(-.5,-2.25,.02),.06,.025)),.1);
 return smn(d,min(capg(p,vec3(.32,.35,.06),vec3(.62,-1.1,.02),.12,.06),capg(p,vec3(.62,-1.1,.02),vec3(.52,-2.2,.02),.06,.025)),.1);}
float cavd(vec3 p){float dep=mix(1.3,.52,uG);float d=capg(p,vec3(.06,1.5,.02),vec3(.06,max(dep,.98),.02),.05+.07*uG,.06+.06*uG);if(uG>.22){float k=smoothstep(.22,1.,uG);d=smn(d,capg(p,vec3(.06,.92,.02),vec3(.1,mix(.9,.55,k),.02),.1+.3*k,.06+.16*k),.1);}return d;}`;
const BODY = `vec3 p=P;float n=fbm(p*5.),f=vn(p*14.);float ci=crownIn(p);bool cut=uCut<1.2&&p.z>uCut-.03;
 vec3 en=mix(vec3(.95,.86,.70),vec3(.99,.96,.88),smoothstep(.3,1.1,p.y))*(.94+.1*n);vec3 ce=mix(vec3(.80,.66,.44),vec3(.70,.54,.33),n);
 C=mix(ce,en,smoothstep(.0,.26,p.y+.06*n));RO=mix(.5,.17,smoothstep(.0,.26,p.y));B=.004*f*(1.-smoothstep(0.,.3,p.y));
 float fis=smoothstep(.95,1.2,p.y)*(exp(-300.*pow(p.x+.07*sin(6.*p.z),2.))+exp(-300.*pow(p.z+.06*sin(5.*p.x),2.)));C=mix(C,vec3(.42,.26,.13),.35*clamp(fis,0.,1.));
 if(cut){float t=.27*smoothstep(-.02,.5,p.y);float isE=1.-smoothstep(-.012,.012,-ci-t);isE*=step(.0,p.y);
  vec3 de=mix(vec3(.86,.64,.34),vec3(.93,.76,.48),n);de*=.9+.16*sin(atan(p.x,p.y-.4)*95.+n*6.)*smoothstep(2.4,.2,length(p.xy-vec2(0.,.4)));
  C=mix(de,vec3(.93,.92,.88)*(.93+.1*f),isE);C=mix(C,vec3(.7,.5,.28),.5*(1.-smoothstep(.0,.02,abs(-ci-t)))*step(0.,p.y));RO=mix(.45,.22,isE);B=.006*f;
  float pu=pulp(p);float inP=1.-smoothstep(-.012,.012,pu);float ves=smoothstep(.56,.66,fbm(p*vec3(9.,3.5,9.)+3.));float beat=.6+.4*sin(uT*9.);
  vec3 pc=mix(vec3(.72,.13,.13),vec3(.95,.42,.36),n);pc=mix(pc,vec3(.4,.02,.05),ves);pc=mix(pc,vec3(.42,.52,.72),uNumb*.8);
  C=mix(C,pc,inP);RO=mix(RO,.22,inP);B+=inP*.012*f;E+=inP*vec3(1.,.14,.05)*(uPain*(.8*beat+.3)*(.35+pow(max(0.,sin(p.y*5.+uT*11.)),3.)))*(1.-uNumb);E+=exp(-max(pu,0.)*9.)*vec3(.7,.06,.02)*uPain*beat*.5*(1.-uNumb);E+=inP*vec3(.05,.42,1.)*uNumb*(.75+.25*sin(uT*3.+p.y*4.));E+=exp(-max(pu,0.)*11.)*vec3(.02,.18,.5)*uNumb;}
 if(uG>0.){float cd=cavd(p)+.035*(n-.5);float w=float(cut);float k1=1.-smoothstep(mix(.035,.075,w),mix(.05,.09,w),cd),k2=1.-smoothstep(mix(.07,.15,w),mix(.085,.165,w),cd);C=mix(C,vec3(.50,.27,.09),k2*.85);C=mix(C,mix(vec3(.045,.018,.012),vec3(.20,.085,.03),smoothstep(.45,.6,f)),k1);RO=mix(RO,.85,k2);CC=1.-k2;B+=k1*.03*f;}
 if(uFH>0.){float q=length(vec3(p.x,(p.y-.66)*1.05,(p.z-.98)*.75))-uFH-.04*sin(9.*p.x+2.)*sin(8.*p.y)-.03*sin(14.*p.x+5.*p.y);float k1=1.-smoothstep(.012,.03,q),k2=1.-smoothstep(.07,.085,q);C=mix(C,vec3(.52,.29,.10),k2);C=mix(C,mix(vec3(.05,.02,.012),vec3(.22,.09,.03),smoothstep(.45,.6,f)),k1);RO=mix(RO,.85,k2);CC=1.-k2;B+=k1*.03*f;}
 if(uTH>0.){float q=length((p-vec3(.06,1.12,.02))*vec3(1.,.62,1.05))-uTH-.05*sin(9.*p.x+2.)*sin(8.*p.z)-.04*sin(14.*p.x+5.*p.y)-.05*(n-.5);float k1=1.-smoothstep(.0,.05,q),k2=1.-smoothstep(.05,.17,q);C=mix(C,vec3(.55,.33,.14),k2*.8);C=mix(C,mix(vec3(.035,.014,.008),vec3(.24,.11,.04),smoothstep(.4,.65,f)*smoothstep(.3,1.1,p.y)),k1);RO=mix(RO,.8,k2);CC*=1.-.8*k2;B+=k1*.035*f+k2*.01*n;}
 if(uSpot>0.){float sd=length((p-vec3(0.,.66,.95))*vec3(1.,1.15,.4))+.09*(vn(p*7.)-.5);float R0=.40*uSpot;float sp=(1.-smoothstep(R0-.008,R0+.008,sd));float ring=(1.-smoothstep(R0+.03,R0+.045,sd))-sp;C=mix(C,vec3(1.),sp);C=mix(C,vec3(.62,.44,.24),ring);RO=mix(RO,.9,sp);CC=1.-sp;E+=vec3(.22,.24,.26)*sp;}
 C=mix(C,vec3(1.,.10,.07),uRed*.72);E+=vec3(1.,.04,.02)*uRed*(.45+.25*sin(uT*6.));`;
export const U = o => ({ uCut: { value: 9 }, uG: { value: 0 }, uPain: { value: 0 }, uNumb: { value: 0 }, uSpot: { value: 0 }, uFH: { value: 0 }, uTH: { value: 0 }, uRed: { value: 0 }, uT: { value: 0 }, ...o });
export const toothMat = u => solid({ clearcoat: .7, clearcoatRoughness: .12, side: 2 }, u, LAY, BODY);
const cache = new Map();
export function toothGeo(cut, g, st = .042, fh = 0, th = 0) {
  const k = [cut.toFixed(2), g.toFixed(2), st, fh, th].join(); if (cache.has(k)) return cache.get(k); cut = +cut.toFixed(2); g = +g.toFixed(2);
  const f = (x, y, z) => { let d = tooth(x, y, z); if (cut < 1.2) d = max(d, z - cut); if (fh) d = max(d, -(hypot(x, (y - .66) * 1.05, (z - .98) * .75) - fh - .04 * sin(9 * x + 2) * sin(8 * y) - .03 * sin(14 * x + 5 * y))); if (th) d = max(d, -(hypot(x - .06, (y - 1.12) * .62, (z - .02) * 1.05) - th - .05 * sin(9 * x + 2) * sin(8 * z) - .04 * sin(14 * x + 5 * y))); return g > 0 ? max(d, -CAV(x, y, z, g)) : d; };
  const G = net(f, [-1.25, -2.65, -1.25], [1.25, 1.65, min(1.25, cut + .12)], st); cache.set(k, G); if (cache.size > 90) { const o = cache.keys().next().value; cache.get(o).dispose(); cache.delete(o); } return G;
}
/* jaw: gum skin over spongy bone, sockets carved out, cut flush with the tooth */
export const gumMat = u => solid({ clearcoat: .8, clearcoatRoughness: .2, roughness: .35, side: 2 }, u, 'uniform float uCut,uPain,uT;', `float n=fbm(P*4.),f=fbm(P*17.);n=mix(n,vn(P*3.),.6);C=mix(vec3(.74,.22,.27),vec3(.95,.44,.42),n)*(1.+.07*sin(uT*5.+P.x*2.));RO=.34;B=.004*f;
 if(P.z>uCut-.03){float top=-.0+.13*cos(P.x*2.92)-P.y;float sk=smoothstep(.24,.27,top+.05*n);float h=vn(P*13.),h2=vn(P*26.+4.);float hole=smoothstep(.52,.6,h*.7+h2*.3);vec3 bo=mix(vec3(.90,.76,.55),vec3(.45,.22,.13),hole);C=mix(vec3(.88,.38,.36),bo,sk);RO=mix(.3,.62,sk);B=mix(.004*f,-.05*hole,sk);}`);
export const gumSDF = cut => (x, y, z) => { const X = ((x + 1.07) % 2.14 + 2.14) % 2.14 - 1.07, top = .0 + .13 * cos(x * 2.92) - .22 * (z * z) * .5; return max(max(rbox(x, y + 2.9, z, 9, 2.48, .72, .42), y - top), z - cut, -(tooth(X, y, z) - .03)); };
let jawCut = null, jawFull = null;
const jaw = cut => cut < 1 ? (jawCut ??= net(gumSDF(0), [-3.4, -4.4, -1.25], [3.4, .3, .12], .06)) : (jawFull ??= net(gumSDF(9), [-4.6, -4.4, -1.25], [4.6, .3, 1.3], .075));
export function mouth(s, cut) { // centre tooth + neighbours + gum
  const uM = U(), uN = U({ uCut: { value: cut < 1 ? 0 : 9 } }), g = new THREE.Group(); s.add(g); const t = mesh(new THREE.BufferGeometry(), toothMat(uM), g), nm = toothMat(uN), ng = toothGeo(cut < 1 ? 0 : 9, 0, .05);
  for (const x of [-2.14, 2.14, -4.28, 4.28]) mesh(ng, nm, g).position.x = x; const uJ = { uCut: { value: cut < 1 ? 0 : 9 }, uPain: { value: 0 }, uT: { value: 0 } }; mesh(jaw(cut), gumMat(uJ), g);
  return { g, uM, uN, uJ, set(c, gg) { t.geometry = toothGeo(c, gg); uM.uCut.value = c; uM.uG.value = +gg.toFixed(2); } };
}
