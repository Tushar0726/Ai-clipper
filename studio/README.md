# Video Studio (animated history documentaries)

Everything lives in this folder. Nothing was installed system-wide.
ffmpeg 6.1 (`/usr/bin/ffmpeg`) and Chrome were already on the machine, so they are used as they are.

## What is installed

| Tool | Where | Purpose |
|---|---|---|
| HyperFrames 0.10.10 | `node_modules/` (dev dependency in `package.json`) | Write a video as HTML + GSAP, render it to MP4 |
| HyperFrames skills (9) | `.agents/skills/`, symlinked into `.claude/skills/` | Claude Code skills: hyperframes, hyperframes-cli, hyperframes-registry, media-use, reverse-any-video, style-sampling, figma, slideshow, remotion-to-hyperframes |
| Python venv | `.venv/` | kokoro-onnx 0.6.1, faster-whisper 1.2.1 (Whisper via CTranslate2), soundfile, av 15 |
| Kokoro v1.0 model | `models/kokoro/kokoro-v1.0.onnx`, `voices-v1.0.bin` | Local text-to-speech |
| Whisper models | `models/whisper/` (downloaded on first use) | Word-level timing |

Note: `av` is pinned below 16, because newer versions break faster-whisper's audio loading.

## How to run each tool

**Text to speech (Kokoro)**
```bash
.venv/bin/python scripts/tts.py "Your line here" out.wav bm_george 1.0
```
The arguments after the text are: output file, voice, speed. British voices start with `b`, American with `a`. Hindi voices are `hf_alpha`, `hf_beta`, `hm_omega` and `hm_psi`; for those, add `hi` as a fifth argument.

**Word timing (Whisper)**
```bash
.venv/bin/python scripts/words.py out.wav small > words.json
```
The second argument is the model: `tiny`, `base`, `small`, `medium` or `large-v3`. The output is `{language, words:[{text,start,end}]}`.

**HyperFrames video**
```bash
npx hyperframes init my-video --example blank --audio out.wav --skip-transcribe --non-interactive
cd my-video
# edit index.html: clips with data-start / data-duration, animations on the GSAP timeline
npx hyperframes render -o my-video.mp4
```
Other commands:
- `npx hyperframes preview` opens a live studio.
- `npx hyperframes lint` / `check` validate a composition.
- `npx hyperframes docs <topic>` shows the built-in documentation.

**ffmpeg** works as usual, for example to merge or convert: `ffmpeg -i in.mp4 -c:v libx264 -crf 18 out.mp4`.

## Test video
- `test-video/`: HyperFrames project for a 10 s title card plus one Kokoro line in the `bm_george` voice, starting at 1.5 s.
- `test/studio_test.mp4`: the render (1920×1080, H.264 + AAC, 10.0 s).
- `test/words.json`: Whisper word timings for that line.

To rebuild it: `cd test-video && npx hyperframes render -o ../test/studio_test.mp4`

## Lemo-Opuscar (film style library)
- Cloned to `studio/vendor/lemo-opuscar` (not committed; re-clone: `git clone --depth 1 https://github.com/lemomo-ai/lemo-opuscar.git studio/vendor/lemo-opuscar`).
- Deps installed inside it (node_modules, .venv with core/voice/music tiers); browser in `studio/vendor/.pw`.
- ffmpeg 7 static in `studio/bin` (system ffmpeg 6.1 is too old for it).
- Use: `cd studio/vendor/lemo-opuscar && export PATH=$PWD/../../bin:$PATH PLAYWRIGHT_BROWSERS_PATH=$PWD/../.pw`
- Films you make are yours (commercial OK, no credit needed); the STYLE.md docs are CC BY-NC (fine for making your own films).
