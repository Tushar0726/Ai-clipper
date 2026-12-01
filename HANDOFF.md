# Handoff: CarryMinati "IS THIS GAME HAUNTED NOW?!?! | GTA VI" (Kick, 2026-11-30, 2.4 h)

Source (1080p60): https://stream.kick.com/3c81249a5ce0/ivs/v1/196233775518/nzy8f06rvy9G/2026/11/30/10/30/4oYWtQrQXiHn/media/hls/1080p60/playlist.m3u8
(find other Carry streams: `python3 tools/kick_vods.py carryminati`)

Status when handed off: nothing rendered yet; transcript had just started. Start from step 1.

## Steps (same as the approved Carry clips 1-14, see CLAUDE.md "Carry-style layout")
1. `bash setup_linux.sh` (prints READY). Also: `apt-get install -y libegl1 libgles2 libgl1`,
   effects skill: `git clone https://github.com/Vibha-Ramprakash/claude-video-effects ~/.claude/skills/effects` (+ its setup),
   copy `skills/gta6-clipper/scripts/*` to `~/.claude/skills/gta6-clipper/scripts/`, get ggml-large-v3-turbo.bin.
2. Transcript for picking: `mkdir -p ~/GTA6-Clips/haunted/tx`, write the 1080p60 URL to `~/GTA6-Clips/haunted/src_url.txt`,
   run `tools/carry_transcribe.sh` (160p proxy + audio + 10-min `-l hi -tr` pieces). Read with `python3 tools/tx_range.py A B` (run inside tx/).
3. Pick strong moments only (Carry reacting, not walking around; no game-dialogue captions). Download each window with
   `ffmpeg -nostdin -ss S -i URL -t D -c copy name.mp4`, then `name.wav` (16 kHz mono).
4. Word times: `tools/tx_words.sh name 0 D` → write Hinglish (Roman) lines by hand. Mask: `camseg.py name.mp4 400 700 380 380 name_mask.mp4`
   (check cam box with a frame crop first). Spec like `tools/example_spec.json` (stream_cam true) → `carry_wide.py spec.json`.
5. QA frames, effects `postfx.py in out fx.json` (like `tools/example_fx.json`: CARRY pause-point, yellow #FFD60A stamp, Follow tap).
6. Deliver: copy `web/download_page.html` to a new page (capabilities assets + downloads, clips.json `[]`), split mp4 into 18 MB parts
   + thumb, upload as assets, `web/carry_add.py PAGE_DIR RANK MP4 "title" "desc" "tags" thumb_id part_ids...`, republish. Max ~950 MB per page.
Previous Carry pages: 1 Tpf9o84K9hgjKDCiodokaP, 2 PjLTuQrL1ibYZW4eKLKfae, 3 Nymms1s9zbPCggAzfZCvxa, 4 VzBqj3udpeBT6fpox53UfT (full). Number new clips from #15.
