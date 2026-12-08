"""Plate prompts for the Maharana Pratap documentary (part -> list of (key, prompt)).
Rule: Maharana Pratap only as silhouette / from behind / far away; never a clear face."""

MP = "lone rajput warrior king in saffron turban, dark steel chainmail and red sash, long spear, seen from behind"
CHETAK = "majestic blue-grey white stallion with ornate rajput horse armour"
MUGHAL = "mughal army with green and red banners, war elephants, armoured cavalry"
MEWAR = "rajput cavalry in saffron turbans with spears and round shields"
FORT = "massive rajasthani hill fort with high stone walls on aravalli hills"

PLATES = {
 "part1": [
  ("p01_a", "narrow yellow dirt mountain pass at dawn, dust in the air, fallen spears and shields on the ground, aftermath of battle, aravalli hills"),
  ("p01_b", f"single wounded {CHETAK} with one rider galloping away through dusty ravine, wide shot from far behind, dramatic sunset"),
  ("p01_c", "two mughal horsemen in white turbans and green robes with raised curved swords chasing through dusty ravine, dramatic backlight"),
  ("p01_d", f"{MP} on horseback turning his head on a ridge, silhouette against blazing orange sky, epic"),
 ],
 "part2": [
  ("p02_a", "aerial view of aravalli hills of mewar rajasthan, rolling rocky green hills, lakes, golden light, mist in valleys"),
  ("p02_b", "ancient shiva temple of eklingji in stone, carved spires, oil lamps, devotees, rajasthan, golden evening"),
  ("p02_c", "tall carved sandstone victory tower vijay stambh on chittor fort, nine storeys, dramatic sky"),
  ("p02_d", "battle-scarred one-eyed rajput king with many wounds on horseback, silhouette, war of khanwa, cannons smoke"),
  ("p02_e", f"{MEWAR} charging across open plain against cannons and smoke, 16th century battle"),
 ],
 "part3": [
  ("p03_a", "rajasthani palace corridor at night, oil lamps, long shadows, carved arches, tense atmosphere"),
  ("p03_b", "rajasthani nurse woman in simple dress hiding a sleeping royal baby in a woven fruit basket, candlelight, from behind"),
  ("p03_c", "servant carrying covered fruit basket out of fort gate at night, torches, guards, secret escape"),
  ("p03_d", "shadow of a man with drawn sword on palace wall, empty cradle, moonlight through jali window"),
  ("p03_e", "grieving rajasthani woman seen from behind in dark palace room, single oil lamp, sorrow"),
 ],
 "part4": [
  ("p04_a", "kumbhalgarh fort with huge long wall winding over aravalli hills, sunrise, epic wide shot"),
  ("p04_b", "rajput palace courtyard celebration of royal birth, drums, flower petals, lamps, festive night"),
  ("p04_c", "rajput boy and bhil tribal boys practicing archery in forest, bows and arrows, dappled sunlight, from behind"),
  ("p04_d", "young indian rajput boy in small saffron turban riding a horse bareback through forest stream, bhil tribal friends running alongside"),
  ("p04_e", "rajput queen alone in palace window, politics, other courtiers whispering behind curtains, evening"),
 ],
 "part5": [
  ("p05_a", "rajput royal wedding procession, decorated horses and elephants, saffron and red, torches, night"),
  ("p05_b", "rajput prince in turban and princess in red odhni sitting together on a rajasthani fort terrace at sunset, seen from behind, hills and lake"),
  ("p05_c", "rajput queen in simple clothes cooking in forest camp, children, dignity, warm firelight, from behind"),
 ],
 "part6": [
  ("p06_a", "royal hunt in aravalli forest, two rajput princes on horseback with bow and spear, deer running, dust"),
  ("p06_b", "two rajput princes facing each other with drawn swords in forest clearing, tense standoff, silhouettes"),
  ("p06_c", "old priest stepping between two drawn swords in forest, dramatic light, silhouettes"),
  ("p06_d", "lone rajput rider leaving through fort gate at dusk, seen from behind, long shadow, sad"),
 ],
 "part7": [
  ("p07_a", "grand mughal court of akbar at agra, throne, nobles in rows, red sandstone pillars, rich carpets"),
  ("p07_b", f"chittorgarh fort on long plateau surrounded by huge mughal army camp, tents and smoke, aerial view"),
  ("p07_c", "mughal sappers digging tunnel under fort wall at night, gunpowder barrels, lanterns"),
  ("p07_d", "massive explosion breaching stone fort wall at night, debris and fire, siege"),
  ("p07_e", "rajput warriors repairing broken fort wall by torchlight, musket fire from far away, night siege"),
 ],
 "part8": [
  ("p08_a", "huge fire glow rising behind fort walls at night, sparks into dark sky, seen from far away, solemn, no people visible"),
  ("p08_b", "rajput warriors in saffron robes walking out of an opened stone fort gate at dawn, swords drawn, seen from behind, fort walls"),
  ("p08_c", "wounded rajput warrior sitting on another warrior's shoulders fighting with two swords, battle chaos, silhouette"),
  ("p08_d", "two stone statues of rajput warriors on elephants at the gate of a red sandstone mughal fort"),
  ("p08_e", "smoke over ruined fort at sunset, crows, silence after battle"),
 ],
 "part9": [
  ("p09_a", "lake pichola udaipur with palaces and hills at golden hour, 16th century, boats"),
  ("p09_b", "funeral pyre at dusk with rajput nobles standing in silence, smoke, gogunda hills"),
  ("p09_c", "empty royal throne in rajput darbar hall, a young prince stepping towards it, nobles entering angrily"),
  ("p09_d", f"{MP} being crowned, nobles bowing, torches, seen from behind, majestic"),
 ],
 "part10": [
  ("p10_a", "mughal envoy with entourage on horses arriving at a rajput camp among dry rocky aravalli hills, banners, warm light"),
  ("p10_b", "royal indian feast laid on floor carpets in a rajasthani lakeside pavilion, brass thali plates, low cushions, oil lamps, no chairs, empty seat of honour"),
  ("p10_c", "angry nobleman rising from feast and leaving, silhouette against lake sunset"),
 ],
 "part11": [
  ("p11_a", "villagers with bullock carts migrating into the hills, abandoned fields, burning stubble, dusty"),
  ("p11_b", "bhil tribal archers gathering on rocks with bows, war paint, forest, dramatic"),
  ("p11_c", "rajput war council around a campfire in dry rocky aravalli hills at night, warriors in turbans, swords, seen from behind"),
  ("p11_d", "afghan pathan general in turban with sword leading rajput vanguard, seen from behind, dawn"),
 ],
 "part12": [
  ("p12_a", "haldighati pass with yellow turmeric coloured soil, narrow valley between rocky hills, morning haze, empty"),
  ("p12_b", f"{MUGHAL} massed in a valley, banners, morning dust, wide shot"),
  ("p12_c", f"{MEWAR} charging down the rocky hillside like a storm, dust clouds, epic wide"),
  ("p12_d", "chaotic medieval indian battle, swords clashing, war elephants, spears, yellow dust everywhere"),
  ("p12_e", "mughal soldiers fleeing in dust, broken banners, panic"),
 ],
 "part13": [
  ("p13_a", "white horse wearing an ornate decorative elephant trunk mask over its face, rajput horse armour, rider in saffron, battlefield dust"),
  ("p13_b", "mughal general on armoured war elephant in tall howdah, battle around, dust and arrows"),
  ("p13_c", "rajput warrior on white horse rearing up against a giant war elephant, horse front hooves on the elephant's head, rider throwing a spear, epic silhouette"),
  ("p13_d", "elephant with sword tied to trunk swinging at horse legs, battle dust, dramatic"),
 ],
 "part14": [
  ("p14_a", "rajput warriors falling in battle, dusk, father and three sons fighting back to back, silhouettes"),
  ("p14_b", "rajput warrior holding a tall red royal umbrella high above the battle, crowd of fighting soldiers, dust"),
  ("p14_c", "rajput chieftain on horseback holding a tall red royal umbrella aloft and shouting, mughal soldiers charging towards him, heroic, silhouette"),
  ("p14_d", "fallen royal parasol on battlefield at sunset, broken spears, silence"),
 ],
 "part15": [
  (f"p15_a", f"wounded {CHETAK} leaping across a wide stream with rider, slow motion, splashes, dramatic sunset"),
  ("p15_b", "rajput horseman galloping after two mughal riders in rocky ravine, dust, sunset"),
  ("p15_c", "two brothers embracing beside a dying horse under a tree, sunset, silhouettes, emotional"),
  ("p15_d", "small stone memorial chhatri for a horse on a hill at sunset, haldighati"),
 ],
 "part16": [
  ("p16_a", "royal war elephant being led away in chains to mughal camp, sad, dust"),
  ("p16_b", "mughal army occupying a hill fort, banners raised over rajput gates, smoke"),
  ("p16_c", f"{MP} standing alone on a rocky hilltop looking at distant captured fort, wind, dusk"),
 ],
 "part17": [
  ("p17_a", "simple meal served on leaf plates on the forest floor, rajput warriors sitting, campfire"),
  ("p17_b", "bed of dry grass in a rock cave, sword resting beside it, moonlight"),
  ("p17_c", "close up still life of a golden thali plate with a single green leaf under it, on a red carpet, soft lamp light"),
  ("p17_d", f"{MP} walking through rainy forest with few loyal warriors, seen from behind"),
 ],
 "part18": [
  ("p18_a", "woven baskets hanging high in trees, rajput children hidden, bhil guards below with bows, forest"),
  ("p18_b", "bhil archers ambushing a mughal outpost at night, flaming arrows, chaos"),
  ("p18_c", "maze-like aravalli forest hills from above, mist, tiny mughal patrol lost"),
  ("p18_d", "ornate golden royal sun emblem on a heraldic shield on dark red cloth, rajput crest, crossed spears, no people"),
 ],
 "part19": [
  ("p19_a", "rajput queen grinding wild grass seeds on stone in forest cave, children watching, dim firelight"),
  ("p19_b", "wild cat running off with a piece of flatbread in the forest, little girl crying from behind"),
  ("p19_c", "lone rajput warrior sitting by a dying campfire in a rock cave at night, head bowed, seen from behind, silhouette, sorrow"),
 ],
 "part20": [
  ("p20_a", "male poet in rajasthani turban writing on paper by an oil lamp, sitting on a floor carpet in a mughal palace room, night"),
  ("p20_b", "messenger riding at night through desert with a sealed letter, moonlight"),
  ("p20_c", f"{MP} reading a letter by torchlight in a cave, then raising his sword, silhouette, determination"),
 ],
 "part21": [
  ("p21_a", "rajasthani merchant minister bowing and offering chests overflowing with gold coins and jewels, forest camp"),
  ("p21_b", "open treasure chests with gold coins and silver in firelight, close up"),
  ("p21_c", f"{MP} receiving the treasure with folded hands, seen from behind, warriors watching"),
 ],
 "part22": [
  ("p22_a", f"new rajput army assembling with fresh horses and weapons, saffron banners, sunrise, hills"),
  ("p22_b", "mughal fortified outpost of dewair in a mountain valley, walls and tents"),
  ("p22_c", "rajput cavalry in saffron turbans charging down dry rocky aravalli hills onto a mughal camp, dust clouds, epic wide"),
  ("p22_d", "rajput warrior king's sword strike cleaving an armoured rider and horse, flash of light, epic silhouette"),
  ("p22_e", "young rajput prince hurling a spear through an armoured horseman, dust explosion, silhouette"),
  ("p22_f", "mughal soldiers fleeing from burning outpost, rajput victory banners raised"),
 ],
 "part23": [
  ("p23_a", "veiled noblewomen being escorted with respect on palanquins by rajput guards, mountain road"),
  ("p23_b", "rajput father scolding his son in a war tent, lamp light, silhouettes"),
  ("p23_c", "mughal general and poet reading in a tent, books and calligraphy, contemplative"),
 ],
 "part24": [
  ("p24_a", "chavand small hill capital with new palace, villages, green fields, rajasthan, peaceful morning"),
  ("p24_b", "farmers ploughing fields and building a stepwell, rajasthan village revival, golden light"),
  ("p24_c", "chamunda mata temple on hill at chavand, flags, lamps, dusk"),
  ("p24_d", "mewar miniature painting artists painting in a royal workshop, colours and brushes"),
 ],
 "part25": [
  ("p25_a", f"{MP} drawing a huge bow in forest, strain, seen from behind"),
  ("p25_b", "dim royal chamber, nobles gathered around a bed, oil lamps, sorrow, no face visible"),
  ("p25_c", "rajput nobles raising hands to take an oath, lamp light, determination"),
  ("p25_d", "funeral pyre at chavand at sunset, smoke rising to sky, mourners from behind"),
 ],
 "part26": [
  ("p26_a", "akbar's court at lahore, messenger kneeling with news, emperor on throne far away, silence"),
  ("p26_b", "charan poet reciting before the mughal emperor in a grand hall, courtiers shocked, wide shot"),
 ],
 "part27": [
  ("p27_a", "maharana pratap memorial statue on horseback on a hill at sunset, silhouette, udaipur"),
  ("p27_b", "rajput warrior, bhil archer, afghan soldier and merchant standing together, silhouettes at sunset"),
  ("p27_c", "chittorgarh fort at golden hour today, vast walls, tourists far away"),
 ],
 "part28": [
  (f"p28_a", f"{MP} on {CHETAK} on a hilltop, huge setting sun, saffron banner waving, epic final shot"),
  ("p28_b", "aravalli hills at dusk with a single saffron flag on a fort, stars appearing"),
 ],
}
