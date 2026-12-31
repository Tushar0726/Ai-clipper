// node render.js <story>                   -> out/<story>/reel.mp4 (run master.sh <story> first)
// node render.js <story> 0.5 1.5           -> still frames at those times
// node render.js <story> --redo 7-9.2      -> re-render only those seconds, then re-encode
const fs = require('fs'), path = require('path'), { spawn } = require('child_process');
const { chromium } = require('playwright');
const FPS = 60, WORKERS = 4, [STORY, ...ARGS] = process.argv.slice(2), OUT = path.join(__dirname, 'out', STORY);
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const js = ['engine.js', 'props.js', `stories/${STORY}.js`].map((f) => fs.readFileSync(path.join(__dirname, f), 'utf8')).join('\n');
  const read = (f) => JSON.parse(fs.readFileSync(path.join(OUT, f)));
  const b64 = (f) => 'data:image/jpeg;base64,' + fs.readFileSync(path.join(__dirname, 'assets', f)).toString('base64'), two = js.match(/^\/\/ plates: (\S+) (\S+)/m), assets = { molar: !!two, bare: b64(two ? two[1] : (js.match(/^\/\/ plate: (\S+)/m) || [])[1] || 'bare.jpg'), chain: b64(two ? two[2] : 'chain.jpg'), mouth: read('mouth.json'), clock: read('clock.json') };
  const DURATION = (assets.clock.length - 1) / FPS;
  // One browser per worker: pages in a single browser share one software-GL process.
  const browsers = [], launch = () => chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const open = async () => {
    const browser = await launch(); browsers.push(browser);
    const p = await browser.newPage(); p.on('pageerror', (e) => { console.error('PAGE', e.stack); process.exit(1); }); p.on('console', (m) => m.type() === 'error' && console.error(m.text()));
    p.setDefaultTimeout(180000);
    await p.setContent('<body></body>');
    await p.evaluate((a) => { window.ASSETS = a; }, assets); await p.addScriptTag({ content: js }); await p.waitForFunction('window.ready'); return p;
  };
  const shot = async (p, t) => Buffer.from((await p.evaluate((x) => window.frame(x), t)).split(',')[1], 'base64');
  const redo = ARGS[0] === '--redo' ? ARGS.slice(1).map((r) => r.split('-').map(Number)) : null;
  const times = redo ? [] : ARGS.map(Number);
  if (times.length) {
    const p = await open();
    for (const t of times) { const s = Date.now(); fs.writeFileSync(path.join(OUT, `still-${t}.jpg`), await shot(p, t)); console.log(t, Date.now() - s, 'ms'); }
  } else {
    const dir = path.join(OUT, 'frames'); if (!redo) { fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir); }
    const todo = Array.from({ length: FPS * DURATION }, (_, i) => i).filter((i) => !redo || redo.some(([a, b]) => i / FPS >= a && i / FPS <= b));
    const n = todo.length; let next = 0;
    await Promise.all(Array.from({ length: WORKERS }, async () => {
      const p = await open();
      while (next < n) { const i = todo[next++]; fs.writeFileSync(path.join(dir, String(i).padStart(5, '0') + '.jpg'), await shot(p, i / FPS)); if (i % 300 === 0) console.log('frame', i); }
    }));
    const audio = path.join(OUT, 'audio.wav'), a = fs.existsSync(audio) ? ['-i', audio, '-c:a', 'aac', '-b:a', '256k'] : [];
    const args = ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(dir, '%05d.jpg'), ...a, '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
      '-c:v', 'libx264', '-crf', '15', '-preset', 'slow', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-t', String(DURATION), '-movflags', '+faststart', path.join(OUT, 'reel.mp4')];
    await new Promise((ok, no) => spawn('ffmpeg', args, { stdio: 'inherit' }).on('exit', (c) => c ? no(new Error('ffmpeg ' + c)) : ok()));
  }
  await Promise.all(browsers.map((b) => b.close()));
})().catch((e) => { console.error(e); process.exit(1); });
