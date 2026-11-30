# JEELIVE.AI website: app ke saath poora sync aur baki saara kaam, 12 charan mein

> Yeh Owner ka manzoor kiya hua 12 charan ka plan hai, akshar-ba-akshar. 30 Nov 2026 ko `plan/plan.md` se yahan rakha gaya, jab `plan/plan.md` mein naya (tags format aur app sync) plan aaya. Charan 12 ka bacha kaam isi file se chalta hai.

Website aur app ek hi platform hain: ek account, wahi paper, wahi attempt, wahi result. Is plan mein website ka bacha hua saara kaam 12 chhote charan mein baanta gaya hai, aur har charan ke ant mein uski apni jaanch hoti hai.
Pehle woh banta hai jo AITS Day 1 (9 Dec 2026) aur app ke store build se pehle chahiye; phir chapter, tags aur High chance; phir 2027 Jan Attempt aur Matched (20 Jan 2027 se pehle); sabse ant mein asli data par jaanch.

## Kiske liye
- **Owner (Super Admin):** switch, upload, students, final check, "deploy".
- **Students:** ek hi account se website (browser) aur app: test, result, analysis, leaderboard.
- **App team:** har darwaze ka shape aur haalat, likhit jawab ke saath.
- **Agla agent:** is file se kaam uthata hai. Yeh file 29 Nov ke plan ki jagah leti hai; uske manzoor faisle isme laaye gaye hain (purane shabd git history mein).

## Core features aur experience

### 0. Owner ke niyam (plan ka hissa; har charan par lagu)

1. Kaam chhote aur poore pockets mein. Ek pocket ka badlav doosre pocket ko nahi chhoota.
2. Jaldi nahi. Quality pehle. Adhoora ya bina jaanch ka kaam "ho gaya" nahi likha jata.
3. Jo ban chuka hai use bahut sambhal kar: koi paper, attempt, score, rank ya result nahi badalta.
4. Har charan ke ant mein uski jaanch. Pass hone par hi agla charan. Fail ho to pehle wajah, phir sudhaar, phir dobara jaanch.
5. Manzoor phase ke andar kaam nahi rukta aur beech mein Owner se sawaal nahi poochha jata. Jo pocket atke, use surakshit chhod kar agla pocket chalta hai; atki cheez report mein likhi jaati hai.
6. Har naya vyavahaar switch ke peeche, Off se shuru. Off par jawab akshar-ba-akshar pehle jaisa.
7. Sirf jodna. Kisi purane darwaze ya field ka naam ya shape nahi badalta.
8. Kuch delete nahi hota. Ek hi apvaad: student ki apni maang par uske account se number aur naam hatna (hissa 6).
9. Deploy sirf Owner ke "deploy" likhne par (hissa 16).
10. `LiveSeries.js` nahi chhui jaati. Rapid Fire ka code nahi chhua jata. Owner ke asli account se koi jaanch kuch nahi likhti.
11. Jaanch alag test database par, ek samay mein ek. Naya test apna test database nahi hatata; uska naam ek list mein likha jata hai; safai Owner ke kehne par.
12. Capacity (1 lakh students) ka daava sirf test ke saboot par.

### 1. Ek account, dono jagah (Owner ke sawaal ka jawab)

**Haan, samajh sahi hai.** Ek phone number + PIN = ek hi account. Account ka ghar website hai; app usi account se chalta hai. Test kahin bhi diya jaye, attempt, result aur analysis website ke paas rehte hain aur dono jagah dikhte hain.

| Cheez | Kahan rakhi hai | Dono jagah dikhti hai? |
| --- | --- | --- |
| Account (number + PIN), naam | Website | Haan |
| Paper, attempt, result, analysis, My Tests, Misfire | Website | Haan |
| AITS aur leaderboard | Website | Haan |
| Rank ke tool, Mission, Dream College ka data | App ka server | Haan; website wahin se padhti hai |
| "Meri details" (Rank ki) | Aaj phone ya browser mein, alag-alag | Abhi nahi; charan 6 ke baad haan |
| Rapid Fire | Sirf app | Website par sirf Play Store ka button |

- Farq sirf **screen** ka hota hai, account ka nahi. Misaal: High chance ka mock app mein bane to website ke My Tests mein bhi dikhta hai. Par mock **banane ka page** website par tabhi hota hai jab website apna page banaye.
- Owner ka faisla: High chance aur Matched ke page website par bhi bante hain, app jaise.
- Kitna pakka: alag test database par dono taraf se jaancha gaya (39 / 39). App ne 29 Nov ko live par TEST account bana kar paper banaya aur result dekha. Website ki taraf se asli phone par nahi dekha gaya.
- Live par dono taraf ka ek check (app mein bana account website par sign-in, aur ulta; dono jagah wahi id) app team TEST account se karti hai.

