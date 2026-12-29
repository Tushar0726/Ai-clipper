# python3 sync_voice.py : fit the 82 s scenes to the recorded voice. Cues are (second in the voice, second inside the original scene).
import json
OLD=[["hook",5],["shock",5],["city",7],["paper",7],["villain",7],["sugar",8],["attack",8],["pain",8],["clove",8],["truth",8],["cta",11]]
C={"hook":[(0,0),(.35,.55),(3.1,2.35),(3.4,2.65),(4.75,3.0),(5.9,4.5)],"shock":[(5.9,0),(8.2,1.4),(9.8,3.45),(11.3,5)],
"city":[(11.3,0),(11.8,.35),(12.55,1.15),(13.25,2.15),(13.9,2.95),(14.75,3.85),(15.3,4.7),(16.2,6.2)],
"paper":[(16.2,0),(17.5,1.25),(18.75,2.35),(19.45,2.68),(21.35,5.3)],"villain":[(21.35,0),(22.45,.75),(23.3,2.2),(24.1,2.5),(24.9,3.35),(25.4,3.9),(27.0,6.0)],
"sugar":[(27.0,0),(27.6,.6),(28.4,1.47),(29.25,2.75),(30.2,5.6),(30.7,5.8),(31.45,7.2)],"attack":[(31.45,0),(31.8,.5),(34.6,5.2),(35.4,6.4),(36.45,7.8)],
"pain":[(36.45,0),(37.6,1.15),(38.35,3.1),(39.0,3.55),(39.6,5.5),(41.15,7.7)],"clove":[(41.15,0),(42.2,.95),(43.45,2.3),(44.5,4.0),(44.9,4.4),(47.3,7.4)],
"truth":[(47.3,0),(48.75,2.15),(49.4,3.2),(50.7,5.3),(51.55,6.9)],"cta":[(51.55,0),(52.8,.85),(53.85,2.6),(55.2,4.4),(55.95,7.12),(57.3,8.55),(60.5,11)]}
CAP={"hook":"KEEDA?:1.6 | *NAHI:3.1 *BHAI!:3.35","shock":"*ABHI:7.1 *SURANG:8.18 | BAN:8.86 RAHI:8.98 HAI:9.2","city":"HAR:14.66 *SHEHER:14.82 MEIN:15.12 | YEHI:15.28 *HAAL:15.52","paper":"10:18.9 MEIN:19.1 SE:19.3 | *9:19.56 *LOG:19.9",
"villain":"ASLI:21.74 VILLAIN:21.95 | *BACTERIA:25.9","sugar":"SIRF:29.3 | #3:29.5 *MINUTE:29.94","attack":"#30:32.64 *MINUTE:33.1 | TAK:33.44 ATTACK:34.1","pain":"RAAT:38.74 KO:38.9 | *DARD:39.5 KYUN?:40.48",
"clove":"LAUNG:41.4 TEL:42.2 =:42.4 | *ILAJ:43.76 *NAHI:44.48","truth":"ENAMEL:47.5 DOBARA:48.28 | *NAHI:48.66 *BANTA:48.88","cta":"*FOLLOW:55.95 *KARO:56.2 | @avyukt.clips:56.7"}
for T in ('01-tooth-worm-v3','01-tooth-worm-3d'):
    json.dump({"all":[[k,round(c[-1][0]-c[0][0],3)] for k,c in C.items()],"old":OLD,"warp":{k:[[round(a-c[0][0],3),b] for a,b in c] for k,c in C.items()}},open(f'{T}/timeline.json','w'))
    o=json.load(open(f'{T}/overlay.json')); o['captions']=CAP; json.dump(o,open(f'{T}/overlay.json','w'),indent=1)
