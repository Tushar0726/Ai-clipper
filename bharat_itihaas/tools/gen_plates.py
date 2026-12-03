"""Batch-generate cinematic plates for every scene (resumable)."""
import os
import sys
import time

import torch
from diffusers import DiffusionPipeline, LCMScheduler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_prompts import P  # noqa: E402

torch.set_num_threads(4)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out", "plates")
STYLE = ("epic cinematic digital painting, historical documentary, dramatic rim lighting, volumetric light, "
         "highly detailed, sharp focus, rich warm colors, artstation, ancient india")
NEG = ("text, watermark, signature, logo, blurry, deformed, extra limbs, bad anatomy, ugly face, modern clothes, "
       "japanese, chinese, pagoda, mount fuji, samurai, kimono, cartoon, anime")
pipe = DiffusionPipeline.from_pretrained("Lykon/dreamshaper-8", torch_dtype=torch.float32, safety_checker=None)
pipe.load_lora_weights("latent-consistency/lcm-lora-sdv1-5")
pipe.fuse_lora()
pipe.scheduler = LCMScheduler.from_config(pipe.scheduler.config)
os.makedirs(OUT, exist_ok=True)
import ast
SKIP = ast.literal_eval(open(os.path.join(ROOT, "out", "map_scenes.txt")).read()) if os.path.exists(
    os.path.join(ROOT, "out", "map_scenes.txt")) else {}
order = sys.argv[1:] or ["part1", "part2", "part3", "part4"]
only = os.environ.get("ONLY")  # e.g. "2,3,4,5"
only = {int(x) for x in only.split(",")} if only else None
for part in order:
    for i, prompt in enumerate(P[part]):
        if only and (i + 1) not in only:
            continue
        if not only and (i + 1) in SKIP.get(part, []):
            continue
        name = f"{part}_s{i + 1:02d}.png"
        path = os.path.join(OUT, name)
        if os.path.exists(path):
            continue
        t = time.time()
        img = pipe(prompt + ", " + STYLE, negative_prompt=NEG, width=912, height=512, num_inference_steps=6,
                   guidance_scale=1.8, generator=torch.Generator().manual_seed(1000 + i)).images[0]
        img.save(path + ".tmp.png")
        os.replace(path + ".tmp.png", path)
        print(name, f"{time.time() - t:.0f}s", flush=True)
print("PLATES_DONE", flush=True)