### 2. Aaj ki haalat (29–30 Nov 2026; live ko sirf padha gaya)

| Cheez | Live jeelive.ai | Preview (yeh project) |
| --- | --- | --- |
| Student Choice (khud chuno, Random mock), Misfire Mock, Cut off, naam, 100 row wali chapter list, My Tests par paper ki kism | Hai | Hai |
| Chapter test ka samay ratio se; Matched (Super Admin); 2027 Jan Attempt ka upload aur list | Nahi | Bana, jaancha hua |
| Random sawaal aur "zyada" (pehla roop) | Nahi | Bana, jaancha hua, switch Off |
| 4 level aur "Level aur Tags" | Nahi | Bana. Matched wala hissa pakka (84 / 84); baaki ki jaanch ek baar bhi nahi chali |
| Poori series ka leaderboard, tags, Matched ke darwaze, shift-papers, "Meri details", High chance, account delete | Nahi | Nahi |

- AITS: live par 50 din ki series 9 Dec se tay hai. Bina login ke padhne par kisi din ka paper taiyaar nahi dikha (29 Nov).
- Live ka database: Owner ne bataya ki usne purane database se dobara jodne se mana kiya tha. Isliye aaj live jis database se chal raha hai, wahi asli maana jata hai. Is project se yeh dekha nahi ja sakta; pakka jawab sirf Emergent support de sakta hai.

### 3. Chaar level aur card wala level (bana hua; jaanch aur app ke field baki)

| Level | Score (0–100) |
| --- | --- |
| Easy | 0–37 |
| Medium | 38–50 |
| Hard | 51–59 |
| Extremely hard | 60–100 |

- Score ka formula, kisi sawaal ka score aur Excel nahi badalte. Website ka level hamesha score se nikalta hai.
- **Kin sawaalon par:** AITS ke paper aur JEE Main chapter-wise ke sawaal. Student Choice aur Misfire Mock inhi sawaalon se bante hain, isliye wahan bhi. Pehle student se; doosre students ka intezaar nahi.
- **Card kaise judta hai:** sawaal par chhapa pata ("AITS Mock NN / Qxx") wahi ho aur 3 taale khulein: subject, MCQ / numerical, printed key; shabd 80% milein.
- **Card na jude:** level "Medium". Students ko koi alag line nahi; ginti aur wajah sirf Super Admin mein.
- **Ek pate par paper ka sawaal aur chapter ka sawaal alag niklein:** card kisi par nahi chadhta; dono "Medium".
- **PYQ aur BITSAT:** aaj jaisa (students ke result se; Easy / Moderate / Tough).
- **"Level aur Tags" page (Super Admin, sirf JEE Main):** AITS aur Chapter-wise ke switch, Off se shuru; har press ka record; kitne sawaal card se, kitne "Medium" maane gaye. Student Choice aur Misfire ka level Chapter-wise ke switch ke saath chalta hai.
- **Website par:** Difficulty tab (4 row), Qs by Qs ka chip, Solutions ki line, Compare, report PDF.

**App ke liye (Owner ka faisla: isi charan mein, jaanch pass hone ke baad)**

| Website ka level | Purana key (jaisa aaj) | Naya field `questions[].level` |
| --- | --- | --- |
| Easy | `easy` | `easy` |
| Medium | `moderate` | `medium` |
| Hard | `tough` | `hard` |
| Extremely hard | `tough` | `extreme` |
| Card nahi juda | `moderate` | `medium` |
| Koi level nahi | `unrated` | field nahi aata |

- Purane 4 key har jagah waise hi rehte hain; purana phone 3 row dikhata hai, naya build 4.
- `level` card wale paper ke har sawaal par aata hai; Compare ke liye `compare.by_level`.
- Shabd: sirf AITS aur chapter-wise (card wale) paper par "Moderate" ki jagah "Medium" aur "Tough" ki jagah "Hard". PYQ aur BITSAT par aaj jaise.
- Website ke apne naye field (`band`, `difficulty.bands`, `copy.bands`, `compare.by_band`) saath mein rehte hain; app unhe chhod deta hai.
- Website ki 4 jagah jahan card wale paper par abhi "Tough / Moderate" likha hai (Score Potential ki 2 line, "agle 3 kaam" ki 1 line, PDF ki soochi ki 1 line), wahan "Hard / Medium".

