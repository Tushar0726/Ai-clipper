"""SDXL-Lightning (4-step, openrail++ licence: commercial use OK) image generation on CPU.
Phase 1 encodes all prompts (text encoders), frees them; phase 2 runs the UNet + VAE.
usage: python3 gen_xl.py <set>   (sets defined in XL_SETS below)  -> assets/xl/<key>.png  1344x768"""
import os, sys, gc, time, torch
from diffusers import StableDiffusionXLPipeline, UNet2DConditionModel, EulerDiscreteScheduler, AutoencoderKL
from huggingface_hub import hf_hub_download
from safetensors.torch import load_file
os.environ.setdefault('HF_HUB_OFFLINE', '1')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = f'{ROOT}/assets/xl'; os.makedirs(OUT, exist_ok=True)
BASE = 'stabilityai/stable-diffusion-xl-base-1.0'
torch.set_num_threads(os.cpu_count())

STYLE = ('cinematic film still from an epic historical war movie, photorealistic, 16th century Rajasthan India, '
         'Rajput and Mughal warriors in authentic period costume, dramatic golden light, volumetric dust, highly detailed, 35mm, anamorphic')
NEG = ('text, watermark, logo, modern clothes, guns, cowboy hat, european knight armour, snow, deformed, extra limbs, two heads, '
       'blurry, cartoon, anime, painting frame, close-up face, portrait')
XL_SETS = {
 'part12': [
  ('x12_a', 'dawn over a narrow rocky mountain pass in the Aravalli hills with yellow turmeric-coloured soil, mist, empty, silence, wide establishing shot'),
  ('x12_b', 'huge Mughal army in battle formation on a dusty plain at sunrise, war elephants with armour and howdahs, green and red banners, cavalry lines, wide aerial shot'),
  ('x12_c', 'Rajput cavalry in saffron turbans and chainmail charging down a rocky hillside out of a narrow pass, swords raised, dust storm, seen from behind, epic wide shot'),
  ('x12_d', 'Mughal front line soldiers breaking and fleeing across a dusty plain, horses rearing, chaos, dust, wide shot'),
  ('x12_e', 'fierce close combat between Rajput and Mughal cavalry, swords clashing, spears, horses, dust and blood-red sunlight, mid shot, motion'),
  ('x12_f', 'two armoured war elephants colliding head to head in battle, tusks, dust, soldiers around, dramatic low angle'),
  ('x12_g', 'storm of arrows flying over a battlefield, dark dust clouds, sun behind, warriors below in silhouette'),
  ('x12_h', 'Mughal court historian in a white turban writing in a manuscript by oil lamp in a tent at night, quill, warm light, seen from the side'),
  ('x12_i', 'battlefield after the charge, banners on the ground, dust settling, wounded horses, smoky golden sunset, wide, sombre'),
 ],
 'part13': [
  ('x13_a', 'Rajput warrior king on a blue-grey white war horse in ornate armour, galloping through a battlefield toward a Mughal war elephant, seen from behind, dust, epic'),
  ('x13_b', 'giant Mughal war elephant with a tall golden howdah, a commander seated inside, armoured, battle dust around, low angle, imposing'),
  ('x13_c', 'white war horse rearing up on its hind legs in front of a huge armoured elephant, rider raising a spear, dramatic silhouette, dust and sunlight'),
  ('x13_d', 'spear flying through dusty air toward the howdah of a war elephant, motion blur, battle'),
 ],
}

def main(set_name):
    items = [(k, p) for k, p in XL_SETS[set_name] if not os.path.exists(f'{OUT}/{k}.png')]
    if not items: print('nothing to do'); return
    t0 = time.time()
    pipe = StableDiffusionXLPipeline.from_pretrained(BASE, unet=None, vae=None, torch_dtype=torch.float32, variant='fp16')
    emb = {}
    with torch.no_grad():
        for k, p in items:
            emb[k] = pipe.encode_prompt(prompt=f'{STYLE}, {p}', negative_prompt=NEG, do_classifier_free_guidance=False, device='cpu')
    sched_cfg = pipe.scheduler.config; del pipe; gc.collect(); print('encoded', len(items), f'{time.time()-t0:.0f}s', flush=True)
    unet = UNet2DConditionModel.from_config(UNet2DConditionModel.load_config(BASE, subfolder='unet'))
    unet.load_state_dict(load_file(hf_hub_download('ByteDance/SDXL-Lightning', 'sdxl_lightning_4step_unet.safetensors'))); unet.eval()
    vae = AutoencoderKL.from_pretrained('madebyollin/sdxl-vae-fp16-fix', torch_dtype=torch.float32)
    pipe = StableDiffusionXLPipeline.from_pretrained(BASE, unet=unet, vae=vae, text_encoder=None, text_encoder_2=None, tokenizer=None, tokenizer_2=None, torch_dtype=torch.float32)
    pipe.scheduler = EulerDiscreteScheduler.from_config(sched_cfg, timestep_spacing='trailing')
    for k, p in items:
        t1 = time.time(); pe, _, ppe, _ = emb[k]
        g = torch.Generator().manual_seed(abs(hash(k)) % 2**31)
        im = pipe(prompt_embeds=pe, pooled_prompt_embeds=ppe, num_inference_steps=4, guidance_scale=0, width=1344, height=768, generator=g).images[0]
        im.save(f'{OUT}/{k}.png'); print(k, f'{time.time()-t1:.0f}s', flush=True)

if __name__ == '__main__':
    main(sys.argv[1])
