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
    # key: wikipedia article title
    "bhimbetka": "Bhimbetka rock shelters", "mehrgarh": "Mehrgarh", "mohenjodaro": "Mohenjo-daro",
    "greatbath": "Great Bath, Mohenjo-daro", "lothal": "Lothal", "dholavira": "Dholavira",
    "indus_seal": "Pashupati seal", "priest_king": "Priest-King (sculpture)", "dancing_girl": "Dancing Girl (sculpture)",
    "indus_script": "Indus script", "rigveda": "Rigveda", "upanishads": "Upanishads", "magadha": "Magadha",
    "buddha": "Gautama Buddha", "mahavira": "Mahavira", "porus": "Battle of the Hydaspes",
    "chanakya": "Chanakya", "maurya": "Maurya Empire", "ashoka_pillar": "Pillars of Ashoka",
    "lion_capital": "Lion Capital of Ashoka", "sanchi": "Sanchi", "kalinga": "Kalinga War", "gandhara_art": "Gandhara art",
    "ajanta": "Ajanta Caves", "aryabhata": "Aryabhata", "nalanda": "Nalanda mahavihara", "mahabalipuram": "Shore Temple",
    "kailasa": "Kailasa temple, Ellora", "brihadeeswarar": "Brihadisvara Temple, Thanjavur", "somnath": "Somnath temple",
    "qutub": "Qutb Minar", "hampi": "Hampi", "vittala": "Vittala Temple", "kabir": "Kabir", "guru_nanak": "Guru Nanak",
    "panipat1": "First Battle of Panipat", "fatehpur": "Fatehpur Sikri", "akbar": "Akbar", "haldighati": "Battle of Haldighati",
    "taj": "Taj Mahal", "red_fort": "Red Fort", "raigad": "Raigad Fort", "shivaji": "Shivaji", "panipat3": "Third Battle of Panipat",
    "vasco": "Vasco da Gama", "plassey": "Battle of Plassey", "tipu": "Tipu Sultan", "seringapatam": "Siege of Seringapatam (1799)",
    "rammohan": "Ram Mohan Roy", "savitribai": "Savitribai Phule", "first_train": "Bori Bunder", "rebellion1857": "Indian Rebellion of 1857",
    "lakshmibai": "Rani of Jhansi", "inc1885": "Indian National Congress", "tilak": "Bal Gangadhar Tilak",
    "jallianwala": "Jallianwala Bagh", "noncoop": "Non-cooperation movement", "bhagat": "Bhagat Singh",
    "saltmarch": "Salt March", "roundtable": "Round Table Conferences (India)", "quitindia": "Quit India Movement",
    "bose": "Subhas Chandra Bose", "ina": "Indian National Army", "independence": "Indian Independence Act 1947",
    "partition": "Partition of India", "nehru": "Jawaharlal Nehru", "gandhi": "Mahatma Gandhi", "patel": "Vallabhbhai Patel",
    "constitution": "Constitution of India", "ambedkar": "B. R. Ambedkar", "bhakra": "Bhakra Dam",
    "shastri": "Lal Bahadur Shastri", "green_rev": "Green Revolution in India", "isro": "Indian Space Research Organisation",
    "war1971": "Indo-Pakistani war of 1971", "wc1983": "1983 Cricket World Cup", "pokhran": "Pokhran-II",
    "kargil": "Kargil War", "bengaluru": "Bangalore", "chandrayaan3": "Chandrayaan-3", "mangalyaan": "Mars Orbiter Mission",
    "parliament": "Parliament House (India)",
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
