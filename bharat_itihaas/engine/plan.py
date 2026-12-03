"""Scene timing plan: tightened durations (from narration length) + animation clock mapping."""
import json
import os

from .cine import Scene

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def planned(part):
    p = os.path.join(ROOT, "out", f"durations_{part}.json")
    if os.path.exists(p):
        return {int(k): float(v) for k, v in json.load(open(p)).items()}
    return {}


def make(part, SCENES, VOICED, TEMPO=0.9):
    """Return (build, scene_dur) for a part module.

    - narration-synced scenes (VOICED): keep their 0.9x clock, only the tail is trimmed;
    - other scenes: the animation clock is sped up so the original choreography fits the new length.
    """
    def scene_dur(i):
        return planned(part).get(i + 1, SCENES[i]()[0])

    def build(i, prev_year=None):
        dur, year, layers, label = SCENES[i]()
        new = scene_dur(i)
        pk = plate_kwargs(part, i, layers)
        layers = pk.pop("layers")
        names = {type(l).__name__ for l in layers}
        if "MapLayer" in names:
            pk["tilt"] = 0.5
        caps = CAPTIONS.get(part, [])
        if "Title" not in names and i < len(caps) and caps[i]:
            pk["caption"] = caps[i]
        if part == "part4" and i == len(SCENES) - 1:
            pk["end_black"] = True
        if (i + 1) in VOICED:
            return Scene(new, year, layers, prev_year=prev_year, year_label=label, speed=TEMPO, pivot=VOICED[i + 1],
                         **pk)
        speed = max(1.0, dur / new) if new < dur else 1.0
        return Scene(new, year, layers, prev_year=prev_year, year_label=label, speed=speed, pivot=0.0, **pk)
    return build, scene_dur


# icon layer classes that look 'clip-art' once a real illustration is behind the scene
_ICON_CLASSES = {"Icon", "CityPlan", "RockArt", "Wheel", "ZeroDigits", "BrickBuilding", "QutubMinar", "Coin", "Hampi",
                 "HillFort", "CoinChest", "Train", "WallGate", "ThreeBusts", "March", "OpenBook", "Wheat", "Laptop",
                 "RocketLaunch", "Converge", "ScreenArrow", "Watermark"}


def plate_kwargs(part, i, layers):
    path = os.path.join(ROOT, "out", "plates", f"{part}_s{i + 1:02d}.png")
    if not os.path.exists(path):
        return {"layers": layers}
    names = {type(l).__name__ for l in layers}
    if "MapLayer" in names:
        return {"layers": layers, "plate": path, "plate_mode": "intro", "plate_dark": 0.25, "seed": i}
    keep = [l for l in layers if type(l).__name__ not in _ICON_CLASSES]
    heavy = names & {"Timeline", "Compare", "Quote", "Number", "Title"}
    return {"layers": keep, "plate": path, "plate_mode": "full", "plate_dark": 0.5 if heavy else 0.32, "seed": i}


CAPTIONS = {
    "part1": ["भारत का इतिहास", "भीमबेटका · मेहरगढ़", "सिंधु घाटी सभ्यता", "नगर योजना", "रहस्यमयी लिपि",
              "पतन क्यों हुआ?", "वैदिक काल", "16 महाजनपद", "बुद्ध और महावीर", "सिकंदर", "मौर्य साम्राज्य",
              "सम्राट अशोक", "मौर्य के बाद", "गुप्त साम्राज्य", "नालंदा", "हर्ष और दक्षिण", "पुनरावलोकन"],
    "part2": ["मध्यकालीन भारत", "त्रिकोणीय संघर्ष", "चोल साम्राज्य", "उत्तर-पश्चिम से हमले", "तराइन के युद्ध",
              "दिल्ली सल्तनत", "अलाउद्दीन खिलजी", "मुहम्मद बिन तुगलक", "विजयनगर", "भक्ति और सूफी",
              "मुग़ल शुरुआत", "अकबर", "हल्दीघाटी", "ताजमहल का दौर", "औरंगज़ेब", "छत्रपति शिवाजी महाराज",
              "मुग़लों का पतन"],
    "part3": ["व्यापारी से शासक तक", "यूरोप के व्यापारी", "प्लासी और बक्सर", "ब्रिटिश विस्तार", "आर्थिक नुकसान",
              "समाज सुधार", "1857 की क्रांति", "कांग्रेस की स्थापना", "लोकमान्य तिलक", "1905–1917",
              "जलियाँवाला बाग", "असहयोग आंदोलन", "क्रांतिकारी", "दांडी मार्च", "गोलमेज सम्मेलन", "भारत छोड़ो",
              "नेताजी और आज़ाद हिंद फ़ौज", "आज़ादी की ओर", "विभाजन", "15 अगस्त 1947"],
    "part4": ["आज़ाद भारत", "नियति से मिलन", "रियासतों का विलय", "संविधान", "नेहरू युग", "युद्ध और शांति",
              "हरित क्रांति", "1971", "आपातकाल", "1980 का दशक", "1991 के सुधार", "1990 का दशक", "नया भारत",
              "अंतरिक्ष में भारत", "2014–2024", "अनेकता में एकता", "भारत का इतिहास", None],
}
