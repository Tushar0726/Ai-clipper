"""Generate all documentary plates (resumable). usage: gen_plates.py [part ...]"""
import os, sys, time, torch
from diffusers import DiffusionPipeline, LCMScheduler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plates import PLATES
torch.set_num_threads(os.cpu_count())
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "plates"); os.makedirs(OUT, exist_ok=True)
STYLE = ("epic cinematic digital painting, historical movie concept art, 16th century rajasthan india, dramatic rim lighting, "
         "volumetric light, rich warm colors, highly detailed, sharp focus, artstation")
NEG = ("photo, photorealistic, 3d render, blurry, text, watermark, signature, deformed, extra limbs, extra heads, bad anatomy, "
       "modern clothes, modern buildings, cars, japanese, samurai, chinese, european knight, plate armor, visor, face closeup, portrait, cartoon, cowboy hat, western, taj mahal, dome mosque, snow, snowy peaks, pyramid, chairs, dining table, chandelier, european furniture, wings, balloon")
pipe = DiffusionPipeline.from_pretrained("Lykon/dreamshaper-8", torch_dtype=torch.float32, safety_checker=None)
pipe.load_lora_weights("latent-consistency/lcm-lora-sdv1-5", weight_name="pytorch_lora_weights.safetensors"); pipe.fuse_lora()
pipe.scheduler = LCMScheduler.from_config(pipe.scheduler.config)
parts = sys.argv[1:] or list(PLATES)
for part in parts:
    for key, prompt in PLATES[part]:
        out = os.path.join(OUT, key + ".png")
        if os.path.exists(out):
            continue
        t = time.time()
        im = pipe(prompt + ", " + STYLE, negative_prompt=NEG, width=912, height=512, num_inference_steps=7, guidance_scale=1.6,
                  generator=torch.Generator().manual_seed(abs(hash(key + prompt)) % 10000)).images[0]
        im.save(out); print(key, f"{time.time()-t:.0f}s", flush=True)
print("ALL_DONE", flush=True)
