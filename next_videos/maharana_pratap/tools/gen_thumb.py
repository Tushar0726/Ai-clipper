"""Thumbnail portrait candidates (painted epic style, like top history-channel thumbnails). -> assets/xl/th_*.png"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_xl as G
G.STYLE = ('epic digital oil painting, highly detailed historical illustration, dramatic cinematic lighting, rich warm colours, '
           'golden hour, Indian historical epic poster art, sharp focus, 16th century Rajasthan')
G.NEG = ('text, watermark, logo, letters, modern clothes, guns, european knight, deformed, extra limbs, two heads, bad anatomy, '
         'blurry, cartoon, anime, photo frame, ugly face, cross-eyed')
KING = ('Maharana Pratap, majestic Rajput king, strong proud face, thick upturned moustache and sideburns, fierce determined eyes looking into the distance, '
        'steel helmet wrapped with a saffron orange turban, chainmail and ornate steel armour, gold jewellery, holding a long spear')
G.XL_SETS['thumb'] = [
    ('th_a', f'{KING}, three-quarter portrait on the right side of the frame, beside his white war horse Chetak in ornate armour, '
             'Mewar fort on a hill and a battle with war elephants in the background, saffron flag, dramatic stormy golden sky'),
    ('th_b', f'{KING}, riding a rearing white horse Chetak with an elephant trunk mask, close heroic low angle, on the right side, '
             'Haldighati battlefield with dust and war elephants behind, blazing sunset sky'),
    ('th_c', f'{KING}, upper body portrait on the right side of the frame, white horse head beside him, '
             'burning battlefield and Kumbhalgarh fort behind, embers in the air, dark dramatic sky with golden light'),
]
if __name__ == '__main__':
    G.main('thumb')
