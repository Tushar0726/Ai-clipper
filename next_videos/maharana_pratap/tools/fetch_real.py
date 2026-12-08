"""Fetch real, commercially-usable photos/paintings (CC0, PD, CC BY, CC BY-SA) from Openverse.
Saves to assets/real/<topic>/ and writes assets/real/CREDITS.md (attribution needed for BY / BY-SA in the YouTube description).
usage: python3 fetch_real.py [per_topic=8]"""
import os, sys, json, time, urllib.request, urllib.parse, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = f'{ROOT}/assets/real'
UA = {'User-Agent': 'TYChroniclesResearch/1.0 (educational documentary)'}
N = int(sys.argv[1]) if len(sys.argv) > 1 else 8
TOPICS = {
    'chittorgarh_fort': 'Chittorgarh fort', 'vijay_stambh': 'Vijay Stambh Chittorgarh', 'kumbhalgarh_fort': 'Kumbhalgarh fort',
    'kumbhalgarh_wall': 'Kumbhalgarh wall', 'haldighati': 'Haldighati', 'chetak_smarak': 'Chetak memorial Haldighati',
    'pratap_statue': 'Maharana Pratap statue', 'pratap_painting': 'Maharana Pratap painting', 'haldighati_painting': 'Battle of Haldighati painting',
    'udaipur_city_palace': 'City Palace Udaipur', 'lake_pichola': 'Lake Pichola', 'aravalli': 'Aravalli hills', 'mewar_miniature': 'Mewar painting',
    'akbarnama': 'Akbarnama', 'akbar_portrait': 'Akbar Mughal emperor portrait', 'man_singh': 'Raja Man Singh Amber', 'rajput_sword': 'Rajput sword museum',
    'war_elephant': 'Mughal war elephant painting', 'marwari_horse': 'Marwari horse', 'rajasthan_village': 'Rajasthan village', 'amber_fort': 'Amber fort',
    'gogunda': 'Gogunda', 'chavand': 'Ruined Palace of Maharana Pratap Chavand', 'pratap_museum': 'Maharana Pratap Museum Haldighati', 'chetak': 'Chetak horse statue', 'rajput_armour': 'Indian armour museum', 'jauhar_kund': 'Jauhar kund Chittorgarh',
}
OK_LIC = {'cc0', 'pdm', 'by', 'by-sa'}
def get(url, tries=6):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r: return r.read()
        except Exception as e:
            err = e; time.sleep(20 * (k + 1) if getattr(e, 'code', 0) in (401, 429) else 4 * (k + 1))
    raise err
credits = []
for slug, q in TOPICS.items():
    d = f'{OUT}/{slug}'; os.makedirs(d, exist_ok=True)
    api = 'https://api.openverse.org/v1/images/?' + urllib.parse.urlencode({'q': q, 'page_size': 30, 'license_type': 'commercial,modification'})
    try: res = json.loads(get(api))['results']
    except Exception as e: print('search fail', slug, e); continue
    got = 0
    for r in res:
        if got >= N: break
        if r['license'] not in OK_LIC or (r.get('width') or 0) < 900: continue
        ext = os.path.splitext(urllib.parse.urlparse(r['url']).path)[1].lower() or '.jpg'
        if ext not in ('.jpg', '.jpeg', '.png', '.tif', '.tiff'): continue
        fn = f'{d}/{slug}_{got + 1:02d}_{hashlib.md5(r["url"].encode()).hexdigest()[:6]}{ext}'
        try:
            if not os.path.exists(fn): open(fn, 'wb').write(get(r['url'])); time.sleep(.6)
        except Exception as e: print('  dl fail', r['url'][:80], e); continue
        got += 1
        lic = r['license'].upper() + (' ' + r['license_version'] if r.get('license_version') else '')
        credits.append(f"| {os.path.relpath(fn, OUT)} | {r['title'][:60]} | {r.get('creator') or 'unknown'} | {lic} | {r.get('foreign_landing_url') or r['url']} |")
    print(slug, got, flush=True); time.sleep(15)
with open(f'{OUT}/CREDITS.md', 'w') as f:
    f.write('# Real image credits (Openverse)\n\nCC BY / BY-SA images need credit in the video description. CC0/PDM need none.\n\n| file | title | creator | license | source |\n|---|---|---|---|---|\n')
    f.write('\n'.join(credits) + '\n')
print('done', len(credits))