### 4. Poori AITS series ka leaderboard, aur AITS Day 1 ki taiyaari

**Leaderboard** (app ke liye darwaza `GET /api/series/all-india-jee/leaderboard`, khoj `?q=` ke saath; website par bhi)
- Sirf sign-in kiye hue student ke liye.
- Sirf live attempt gine jaate hain, aur sirf un dinon ke jinka result khul chuka hai. Ek din ka pehla attempt.
- Rank kul marks se (khule dinon ka jod). Barabar hone par wahi niyam jo ek din ke leaderboard mein hai.
- Har row: naam (leaderboard naam, ya "Learner XXXXXXXX"), kul marks, kitne din diye, rank. Phone number kabhi nahi. Ek student ka poori series mein ek hi handle.
- Upar: kitne din gine gaye, aur zyada se zyada marks.
- Jawab ek saved table se aata hai, har maang par dobara nahi gina jata. Table tab taaza hota hai jab kisi din ka result khulta hai ya score badalta hai.
- Website par: All India series ke "Analysis" page par naya tab "Poori series".

**Test account ka nishaan**
- Owner Super Admin › Students mein kisi account par "Test account" laga sakta hai. PIN kabhi kisi file ya chat mein nahi likha jata.
- Aisa account doosre students ke kisi leaderboard (din ya poori series), series ke rank aur CEO ki ginti mein nahi gina jata.
- Khud use apna result, analysis aur leaderboard mein apni jagah dikhti hai, taaki screens jaanchi ja sakein.
- App Store ke reviewer ka demo login bhi aisa hi ek account ho sakta hai.

**AITS ke Analysis ki raftaar**
- Napa jata hai: Analysis kitni der mein khulta hai, aur class ke number kitni der mein taiyaar hote hain (app 12 second tak dobara poochta hai). Number report mein likhe jaate hain.

**Series ki 3 pushti (app ne maangi hain):** purane din ka slot baad mein practice ke liye shuru hota hai; result khulne tak attempt "ruka hua" dikhta hai; purane din ke practice paper par bhi "taiyaar ho" wali jaanch chalti hai.

### 5. Sign-in ki suraksha (login ka tareeka wahi: number + PIN)

**Sudhaar (code padh kar):** Owner se pooche gaye sawaal mein likha tha ki aaj rok sirf "address" par hai. Yeh adhoora tha. Aaj do rok hain:

| Rok | Aaj kya hai |
| --- | --- |
| Number par | Ek number par 10 galat PIN → us number ka naya sign-in 15 minute band. **Pehle se bani hai**; sahi PIN se ginti saaf hoti hai |
| Address par | Ek address se 100 galat PIN → us address ka sign-in 15 minute band. Ek address se 15 minute mein 60 se zyada sign-up / PIN badlav / Forgot PIN nahi |

- **Dikkat sirf address wali rok mein hai.** App ke saare students app ke server ke address se aate dikh sakte hain. Tab launch ke din 15 minute mein 60 se zyada naye sign-up app se aane par baaki ko "thodi der baad" milta. Live par aisa hota hai ya nahi, dekha nahi gaya.
- **Naya kaam: app ke server ki gupt pehchaan.** Sahi pehchaan ke saath aayi maang par app ke server ka address nahi gina jata; student ka apna address gina jata hai (app ka server use saath bhejta hai). Pehchaan galat ya gayab ho to sab aaj jaisa.
- Gupt pehchaan Owner dono taraf surakshit khaane mein bharta hai; kisi chat ya file mein nahi.
- Number wali rok jaisi hai waisi rehti hai. Chalta hua test aur khula hua session aaj bhi nahi rukta.
- Koi doosra login nahi judta. Purane account, PIN aur session jaise hain waise.
- **Owner ke dhyan ke liye:** "Forgot PIN" sirf number se naya PIN bana deta hai (OTP nahi; yeh pehle ka faisla hai). Isliye galat PIN ki rok account ko us vyakti se nahi bachati jise number pata ho. Is plan mein Forgot PIN nahi badalta.

### 6. Account delete (Play Store aur App Store ki maang; Owner ka faisla)

