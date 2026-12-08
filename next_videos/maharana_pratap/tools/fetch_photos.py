"""Slowly fetch lead images of Wikipedia articles (polite pacing; resumable). Writes photos/<key>.jpg + .json meta."""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "photos")
UA = {"User-Agent": "EduHistoryVideo/0.1 (educational documentary; low-rate)"}

ITEMS = {
    "mp_painting": "Maharana Pratap", "chittor": "Chittor Fort", "kumbhalgarh": "Kumbhalgarh", "haldighati": "Battle of Haldighati",
    "haldighati_pass": "Haldighati", "chetak": "Chetak", "udaipur": "Udaipur", "city_palace": "City Palace, Udaipur",
    "gogunda": "Gogunda", "chavand": "Chavand", "bhamashah": "Bhamashah", "panna_dai": "Panna Dai", "akbar": "Akbar",
    "man_singh": "Man Singh I", "jhala_man": "Jhala Man Singh", "amar_singh": "Amar Singh I", "udai_singh": "Udai Singh II",
    "rana_sanga": "Rana Sanga", "siege_chittor": "Siege of Chittorgarh (1567–1568)", "dewair": "Battle of Dewair",
    "vijay_stambh": "Vijay Stambha", "aravalli": "Aravalli Range", "bhil": "Bhil people", "mewar": "Kingdom of Mewar",
    "rana_kumbha": "Rana Kumbha", "badayuni": "Abd al-Qadir Bada'uni", "abul_fazl": "Abu'l-Fazl ibn Mubarak",
    "pichola": "Lake Pichola", "chetak_smarak": "Chetak Smarak", "meera": "Mirabai", "rahim": "Abdul Rahim Khan-i-Khanan",
}


def get(url, binary=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    return data if binary else json.loads(data)


os.makedirs(OUT, exist_ok=True)
keys = sys.argv[1:] or list(ITEMS)
for k in keys:
    if os.path.exists(os.path.join(OUT, k + ".json")):
        continue
    title = ITEMS[k]
    for attempt in range(6):
        try:
            s = get("https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(title.replace(" ", "_")))
            img = (s.get("originalimage") or s.get("thumbnail") or {}).get("source")
            meta = {"key": k, "article": title, "image": img}
            if img:
                src = img.split("?")[0]
                # prefer a ~2400px thumbnail for big originals
                data = get(src, binary=True)
                ext = os.path.splitext(src)[1].lower() or ".jpg"
                with open(os.path.join(OUT, k + ext), "wb") as f:
                    f.write(data)
                meta["file"] = k + ext
                meta["commons_file"] = urllib.parse.unquote(src.rsplit("/", 1)[-1])
            json.dump(meta, open(os.path.join(OUT, k + ".json"), "w"), indent=1)
            print("ok", k, meta.get("file"), flush=True)
            break
        except Exception as e:
            wait = 20 * (attempt + 1)
            print("retry", k, str(e)[:60], "wait", wait, flush=True)
            time.sleep(wait)
    time.sleep(8)
print("FETCH_DONE", flush=True)
