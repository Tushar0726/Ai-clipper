"""Film-aligned audio WITHOUT music (voice + sfx) -> final/film_nomusic.wav, for Shorts (music gets added in the YouTube app)."""
import os, subprocess, sys
os.environ['NOMUSIC'] = '1'
MP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f'{MP}/final')
import ch1, chapters as C
FF = ch1.FF; T = f'{MP}/final/.nm'; os.makedirs(T, exist_ok=True)
def dur(p): return float(subprocess.run([FF.replace('ffmpeg', 'ffprobe'), '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
files = [l.split("'")[1] for l in open(f'{MP}/final/film.txt') if l.strip()]
ch1.audio(f'{T}/c1.wav'); parts = []
d = dur(f'{MP}/final/{files[0]}')
subprocess.run([FF, '-y', '-loglevel', 'error', '-ss', '8.6', '-i', f'{T}/c1.wav', '-af', f'afade=t=in:d=0.25,apad', '-t', f'{d:.3f}', '-ar', '48000', '-ac', '1', f'{T}/p1.wav'], check=True); parts.append(f'{T}/p1.wav')
for ch, f in zip(range(2, 9), files[1:]):
    SC, OV, TOTAL, VO, SFX, BEDS = C.build(ch); C.audio(f'{T}/c{ch}.wav', SC, TOTAL, VO, SFX, BEDS)
    d = dur(f'{MP}/final/{f}')
    subprocess.run([FF, '-y', '-loglevel', 'error', '-i', f'{T}/c{ch}.wav', '-af', 'apad', '-t', f'{d:.3f}', '-ar', '48000', '-ac', '1', f'{T}/p{ch}.wav'], check=True)
    parts.append(f'{T}/p{ch}.wav'); print('ch', ch, flush=True)
open(f'{T}/l.txt', 'w').writelines(f"file '{p}'\n" for p in parts)
subprocess.run([FF, '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{T}/l.txt', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', f'{MP}/final/film_nomusic.wav'], check=True)
print('done', dur(f'{MP}/final/film_nomusic.wav'), dur(f'{MP}/final/Maharana_Pratap_FULL.mp4'))