- **Kaise:** student sign-in karke PIN dobara daal kar maangta hai. Website par Profile mein "Account delete karo"; app apne server se yahi darwaza maangta hai. Play Store ke liye ek khula page bhi: `jeelive.ai/delete-account`.
- **Turant:** har jagah se sign-out, naya sign-in band, leaderboard se naam hat jata hai ("Learner XXXXXXXX").
- **30 din ke andar:** account se phone number, naam, PIN, "Meri details" aur Mission mein chune hue doston ke number hata diye jaate hain. Screen par yeh samay likha rehta hai.
- **Jo rehta hai:** us account ke test ke number bina naam ke ginti mein (class ke aankde, rank).
- **Wapas:** 30 din ke andar Owner Super Admin › Students se "Wapas lao" kar sakta hai. Uske baad wahi number naya account bana sakta hai; purana kuch nahi judta.
- Chalte hue test ke dauran maang nahi li jaati: "Pehle chalta hua test submit karo."
- Record mein sirf tareekh aur account ki id rehti hai, number nahi.

### 7. Result seedha khule (website app jaisi)

- Aaj: phone par result ek share ke baad khulta hai; laptop par 5 second baad apne aap.
- Naya: test submit hote hi result (marks) khulta hai, phone aur laptop dono par.
- Analysis kholne par ek baar Mission card ka popup aata hai: "Share karo" aur "Abhi nahi, Analysis dikhao". Dono se Analysis khulta hai.
- Popup ek attempt par ek hi baar.

### 8. Chapter ka naam, tags, Class 11 / 12 (charan 5)

- **Ek chapter, ek naam, bina number:** "Redox Reactions". Analysis aur result ke har sawaal par chapter; chapter ki row; "Marks kis chapter se gaye". Test ka apna title jaisa hai waisa.
- PYQ paper mein asli chapter ke naam nahi hain, isliye wahan chapter ki row nahi dikhti (app ki maang).
- **Tags ka darwaza** (`GET /api/question-tags/<set_id>`, bina sign-in): har sawaal ke tag (topic, subtopic, concept, sawaal ka type, skill, source), 3 tak note (nirnayak kadam, trap, shortcut). Tag Excel se aate hain; score ka number kabhi nahi jata; level is darwaze se nahi jata.
- AITS ke din ke tag us din ka result khulne ke baad hi. Jo din hua nahi, uska sawaal kisi chip, source ya Matched mein nahi dikhta.
- "Level aur Tags" par naya switch "Tags students ko", Off se shuru. Pehle ek TEST paper.
- Website par: Solutions aur Qs by Qs mein chip; "Topic-wise" table.
- **Class 11 / 12:** har chapter row par `class_level` (11, 12 ya khaali), app ki list ke mutabiq; Owner Super Admin mein kisi chapter ka badal sakta hai.

### 9. Student Choice ka naya roop aur chhote darwaze (charan 6)

- **"Zyada ×2" (app ka niyam):** chune hue chapter ke har sawaal ka chance doguna. Ginti ka vaada nahi. Naye sawaal pehle. Website ki apni screen ka shabd "kam se kam aadhe" bhi yahi ho jata hai.
- **Chapter ki pakki ginti:** student kisi chapter se theek itne sawaal maang sakta hai; subject ki ginti in gintiyon ke jod se kam nahi ho sakti; kul 75 tak. Naya switch, Off se shuru.
- Purane teen raaste (Sawaal khud chuno, Random mock, Misfire Mock) nahi chhue jaate.
- 2,000 paper bana kar ginti ki report app ko jaati hai.
- **My Tests:** kism se chhaantna (`kind=`) aur 100 row ek page par. Bina maange aaj jaisa (12).
- **"Meri details" account ke saath:** phone aur browser dono mein ek hi; jo baad mein badla, wahi rehta hai.
- **PYQ pictures:** khaali hissa "dobara maango" kehta hai (preview mein bana hai); bacha hua: app us jawab ka samay padh sake.
- Test account class ke aankdon (average, percentile) mein bhi nahi gina jata.

### 10. High chance (charan 7; sawaal Owner deta hai)

- **Super Admin › High chance**, har subject ke liye: PDF upload (sawaal, answer key, solution), tags ki Excel (chapter ka naam, tag, score), list ka kram, sawaal ko list se hatana, aur subject ka "khula" switch (Off se shuru).
- List se hataya sawaal bane hue paper mein rehta hai.
- **Teen darwaze app ke liye:** kaun sa subject khula hai aur kitne sawaal; ek subject ke sawaal bina option aur bina jawab; mock banana.
- **Mock ke teen tareeke:** teeno subject barabar (3 se 75); ek subject random (1 se 75); khud chune hue (1 se 75).
- **Paper:** +4 / −1 / 0; zyada se zyada 75 sawaal aur 180 minute (ginti kabhi nahi ghat-ti); Physics, Chemistry, Maths ka kram; naye sawaal pehle; kism `high_chance`.
- Rank nahi, leaderboard nahi, Dream College meter mein nahi. Galat sawaal Misfire mein aate hain.
- Level uski apni Excel ke score se (4 level); "Level aur Tags" par iski apni row aur switch, Off se shuru.
- Roz ki apni seema, Student Choice wali ginti se shuru; Owner badal sakta hai.
- **Website par bhi page:** JEE Main ke page par bada button "High chance questions" aur PHY 100, CHEM 100, MATHS 100.

