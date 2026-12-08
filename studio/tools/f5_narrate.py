"""Generate Hindi narration lines with F5-Hindi. Usage: python f5_narrate.py lines.txt outdir [output1|output2|output3]"""
import sys, soundfile as sf
from f5_tts.model import DiT
from f5_tts.infer.utils_infer import load_model, load_vocoder, preprocess_ref_audio_text, infer_process
M = "/home/user/Ai-clipper/studio/models/f5-hindi"
REFS = {
 "output1": "उसके दोस्त, प्रेमिकाएँ, और रिश्तेदार, उसे इसी नाम से बुलाते थे, और वो भी, अक्सर समझ जाता था, कि क्वैं उसी को संबोधित है",
 "output2": "इस बागीचे में, आप शुरू से अन्त तक घूम आइये, तो दुनिया भर की सुन्दर चीज़ों के साथ, एक अनन्यता महसूस करेंगें",
 "output3": "शिवगढ़ी गाँव, एक बड़ा गाँव था, और उसमेँ सबसे बड़ा मकान, पण्डित दुर्गाशङ्कर श्रीमुख का था"}
REF = sys.argv[3] if len(sys.argv) > 3 else "output3"
REF_WAV, REF_TXT = f"{M}/samples/{REF}.wav", REFS[REF]
cfg = dict(dim=768, depth=18, heads=12, ff_mult=2, text_dim=512, conv_layers=4, text_mask_padding=False, pe_attn_head=1)
model = load_model(DiT, cfg, f"{M}/model_2500000.safetensors", mel_spec_type="vocos", vocab_file=f"{M}/vocab.txt", device="cpu")
voc = load_vocoder("vocos", device="cpu")
ra, rt = preprocess_ref_audio_text(REF_WAV, REF_TXT)
lines = [l.strip() for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
for i, line in enumerate(lines, 1):
    wav, sr, _ = infer_process(ra, rt, line, model, voc, mel_spec_type="vocos", device="cpu", nfe_step=32, speed=0.92)
    sf.write(f"{sys.argv[2]}/line{i:02d}.wav", wav, sr); print(i, round(len(wav)/sr, 2), flush=True)
