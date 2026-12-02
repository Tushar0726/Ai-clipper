"""Audio: code-generated background score (tanpura drone + pads + hits), Piper TTS narration, ducking mix."""
import os
import subprocess
import tempfile
import wave

import numpy as np

SR = 44100
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICES = os.path.join(ROOT, "assets", "voices")

SA = 138.59  # C#3


# ---------------------------------------------------------------- music primitives
def _env(n, attack, release_tau):
    t = np.arange(n) / SR
    return (1 - np.exp(-t / max(attack, 1e-4))) * np.exp(-t / release_tau)


def tanpura_pluck(f, dur=5.0, seed=0):
    """Additive tanpura-like pluck with jawari 'bloom' in upper harmonics."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n, np.float64)
    for h in range(1, 28):
        fh = f * h * (1 + 0.0004 * h * h * 0.02)
        if fh > 9000:
            break
        amp = 1.0 / h ** 0.9
        tau = 3.2 / (1 + 0.08 * h)
        bloom_t = 0.25 + 0.04 * h
        bloom = 1 + (1.8 if 4 <= h <= 16 else 0.4) * np.exp(-((t - bloom_t) / (0.35 + 0.02 * h)) ** 2)
        ph = rng.random() * 2 * np.pi
        vib = 1 + 0.0015 * np.sin(2 * np.pi * 4.5 * t + ph)
        out += amp * bloom * np.exp(-t / tau) * np.sin(2 * np.pi * fh * t * vib + ph)
    out *= (1 - np.exp(-t / 0.004))
    return out / np.max(np.abs(out))


def tanpura_track(n, sa=SA, cycle=2.6, seed=1):
    """Pa-Sa'-Sa'-Sa pattern repeated."""
    notes = [sa * 3 / 4, sa * 2, sa * 2, sa]
    gains = [0.8, 0.6, 0.6, 1.0]
    plucks = [tanpura_pluck(f, 5.0, seed + i) for i, f in enumerate(notes)]
    out = np.zeros(n + int(6 * SR))
    rng = np.random.default_rng(seed)
    t = 0.0
    k = 0
    while int(t * SR) < n:
        i = k % 4
        s = int((t + rng.normal(0, 0.012)) * SR)
        s = max(s, 0)
        p = plucks[i] * gains[i] * (0.85 + 0.15 * rng.random())
        out[s:s + len(p)] += p
        t += cycle / 4 * (1.25 if i == 3 else 0.917)
        k += 1
    return out[:n]


def pad_track(n, sa=SA, seed=2):
    """Warm string-like pad: detuned saw-ish stacks with slow swells."""
    t = np.arange(n) / SR
    rng = np.random.default_rng(seed)
    out = np.zeros(n)
    for f, g in [(sa / 2, 1.0), (sa * 3 / 4, 0.55), (sa, 0.7), (sa * 1.5, 0.35), (sa * 2, 0.25)]:
        for det in (-0.25, 0.0, 0.3):
            ff = f * 2 ** (det / 100 * 12 / 12)
            ph = rng.random() * 2 * np.pi
            w = np.zeros(n)
            for h in range(1, 7):
                w += np.sin(2 * np.pi * ff * h * t + ph * h) / h ** 1.6
            out += g * w
    swell = 0.65 + 0.35 * np.sin(2 * np.pi * t / 17.0 - 1.2)
    return out * swell / np.max(np.abs(out))


def boom(dur=3.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 34 + 40 * np.exp(-t / 0.25)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-t / 1.0) * (1 - np.exp(-t / 0.01))
    noise = np.random.default_rng(3).normal(0, 1, n) * np.exp(-t / 0.08) * 0.15
    k = np.ones(40) / 40
    noise = np.convolve(noise, k, mode="same")
    return (s + noise) / 1.1


def shimmer(dur=3.0, f=SA * 4):
    """soft bell/chime swell"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for r, g in [(1, 1), (2.0, 0.4), (3.01, 0.25), (4.2, 0.12)]:
        out += g * np.sin(2 * np.pi * f * r * t)
    return out * (1 - np.exp(-t / 0.002)) * np.exp(-t / 1.2) * 0.5


def fftconv(x, h, block=1 << 20):
    """Overlap-add FFT convolution (memory-safe for long signals). Output has len(x)."""
    L = len(h)
    N = 1 << (block + L - 1).bit_length()
    H = np.fft.rfft(h, N)
    y = np.zeros(len(x) + L)
    for i in range(0, len(x), block):
        seg = x[i:i + block]
        out = np.fft.irfft(np.fft.rfft(seg, N) * H, N)[: len(seg) + L - 1]
        y[i:i + len(out)] += out
    return y[: len(x)]