### 11. Badle hue 150 Chemistry sawaal: "Organic Mix 1 / 2 / 3" (charan 8)

- Naye 150 sawaal teen naye chapter-wise test bante hain, 50-50: **Organic Mix 1, Organic Mix 2, Organic Mix 3**. Purane chapter test nahi chhue jaate (un par attempt aur result hain).
- Har sawaal Analysis aur tags mein **apne asli chapter** ke naam se gina jata hai.
- Student Choice ki chapter list mein yeh teen alag line mein dikhte hain.
- Upload wahi jagah: Master › JEE Main › Chapter-wise › Upload PDF ("Replace" nahi). Har sawaal par "Source: AITS Mock NN / Qxx" aur uske neeche asli chapter.
- Jod ki screen par naya hissa "Badle hue sawaal" (ummeed: 150, har mock mein 3). Owner "Inhe purana version maano" dabata hai; purana sawaal apne alag record par chala jata hai.
- 150 rows ki sheet (wahi Excel format): naye sawaal ka level aur tag nayi sheet se; purane ka apne purane score se.
- Jab tak yeh na bane: in pate par dono sawaal "Medium" dikhte hain. Kuch toot-ta nahi.

### 12. 2027 Jan Attempt (charan 9)

- **Level sheet:** paper ki apni row par, wahi Excel format, pehle dry run, phir "Lagao". Sheet nahi lagi to level aaj jaisa; sheet lagi par row nahi to "Medium". NTA paper ki apni sheet. "Level aur Tags" par iska switch, Off se shuru.
- **App ke liye list** (`GET /api/shift-papers`): har shift ki ek row; Memory-based ya NTA; sawaalon ki ginti; samay; 4 level ki ginti (sirf jab sheet lagi ho aur switch On ho); student ka apna attempt.
- **Rank sirf pehle attempt ka.** Kism `shift`. Adhoore paper ka samay ratio se (2.4 / 1.6 / 3.2), poora paper 180 minute.
- NTA aate hi memory-based chhup jata hai; kuch delete nahi hota.

### 13. Matched (charan 10 aur 11)

- **Machine (charan 10):** naam wali jodi aur match %, bar aur uska apne aap neeche aana, jaanch ki mez ("Pass", "Hatao", "Khud jodo"), woh 242 pate jahan dono Excel chapter alag bolte hain, rehearsal (21 Jan 2026 Shift 1). Poore niyam: `plan/plan_2027_jan_matched.md` hissa 6 aur 7.
- **Students tak (charan 11):** har shift par "Publish" / "Wapas lo"; app ke do darwaze; har shift ka ek paper ("Attempt all matched").
- **Matched ke mock (Owner ka faisla):** kai shift ke matched sawaal mila kar; ek mock mein zyada se zyada 75 (har subject 25 tak); ek sawaal ek hi mock mein.
- Matched ka paper aur mock: rank nahi, Dream College meter mein nahi.
- Sawaal ke neeche JEE ka sawaal: tags ke darwaze se.
- Students ko dikhne wale shabd: source "AITS Day 12 · Q 34"; tag "82% match".
- Website ka Matched page: shift → jodiyan aur %; mock ki list.
- Pehli asli shift se pehle ek rehearsal shift, Home ka card Off rakh kar.

### 14. Rank, Misfire, CEO (charan 11)

- **Rank mein WBJEE aur JEE Advanced:** data app ka hai. Website ke Rank page par dono ke tool app ke server se; tile tabhi dikhte hain jab app ka server jawab deta hai. Shabd "estimate, guarantee nahi" saath rehte hain.
- **Cut off ke bache hisse:** pichhle saal ka teer, Compare ka button, do PDF button.
- **Misfire ki jaanch:** har kism ke paper (Student Choice, High chance, Matched, shift) ke galat sawaal Misfire mein; history mein kism se chhaantna; taiyaar ho raha Misfire "intezaar" mein gina jaye. "Yeh mock pehle hi ban chuka hai" wale sandesh mein "Misfire ke Mock tab mein dekho" judta hai.
- **Series mein "mere din":** din-ba-din rank ka halka jawab app ke liye. Dost se tulna is plan mein nahi.
- **CEO dashboard:** signups ka export aur "Sync now" ka darwaza, dashboard project ke likhe shape se.

