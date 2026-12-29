# python3 make_en.py : English photo reel (01-tooth-worm-v3-en) from the Hindi one: same scenes, English screen text, timed to the English voice.
import json,os,re
S='01-tooth-worm-v3'; T=S+'-en'; os.makedirs(T,exist_ok=True)
s=open(f'{S}/scenes.js').read()
for a,b in [("'SURANG'","'TUNNEL'"),("'SHEHER'","cn > 1 ? 'CITIES' : 'CITY'"),("'LOG'","'PEOPLE'"),("'KEEDA'","'WORM'"),("'LAUNG KA TEL'","'CLOVE OIL'"),("'NERVE SUNN:'","'NUMBS IT:'"),("'ILAAJ:'","'CURES IT:'"),("'HAAN'","'YES'"),("'NAHI'","'NO'"),("'SIRF SUNN'","'ONLY NUMBS'"),("'FILLING HI ILAAJ'","'FILLING IS THE CURE'"),("'KULLA'","'RINSE'"),(" saal"," years"),(f"'/{S}/timeline.json'",f"'/{T}/timeline.json'")]:
    assert a in s,a; s=s.replace(a,b)
open(f'{T}/scenes.js','w').write(s)
C={"hook":[(0,0),(.35,.55),(4.55,2.35),(4.85,2.65),(5.2,3.0),(6.1,4.5)],"shock":[(6.1,0),(6.9,1.2),(8.8,3.45),(10.4,5)],
"city":[(10.4,0),(10.65,.35),(11.5,1.15),(12.15,2.15),(12.75,2.95),(13.4,3.85),(15.3,4.7),(16.95,6.2)],
"paper":[(16.95,0),(17.5,1.25),(18.6,2.35),(18.8,2.68),(21.3,5.3)],"villain":[(21.3,0),(22.2,.75),(23.2,2.2),(23.7,2.5),(24.4,3.35),(24.9,3.9),(26.55,6.0)],
"sugar":[(26.55,0),(26.9,.6),(27.8,1.47),(28.6,2.75),(29.5,5.6),(30.05,5.8),(30.8,7.2)],"attack":[(30.8,0),(31.2,.5),(33.7,5.2),(34.4,6.4),(35.6,7.8)],
"pain":[(35.6,0),(36.6,1.15),(37.25,3.1),(38.1,3.55),(38.6,5.5),(40.1,7.7)],"clove":[(40.1,0),(40.6,.95),(42.0,2.3),(43.1,4.0),(43.5,4.4),(45.95,7.4)],
"truth":[(45.95,0),(46.9,2.15),(47.5,3.2),(49.5,5.3),(50.9,6.9)],"cta":[(50.9,0),(51.2,.85),(52.3,2.6),(53.3,4.4),(54.7,7.12),(56.0,8.55),(59.5,11)]}
CAP={"hook":"WORM?:1.26 | *NOT:4.68 *A:4.94 *WORM!:5.06","shock":"A:6.22 *TUNNEL:6.3 | IS:6.66 FORMING:6.9 *NOW:8.08","city":"EVERY:15.02 *CITY:15.34 | SAME:15.96 *STORY:16.28","paper":"*9:18.74 OUT:19.42 OF:19.64 | 10:19.78 *PEOPLE:20.08",
"villain":"REAL:21.55 VILLAIN:21.68 | *BACTERIA:25.6","sugar":"JUST:28.72 | #3:28.9 *MINUTES:29.24","attack":"#30:32.99 *MINUTES:33.43 | OF:33.6 ACID:33.75 ATTACK:33.9","pain":"*PAIN:37.33 | AT:38.09 *2:38.23 *AM:38.41",
"clove":"CLOVE:40.25 OIL:40.63 | *NOT:43.09 A:43.25 *CURE:43.4","truth":"ENAMEL:46.07 *NEVER:46.43 | GROWS:46.83 *BACK:47.11","cta":"*FOLLOW:54.63 *ME:54.83 | @avyuktclips.en:55.35"}
SAY={"hook":"See that? A worm coming out of the tooth! Wait brother, this is not a worm at all.","shock":"A tunnel is forming inside your tooth right now. And you do not even know it.","city":"Delhi or Mumbai, Lucknow or Patna, Jaipur or anywhere, every city has the same story.","paper":"Look at this paper, research says 9 out of 10 people have cavities.",
"villain":"The villain is not a worm, its name is Streptococcus mutans. It is bacteria.","sugar":"You drank tea, you ate a biscuit, in just 3 minutes they made acid.","attack":"And that acid kept dissolving your tooth for 30 minutes. You did not even notice.","pain":"The tunnel reached the nerve, then pain woke you at 2 am. Has that happened to you?",
"clove":"Clove oil numbs the nerve. Yes. Cure? No. It only numbs. It does not cure.","truth":"Enamel never grows back, brother. Once the tunnel forms, filling is the only cure.","cta":"Rinse after sweets, brush at night, dentist once a year. Follow me. I will tell you such truths every day."}
json.dump({"all":[[k,round(c[-1][0]-c[0][0],3)] for k,c in C.items()],"old":json.load(open(f'{S}/timeline.json'))['old'],"warp":{k:[[round(a-c[0][0],3),b] for a,b in c] for k,c in C.items()}},open(f'{T}/timeline.json','w'))
json.dump({"lang":"en","disclaimer":"For information only. If it hurts, see a dentist.","scenes":{k:[SAY[k],""] for k in C},"captions":CAP},open(f'{T}/overlay.json','w'),indent=1)