def reverb(x, seconds=2.8, wet=0.35, seed=5):
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = rng.normal(0, 1, n) * np.exp(-t / (seconds / 6.9))
    ir[: int(0.015 * SR)] = 0
    ir /= np.sqrt(np.sum(ir ** 2))
    return (1 - wet) * x + wet * fftconv(x, ir) * 0.6


def lowpass(x, cutoff, taps=1023):
    """Linear-phase windowed-sinc FIR lowpass (delay compensated)."""
    m = np.arange(taps) - (taps - 1) / 2
    h = np.sinc(2 * cutoff / SR * m) * np.hamming(taps)
    h /= h.sum()
    y = fftconv(np.concatenate([x, np.zeros(taps // 2)]), h)
    return y[taps // 2: taps // 2 + len(x)]


def movavg(x, k):
    c = np.cumsum(np.concatenate([[0.0], x]))
    out = (c[k:] - c[:-k]) / k
    pad = k // 2
    return np.concatenate([np.full(pad, out[0]), out, np.full(len(x) - len(out) - pad, out[-1])])


def score(duration, hits=(), chimes=(), seed=1):
    """Full background score. hits/chimes: lists of times (s)."""
    n = int(duration * SR)
    tan = lowpass(tanpura_track(n, seed=seed), 5000) * 0.55
    pad = lowpass(pad_track(n, seed=seed + 1), 1800) * 0.35
    mix = tan + pad
    for h in hits:
        b = boom()
        s = int(h * SR)
        e = min(n, s + len(b))
        if s < n:
            mix[s:e] += b[: e - s] * 0.9
    for c in chimes:
        b = shimmer()
        s = int(c * SR)
        e = min(n, s + len(b))
        if s < n:
            mix[s:e] += b[: e - s] * 0.25
    mix = reverb(mix, 3.0, 0.4)
    t = np.arange(n) / SR
    fade = np.clip(t / 1.5, 0, 1) * np.clip((duration - t) / 2.0, 0, 1)
    mix *= fade
    return mix / (np.max(np.abs(mix)) + 1e-9)


# ---------------------------------------------------------------- voice
def tts(text, voice="pratham", length_scale=1.0, sentence_silence=0.25):
    """Piper TTS -> float array at SR (mono)."""
    model = os.path.join(VOICES, f"hi_IN-{voice}-medium.onnx")
    with tempfile.TemporaryDirectory() as d:
        raw = os.path.join(d, "v.wav")
        out = os.path.join(d, "v44.wav")
        subprocess.run(["python3", "-m", "piper", "-m", model, "-f", raw, "--length-scale", str(length_scale),
                        "--sentence-silence", str(sentence_silence)], input=text.encode(), check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # broadcast-style voice chain: HPF, presence, gentle compression
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af",
                        "highpass=f=70,equalizer=f=180:t=q:w=1:g=2,equalizer=f=3500:t=q:w=1.2:g=2.5,"
                        "acompressor=threshold=-20dB:ratio=3:attack=5:release=120,aresample=44100",
                        "-ac", "1", out], check=True)
        with wave.open(out) as w:
            a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    return a / (np.max(np.abs(a)) + 1e-9)


def place(track, clip, at):
    s = int(at * SR)
    e = min(len(track), s + len(clip))
    if s < len(track):
        track[s:e] += clip[: e - s]


def duck(music, voice, depth=0.6, thr=0.02):
    k = int(0.25 * SR)
    env = movavg(np.abs(voice), k)
    g = 1 - depth * np.clip(env / thr, 0, 1)
    g = movavg(g, k)
    return music * g


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    st = np.stack([x, x], 1) if x.ndim == 1 else x
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())


def mix_and_mux(video_path, out_path, duration, voice_track, music_track, music_db=-17, voice_db=-2, duck_depth=0.6,
                lufs=-16):
    m = music_track * 10 ** (music_db / 20)
    v = voice_track * 10 ** (voice_db / 20)
    m = duck(m, v, depth=duck_depth)
    mix = m + v
    with tempfile.TemporaryDirectory() as d:
        wav = os.path.join(d, "mix.wav")
        write_wav(wav, mix / max(1.0, np.max(np.abs(mix)) / 0.97))
        tmp = out_path[:-4] + ".tmp.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video_path, "-i", wav, "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=11",
                        "-shortest", "-movflags", "+faststart", tmp], check=True)
        os.replace(tmp, out_path)