### 15. Aakhri jaanch: asli data par (charan 12; Owner ka faisla: sabse ant mein, alag charan)

- Asli Excel aur asli AITS PDF: Jod, card, 4 level ki ginti, "Medium" maane gaye sawaalon ki wajah.
- Ek asli paper asli AI ke saath (Matched); iske liye Owner ki "haan" (paid AI).
- App ke saath poora saajha run, TEST account se: level, tags, Random sawaal, High chance, shift paper, Matched.
- Super Admin ki "Final check" screen: Excel, Jod, switch, TEST paper, har shift ke baad ke kadam, "deploy".
- Purani sab cheezon ki ek aakhri dobara jaanch, aur poori report.
- Tab tak har report mein likha rehta hai: **"asli Excel par nahi dekha gaya"**.

### 16. Deploy ke niyam

1. Deploy sirf Owner ke "deploy" likhne par.
2. **Is project se pehle deploy se pehle** Emergent support ki likhit pushti chahiye ki deploy ke baad live usi database se juda rahega jisse aaj juda hai. 28 Nov ko ek fork se deploy karne par database badal gaya tha, aur yeh project bhi fork hai.
3. Deploy poora preview ek saath le jata hai. Students ko turant yeh dikhega:

| Kya | Asar |
| --- | --- |
| Chapter-wise test ka samay | Ek baar badalta hai: Physics 2.4, Chemistry 1.6, Maths 3.2 minute prati sawaal, zyada se zyada 180. Chalte attempt ki ghadi nahi badalti |
| Home ka card | COMEDK ki jagah "2027 JEE MAIN · jan attempt" (COMING SOON) |
| Result | Seedha khulta hai |
| Baaki sab | Switch ke peeche, Off |

### 17. App ko jawab

- Har charan ke baad app ke liye chhota likhit jawab: kya bana, preview ya live, kab se.
- Phase 1 ke ant mein poora jawab: app ki 30 Nov ki list ki har line (1.1 se 13.3) par ek shabd, aur uske khule sawaalon ke jawab (load, 28 Nov ke baad purane account ki id, My Tests ka `version`, pictures ke 3 sawaal, Rank page aur Rapid Fire button live hain ya nahi).
- App ki list yahan rakhi hai (uska link 2 Dec ko band hota hai): `plan/app_website_work_list_2026-11-30.md`.
- Kisi darwaze ka raasta ya shape badle to pehle likh kar bataya jata hai.

## User flow

**Owner, Phase 1 ke baad**
1. Report milti hai: kya pakka, kya nahi, bache test database ke naam.
2. Support se database ki pushti → "deploy".
3. Live par: gupt pehchaan dono taraf bharna; TEST account par "Test account" lagana.
4. Master › JEE Main › All India Test Series mein AITS ke mock upload → "Jod banao" → "AITS ke analysis mein chapter ke naam" On.
5. Matched › Upload mein Excel → dry run → "Lagao".
6. "Level aur Tags": ginti dekhna → TEST account se ek result kholna → theek lage to "Chapter-wise" aur "AITS" On.

**Student, AITS ke din**
1. Sign-in → aaj ka paper → submit.
2. Marks turant. "Analysis" dabane par Mission popup; "Share karo" ya "Abhi nahi" → Analysis.
3. Difficulty mein 4 level; din ka leaderboard; "Poori series" tab.

**Student, account delete**
1. Profile → "Account delete karo" → PIN → "Haan".
2. Sign-out. Screen: "30 din ke andar aapka number aur naam hata diye jayenge."

**App team**
1. Har charan ka jawab padhta hai.
2. Live par TEST account se ek-ek darwaza jaanchta hai.
3. Apne server mein gupt pehchaan aur account delete ka chhota badlav karta hai.

**Owner, High chance (Phase 2)**
1. Super Admin › High chance → Physics → PDF → Draft → Fix.
2. Tags ki Excel → dry run → "Lagao" → kram.
3. TEST account se ek mock → "khula" switch On.

**Owner, JEE Main shift ke din (Phase 3)**
1. 2027 Jan Attempt mein paper upload → Fix → Live → "Level sheet".
2. Matched: jaanch ki mez → "Publish" → shift ka paper → mock.

