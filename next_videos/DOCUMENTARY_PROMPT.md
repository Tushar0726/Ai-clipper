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
