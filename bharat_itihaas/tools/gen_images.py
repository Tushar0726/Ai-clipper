"""Generate ukiyo-e style illustrations locally (DreamShaper-8 + LCM-LoRA, CPU). usage: gen_images.py name "prompt" [seed]"""
import os
import sys
import time

import torch
from diffusers import DiffusionPipeline, LCMScheduler

torch.set_num_threads(4)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out", "ukiyo")
STYLE_UKIYO = ("ukiyo-e japanese woodblock print, hokusai style, bold black ink outlines, flat colors, prussian blue, vermilion red, "
         "ochre, aged washi paper texture, stylized clouds, highly detailed, masterpiece")
STYLE_CINE = ("epic cinematic digital painting, movie poster, dramatic rim lighting, volumetric light, golden hour, "
              "highly detailed, sharp focus, artstation, concept art, rich colors")
STYLE = STYLE_CINE if os.environ.get("IMG_STYLE") == "cine" else STYLE_UKIYO
NEG = ("photo, photorealistic, 3d render, blurry, text, watermark, signature, deformed, extra limbs, modern clothes, "
       "japanese pagoda, mount fuji, samurai, kimono, japanese architecture, chinese architecture")

pipe = DiffusionPipeline.from_pretrained("Lykon/dreamshaper-8", torch_dtype=torch.float32, safety_checker=None)
pipe.load_lora_weights("latent-consistency/lcm-lora-sdv1-5")
pipe.fuse_lora()
pipe.scheduler = LCMScheduler.from_config(pipe.scheduler.config)
os.makedirs(OUT, exist_ok=True)
jobs = [a.split("|") for a in sys.argv[1:]]
for name, prompt, seed in jobs:
    t = time.time()
    img = pipe(prompt + ", " + STYLE, negative_prompt=NEG, width=912, height=512, num_inference_steps=6, guidance_scale=1.5,
               generator=torch.Generator().manual_seed(int(seed))).images[0]
    img.save(os.path.join(OUT, name + ".png"))
    print(name, f"{time.time() - t:.0f}s", flush=True)
