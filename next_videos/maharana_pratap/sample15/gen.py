"""Anime-painted vertical plates for the 15s sample (DreamShaper-8 + LCM, CPU)."""
import os, sys, time, torch
from diffusers import DiffusionPipeline, LCMScheduler
torch.set_num_threads(os.cpu_count())
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img"); os.makedirs(OUT, exist_ok=True)
STYLE = ("anime key visual, painterly 2d illustration, cel shading, dramatic cinematic lighting, vibrant orange and deep blue palette, "
         "glowing embers, highly detailed, masterpiece, studio quality")
NEG = ("photo, photorealistic, 3d render, blurry, text, watermark, signature, deformed, extra limbs, bad anatomy, modern clothes, "
       "japanese, samurai, chinese, european knight, plate armor, helmet visor, face closeup")
P = {
 "s1": "silhouette of a lone indian rajput warrior king on a white horse on a rocky hilltop, seen from behind, turban, long spear, "
       "huge blood red full moon, aravalli hills, rajasthan fort far away, dusk sky, wind blowing cape",
 "s2": "rajput warrior on white war horse charging through dust storm on battlefield, seen from behind, raised long spear, "
       "huge army with war elephants ahead in yellow dust haze, burning orange sunset, motion, epic battle",
 "s3": "rajput warrior king on rearing white horse, silhouette against blazing fire and sparks, raised sword striking down, "
       "dust explosion, embers flying, dark smoky battlefield, epic heroic moment",
}
pipe = DiffusionPipeline.from_pretrained("Lykon/dreamshaper-8", torch_dtype=torch.float32, safety_checker=None)
pipe.load_lora_weights("latent-consistency/lcm-lora-sdv1-5", weight_name="pytorch_lora_weights.safetensors"); pipe.fuse_lora()
pipe.scheduler = LCMScheduler.from_config(pipe.scheduler.config)
for arg in sys.argv[1:]:
    k, seed = arg.split(":")
    t = time.time()
    im = pipe(P[k] + ", " + STYLE, negative_prompt=NEG, width=576, height=1024, num_inference_steps=7, guidance_scale=1.6,
              generator=torch.Generator().manual_seed(int(seed))).images[0]
    im.save(f"{OUT}/{k}_{seed}.png"); print(k, seed, f"{time.time()-t:.0f}s", flush=True)
