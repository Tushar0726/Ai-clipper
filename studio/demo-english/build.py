"""Builds index.html for the English Lindisfarne demo from map.json and lines.json."""
import json, pathlib

here = pathlib.Path(__file__).parent
m = json.loads((here / "map.json").read_text())
_meta = json.loads((here / "lines.json").read_text())
lines = _meta["lines"]
PH = [x["start"] for x in _meta["phrases"]]
P = m["points"]
TOTAL = _meta["total"]
# scene boundaries
S2, S3, S4 = 12.2, 22.0, 31.1

land = "\n".join(
    f'<path class="land {"hl" if p["id"] in ("uk","ie") else ""} {"norse" if p["id"] in ("no","dk","se") else ""}" d="{p["d"]}"/>'
    for p in m["paths"]
)

def map_svg(sid):
    return f'''<svg id="{sid}" class="map" viewBox="0 0 1920 1080" width="1920" height="1080">
  <defs>
    <radialGradient id="{sid}-sea" cx="50%" cy="45%" r="75%">
      <stop offset="0" stop-color="#d9c49a"/><stop offset="1" stop-color="#a88c5f"/>
    </radialGradient>
  </defs>
  <rect width="1920" height="1080" fill="url(#{sid}-sea)"/>
  <g class="grid" stroke="#7a6040" stroke-opacity=".18" stroke-width="1">
    {''.join(f'<line x1="{x}" y1="0" x2="{x}" y2="1080"/>' for x in range(0,1921,160))}
    {''.join(f'<line x1="0" y1="{y}" x2="1920" y2="{y}"/>' for y in range(0,1081,160))}
  </g>
  <g class="lands">{land}</g>
</svg>'''

# Longship silhouette, drawn facing left, about 420 px long.
ship = '''<g class="ship">
  <path d="M0 60 Q60 110 210 112 Q360 110 420 60 Q400 52 395 40 Q370 92 210 94 Q60 92 25 40 Q20 52 0 60Z" fill="#120d0a"/>
  <path d="M25 40 Q10 10 -8 -6 Q-20 -14 -12 4 Q-2 6 2 14 Q14 26 18 44Z" fill="#120d0a"/>
  <path d="M395 40 Q410 12 428 0 Q436 -4 432 8 Q420 22 414 50Z" fill="#120d0a"/>
  <rect x="205" y="-150" width="8" height="215" fill="#120d0a"/>
  <path d="M110 -140 L310 -140 Q320 -40 300 30 L120 30 Q100 -40 110 -140Z" fill="#3a1410"/>
  <path d="M150 -140 L170 -140 L165 30 L145 30Z M250 -140 L270 -140 L275 30 L255 30Z" fill="#8a2a1c" opacity=".9"/>
  <g fill="#2a1d14" stroke="#120d0a" stroke-width="3">
    <circle cx="80" cy="78" r="13"/><circle cx="125" cy="84" r="13"/><circle cx="170" cy="86" r="13"/>
    <circle cx="250" cy="86" r="13"/><circle cx="295" cy="84" r="13"/><circle cx="340" cy="78" r="13"/>
  </g>
</g>'''

def ship_div(sid, x, y, sc):
    # Ship origin (0,0) in ship units sits at screen (x, y); viewBox starts at (-20,-160).
    return (f'<div id="{sid}" style="position:absolute; left:{x - 20*sc:.0f}px; top:{y - 160*sc:.0f}px;">'
            f'<svg width="{460*sc:.0f}" height="{290*sc:.0f}" viewBox="-20 -160 460 290">{ship}</svg></div>')

def wave(cls, y, amp, color, op):
    pts = " ".join(f"Q{x+60},{y-amp if (x//120)%2==0 else y+amp} {x+120},{y}" for x in range(0, 3840, 120))
    return f'<path class="{cls}" d="M0,{y} {pts} L3840,1080 L0,1080Z" fill="{color}" opacity="{op}"/>'

def arrow(i, x1, y1, x2, y2):
    cx, cy = (x1 + x2) / 2 + (y2 - y1) * 0.18, (y1 + y2) / 2 - (x2 - x1) * 0.18
    return f'<path id="ar{i}" class="raid" d="M{x1},{y1} Q{cx:.0f},{cy:.0f} {x2},{y2}" marker-end="url(#head)"/>'

