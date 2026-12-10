# Mahabharat documentary — handoff (continue from here)

Branch: `claude/bharat-itihaas-video-j7zzoy` (repo Tushar0726/Ai-clipper)
Channel: TY Chronicles. User talks in short Hinglish; reply in short Hinglish.

## Goal
1. Read the WHOLE Mahabharata and build a complete master list of events (nothing missed).
2. User then decides what goes in. Main video = "Mahabharat: Poori Kahani" in 2–3 parts
   (rough split: Part 1 janm → Indraprastha, Part 2 dyut → yuddh ki taiyaari, Part 3 Kurukshetra → swarga).
   After that: character episodes (Ep 1 Karna — see `next_videos/karna/OUTLINE.md`).
3. Full production spec (voice, visuals, faces rule, music, render, upload pack) is in
   `next_videos/PROMPT_KARNA_MAHABHARAT.md` — follow it for production. Shorts are ON HOLD (user said: main video first).

## Source text
- K. M. Ganguli English translation (public domain, Northern/vulgate text):
  `git clone --depth 1 https://github.com/rahulnyk/mahabharata` → `text/KMGanguli/01.txt … 18.txt` (~2.55M words).
- Split: `python3 tools/split_text.py <KMGanguli dir> <out>` → one file per section + index.csv.
  Then group into ~14k-word reading chunks (171 chunks total; script was inline — chunk = consecutive sections until >14k words).
- Ganguli ≠ BORI Critical Edition (CE). Flag anything that may differ from CE as [CHECK] and verify before scripting.

## Notes format (`notes/NN_<parva>.md`)
Per sub-parva/section range: numbered scene-beats in story order, exact names/numbers, key dialogue lines,
[KEY] for must-have moments, [CHECK] for CE/vulgate doubts. No Shorts notes for now.

## Progress (Ganguli section numbers)
Adi Parva (book 01): DONE 1–19, 42–61, 95–139.
Adi remaining: 20–41 (Garuda/Astika side story — brief), 62–94 (Shakuntala, Yayati, Puru line — brief), 140–234 (lakshagriha → Khandava — FULL).
Books 02–18: not started.
Suggested order: finish story parvas first (Adi rest, Sabha, Vana narrative, Virata, Udyoga, Bhishma, Drona, Karna, Shalya, Sauptika, Stri, Ashvamedhika narrative, 15–18), then teaching sections (Shanti, Anushasana, Gita, Vidura-niti, Sanatsujata, Markandeya upakhyanas) in brief.
Faster option the user may approve: parallel sub-agents, one per parva, same notes format.

## Open [CHECK] items
- Kashi swayamvar: Ganguli says "Salya" challenged Bhishma; Amba's lover is Shalva of Saubha — resolve vs CE.
- Khandava: Ganguli says Arjuna's chariot had "Garuda" on the standard; popular = Hanuman (Kapidhvaja).
- Ganesha as scribe: vulgate only, not CE main text → say "parampara".
- Draupadi swayamvar Karna episode: Northern = rejected as suta; CE = not mentioned; Southern = failed to string bow.
- Durvasa's 10,000 disciples / Krishna eats one leaf: verify CE status before stating.

## Blockers for production (cloud sandbox had these; may not apply on the user's Mac)
- Network: huggingface.co, api.elevenlabs.io, Wikimedia were blocked in the cloud sandbox.
- Compute: cloud box had 2 CPU / 7 GB RAM, no GPU — too weak for RealVisXL/Juggernaut at 30 steps + face-fix.
  The user's MacBook Air (Apple Silicon) can run diffusers on MPS — test speed first.
- ElevenLabs key: ask the user; never print or commit it.
- Repo lacks studio/bin/ffmpeg and fonts from the old project (gitignored) — install/obtain.

## Also exists
- Research doc (claude.ai Docs): "Mahabharat Research Bible · TY Chronicles" — sections 0–3 filled (rules/spellings, structure, Adi/Sabha/Vana summaries).
