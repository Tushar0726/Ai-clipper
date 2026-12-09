"""Release pack: YouTube description with chapter timestamps + image credits, and Shorts/Reels (via shorts.py)."""
import json, os, subprocess, sys
MP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f'{MP}/final'); sys.path.insert(0, f'{MP}/tools')
import ch1, chapters as C, shorts
REL = f'{MP}/final/release'; os.makedirs(REL, exist_ok=True)
def dur(p): return float(subprocess.run([ch1.FF.replace('ffmpeg', 'ffprobe'), '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
def ts(x): x = int(x); return f'{x // 3600}:{x % 3600 // 60:02d}:{x % 60:02d}' if x >= 3600 else f'{x // 60}:{x % 60:02d}'
# ---- timeline: part -> (file, start-in-file, start-in-film)
files = [l.split("'")[1] for l in open(f'{MP}/final/film.txt') if l.strip()]
P, off = {}, 0.0
TRIM = 8.6                                        # silent cold-open cut from the film: narration starts at once
for k, (a, b) in enumerate(ch1.SEGS): P[k + 1] = (files[0], a + ch1.OFF[k] - TRIM if k else 0.0)
P = {n: (f, s, off + s) for n, (f, s) in P.items()}; off += dur(f'{MP}/final/{files[0]}')
for ch, f in zip(range(2, 9), files[1:]):
    t = 0.0
    for n in C.CHAPTERS[ch]:
        st, d, v = C.timing(n); P[n] = (f, t, off + t); t = t + C.GAP + d
    off += dur(f'{MP}/final/{f}')
TOTAL = off
# ---- description
def title(n): return C.PARTS[n]['title'].replace('"', '') if n in C.PARTS else ''
names = {1: 'Ek Raja jo kabhi nahi jhuka (Hook)'}
lines = [f'{ts(P[n][2])} {names.get(n, title(n).title())}' for n in sorted(P)]
cred = open(f'{MP}/assets/real_wm/CREDITS.md').read().split('\n', 1)[1].strip()
desc = f"""# YouTube upload pack

## Title (pick one)
1. Maharana Pratap: Woh Raja Jo 25 Saal Tak Akbar Ke Saamne Nahi Jhuka | Poori Kahani | TY Chronicles
2. Haldighati, Chetak aur Ghaas Ki Roti: Maharana Pratap Ki Asli Kahani (Full Documentary)
3. Maharana Pratap Ki Poori Kahani: Janm Se Chavand Tak | Haldighati 1576 | TY Chronicles

## Description
Ek raja... jo 25 saal tak Mughal saltanat ke saamne nahi jhuka.
Kumbhalgarh mein janm, Chittor ka jauhar, Haldighati ka yuddh (18 June 1576), Chetak ki aakhri chhalaang, Jhala Maan ki qurbani, Bhamashah ka daan, Dewair ki jeet aur Chavand se Mewar ki wapsi: Maharana Pratap ki poori kahani, ek hi video mein.

Is documentary mein asli jagahon ki photos, 400+ saal purani paintings, aur cinematic AI visuals ka mix hai. Jahan baat lok-katha ya parampara ki hai, wahan video mein saaf bataya gaya hai.

⏱️ Chapters
{chr(10).join(lines)}

📚 Sources: Akbarnama (Abul Fazl), Muntakhab-ut-Tawarikh (Badauni, jo khud Haldighati mein maujood the), James Tod: Annals and Antiquities of Rajasthan, G.N. Sharma aur Rima Hooja jaise itihaaskaron ka kaam.

🖼️ Real photos & paintings: Wikimedia Commons (free licences). Full credits:
{cred}

🎙️ Narration: ElevenLabs · Visuals: TY Chronicles
🎵 Music by Kevin MacLeod (incompetech.com), licensed under Creative Commons: By Attribution 4.0 (creativecommons.org/licenses/by/4.0/): Heroic Age, Lightless Dawn, Teller of the Tales, Meditation Impromptu 02, Clash Defiant, Curse of the Scarab, Five Armies, Volatile Reaction

#MaharanaPratap #Haldighati #Chetak #Mewar #IndianHistory #Rajput #Akbar #TYChronicles #HistoryInHindi #Documentary

## Tags
Maharana Pratap, Haldighati yuddh, Chetak, Maharana Pratap story in Hindi, Mewar history, Akbar vs Maharana Pratap, Jhala Maan, Bhamashah, Chittorgarh jauhar, Panna Dai, Rajput history, Indian history documentary, TY Chronicles

## Upload settings
- Thumbnail: thumbnail.jpg (1280x720)
- Altered or synthetic content: YES (AI visuals + AI narration)
- Category: Education · Language: Hindi
"""
open(f'{REL}/YOUTUBE_UPLOAD.md', 'w').write(desc)
# ---- shorts (50-60 s each)
# (part, story from, story to, teaser from, teaser to, hook title) - seconds in the part's own narration
SH = [(1, 0.0, 53.9, None, None, 'Ek Raja jo 25 saal tak Mughalon ke saamne nahi jhuka'),
      (3, 157.3, 211.4, 198.6, 203.3, 'Panna Dai: ek maa ne apne bete ki qurbani di'),
      (10, 11.5, 63.7, 73.6, 78.6, 'Akbar ne 4 baar doot bheje... jawab ek hi tha'),
      (13, 0.0, 53.6, 42.6, 44.4, 'Haldighati: jab Chetak ne Man Singh ke haathi par vaar kiya'),
      (14, 34.5, 87.4, 65.7, 68.0, 'Jhala Maan ne raja ka chhatra uthaya... aur jaan de di'),
      (15, 0.2, 56.9, 29.4, 32.4, 'Chetak ki aakhri chhalaang'),
      (19, 0.2, 48.1, 30.3, 35.5, 'Ghaas ki roti: Maharana Pratap ka sabse mushkil pal'),
      (26, 0.5, 47.6, 41.7, 47.5, 'Jab Akbar ki aankhein bhi bhar aayi'),
      (6, 11.1, 59.5, 42.8, 47.9, 'Do bhaiyon ki talwarein... aur ek purohit ki qurbani'),
      (8, 0.1, 52.7, 41.8, 46.4, 'Chittor ka Saka: jab Jaimal kandhon par baithkar lade'),
      (9, 10.3, 65.1, 58.9, 62.3, 'Jab sardaron ne Jagmal ko takht se utaar diya'),
      (17, 0.0, 52.3, 17.6, 22.2, 'Maharana Pratap ki pratigya: patton par khaana, ghaas par sona'),
      (21, 11.5, 66.3, 50.9, 53.4, 'Bhamashah: jisne apna sab kuch Mewar par luta diya'),
      (22, 22.9, 72.2, 45.7, 51.0, 'Dewair: ek vaar, aur ghoda-savaar dono do hisson mein'),
      (25, 28.0, 80.7, 51.1, 56.9, 'Maharana Pratap ki aakhri chinta')]
def film_t(n, x):
    f, s, g = P[n]
    if n <= 3:
        k = n - 1; return x + ch1.OFF[k] - TRIM
    return g + C.GAP + x
spec = []
for n, a, b, ha, hb, t in SH:
    segs = ([[round(film_t(n, ha) - 0.1, 2), round(hb - ha + 0.2, 2)]] if ha is not None else []) + [[round(film_t(n, a) - 0.15, 2), round(b - a + 0.15, 2)]]
    spec.append(dict(src='Maharana_Pratap_FULL.mp4', segs=segs, title=t, part=n))
json.dump(spec, open(f'{REL}/shorts.json', 'w'), indent=1, ensure_ascii=False)
NM = f'{MP}/final/film_nomusic.wav'                     # Shorts: voice + sfx only, music is added in the app
for i, s in enumerate(spec, 1):
    if not os.path.exists(f'{REL}/Short_{i:02d}.mp4'): shorts.make(i, f"{MP}/final/{s['src']}", s['segs'], s['title'], aud=NM if os.path.exists(NM) else None)
print('RELEASE DONE', ts(TOTAL), flush=True)