no, dk = P["norway"], P["denmark"]
targets = [P["lindisfarne"], P["york"], P["dublin"], [790, 1040]]
arrows = "".join(
    arrow(i, *(no if i % 2 == 0 else dk), *t) for i, t in enumerate(targets)
) + arrow(9, *no, 330, 250)  # towards Scotland and the isles

caps = "\n".join(
    f'<div id="cap{i}" class="clip cap" data-start="{l["start"]}" data-duration="{round(l["end"]-l["start"]+0.3,2)}" data-track-index="5"><span>{l["text"]}</span></div>'
    for i, l in enumerate(lines)
)
cap_tweens = "\n".join(
    f'tl.from("#cap{i} span", {{opacity:0, y:12, duration:.35}}, {l["start"]});' for i, l in enumerate(lines)
)

lx, ly = P["lindisfarne"]
html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1920, height=1080" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1920px; height:1080px; overflow:hidden; background:#000; }}
body {{ font-family: Georgia, "Times New Roman", serif; }}
.scene {{ position:absolute; inset:0; overflow:hidden; }}
.map {{ position:absolute; inset:0; transform-origin:{lx}px {ly}px; }}
.land {{ fill:#efe0bd; stroke:#5b4128; stroke-width:2.2; }}
.land.hl {{ fill:#f6e9c8; }}
#s4map .land {{ fill:#3b2b22; stroke:#120c09; }}
#s4map .land.norse {{ fill:#5a1c14; }}
#s4map rect:first-of-type {{ fill:#1d1612; }}
.raid {{ opacity:0; fill:none; stroke:#d8402a; stroke-width:7; stroke-linecap:round; }}
.cap {{ position:absolute; left:0; right:0; bottom:70px; text-align:center; }}
.cap span {{ display:inline-block; max-width:1500px; padding:14px 30px; background:rgba(10,7,5,.62);
  color:#f6ead0; font-size:40px; line-height:1.3; border-radius:6px; }}
.label {{ position:absolute; color:#3a2616; font-size:34px; letter-spacing:6px; font-weight:bold; }}
.vignette {{ position:absolute; inset:0; pointer-events:none;
  background:radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,.65) 100%); }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1920" data-height="1080">

  <!-- Scene 1: the map, zoom to Lindisfarne -->
  <div id="s1" class="clip scene" data-start="0" data-duration="{S2+0.1}" data-track-index="0">
    {map_svg("s1map")}
    <svg class="scene" viewBox="0 0 1920 1080" width="1920" height="1080" id="s1marks">
      <circle id="pulse" cx="{lx}" cy="{ly}" r="14" opacity="0" fill="none" stroke="#b3261e" stroke-width="5"/>
      <circle id="dot" cx="{lx}" cy="{ly}" r="10" fill="#b3261e"/>
    </svg>
    <div id="s1label" class="label" style="left:{lx+34}px; top:{ly-62}px;">LINDISFARNE</div>
    <div id="s1title" style="position:absolute; left:120px; top:110px; color:#3a2616;">
      <div style="font-size:44px; letter-spacing:16px; opacity:.75">THE NORTH SEA</div>
      <div style="font-size:150px; font-weight:bold; line-height:1">AD 793</div>
    </div>
  </div>

  <!-- Scene 2: the monastery at dusk -->
  <div id="s2" class="clip scene" data-start="{S2}" data-duration="{round(S3-S2+0.1,2)}" data-track-index="1">
    <svg id="s2art" class="scene" viewBox="0 0 1920 1080" width="1920" height="1080" style="transform-origin:960px 700px">
      <defs>
        <linearGradient id="dusk" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stop-color="#1b2140"/><stop offset=".55" stop-color="#7a4a5a"/><stop offset="1" stop-color="#e59a5c"/>
        </linearGradient>
        <radialGradient id="glow"><stop offset="0" stop-color="#ffd27a"/><stop offset="1" stop-color="#ffd27a" stop-opacity="0"/></radialGradient>
      </defs>
      <rect width="1920" height="1080" fill="url(#dusk)"/>
      <g id="stars" fill="#fff">
        {''.join(f'<circle cx="{(i*397)%1920}" cy="{(i*131)%380+20}" r="{1.5+(i%3)}" opacity=".8"/>' for i in range(40))}
      </g>
      <circle cx="1450" cy="330" r="70" fill="#f6e3b0" opacity=".85"/>
      <path d="M0 820 Q480 700 960 720 Q1440 700 1920 830 L1920 1080 L0 1080Z" fill="#1a1414"/>
      <g fill="#0d0a0a">
        <rect x="700" y="520" width="520" height="220"/>
        <path d="M680 525 L960 380 L1240 525Z"/>
        <rect x="900" y="300" width="120" height="240"/>
        <path d="M885 305 L960 230 L1035 305Z"/>
        <rect x="955" y="150" width="10" height="90"/><rect x="930" y="175" width="60" height="10"/>
      </g>
      <g id="windows" fill="#ffc463">
        <path d="M760 600 a22 22 0 0 1 44 0 v60 h-44Z"/><path d="M860 600 a22 22 0 0 1 44 0 v60 h-44Z"/>
        <path d="M1016 600 a22 22 0 0 1 44 0 v60 h-44Z"/><path d="M1116 600 a22 22 0 0 1 44 0 v60 h-44Z"/>
        <path d="M945 360 a15 15 0 0 1 30 0 v40 h-30Z"/>
      </g>
      <circle id="halo" cx="960" cy="620" r="340" fill="url(#glow)" opacity=".25"/>
      <path d="M0 900 Q600 860 1100 900 T1920 910 L1920 1080 L0 1080Z" fill="#0f1a26" opacity=".9"/>
    </svg>
  </div>

  <!-- Scene 3: ships across the sea -->
  <div id="s3" class="clip scene" data-start="{S3}" data-duration="{round(S4-S3+0.1,2)}" data-track-index="2">
    <svg class="scene" viewBox="0 0 1920 1080" width="1920" height="1080">
      <defs>
        <linearGradient id="storm" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stop-color="#2e3640"/><stop offset=".6" stop-color="#8d969a"/><stop offset="1" stop-color="#c8c6bb"/>
        </linearGradient>
      </defs>
      <rect width="1920" height="1080" fill="url(#storm)"/>
      <circle cx="420" cy="420" r="160" fill="#f1e6c8" opacity=".35"/>
      {wave("w1", 640, 10, "#3f4d58", .9)}
    </svg>
    <div id="ships" class="scene">
      {ship_div("sh1", 2050, 560, .55)}
      {ship_div("sh2", 2300, 600, .75)}
      {ship_div("sh3", 2150, 660, 1.05)}
    </div>
    <svg class="scene" viewBox="0 0 1920 1080" width="1920" height="1080">
      {wave("w2", 760, 16, "#25313a", .95)}
      {wave("w3", 880, 22, "#151d24", 1)}
      <rect id="fog" width="1920" height="1080" fill="#d8d6cc" opacity=".55"/>
    </svg>
  </div>

  <!-- Scene 4: Vikings, raids spread -->
  <div id="s4" class="clip scene" data-start="{S4}" data-duration="{round(TOTAL-S4,2)}" data-track-index="3">
    {map_svg("s4map")}
    <svg class="scene" viewBox="0 0 1920 1080" width="1920" height="1080">
      <defs><marker id="head" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="4" markerHeight="4" orient="auto">
        <path d="M0 0 L10 5 L0 10Z" fill="#d8402a"/></marker></defs>
      {arrows}
    </svg>
    <div id="vik" style="position:absolute; inset:0; display:flex; align-items:center; justify-content:center; flex-direction:column;">
      <div style="font-size:230px; font-weight:bold; letter-spacing:30px; color:#e8d8b8; text-shadow:0 8px 40px #000">VIKINGS</div>
    </div>
    <div id="age" style="position:absolute; left:0; right:0; top:120px; text-align:center; color:#e8d8b8; font-size:64px; letter-spacing:10px; text-shadow:0 4px 20px #000">THE VIKING AGE BEGINS</div>
  </div>

  {caps}

  <div id="vignette" class="clip vignette" data-start="0" data-duration="{TOTAL}" data-track-index="4"></div>
  <div id="fadein" class="clip" data-start="0" data-duration="1" data-track-index="7" style="position:absolute; inset:0; background:#000;"></div>
  <div id="fadeout" class="clip" data-start="{TOTAL-1.2:.2f}" data-duration="1.2" data-track-index="7" style="position:absolute; inset:0; background:#000;"></div>

  <audio id="narration" src="mix.wav" data-start="0" data-duration="{TOTAL}" data-track-index="8" data-volume="1"></audio>
</div>

<script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#fadein", {{opacity:1}}, {{opacity:0, duration:1}}, 0);
// scene 1: the map
tl.from("#s1map .lands", {{opacity:0, duration:1.6}}, 0.2);
tl.from("#s1title", {{opacity:0, x:-40, duration:1.4}}, {PH[0]});
tl.to("#s1title", {{opacity:0, duration:1}}, {PH[1]});
tl.fromTo("#s1map", {{scale:1}}, {{scale:2.3, duration:5.5, ease:"power2.inOut"}}, {PH[1]});
tl.from("#dot", {{scale:0, transformOrigin:"center", duration:.5}}, {PH[2]+0.8:.2f});
tl.fromTo("#pulse", {{scale:1, opacity:1, transformOrigin:"center"}}, {{scale:4, opacity:0, duration:1.3, repeat:2, immediateRender:false}}, {PH[2]+0.9:.2f});
tl.from("#s1label", {{opacity:0, x:-20, duration:.8}}, {PH[3]});
// scene 2: the monastery
tl.fromTo("#s2", {{opacity:0}}, {{opacity:1, duration:1}}, {S2});
tl.fromTo("#s2art", {{scale:1}}, {{scale:1.15, duration:{S3-S2+0.1:.2f}, ease:"none"}}, {S2});
tl.fromTo("#windows", {{opacity:.55}}, {{opacity:1, duration:1.1, repeat:8, yoyo:true}}, {S2});
tl.fromTo("#stars", {{opacity:.4}}, {{opacity:1, duration:1.5, repeat:6, yoyo:true}}, {S2});
// scene 3: ships out of the fog
tl.fromTo("#s3", {{opacity:0}}, {{opacity:1, duration:1}}, {S3});
tl.fromTo(".w1", {{x:0}}, {{x:-480, duration:{S4-S3:.2f}, ease:"none"}}, {S3});
tl.fromTo(".w2", {{x:-120}}, {{x:-960, duration:{S4-S3:.2f}, ease:"none"}}, {S3});
tl.fromTo(".w3", {{x:0}}, {{x:-1440, duration:{S4-S3:.2f}, ease:"none"}}, {S3});
tl.fromTo("#fog", {{opacity:.85}}, {{opacity:.1, duration:{PH[9]-S3:.2f}}}, {S3});
tl.to("#sh1", {{x:-1550, duration:6, ease:"power1.out"}}, {PH[8]-1.2:.2f});
tl.to("#sh2", {{x:-900, duration:5.5, ease:"power1.out"}}, {PH[8]-0.6:.2f});
tl.to("#sh3", {{x:-1300, duration:5, ease:"power1.out"}}, {PH[9]-0.4:.2f});
tl.fromTo("#ships", {{y:0}}, {{y:10, duration:.9, repeat:9, yoyo:true, ease:"sine.inOut"}}, {S3});
// scene 4: Vikings
tl.fromTo("#s4", {{opacity:0}}, {{opacity:1, duration:.25}}, {S4});
tl.from("#vik", {{scale:2.2, opacity:0, duration:.45, ease:"power4.in"}}, {PH[11]-0.2:.2f});
tl.fromTo("#vik", {{x:0}}, {{x:14, duration:.05, repeat:7, yoyo:true}}, {PH[11]+0.25:.2f});
tl.to("#vik", {{opacity:0, scale:.92, duration:1}}, {PH[12]-0.3:.2f});
tl.fromTo("#s4map", {{scale:1.15}}, {{scale:1, duration:{TOTAL-S4:.2f}, ease:"power1.out"}}, {S4});
{"".join(f'''tl.fromTo("#ar{i}", {{opacity:0, strokeDasharray:2000, strokeDashoffset:2000}}, {{opacity:1, strokeDashoffset:0, duration:1.5, ease:"power2.out"}}, {PH[12] + 0.3 + n*0.45:.2f});
''' for n, i in enumerate([0, 1, 9, 2, 3]))}
tl.from("#age", {{opacity:0, y:-20, duration:1.2}}, {PH[13]+1.0:.2f});
tl.fromTo("#fadeout", {{opacity:0}}, {{opacity:1, duration:1.2}}, {TOTAL-1.2:.2f});
{cap_tweens}
window.__timelines["main"] = tl;
</script>
</body>
</html>
'''
(here / "index.html").write_text(html)
print("wrote index.html", len(html))