## UI/UX feel
- Level ke rang har jagah wahi: Easy hara, Medium amber, Hard naarangi, Extremely hard gehra laal.
- Leaderboard ka "Poori series" tab din wale leaderboard jaisa hi; apni row upar chipki hui.
- Account delete ki screen saaf aur chhoti: kya turant hota hai, kya 30 din mein, kya rehta hai. Laal button, PIN ke baad hi.
- Result: pehle marks; Mission ka popup halka, "Abhi nahi" saaf dikhta hai.
- High chance aur Matched ke page app jaise; Super Admin ke page Master / Matched jaise; shabd Hinglish.
- Koi purana page dobara design nahi hota. Desktop aur 390 px phone dono par bina side-scroll.

## Implementation phases

12 charan, 3 phase. **Abhi sirf Phase 1 banta hai.** Manzoori ke baad Phase 1 ke chaaron charan aur unki jaanch bina ruke chalte hain. Phase 2 aur Phase 3 Owner ke "Phase 2 chalu" / "Phase 3 chalu" par, isi niyam se.

**Har charan ki jaanch:** us charan ki apni jaanch, screens desktop aur phone par, phir ek swatantra tester. Har charan ki chhoti report likhi jaati hai.

**Phase 1: 9 Dec aur store build se pehle (abhi)**

| Charan | Pockets | Band hone ki shart |
| --- | --- | --- |
| 1. Level pakka | (a) "Level aur Tags" aur Analysis ke level ki jaanch pehli baar chalti hai. (b) Chhooti jaanch: AITS paper ka attempt; BITSAT aur 2027 paper dono switch On par bhi waise; Jod purana; purana attempt. (c) App ke field, shabd. (d) Website ke bache 4 shabd. (e) Screens aur report PDF aankh se | Switch Off: jawab pehle jaisa. On: har `level` apne purane key se mel khata hai. PDF ke page dekhe gaye |
| 2. AITS Day 1 | (a) Poori series ka leaderboard. (b) Website ka tab. (c) Test account ka nishaan. (d) Analysis ki raftaar napna. (e) Series ki 3 pushti | Haath ki ginti se mel. Kisi jawab mein phone number nahi. Test account doosron ki kisi row mein nahi |
| 3. Account | (a) App server ki gupt pehchaan; address wali rok usi ke hisaab se. (b) Account delete: maang, band, wapas, 30 din. (c) Profile ka button aur khula page | Sign-in, sign-up, PIN badalna, Forgot PIN, ek-account wali jaanch pehle jaise pass. Pehchaan ke bina sab aaj jaisa |
| 4. Result aur band karna | (a) Result seedha khule. (b) Purane sab suites ek-ek karke. (c) App ko poora jawab. (d) Owner ko report | Naya fail 0 (pehle se fail 20 line alag gini jaati hain). Report mein saaf: kya pakka, kya nahi |

**Phase 2: chapter, tags, Student Choice, High chance, 150**

| Charan | Kya |
| --- | --- |
| 5 | Chapter ka ek naam; tags ka darwaza aur website par chip; Class 11 / 12 |
| 6 | "Zyada ×2" aur pakki ginti; My Tests; "Meri details"; PYQ pictures; test account class ke aankdon mein |
| 7 | High chance: Super Admin ki jagah, 3 darwaze, website ka page |
| 8 | Badle hue 150 (Organic Mix 1 / 2 / 3); Phase 2 ki poori dobara jaanch |

**Phase 3: 2027 Jan Attempt, Matched, aakhri jaanch**

| Charan | Kya |
| --- | --- |
| 9 | 2027 paper ki level sheet; app ke liye shift-papers; pehle attempt ka rank |
| 10 | Matched ki machine: jodi, %, bar, jaanch ki mez, rehearsal |
| 11 | Matched students tak aur mock; Rank mein WBJEE aur JEE Advanced; Misfire; CEO |
| 12 | Aakhri jaanch asli data par; app ke saath saajha run; "Final check" screen; poori report |

## Assumptions

**Phase aur kaam ka tareeka**
- Owner ne 12 phase bina ruke maange the. Plan mein 12 charan 3 phase mein hain, aur abhi sirf Phase 1 manzoor hota hai. Wajah: Phase 1 hi 9 Dec se pehle chahiye, aur Owner ka niyam "jaldi nahi".
- Samay ka vaada nahi (Owner ne "next 24 hrs" kaha tha): har charan apni jaanch pass hone par hi band hota hai.
- "Testing sabse last mein" ko aise padha gaya: **asli data** wali jaanch charan 12 mein. Har charan ki apni jaanch (alag test database par) phir bhi har charan ke ant mein hoti hai.
- Isliye 9 Dec ko AITS ka level live par asli Excel par pehli baar dikhega. Bachav: User flow ke kadam 4 se 6 (switch Off rakh kar ginti aur ek TEST result, phir On). Owner kahe to charan 12 ka yeh hissa pehle chal sakta hai.
- Purane test nahi badle jaate. Jo 20 purani line pehle se fail hain, woh is kaam ka fail nahi maani jaati. Login ki purani ummeedein sirf charan 3 mein dekhi jaati hain.
- Preview ke 78 chapter test (Library mein) aur bacha hua test database `tejas_isolated_book170_f0b5013d` nahi chhue jaate.
- Phase 1 aur Phase 2 mein paid AI nahi chalta.

