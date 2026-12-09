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
for k, (a, b) in enumerate(ch1.SEGS): P[k + 1] = (files[0], a + ch1.OFF[k] if k else 0.0)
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

🎙️ Narration: ElevenLabs · Music: royalty-free · Visuals: TY Chronicles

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
SH = [(1, 0.0, 58, 'Ek Raja jo 25 saal tak Mughalon ke saamne nahi jhuka'),
      (3, 0.0, 58, 'Panna Dai: ek maa ne apne bete ki qurbani di'),
      (10, 0.5, 57, 'Akbar ne 4 baar doot bheje... jawab ek hi tha'),
      (13, 0.5, 57, 'Haldighati: jab Chetak ne Man Singh ke haathi par vaar kiya'),
      (14, 0.5, 57, 'Jhala Maan ne raja ka mukut pehna... aur jaan de di'),
      (15, 0.5, 58, 'Chetak ki aakhri chhalaang'),
      (19, 0.5, 56, 'Ghaas ki roti: Maharana Pratap ka sabse mushkil pal'),
      (26, 0.5, 56, 'Jab Akbar ki aankhein bhi bhar aayi')]
spec = []
for n, a, d, t in SH:
    f, s, g = P[n]; spec.append(dict(src='Maharana_Pratap_FULL.mp4', start=round(g + a, 2), dur=d, title=t, part=n))
json.dump(spec, open(f'{REL}/shorts.json', 'w'), indent=1, ensure_ascii=False)
for i, s in enumerate(spec, 1):
    if not os.path.exists(f'{REL}/Short_{i:02d}.mp4'): shorts.make(i, f"{MP}/final/{s['src']}", s['start'], s['dur'], s['title'])
print('RELEASE DONE', ts(TOTAL), flush=True)
