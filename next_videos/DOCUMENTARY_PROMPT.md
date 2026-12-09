# TY Chronicles — New Documentary Prompt (copy everything below the line, fill in TOPIC)

---

Make a complete YouTube documentary for my channel **TY Chronicles**, plus YouTube Shorts / Instagram Reels, end to end.

**TOPIC:** `<<WRITE THE TOPIC HERE, e.g. "Rani Lakshmibai" / "Prithviraj Chauhan">>`
**Target length:** 25–40 min (decide from how much true story there is; don't pad).

## 0. Reuse what already exists
The previous documentary is in `next_videos/maharana_pratap/` (repo `Tushar0726/Ai-clipper`). Read it first and reuse its pipeline instead of starting from zero:
- `final/ch1.py`, `final/chapters.py`: cv2 frame renderer → ffmpeg (`studio/bin/ffmpeg`). Scenes, transitions, overlays, chapter cards.
- `tools/gen_xl.py`: SDXL-Lightning image generation on CPU. `tools/gen_thumb.py` + `tools/thumbnail3.py`: thumbnail.
- `tools/subs_timing.py` + `tools/subs_srt.py`: English SRT from whisper timings.
- `tools/voice_track.py`: music-free voice+sfx track. `tools/shorts.py`, `tools/release.py`: Shorts + upload pack.
- Create the new project as `next_videos/<topic_slug>/` with the same layout. Fix any bugs listed in "Lessons learned" below in the copied code.

## 1. Script (Hinglish)
- Narration in **Hinglish** (Roman script Hindi + natural English words), storytelling tone, cold-open hook in the first 10 s, chapters ("Adhyay"), cliffhangers between chapters.
- **Facts must be accurate.** Use dates, names and places that are historically established. Anything that is legend/folklore must be framed as "kehte hain…" / "parampara ke anusaar…". Never present a legend as fact.
- Spell names correctly and consistently (decide the spelling once, e.g. "Maharana Pratap", and use it everywhere: script, captions, titles, thumbnail).
- Show me the script outline (chapters + 1 line each) before generating voice — one quick check, then continue.

## 2. Voice
- ElevenLabs, voice **"Bunty"** (ask me for the API key via the credential flow if it isn't available; never print it or commit it).
- Generate per part, keep the files, run faster-whisper word timings for sync.

## 3. Visuals
- AI images (SDXL) in a consistent cinematic painted style; heads and horses must never be cut by crops/letterbox. Real places/paintings only from Wikimedia Commons with proper credit.
- **Render every scene twice-capable:** the renderer must support a `NOTEXT=1` mode (no captions, lower-thirds, chapter cards, big words, labels). Shorts/Reels are made from this text-free render (see §7).

## 3b. EDITING STYLE GUIDE (follow this exactly — it is the channel's look)
The existing renderer already has all of these (`ch1.py`, `chapters.py`: `S_para`, `S_kb`/`K`, `P`, `S_real`, `S_word`, `S_split`, `S_map`, `trans()`, `EX` effects, `grade()`, `MOTES`, `STYLE_PLAN`). Use them; improve them if needed.

### Images
- **Shot change every 3–6 s** (roughly one new image per narration line); ~10–14 images per minute. Never hold a static frame.
- Mix shot sizes like a film: wide establishing (fort/valley/army) → medium (characters) → close-up (eyes, hands, sword, hooves) → back to wide.
- SDXL prompt base: `cinematic film still, dramatic volumetric lighting, highly detailed digital painting, 16th-century India, epic, 35mm, shallow depth of field, 16:9` + scene. Negative: `text, watermark, modern objects, extra limbs, deformed face, cropped head, blurry`.
- **Character consistency:** write one fixed description per main character (clothes, turban/crown, beard/moustache, age, horse colour) and paste it into every prompt where they appear. Generate 2–3 variants, keep the best.
- **FACES — STRICT RULE (biggest complaint last time: faces looked distorted/ugly in almost every AI image).**
  - Don't use SDXL-Lightning 4-step for anything with a visible face. Use a strong photoreal/cinematic model (e.g. RealVisXL / Juggernaut XL / FLUX if it runs) at full steps (25–35) and native 1024 px or larger.
  - Run a **face-fix pass on every image with a face**: detect faces → crop with margin → regenerate that crop at high resolution (img2img/inpaint, denoise ~0.35–0.45, same prompt + "detailed realistic face, symmetric eyes") → paste back with feathered mask. Then a face-restore model (CodeFormer/GFPGAN, fidelity ~0.7). (ADetailer-style.) Install these inside the project venv only; ask me before any system-wide install.
  - Keep the hero's face identical across shots: use one approved reference portrait + IP-Adapter/FaceID (or the same seed + fixed description).
  - Prefer compositions where faces are large enough to render well (close-up/medium) OR deliberately not readable (silhouette against sunset, backlit, from behind, helmet/turban shadow, far away in dust). **Avoid mid-distance crowds with many small visible faces** — that is where faces break most.
  - **QA:** zoom into every face (crop at 2×) before using an image. Reject any image with wrong eyes, melted/asymmetric face, extra fingers or weird teeth — regenerate it. Show me a contact sheet of the main character's face shots before rendering the film.
- Heads/faces must never be cut (head-safe framing: keep the top edge of the camera move below the subject's head).
- No text inside AI images. Historical accuracy of costumes/weapons/architecture.
- Real photos of places + period paintings from Wikimedia Commons for key moments (small credit label top-right).
- Battles: animated map (`S_map`) with army arrows/positions + date label.
- Art-style variety: every 2nd still re-styled per mood (`STYLE_PLAN`: watercolor, pencil, miniature, engraving, woodcut, silent-film, chalk, blueprint, oil, comic, tiltshift) so the look keeps changing but stays tasteful.

### Motion (every shot moves)
- **2.5D parallax "3D" camera** (`S_para` / `S_real`): estimate a depth map, split foreground/background, then dolly in/out with depth-based displacement + slight sway. This is the main "3D cinematic" look — use it on 40–60 % of shots, especially wides and character reveals.
- Ken Burns on the rest (`K` moves): `push` (tension/importance), `pull` (reveal/loneliness), `panL`/`panR` (journeys, armies), `drift` (calm). Slow: 4–16 % zoom over the shot.
- Battle/impact: camera shake (`shk`), motion blur, quick push.
- Cold open (first ~9 s): fast montage of the biggest moments, then the hook line.

### "Cinematic 3D" atmosphere layers
- Particles in front of the image: **dust** (desert/travel), **embers** (war, fire, anger), **ash** (death, jauhar, loss).
- Light: god **rays**, **bloom** on highlights, warm **light leaks**, **torch** flicker at night, **vignette** always (subtle).
- **Colour grade per mood:** `gold`/`warm` (glory, royalty), `teal` (strategy, cold politics), `night`/`moon` (night, sorrow), `sepia` (old memories), `bw`/`bleach` (death, flashback), `heart`/`redpulse` (danger, heartbeat).
- **Letterbox 2.39:1** for epic moments — slide the picture down, never hide heads.
- Film grain on every frame (subtle).

### Transitions (match the meaning; 0.1–1.0 s)
- `fade` 0.9 s: calm continuation. `dip` 0.8 s (to black): time jump, new place, chapter start.
- `flash` 0.3 s: reveal, shock, a famous line. `whip` 0.1 s: fast action, battle.
- `zoom` punch: sudden emphasis. `burn` 0.9 s: fire, war, destruction. `ink` 0.9 s: history/legend/painting moments.
- `glitch`: almost never (only for "hologram/map" style). Don't use the same transition 3 times in a row.

### On-screen words (typography)
- One text element at a time, never on faces, never on top of another text, inside a 5 % safe margin, min 1.2 s on screen.
- **Chapter card** every 3–5 min: "ADHYAY n" + title (Cinzel, gold) + subtitle (Cormorant).
- **Lower third** (`LT`) the first time a person or place appears: NAME + 1-line role ("Udai Singh ki priya rani").
- **Top caption** (`CAP`) for date + place: "JANM · 9 MAY 1540 · KUMBHALGARH".
- **POP word** (`POP`, Khand-Bold 96–130, gold) for punch words: "KIKA", "SAKA!", numbers like "20,000".
- **Quote type-on** (`Q`, Playfair) for famous dialogue lines.
- **Full-screen big word** (`S_word`, Cinzel 150) once or twice per chapter for the chapter-defining word ("PRATAP", "HALDIGHATI").
- Fonts: Cinzel (titles), Cormorant/Playfair (elegant captions/quotes), Khand-Bold / Mukta-ExtraBold (punchy Hinglish). Colours: gold (236,190,105), cream (245,232,205), red (220,60,45).

### Subtitles
- **Long video:** do NOT burn narration subtitles into the picture. Upload the English `.srt` to YouTube (and optionally a Hinglish `.srt`). Only the short on-screen captions above are burned in.
- **Shorts/Reels:** burn big captions 3–4 words at a time (Mukta ExtraBold ~84 px, white, 9 px black stroke, optional key word in yellow), synced from whisper word timings, in the safe zone (see §7).

### Sound design & pacing
- Music ducked ~−18 dB under the voice, swells in pauses and chapter cards; change track per chapter mood.
- SFX on cuts: whoosh on `whip`, boom on `flash`/reveals, sword clang in battle, heartbeat for tension, wind for empty landscapes, horse gallop for riding.
- Put a 0.5–1 s silence/beat before a big reveal. Hook in the first 10 s; end with a strong emotional line + "subscribe" card.

## 4. Music & sound — YouTube-safe ONLY
- Use **only YouTube Audio Library tracks that need no attribution** (I will download them and put them in the project folder if you can't), or no music. **Do NOT use Kevin MacLeod / incompetech or any Content ID–registered music** — it caused a copyright claim last time.
- If any track needs attribution, the exact attribution line MUST go in the description.
- SFX: synthesized in code (whoosh, boom, etc.) is fine.

## 5. Final video
- 1920×1080, 30 fps, H.264 high quality (~12 Mbps upload file, keep the master too). **Never lower the quality** to make delivery easier.
- QA before saying "done": voice starts correctly, no text overlapping, no cut heads, chapter timestamps correct, audio loudness −14 LUFS. Extract frames and look at them.

## 6. Upload pack (all in `final/release/`)
- `thumbnail.jpg` 1280×720: painted portrait style, huge Hinglish title (e.g. "<NAME>" white + yellow), red banner hook, a "POORI KAHANI · FULL DOCUMENTARY" tagline. Title text must NOT cover the main character; the subject (and horse, if any) must not be cut. Give me 2 options.
- `YOUTUBE_DESCRIPTION.txt` (< 5000 chars): hook paragraph, chapters with correct timestamps (00:00 first), sources/credits, music attribution if any, "Narration: ElevenLabs (AI voice)".
- Tags (< 500 chars), title options (Hinglish, curiosity-driven, include "documentary"/"kahani").
- `<Topic>_English.srt`: English subtitles, synced (verify at 4+ points across the film; remember any GAP/offset between chapter start and voice start).
- Remind me: YouTube "Altered or synthetic content" = **Yes** (AI voice/visuals); Made for kids = No; Category = Education.

## 7. Shorts / Reels (15 pieces, 50–59 s each) — PROPER full-screen 9:16
- Pick the 15 strongest self-contained moments (twists, sacrifices, battles, emotional peaks). Each: 2–4 s voice teaser from its climax, then the story; the voice must start on frame 1; ends on a line that makes people want the full video.
- **Build them full-screen 1080×1920, not a 16:9 strip in the middle.** Render the needed time ranges from the renderer in `NOTEXT=1` mode (so no baked-in words get cut), then reframe to 9:16 (subject-aware crop per scene, slow push-in). Add our own text designed for vertical:
  - hook title at top (y ≈ 250–450 px), big Reels-style captions 3–4 words at a time (Mukta ExtraBold ~84 px, white with black stroke) at y ≈ 1180–1400, max width ~800 px (clear of Instagram/YouTube right-side buttons and bottom caption area);
  - end card in the last 3 s: "Poori kahani YouTube par" + "TY CHRONICLES".
- **No music** in Shorts (voice + sfx only) — I add trending music in the app.
- QA every Short: contact sheet of 3+ frames each — no cut words, no cut heads, captions readable, colours correct (watch RGB/BGR), voice at 0 s.
- Deliver `SHORTS_TITLES_DESC.txt` (title with emoji + #Shorts, 2-line description, common block "Poori kahani dekhne ke liye channel par full documentary dekho", hashtags, common + per-short tags) and `INSTA_CAPTIONS.txt` (caption, "link bio mein", 8–10 hashtags, bio suggestion).

## 8. Delivery
- Send files with SendUserFile (≤ 500 MB each). The Google Drive connector only takes ~7 MB, so for big files: if my Mac is connected, put them on my Desktop in a folder; otherwise tell me the options. Don't compress to make it fit.
- Don't leave videos on temporary public git branches; if you must use one, tell me exactly which branch to delete.

## 9. Rules for you
- Reply to me in short Hinglish. Give honest ETAs; if an ETA changes, say why.
- Don't publish/post anywhere, don't install anything system-wide, without asking me.
- Commit + push code/text (not media; media stays gitignored) on the working branch.
- Work through to the end without asking unnecessary questions; only ask when you are truly blocked or at the script-outline check.

## Lessons learned from the Maharana Pratap video (don't repeat)
1. Music claim: Kevin MacLeod tracks got a Content ID claim and the CC BY attribution was missing. → YouTube Audio Library only.
2. Concat list used the untrimmed Ch1 once → always check `film.txt` before the final concat.
3. Subtitles were 2.6 s early in later chapters (forgot GAP between chapter start and voice) → apply all offsets; verify sync.
4. Thumbnail text covered the hero and the horse was cut → reserve a clean text column; keep subject whole.
5. Shorts as a 16:9 strip looked "not like a reel"; full-screen crops then cut the film's on-screen words → use the text-free render (NOTEXT) for Shorts.
6. PIL renders RGB, OpenCV frames are BGR → convert before blending (title came out blue).
7. **Faces of people looked bad/distorted in almost all AI images** (fast 4-step SDXL-Lightning on CPU, small faces, no face fix, no QA) → follow the FACES rule in §3b: better model, full steps, face-fix pass + restore, consistent reference, face QA before rendering.
