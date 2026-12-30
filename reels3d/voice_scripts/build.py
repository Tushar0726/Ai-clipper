# Hindi voice scripts for the ten reels: data -> NN-*.txt, index.html, and a per-scene check against timeline.json
import json,re,os
D={}
D['01','Akal Daadh','wisdom']='''hook|shocked|Bhai, tumhare jabde mein ek daant leta hua ho sakta hai, aur tumhe pata bhi nahi!
push|urgent|Aur wo chupchaap saamne wale daant ko dhakka maar raha hai!
gum|pained|Isiliye peeche masooda sooj jata hai...
lock|pained|...muh khulta nahi hai.
days|curious|Tum sochte ho, do din mein theek ho jayega, right?
trap|serious|Lekin jab daant aadha bahar, aadha andar atka ho...
infect|scared|Toh khana phasta hai, bacteria ghusta hai, infection banta hai.
paper|confident|Research kehti hai, duniya mein har chaar mein se ek insaan ki akal daadh phasi hui hai.
city|dramatic|Delhi, Mumbai, Lucknow, Patna... har jagah dentist yahi dekh rahe hain.
small|curious|Aaj kal jabda chhota, lekin daant pure battis chahiye!
small|laughs|Matlab parking chhoti, aur gaadiyan zyada, jam toh lagega!
xray|serious|X-ray mein dikhta hai daant leta hua hai, ya jad nas ke paas hai.
signs|urgent|Agar dard kaan tak jaye, bukhaar aaye, ya soojan badhe...
salt|firm|Toh ghar pe namak paani se kaam nahi chalega, bhai.
anti|whispers|Aur haan, bina doctor ke antibiotic bilkul mat lena.
notall|serious|Har tedhi akal daadh nikalna zaroori nahi hota.
watch|hopeful|Kuch seedhi nikal aati hain, kuch ko doctor sirf watch karte hain.
check|excited|Checklist suno! Dard teen din se zyada?
check|firm|Muh khulna kam? Soojan ya badbu? Dentist ko dikhao.
decide|confident|X-ray karwao, phir hi decide hoga nikalna hai ya nahi.
end|hopeful|Time pe dikha diya, toh bada dard bach sakta hai.
end|excited|Aisi body ki baatein roz chahiye, toh Avyukt Clips ko follow karo!'''
D['02','Appendix','appendix']='''hook|shocked|Bhai, pet ke is dard ko gas samjha, toh jaan ja sakti hai!
urgent|urgent|Kyunki andar ek chhoti si nali phatne wali ho sakti hai!
navel|pained|Pehle dard nabhi ke paas hota hai...
right|pained|...phir right side neeche jaata hai.
gas|curious|Tum sochte ho gas hai, khana heavy ho gaya hoga.
signs|serious|Lekin saath mein ulti, bukhaar, bhookh gayab ho jaye...
notgas|scared|Toh ye sirf gas nahi, appendix ki soojan ho sakti hai.
paper|confident|America ki research kehti hai, sau mein lagbhag saat-aath logon ko ye kabhi na kabhi hota hai.
city|dramatic|Delhi, Mumbai, Lucknow, Patna... emergency mein ye case roz aata hai.
plug|curious|Appendix ka muh band ho jaye...
germs|serious|...toh andar bacteria badhne lagte hain.
wall|serious|Deewar soojti hai, khoon rukta hai...
risk|serious|...phir woh phat sakti hai.
spread|scared|Phatte hi infection poore pet mein phail sakta hai.
walk|urgent|Dard badh raha hai, chalne se dard tez hota hai?
press|firm|Pet dabane pe dard, chhodne pe aur zyada?
hide|whispers|Ghar pe garam sek aur painkiller se mat chhupao, bhai.
relief|serious|Dard achanak kam ho jaye, toh bhi khush mat hona.
trap|scared|Kabhi kabhi phatne ke baad kuch der dard kam lagta hai.
check|urgent|Checklist! Right side dard, bukhaar, ulti, bhookh band?
go|firm|Khana paani roko aur turant hospital jao, wait mat karo.
doctor|confident|Doctor khoon test aur scan karke hi confirm karega.
time|hopeful|Time pe pahunche, toh ilaaj se jaan bach sakti hai.
end|excited|Aisi zaroori body baaton ke liye Avyukt Clips ko follow karo!'''
D['03','Pitte ki Pathri','gallstones']='''hook|shocked|Bhai, tumhare pet mein is waqt pathar ban rahe ho sakte hain, bina kisi dard ke!
plug|urgent|Aur jis din ek pathar nali mein phasa, dard zameen par gira dega!
food|pained|Raat ko tala khana khaya, phir right side upar dard utha.
acid|curious|Tum sochte ho acidity hai, gas upar chadh gayi hogi.
travel|serious|Lekin dard kandhe ya peeth tak jaye...
vomit|serious|...ulti aaye...
attack|scared|Toh ye pitte ki pathri ka attack ho sakta hai.
paper|confident|Research kehti hai, duniya mein har sau mein lagbhag chhe logon ko pitte ki pathri hai.
city|dramatic|Delhi, Mumbai, Lucknow, Patna... ultrasound mein ye roz dikhta hai.
bile|curious|Pitta khana pachane wala ras rakhta hai, samjhe?
thick|serious|Jab ras gaadha ho...
stone|serious|...cholesterol jam ke pathri ban jata hai.
tank|laughs|Matlab tank mein kachra jama, aur pipe band!
fever|urgent|Dard paanch ghante se zyada, bukhaar...
eye|urgent|...ya aankhein peeli?
doctor|firm|Toh ghar pe mat ruko, turant doctor ko dikhao.
totke|whispers|Aur suno, pathri ghulane ke totke pe bharosa mat karo.
silent|serious|Chhoti pathri bina dard ke bhi reh sakti hai.
ultra|hopeful|Doctor ultrasound dekh ke hi sahi raasta batayega.
check|excited|Checklist! Tala khane ke baad right side dard?
check|firm|Ulti, peeth tak dard, ya baar baar attack?
nomed|confident|Ultrasound karwao, khud se ilaaj mat shuru karo.
safe|hopeful|Time pe pata chala, toh complication bach sakta hai.
end|excited|Roz body ke raaz jaanne ke liye Avyukt Clips ko follow karo!'''
D['04','Slip Disc','slipdisc']='''hook|shocked|Bhai, ek galat jhatka, aur kamar ki disc seedha nas par!
leg|urgent|Phir dard kamar se pair tak bijli ki tarah daudta hai!
lift|pained|Jhuk ke wazan uthaya, aur kamar mein kuch atak gaya.
muscle|curious|Tum sochte ho sirf muscle khich gaya hoga, right?
numb|serious|Lekin sunnpan, jhanjhanahat...
weak|serious|...pair mein kamzori aaye...
pinch|scared|Toh disc nas ko daba rahi ho sakti hai, bhai.
paper|confident|Research kehti hai, bees saal ke tees percent logon ki disc ubhri hoti hai, bina dard ke!
city|dramatic|Delhi, Mumbai, Lucknow, Patna... desk job walon mein ye aam hai.
cushion|curious|Do haddiyon ke beech jelly jaisi disc hoti hai.
ring|serious|Bahari hissa kamzor ho...
bulge|serious|...toh jelly bahar ubhar aati hai.
burger|laughs|Jaise burger dabao, toh andar ka hissa bahar nikle!
flagleg|urgent|Pair kamzor ho...
flagbl|urgent|...peshab rokna mushkil ho jaye?
go|firm|Toh wait mat karo, turant hospital jao, bhai.
nolift|whispers|Aur dard mein heavy wazan aur jhukna bilkul band.
noop|serious|Har slip disc ka matlab operation nahi hota.
physio|hopeful|Sahi exercise aur physio se kai log behtar hote hain.
check|excited|Checklist! Kamar dard pair tak jaata hai?
check|firm|Sunnpan, kamzori, ya khansi se dard badhta hai?
mri|confident|Doctor ko dikhao, MRI sirf salah se karwao.
posture|hopeful|Posture sudhara, toh kamar tumhe dhanyavaad degi.
end|excited|Roz body ke raaz ke liye Avyukt Clips ko follow karo!'''
D['05','Stroke','stroke']='''hook|shocked|Bhai, dimag mein bas ek chhota sa thakka...
reveal|shocked|...aur insaan bolna, chalna, sab bhool sakta hai!
cells|urgent|Aur har minute mein dimag ki cells marne lagti hain!
face|pained|Achanak chehra ek side latak gaya, muskurahat tedhi ho gayi.
tired|curious|Tum sochte ho thakaan hai, so jayega toh theek hoga.
arm|serious|Lekin ek haath kamzor...
speech|serious|...bolna ladkhadaye...
signs|scared|Toh ye stroke ke signs ho sakte hain, bhai.
paper|confident|Research kehti hai, har minute lagbhag unnees lakh dimag ki cells mar jaati hain.
city|dramatic|Delhi, Mumbai, Lucknow, Patna...
race|dramatic|...har bade hospital mein ye race chalti hai.
mech|curious|Khoon ka thakka nali band kare, toh dimag ki oxygen ruk jaati hai.
bleed|serious|Kuch stroke khoon behne se bhi hote hain, samjhe?
nomed|firm|Isiliye bina scan ke koi dawai khud mat do.
fast|urgent|Chehra tedha? Haath uth nahi raha? Bolna ajeeb?
call|firm|Time note karo aur turant ambulance bulao, bhai.
nofood|whispers|Paani, khana, ya ghar ka ilaaj bilkul mat do.
gone|serious|Signs theek ho jayein, toh bhi hospital jana hai.
mini|scared|Chhota attack bade stroke ki warning ho sakta hai.
check|urgent|Checklist! Chehra, haath, boli, teeno check karo.
go|firm|Ek bhi gadbad ho, turant hospital pahuncho.
early|confident|Jaldi ilaaj mile, toh dimag bachne ke chance badhte hain.
minute|hopeful|Tumhari ek minute ki tezi, kisi ki zindagi badal sakti hai.
end|excited|Aisi jaan bachane wali baaton ke liye Avyukt Clips ko follow karo!'''
D['06','Piles (Bawaseer)','piles']='''hook|shocked|Bhai, toilet mein khoon dikha, aur tumne kisi ko bataya nahi?
hope|shocked|Yahi chuppi sabse badi galti ban sakti hai!
stop|urgent|Ruko!
signal|urgent|Yeh bawaseer ka pehla signal ho sakta hai, ignore mat karo!
myth|curious|Tum sochte ho bawaseer matlab sirf bahar nikli hui gaanth, hai na?
press|serious|Nahi bhai, andar ki khoon wali nason par zyada pressure padta hai.
swell|dramatic|Phir woh phool jaati hain...
symp|dramatic|...aur toilet jaate waqt dard, khujli ya khoon aa sakta hai.
shame|whispers|Aur sharam ki wajah se log doctor ko batate hi nahi.
paper|confident|Research mein sau mein untaalis logon ko bawaseer mila, aur aadhe se zyada ko koi lakshan nahi tha!
city|confident|Delhi, Mumbai, Lucknow aur Patna ke doctors ek hi baat bolte hain.
risk1|excited|Kabz, zor lagana...
risk2|excited|...lambi der baithna aur kam fiber, yeh chaar cheezein risk badhati hain!
good*|hopeful|Bachna hai? Toh fiber khao, paani piyo aur thoda chalo-phiro.
notall|firm|Lekin suno, har khoon bawaseer nahi hota, isiliye check karwana zaroori hai.
strain|pained|Jab tum zor lagate ho, woh phooli hui nas aur zyada dabti hai.
burn|scared|Phir jalan, sujan...
lump|scared|...aur kabhi-kabhi bahar aayi gaanth wapas bhi nahi jaati.
red1|urgent|Agar khoon baar-baar aaye, tez dard ho...
red2|urgent|...ya kaala stool aaye, turant doctor ko dikhao!
health|serious|Yeh sharam wali baat nahi hai bhai, yeh sehat wali baat hai.
check|hopeful|Aaj se fiber badhao, paani piyo... toilet mein zor mat lagao, roz chalo.
end|excited|Checklist save kar lo, aur body ki sachchai ke liye Avyukt Clips ko follow karo!'''
D['07','Tonsil Stones','tonsil']='''hook|shocked|Bhai, roz brush karte ho, phir bhi muh se badboo?
dots|shocked|Gale mein jhaanko, wahan safed pathar chhupe ho sakte hain!
brush|urgent|Ruko, brush karne se yeh nahi jayega...
reveal|urgent|...yeh tonsil stones ho sakte hain!
myth|curious|Tum sochte ho yeh khana phasa hai ya infection hai, hai na?
party|laughs|Thoda khana, thode germs aur dead cells, teeno milke party kar rahe hain!
pocket|dramatic|Tonsil ke chhote-chhote gaddhon mein yeh jamta hai...
hard|dramatic|...phir sakht dana ban jata hai.
breath|whispers|Aur wahi dana tumhari saans ko chupke se kharab karta hai.
paper|confident|Research mein scan kiya, toh sau mein chhiyalis logon ke tonsil mein stone mile!
city|confident|Delhi, Mumbai, Lucknow aur Patna ke ENT doctors kya kehte hain?
repeat|excited|Baar-baar tonsil infection...
deep|excited|...aur bade gaddhe wale tonsils mein stones zyada bante hain!
rotate*|serious|Tonsil ko andar se dekho, gaddhe kitne gehre hote hain.
notall|firm|Lekin har safed nishan stone nahi hota, infection bhi ho sakta hai.
symp|pained|Gale mein kuch phasa lage, khaansi aaye, kaan mein dard bhi ho sakta hai.
fever|scared|Agar bukhaar, tez dard ya nigalne mein dikkat ho, toh turant doctor ko dikhao!
pin|urgent|Ungli ya pin se nikaaloge, toh khoon aur infection badh sakta hai!
care|serious|Bhai, gale ke saath experiment nahi, samajhdaari chahiye.
check|hopeful|Paani piyo, namak paani se gargle karo...
check|hopeful|...muh saaf rakho, aur baar-baar ho toh doctor ko dikhao.
fresh|confident|Checklist save karo...
end|excited|...aur body ke raaz ke liye Avyukt Clips ko follow karo!'''
D['08','Fatty Liver','fattyliver']='''hook|shocked|Bhai, patle ho? Phir bhi khush mat hona...
reveal|shocked|...tumhare liver par charbi jam rahi ho sakti hai!
silent|urgent|Aur sabse khatarnaak baat, shuru mein dard bhi nahi hota!
myth|curious|Tum sochte ho fatty liver sirf sharab peene walon ko hota hai, hai na?
sugar|serious|Nahi bhai, zyada meetha, cold drink...
more|serious|...motapa aur diabetes bhi wajah ban sakte hain.
cell|dramatic|Liver ke cells ke andar chhoti-chhoti charbi ki boondein jamne lagti hain.
noidea|whispers|Aur report aane tak tumhe pata bhi nahi chalta.
paper|confident|Research kehti hai, India mein har das mein se lagbhag chaar adults ko fatty liver hai!
city|dramatic|Delhi, Mumbai, Lucknow aur Patna mein yeh case tezi se badh rahe hain.
trio|excited|Doctors bolte hain, weight, sugar aur cholesterol, teeno ko saath mein dekho!
layer*|serious|Dhyaan nahi diya, toh liver par charbi badhti hi jaati hai.
grade|firm|Lekin grade sunke ghabrana nahi, sahi jaanch aur salah zaroori hai.
signal|pained|Thakaan, pet ke right side bhaari-pan, yeh signal ho sakte hain, par hamesha nahi.
ignore|scared|Agar ise lambe samay ignore kiya, sujan aur liver damage ka risk badh sakta hai.
red|urgent|Aankhon ya skin mein peelapan, ya tez dard ho, toh turant doctor ko dikhao!
powder|serious|Koi jadui powder liver saaf nahi karta bhai, sach yahi hai.
check|hopeful|Meetha kam, roz chalo... weight control karo, sugar aur lipid test karwao.
heal*|hopeful|Achhi baat ye hai, shuru mein pakda toh liver theek ho sakta hai.
cta|excited|Checklist save karo, aur body ki sachchai ke liye Avyukt Clips ko follow karo!
edu|firm|Yeh sirf education hai, ilaaj nahi.
visit|firm|Report ho toh doctor se salah lo.
end||'''
D['09','Migraine','migraine']='''hook|shocked|Bhai, aadha sir phat raha hai, aur log bolte hain natak mat kar?
drum|shocked|Andar aisa lagta hai jaise koi drum baja raha ho!
not|urgent|Yeh aam sir dard nahi, yeh migraine ka attack ho sakta hai!
myth|curious|Tum sochte ho zyada sochne ya kam paani se sir dard hai, hai na?
signals|serious|Migraine mein dimaag ke signals aur khoon ki nasein zyada sensitive ho jaati hain.
light|dramatic|Phir roshni chubhti hai, awaaz buri lagti hai...
nausea|dramatic|...ulti jaisa mann karta hai.
aura|whispers|Kuch logon ko pehle chamakti lines ya dhundla bhi dikhta hai.
paper|confident|Karnataka ki research mein, har chaar mein se ek insaan ko saal bhar mein migraine hua!
city|dramatic|Delhi, Mumbai, Lucknow aur Patna ke neurologists triggers par zor dete hain.
trig1|excited|Neend kam, khana chhodna, tez khushboo...
trig2|excited|...stress aur screen, sab trigger ban sakte hain!
fly*|serious|Ye sab milke seedha dimaag par asar karte hain.
diary|firm|Har insaan ka trigger alag hota hai, diary banana kaam aata hai.
hours|pained|Dard ghanton tak reh sakta hai, hilne se aur badh sakta hai.
emerg|scared|Lekin achanak sabse tez sir dard, kamzori ya bolne mein dikkat ho, toh rukna mat!
hosp|urgent|Yeh emergency ho sakti hai, turant hospital jao, ghar par wait mat karo!
pain|serious|Baar-baar painkiller khana bhi dard ko aur bigaad sakta hai, bhai.
check|hopeful|Andhere kamre mein leto, paani piyo... trigger note karo, doctor se plan banao.
relief|confident|Checklist save karo...
cta|excited|...aur body ke raaz ke liye Avyukt Clips ko follow karo!
edu|firm|Yeh sirf education hai, ilaaj nahi.
visit|firm|Baar-baar dard ho toh doctor ko dikhao.
end||'''
D['10','Sleep Paralysis','sleepparalysis']='''hook|scared|Bhai, aadhi raat, aankh khuli, aur shareer hil hi nahi raha!
frozen|scared|Cheekhna chahte ho, par awaaz hi nahi nikalti!
ghost|urgent|Ghabrao mat, yeh bhoot nahi hai, yeh sleep paralysis ho sakta hai!
myth|curious|Tum sochte ho koi chhaati par baith gaya hai, hai na?
awake|serious|Asal mein dimaag jaag jata hai...
locked|serious|...par shareer sapne wali band haalat mein rehta hai.
senses|dramatic|Isiliye tum dekh sakte ho, sun sakte ho, par haath-pair hila nahi sakte.
presence|whispers|Kuch logon ko kamre mein koi khada hua bhi mehsoos hota hai.
paper|confident|Research kehti hai, sau mein lagbhag aath logon ko ye kabhi na kabhi hota hai, students mein aur bhi zyada!
city|dramatic|Delhi, Mumbai, Lucknow aur Patna ke sleep doctors yahi samjhate hain.
risk1|excited|Neend ki kami, ulta-seedha schedule, stress...
risk2|excited|...aur peeth ke bal sona risk badha sakta hai!
split*|serious|Dimaag on, body off... bas yahi hai sleep paralysis.
long|firm|Yeh aam taur par kuch second se kuch minute tak rehta hai.
fear|pained|Darr ki wajah se dil tez dhadakta hai, aur waqt bahut lamba lagta hai.
warn|scared|Lekin din mein zyada neend, achanak girna ya baar-baar aisa ho, toh ignore mat karo!
doc|urgent|Yeh neend ki doosri bimari ka signal ho sakta hai, doctor ko dikhao!
calm|serious|Bhai, darr samajh sakta hoon, par jaankari darr ko kam karti hai.
check|hopeful|Roz ek time par so, phone kam karo... side karwat lo, neend poori karo.
peace|confident|Checklist save karo...
cta|excited|...aur body ke raaz ke liye Avyukt Clips ko follow karo!
edu|firm|Yeh sirf education hai, ilaaj nahi.
visit|firm|Baar-baar ho toh sleep doctor se milo.
end||'''
H=os.path.dirname(os.path.abspath(__file__)); days=[]; tot=0
f=lambda x:f'{int(x)//60}:{int(x)%60:02d}'
for (n,name,slug),t in D.items():
    tl=json.load(open(f'{H}/../d{n}-3d/timeline.json'))['all']; a=0; T={}
    for k,d in tl: T[k]=(a,d); a+=d
    L=[l.split('|') for l in t.split('\n')]; seen=[]
    for k,_,_ in L:
        k=k.strip('*'); seen+=[k] if not seen or seen[-1]!=k else []
    assert seen==[k for k,_ in tl],(n,[x for x in [k for k,_ in tl] if x not in seen],[x for x in seen if x not in T])
    L=[(k.strip('*'),e,s) for k,e,s in L if s]; assert all('/' not in s for _,_,s in L)
    txt='\n\n'.join(f'[{e}] {s}' for _,e,s in L); tot+=len(txt); open(f'{H}/{n}-{slug}.txt','w').write(txt+'\n')
    rows=[]
    for i,(k,e,s) in enumerate(L): rows.append([f(T[k][0]) if i==0 or L[i-1][0]!=k else '',e,s])
    w=sum(len(s.split()) for *_,s in L); days.append([int(n),name,rows]); print(n,len(L),'lines',w,'words',len(txt),'chars')
print('total chars',tot)
open(f'{H}/index.html','w').write(open(f'{H}/page.html').read().replace('/*DAYS*/[]',json.dumps(days,ensure_ascii=False)))