**Sign-in aur account**
- Number wali rok (10 galat PIN, 15 minute) pehle se bani hai, isliye us par naya kuch nahi banta. Naya kaam sirf app ke server ki pehchaan hai.
- App ke students address wali rok se tabhi bahar aate hain jab app ka server gupt pehchaan bhejna shuru kare. Yeh app ke server ka chhota badlav hai, store build nahi.
- Forgot PIN (sirf number se) nahi badalta.
- Account delete: maang student ki apni (PIN ke saath); 30 din poore hone par number aur naam apne aap hat-te hain; Owner pehle bhi "Abhi hatao" kar sakta hai.
- Play Store aur App Store ke niyam 30 Nov ko padhe gaye: sirf account band karna kaafi nahi; samay batana zaroori; Play Store ko ek web link bhi chahiye.

**Leaderboard, test account, result**
- Poori series ka rank kul marks se (ausat se nahi): zyada din dene wale ke marks zyada judte hain.
- Website ka tab series ke "Analysis" page par, kyunki `LiveSeries.js` nahi chhui jaati.
- Test account Phase 1 mein leaderboard, series ke rank aur CEO ki ginti se bahar; class ke aankdon se charan 6 mein.
- Result ke popup ke shabd aur kram app ke screenshot se liye gaye hain.

**Level aur app**
- App ko "level kahan se aaya" mein wahi naam jata hai jo usne maanga (`paper`); website ki apni line "sawaal ke card se" rehti hai.
- Level ki seema badalna ek number ka badlav hai; score nahi badalta.

**150, High chance, Matched**
- "Organic Mix 1 / 2 / 3" purane plan ke "· Diagram Set" ki jagah leta hai. Naam Owner ke PDF ki heading se aata hai.
- High chance: Excel ka format wahi jo AITS ke card ka hai; row ki pehchaan sawaal ka number. Bina score wala sawaal "Medium".
- High chance: "pehle kiya hua" = wahi sawaal jo student ke shuru kiye hue High chance mock mein aaya; doosre paper nahi gine jaate.
- High chance ka upload wahi upload aur storage istemal karta hai jo Master mein hai; koi nayi service nahi judti.
- Matched: har shift ka ek paper aur kai shift wale mock, dono rehte hain. Students ko dikhne wale shabd (source, "82% match") bina pooche chune gaye.

**App ki list ke 13 faisle, jin par Owner ne kuch nahi kaha (default)**
- Rang nahi badalte. Owner ke 10 screenshot ke look wale farq is plan mein nahi.
- Website ke chapter-wise page par Class 11 / 12 ke tab nahi.
- Student Choice ka paper 180 minute par nahi kat-ta. Chapter test ka koi sabse chhota samay nahi.
- Class 11 mock, sabke liye ek All India mock, phone par pehle se rakha paper, website se bina PIN Rapid Fire: nahi bante.
- App ke server ki test copy preview se nahi judti; saajha run live par TEST account se.
- PYQ aur BITSAT ka level aaj jaisa. Tag ki list Excel jaisi hi final.
- Class 11 / 12: app ki list jaisi hai waisi; 7 shak wale chapter bhi usi list ke mutabiq.

**Jo doosron par tika hai**
- CEO ka signups export aur "Sync now": dashboard project ka likha shape aane par hi; andaze se nahi banta. Charan 11 tak na aaye to woh pocket chhod kar report mein likha jata hai.
- WBJEE aur JEE Advanced: app ke Publish ke baad hi website par dikhte hain.
- App ke kuch note sirf app ke GitHub (branch App) par hain; jis charan ko chahiye, usse pehle wahan se padhe jaate hain. Na milein to list ki chhoti line se banta hai.

**Jo nahi badalta**
- PYQ, BITSAT, Student Choice ke purane teen raaste, Misfire, tracking, CEO ke maujooda darwaze.
- Kisi sawaal ka score, kisi student ka score ya rank, koi attempt, koi paper.
- Live ka data. Deploy ke bina live par kuch nahi jata.
