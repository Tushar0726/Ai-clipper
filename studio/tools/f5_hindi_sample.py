import sys, soundfile as sf
from f5_tts.model import DiT
from f5_tts.infer.utils_infer import load_model, load_vocoder, preprocess_ref_audio_text, infer_process
M = "/home/user/Ai-clipper/studio/models/f5-hindi"
cfg = dict(dim=768, depth=18, heads=12, ff_mult=2, text_dim=512, conv_layers=4, text_mask_padding=False, pe_attn_head=1)
model = load_model(DiT, cfg, f"{M}/model_2500000.safetensors", mel_spec_type="vocos", vocab_file=f"{M}/vocab.txt", device="cpu")
voc = load_vocoder("vocos", device="cpu")
refs = {"output2": "इस बागीचे में, आप शुरू से अन्त तक घूम आइये, तो दुनिया भर की सुन्दर चीज़ों के साथ, एक अनन्यता महसूस करेंगें",
        "output3": "शिवगढ़ी गाँव, एक बड़ा गाँव था, और उसमेँ सबसे बड़ा मकान, पण्डित दुर्गाशङ्कर श्रीमुख का था"}
text = "सन सात सौ तिरानवे में, एक शांत द्वीप पर हुए हमले ने, पूरे यूरोप का इतिहास बदल दिया।"
for name, rt in refs.items():
    ra, rt2 = preprocess_ref_audio_text(f"{M}/samples/{name}.wav", rt)
    wav, sr, _ = infer_process(ra, rt2, text, model, voc, mel_spec_type="vocos", device="cpu", nfe_step=32, speed=0.95)
    sf.write(f"/home/user/Ai-clipper/studio/audio/f5_hindi_{name}.wav", wav, sr); print(name, len(wav)/sr)
