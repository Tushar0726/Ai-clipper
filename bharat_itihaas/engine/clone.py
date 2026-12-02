"""F5-Hindi voice cloning (SPRINGLab/F5-Hindi-24KHz, CC-BY-4.0)."""
import os
import warnings

warnings.filterwarnings("ignore")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F5 = os.path.join(ROOT, "assets", "f5")
_model = None


def _patch_torchaudio_load():
    """torchaudio>=2.9 routes load() through torchcodec, which is broken here; use soundfile instead."""
    import soundfile as sf
    import torch
    import torchaudio

    def load(path, *a, **k):
        data, sr = sf.read(path, dtype="float32", always_2d=True)
        return torch.from_numpy(data.T.copy()), sr

    torchaudio.load = load


def model():
    global _model
    if _model is None:
        _patch_torchaudio_load()
        from f5_tts.api import F5TTS
        _model = F5TTS(model="F5TTS_Small", ckpt_file=os.path.join(F5, "model_2500000.safetensors"),
                       vocab_file=os.path.join(F5, "vocab.txt"), device="cpu")
    return _model


def clone_say(ref_wav, ref_text, text, out_wav, speed=0.95, nfe=32, seed=7):
    wav, sr, _ = model().infer(ref_file=ref_wav, ref_text=ref_text, gen_text=text, file_wave=out_wav,
                               speed=speed, nfe_step=nfe, seed=seed, show_info=lambda *a: None)
    return out_wav
