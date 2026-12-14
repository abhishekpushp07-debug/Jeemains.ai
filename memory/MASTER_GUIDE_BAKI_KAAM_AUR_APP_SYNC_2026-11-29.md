# JEELIVE.AI website: MASTER GUIDE (29 Nov 2026, shaam)

Kya ban gaya, kya bacha hai, app ki 3 nayi files aur 5 screenshot ka matlab, aur aage ka pocket-wise plan.

- Kiske liye: Owner, website ka agla agent, aur app team.
- **Hissa 8 akela app ke chat mein paste karne layak hai** (English mein, kyunki app ki files English mein hain).
- Purani guide `memory/WEBSITE_APP_GUIDE_LEVELS_TAGS_SUPPLY_2026-11-29.md` apni jagah hai. Uska hissa 2.3 aur 2.4 (app ke liye `band` wale field) ab purana hai, kyunki app ne woh naam wapas le liye. Sahi baat is file ke hissa 2 aur 8.1 mein hai.
- Is file mein **"bana"** = code website ke preview mein hai. **"Pakka"** = jaanch chal kar pass hui. Dono alag likhe hain.

---

## 00. Update, 29 Nov raat (20:30 UTC): aapke jawab ke baad

Yeh hissa sabse naya hai. Neeche jahan is se alag likha ho, yahi sahi maana jaye.

**Aapke jawab (ab pakke)**

| # | Baat | Aapka faisla |
| --- | --- | --- |
| 1 | App ke naye level field (`level`, `by_level`) | Phase 1 mein, "Level aur Tags" ki jaanch pass hone ke baad (kadam K3b) |
| 2 | "Moderate / Tough" ki jagah "Medium / Hard" | Sirf AITS aur chapter-wise (card wale) paper par. PYQ aur BITSAT aaj jaise |
| 3 | "Zyada ×2" aur chapter ki pakki ginti | App wala niyam (chance doguna, ginti ka vaada nahi, naye sawaal pehle), aur pakki ginti bhi. Dono Phase 2 mein |
| 4 | High chance | Sawaal aap denge. Website Super Admin mein jagah banayegi: subject-wise PDF (solution ke saath) aur tags ki Excel |
| 5 | Ab kaam | Abhi kuch nahi. Pehle aap guide padhenge. K0 se K8 aapke kehne par hi shuru honge |

**Aapki aur baatein (memory mein rakhi gayi)**

| Baat | Aapke shabd | Website ke liye matlab |
| --- | --- | --- |
| Badle hue 150 Chemistry sawaal | "Target toh hai ki sawal apne apne chapter me add ho jaye na hue toh fir 50 ka 3 chapter bna lenge. Organic mix 1 organic mix 2 organic mix 3 krke. Ye better bi hai." | Yeh hissa 4.2 ke P2-5 aur plan ke "Diagram Set" se naya hai. Phase 2 ka 150 wala pocket shuru hone par aapse ek baar pakka karke banega. Live test ke sawaal nahi badalte, isliye naye test wala raasta (Organic Mix 1 / 2 / 3) purane attempt aur result ko nahi chhoota |
| Matched ke mock | "kal shift milakar tbhi ban payega pyara mock" | Aise padha gaya: kai shift ke matched sawaal mila kar mock, ek mock mein zyada se zyada 75 (har subject 25). Pehle plan mein ek shift ka ek paper tha. Phase 3. Padhna sahi hai ya nahi, Owner bata dein |
| Rank mein WBJEE aur JEE Advanced | "jaise jee mains chlta hai ye dono bi chle with a data of 2026 counselling and cutoffs branch wise college wise" | Data app ka hai. Website ka Rank page app ke server se padhta hai aur aaj sirf JEE Main, BITSAT, COMEDK jaanta hai. App ke darwaze banne ke baad website mein ek chhota pocket |

**Jo is file mein ab purana hai**

- "High chance ka koi note nahi mila": **note mil gaya.** App ne use GitHub ki App branch par rakha tha. Ab yahan hai: `memory/APP_HIGH_CHANCE_HANDOFF_2026-11-29.md` (331 lines). Website ka kaam hissa 4.4 mein hai.
- Hissa 6 ke faisle 1 se 5: jawab upar hain.
- "Live par kya chal raha hai, nahi dekha gaya": ab dekha gaya, neeche.

**Live jeelive.ai par aaj kya hai** (29 Nov, 18:23 aur 20:00 UTC; bina login, sirf padh kar; kuch likha nahi)

| Cheez | Live | Preview |
| --- | --- | --- |
| Student Choice (Sawaal khud chuno, Random mock), Misfire Mock, Rank ka Cut off, profile ki settings, "Jod banao" | Hai | Hai |
| Chapter-wise test ka samay ratio se | Nahi | Hai |
| Matched (Super Admin) | Nahi | Hai |
| 2027 Jan Attempt (upload, list) | Nahi | Hai |
| Random sawaal aur "zyada" | Nahi | Hai, switch Off |
| 4 level, "Level aur Tags" | Nahi | Hai, switch Off, jaanch baki |
| Tags ka darwaza, Matched ke darwaze, shift-papers, poori series ka leaderboard, "Meri details" ka darwaza, High chance | Nahi (404) | Nahi (404) |

- Live ka build 28 Nov ke 11:57 UTC ke baad aur 13:45 UTC se pehle ka hai. Us deploy ka koi note memory mein nahi tha.
- **Ek baat khuli hai: live kis database se chal raha hai.** Deployer ki 28 Nov subah ki report (`deployer-agent-docs/RCA_57e69b8f-…MD`) kehti hai ki us din ke deploy ne live ko doosre database se jod diya tha; asli data delete nahi hua tha. Yeh baad mein theek hua ya nahi, iska koi record nahi mila. Theek hone ka ek sanket hai (app ne 29 Nov ko live par chapter test dekhe aur Student Choice ka poora paper banaya), par yeh pakka saboot nahi. Deployer se sirf padhne wala sawaal poocha gaya. Uska jawab: woh is project se live ka deployment dekh hi nahi paya ("deployment not found"), isliye kuch pata nahi chala. Usne kuch padha, badla ya hataya nahi. Yeh sirf us project se dikhega jisse jeelive.ai chal raha hai, ya Emergent support se.
- **Agle "deploy" se pehle** yeh pakka hona chahiye, kyunki yeh project bhi ek naya fork hai aur 28 Nov ko fork se deploy karne par hi database badla tha.

**Naye kaam jo kisi phase mein nahi the**

| Kaam | Kab tak | Haalat |
| --- | --- | --- |
| Poori AITS series ka leaderboard (`GET /api/series/all-india-jee/leaderboard`), app ki list mein 28 Nov se | 9 Dec 2026 | Nahi bana; live aur preview dono 404 |
| High chance: Super Admin ki jagah aur 3 darwaze | App ke store build se pehle shape tay | Nahi bana |
| Rank: WBJEE aur JEE Advanced website ke Rank page par | App ke baad | Nahi bana |
| Matched ke kai mock (kai shift mila kar) | 20 Jan 2027 se pehle | Nahi bana; Phase 3 ka plan ek shift ka ek paper maanta hai |

App ki list ki line "har paper par `test_kind` bhejna": website `GET /api/my/tests` ki har row par yeh pehle se bhejti hai (code padh kar; chala kar nahi dekha). Naye naam `shift`, `matched`, `high_chance` un kaamon ke saath aayenge.

---

## 0. Seedhe jawab

| Sawaal | Jawab |
| --- | --- |
| Guide kahan hai? | (1) Yeh file: `/app/memory/MASTER_GUIDE_BAKI_KAAM_AUR_APP_SYNC_2026-11-29.md`. (2) Pehli guide (app ke liye): `/app/memory/WEBSITE_APP_GUIDE_LEVELS_TAGS_SUPPLY_2026-11-29.md` |
| Live jeelive.ai ka database badla? | **Nahi.** Kuch deploy nahi hua. Live ko na badla, na chhua |
| Preview ka database? | Live se alag hai (isi pod ka apna MongoDB). Maine use sirf padha (ginti dekhne ke liye). Kuch likha ya hataya nahi |
| Is baar kya badla? | Sirf document, aur nayi test file ka ant (drop wali line hatayi; neeche). Website ka koi code nahi badla |
| Kya chala? | Koi test nahi chala. Phase 1 abhi bhi **pakka nahi** hai |

**Is baar (29 Nov shaam) kya kiya gaya**
1. App ki teeno files download karke `memory/` mein shabd-ba-shabd rakhi (unke link 6 Dec ko band ho jayenge).
2. Paanchon screenshot padhe.
3. Teeno files ko website ke code se line-line milaya (sirf padh kar). 6 farq mile: hissa 2.
4. Nayi test file `backend/tests/levels_iso271.py` se test database hatane wali line hata di (aapka faisla). Ab woh apne test database ka naam `/root/p2/kept_test_dbs.txt` mein likhti hai. **File abhi bhi ek baar bhi nahi chali.**
5. Yeh guide likhi. Purani guide, plan aur PRD mein ek-ek chhota note joda.

**Yaad rakhne wali tareekhein:** AITS Day 1 = 9 Dec 2026. Pehla JEE Main shift = 20 Jan 2027. App ke hisaab se uska store build abhi bana nahi; uske baad July 2027 tak phone ki screen nahi badal sakti (app ka server naam aur shape badal sakta hai).

---

## 1. Aapne jo diya: poori list

### 1.1 Teen files (app → website)

| App ki file | Lines | Website mein kahan rakhi | Purani copy se kya naya hai |
| --- | --- | --- | --- |
| JEELIVE_Random_Sawaal_Handoff.md | 457 | `memory/APP_RANDOM_SAWAAL_HANDOFF_V2_2026-11-29.md` | Part 1 se 9 wahi. **Naya Part 10:** "Zyada ×2" ka pakka niyam, chapter ki "pakki ginti" (`exact`), aur door A ka naya shabd `shuffle_exact` |
| JEELIVE_Tags_Pipeline_Handoff.md | 615 | `memory/APP_TAGS_PIPELINE_HANDOFF_V2_4LEVELS_2026-11-29.md` | **Part 1 poora naya:** 7 band hat gaye. 4 level ek naye field `questions[].level` mein (`easy`, `medium`, `hard`, `extreme`); Compare ke liye `compare.by_level`; purane naam ke shabd "Easy / Medium / Hard". Naya 6.6: shift ke card par level ki ginti |
| JEELIVE_2027_Jan_Attempt_Note.md | 134 | `memory/APP_2027_JAN_ATTEMPT_NOTE_V2_LEVELS_2026-11-29.md` | List ki har row par naya `levels` (4 ginti). Hissa F: shift paper ke result mein bhi level aur tags |

### 1.2 Paanch screenshot (app ki screens)

| # | Screen | Kya dikhta hai | Website se kya chahiye | Website par aaj |
| --- | --- | --- | --- | --- |
| 1 | Result se pehle "share" wali screen (08 Redox Reactions) | "Test submit ho gaya", "Share karke Analysis dekho", aapka note, "Abhi nahi, Analysis dikhao" | Jitna pata hai: kuch nahi (app ki apni screen). App se poochna hai (hissa 8.6) | Kuch nahi karna |
| 2 | JEE Main ka page | Naya bada card **"High chance questions"**. Tile: PYQ, Chapter wise, **PHY 100, CHEM 100, MATHS 100**, AITS (50 mocks), Results & history. Upar "PREVIEW: namoone ke sawaal" | High chance ke sawaal, aur unse paper banana | **Kuch nahi bana.** App ka note baad mein mila (hissa 00) |
| 3 | PHY 100 | "Physics · 12 sawaal"; "Random" / "Sawaal khud chuno"; ginti (Max 12); "29 min · 48 marks"; "Mock banao" | wahi | wahi |
| 4 | "High chance mock" (neeche se khulti sheet) | 10 / 15 / 30; Physics 10, Chemistry 10, Maths 10; "1 hr 12 min · 120 marks"; "Mock banao" | wahi | wahi |
| 5 | 2027 Jan Attempt | Countdown. Shift 1: "Memory based · 62 / 75 sawaal", "62 questions · 149 min · 248 marks", patti **"18 Easy · 24 Medium · 13 Hard · 7 Ext. hard"**, Start. Shift 2: "Score 172 / 300", "#123 / 4,560 All India", "2 attempts · rank sirf pehle attempt ka", Result, Re-attempt | List ka darwaza `GET /api/shift-papers`; har row par 4 ginti; pehle attempt ka score aur rank | Nahi bana (404). Website ka apna darwaza alag shape ka hai |

- Screenshot 3 aur 4 ka samay Student Choice wale niyam se milta hai: 12 Physics × 2.4 = 29 min; 10 + 10 + 10 = 72 min. Yeh sirf dekha gaya hai, kisi ne likh kar nahi bataya.
- Har screenshot par "PREVIEW" likha hai: number namoone ke hain, website ke nahi.

### 1.3 App ke agent ka message (uska Phase 1, 6 pocket), website ke kaam ki baatein

- App mein 4 level ban gaye. **Level website bhejti hai; app mein koi seema nahi likhi.**
- 2027 Jan Attempt ke card ki patti: **ginti website ki; app khud nahi ginta.**
- Random sawaal: har chapter teen mein se ek haalat mein: Random, "Zyada ×2", ya pakki ginti.
- App ne khud likha hai ki yeh **check nahi hua**: website abhi yeh paper nahi banati, level aur ginti nahi bhejti, asli phone par nahi dekha, aur uska independent review adhoora raha.

---

## 2. Sabse zaroori: app ki nayi maang aur website ke bane hue mein 6 farq

Yeh sab code padh kar mila hai. Kuch toota nahi hai, kyunki website ka yeh sab preview mein hai aur switch Off hain. Par store build se pehle **shape tay hona** zaroori hai.

| # | App kya maangta hai | Website par aaj (preview) | Kuch na karein to | Sujhav |
| --- | --- | --- | --- | --- |
| 1 | Level ek field mein: `questions[].level` (`easy`, `medium`, `hard`, `extreme`). Compare mein `compare.by_level`. Purane naam `band`, `difficulty.bands`, `copy.bands`, `compare.by_band` app ne wapas le liye | Website ne wahi purane naam banaye hain, aur website ki apni screens unhi se chalti hain. `level` aur `by_level` nahi bhejti | Naya phone 3 row hi dikhayega (Hard aur Extremely hard ek saath). Toot-ta kuch nahi, par 4th level phone par nahi dikhega | Website apne field rakhe (screens ban chuki hain) aur app ke liye **2 field jode**. Chhota pocket 3b. Switch Off par kuch nahi badalta |
| 2 | Purane 3 naam ke shabd badlein: "Moderate" → "Medium", "Tough" → "Hard" (`copy.levels`). App ise aapka faisla likhta hai | Shabd abhi "Easy / Moderate / Tough" hain | Purana phone card wale paper par "Moderate" aur "Tough" likhega | Sirf card wale paper par badlein. PYQ aur BITSAT par aaj jaisa rahe, jab tak aap alag na kahein (faisla 2) |
| 3 | "Zyada ×2": us chapter ke har sawaal ka chance doguna. **Ginti ka vaada nahi.** Naye sawaal pehle jeet-te hain. App ki file ise aapka 29 Nov ka faisla likhti hai | "Zyada" chapters se **kam se kam aadhe** sawaal (ya doguna chance, jo bada ho). Ginti pehle tay hoti hai, phir uske andar naye sawaal pehle. Website ki apni screen bhi "kam se kam aadhe" kehti hai | App aur website students se alag vaada karte hain. Misaal: 48 aur 16 sawaal ke chapter, 16 wala "zyada", 10 maange: website 5 degi, app ka niyam lagbhag 4 | App wala niyam, Phase 2 ke pocket mein (faisla 3). Subah aapne website ko "apne hisab se bana do" kaha tha, isliye aap se poochna zaroori hai |
| 4 | Chapter ki "pakki ginti": `exact` (door C) aur `shuffle_exact` (door A) | Nahi bana. Aisi maang par website 422 deti hai (anjaan field) | Kuch nahi toot-ta: website `shuffle_exact` nahi bhejti, to app − / + dikhata hi nahi | Phase 2 ka pocket, switch Off se shuru (faisla 4) |
| 5 | Shift ke card ki patti: list ki row par `levels` = 4 ginti | List ka darwaza hi nahi bana | Card bina patti ke dikhta hai. App ki file: "Nothing breaks" | Phase 3 ke darwaze ke saath. Ginti tabhi, jab us paper par level sheet lagi ho (Phase 2) |
| 6 | "High chance questions" (PHY 100, CHEM 100, MATHS 100) | Kuch nahi bana. App ka note baad mein mila (hissa 00 aur 4.4) | "Mock banao" par paper nahi banega | Note mil gaya. Sawaal Owner dega (hissa 00). Kaam: hissa 4.4 |

**Jo pehle se mel khata hai** (code padh kar; Random sawaal ke siva chala kar nahi dekha)
- Purane 4 key (`easy`, `moderate`, `tough`, `unrated`) har jagah waise hi rehte hain.
- Extremely hard purane key mein `tough` ke andar gina jata hai; card na jude to `moderate`.
- Card wale paper par `difficulty.unlock` khaali (null): "students ke result se pakka hoga" wali line nahi aati.
- `leak` aur `tough_solved` purane key par chalte hain.
- Level kahan se aaya: app ne `paper` likha tha; website `card` bhejti hai aur uske shabd (`copy.level_sources.card` = "card se") saath bhejti hai. App ki file ke hisaab se naya naam shabdon ke saath chalta hai; purane phone ke liye yeh app se pakka karna hai (hissa 8.1, sawaal 1).
- Score ka number students ko nahi jata.
- Random sawaal ka Part 1 se 9: bana hua aur jaancha hua (preview, switch Off).
- Shift id, `test_kind` ke naam, tags ka darwaza: shape manzoor; code Phase 2 aur 3 mein.

---

## 3. Status board: kya bana, kya pakka, kya baki

| # | Kaam | Kahan tak | Pakka kaise hua | Baki |
| --- | --- | --- | --- | --- |
| 1 | Guide (pehli) | Bani | Padhi gayi | Hissa 2.3 / 2.4 purana; is file se badla |
| 2 | Matched mein 4 level (card, grid, filter, export, ginti, A–B farq) | Bana | `tests/matched_iso246.py` 84 / 84, 29 Nov 15:02 UTC, Matched ke aakhri code badlav (14:31) ke baad. "41 = Medium" test mein pehle se hai | Matched ki browser walk 4 level ke baad nahi chali |
| 3 | "Level aur Tags" page aur 2 switch | Bana | Server chalu; page bina login 401 | Vyavahaar ki jaanch: test likhi hai, **chali nahi** |
| 4 | Card ka level Analysis ke jawab mein | Bana | — | Wahi test; aur app ke 2 field (pocket 3b) |
| 5 | Website ki screens: Difficulty, Qs by Qs, Solutions, Compare, report PDF | Bana | Sirf code padha | Screen aur PDF aankh se dekhna. Card wale paper par 4 jagah abhi bhi "Tough / Moderate" likha hai (hissa 4.1, K4b) |
| 6 | Badle hue 150: suraksha niyam | Bana | — | Test mein hai par chala nahi; AITS paper wali taraf se jaanch likhni hai |
| 7 | Purani cheezon ki dobara jaanch | Shuru nahi | — | Poori |
| 8 | Student Choice: Random sawaal + "zyada" (pehla roop) | Bana, switch Off | 90 / 90, 59 / 59, browser 53 / 53 (29 Nov subah) | App ke saath saajha run; naya roop (farq 3 aur 4) |
| 9 | 2027 Jan Attempt: upload, list, Matched mein apne aap (28 Nov) | Bana | Testing agent, iteration 240 | Level sheet (Phase 2); app ka darwaza (Phase 3) |
| 10 | Chapter-wise test ka samay ratio se (28 Nov) | Bana | 13 / 13 aur 18 / 18 | Live par agle deploy par chalega (hissa 5) |
| 11 | Tags ka darwaza | Nahi bana (404) | — | Phase 2 |
| 12 | Chapter ka ek naam, Analysis aur result mein | Nahi bana | — | Phase 2 |
| 13 | Matched ki supply; shift-papers ka darwaza | Nahi bana (404) | — | Phase 3 |
| 14 | High chance | Kuch nahi | — | Note mil gaya; kaam hissa 4.4 mein |
| 15 | Matched ki "naam wali jodi" ka draft | Juda nahi | 29 / 30 (ek fail) | Phase 3 mein dobara |

Backend lint: Phase 1 ki 6 files mein 45 note (kitne purane hain, pata nahi). Frontend lint ka koi nateeja nahi.

**Preview ka data (sirf padha):** JEE Main ke 78 chapter test hain, sab archived (14 Nov ko ek saath, delete nahi hue). 30 PYQ paper. Matched ka koi card nahi, Jod ka koi record nahi, 2027 Jan Attempt ka koi paper nahi, Student Choice ka koi paper nahi. Isliye preview ke "Level aur Tags" page par ginti 0 dikhegi. Yeh galti nahi hai.

**Iska ek asar (naya, dhyan dein):** preview mein abhi **ek bhi chapter-wise test Live nahi** hai. Isliye preview par Student Choice mein chunne ko koi chapter nahi milega (ginti aur code padh kar; screen par nahi dekha), aur app ke saath "Random sawaal" ya chapter test ke level ka saajha run preview par **tab tak nahi ho sakta** jab tak chapter test wahan wapas na aayein (Library se wapas laana ya naya upload). Yeh aapka kadam hai; main inhe khud wapas chalu nahi karunga (faisla 10).

---

## 4. Baki kaam: pocket-wise plan

### 4.0 Har pocket ke niyam (taaki kuch na toote)

1. Ek pocket = ek chhota badlav + uski apni jaanch + purani jaanch. Pass hone par hi agla.
2. Har naya vyavahaar switch ke peeche, **Off se shuru**. Off par jawab akshar-ba-akshar pehle jaisa (test mein mila kar dekha jata hai).
3. Sirf **jodna**. Purane field ka naam ya shape kabhi nahi badalta.
4. Paper, attempt, score, rank, result mein kuch nahi likha jata (test mein unka nishaan pehle aur baad mein mila kar).
5. Jaanch sirf alag test database par; ek samay mein ek suite (`solo.sh`); paid AI band.
6. Naya test apna test database nahi hatata; uska naam ek list mein likha jata hai. Purane 163 test nahi badle gaye: woh ant mein sirf apna banaya hua throw-away test database hatate hain (naam `tejas_isolated_` se shuru), asli ko nahi chhoote.
7. Fail hone par pehle wajah, phir sudhaar. Bina wajah na code badalta hai, na test ki ummeed.
8. Nahi chhuna: login / PIN, tracking, CEO dashboard, `LiveSeries.js`, Rapid Fire, PYQ aur BITSAT ka level.
9. Deploy sirf aapke "deploy" likhne par. Deploy poora preview ek saath le jata hai (hissa 5).

### 4.1 Phase 1 ko band karna

| Kadam | Kya | Kaunsi file chhuega | Band hone ki shart |
| --- | --- | --- | --- |
| K0 | Test file: PDF `/tmp` ki jagah `/root` mein; purana `utcnow` hatana. (Drop wali line **hat chuki**) | sirf `tests/levels_iso271.py` | App ka code nahi badla |
| K1 | Pocket 3 ki test akeli chalana | koi nahi (sirf chalana) | Har jaanch pass, ya har fail ki likhi wajah aur sudhaar |
| K2 | Test mein chhooti jaanch jodna: AITS paper ka attempt; BITSAT aur 2027 Jan Attempt ka paper dono switch On par bhi waisa hi; Jod "purana"; purana attempt | sirf test | Har ek par nateeja likha ho |
| K3 | Matched ki browser walk dobara | koi nahi | Pass |
| K3b | **Naya:** app ke 2 field `questions[].level`, `compare.by_level` (aur faisla 2 ke shabd) | `analysis_build.py`, `analysis_api.py`, `analysis_rules.py`, aur test | Switch Off: jawab pehle jaisa. On: har `level` apne purane key se mel khata hai. Website ki screens nahi badlin |
| K4 | Screens (desktop aur 390 px) aur report PDF (Off aur On) aankh se dekhna | koi nahi, jab tak galti na mile | Side-scroll nahi; PDF ke page dekhe gaye |
| K4b | Card wale paper par bache shabd "Tough / Moderate", 4 jagah: Score Potential ki 2 line, "agle 3 kaam" ki 1 line, PDF ki soochi ki 1 line. (Difficulty tab ki apni line pehle se theek hai) | `Potential.js`, `explain.js`, `analysis.py`, `analysis_pdf.py` | Sirf card wale paper par shabd badle; baaki paper akshar-ba-akshar wahi |
| K5 | Lint: sirf Phase 1 ki chhui lines | wahi lines | Un lines par note nahi |
| K6 | Purane suites ek-ek karke (Student Choice, Misfire, Analysis, Jod, Matched, 2027 Jan Attempt, PYQ, BITSAT, AITS, login) | koi nahi | **Naya fail 0.** Pichhli ginti: 71 suites, 2,685 jaanch, 21 pehle se fail; woh alag gine jaate hain |
| K7 | Testing agent, poore context ke saath | — | Uski report ka har note band |
| K8 | Aapko report | document | Saaf likha ho: kya pakka, kya nahi, "asli Excel par nahi dekha gaya" |

K3b aur K4b naye hain. Aapki "haan" aa gayi (29 Nov raat): K3b pocket 3 ki jaanch pass hone ke baad; shabd sirf AITS aur chapter-wise par.

### 4.2 Phase 2 (kram se)

| Pocket | Kya | Naya kya juda (app ki files se) |
| --- | --- | --- |
| P2-1 | 2027 ke asli paper ki "Level sheet" aur uska switch | Sheet lagne par us paper ki 4 ginti nikalti hai (baad mein shift ke card ki patti ke liye) |
| P2-2 | Chapter test ke Analysis aur result mein chapter ka naam; har jagah ek hi spelling | App ka Part 4: `questions[].topic`, chapter ki row, "Marks kis chapter se gaye" |
| P2-3 | Tags ka darwaza (Off se shuru) aur website par chip | Tag: topic, subtopic, concept, type, skill, source; notes; level is darwaze se nahi jata |
| P2-4 | Random sawaal ka naya roop: "Zyada ×2" app ke niyam se, pakki ginti (`exact`), `shuffle_exact` | App ka Part 10. 2,000 paper bana kar ginti ki report (app ne maangi hai) |
| P2-5 | Badle hue 150 Chemistry sawaal (3 chhote pocket) | Aapka naya shabd: apne-apne chapter mein, warna "Organic Mix 1 / 2 / 3" (50-50). Pocket shuru hone par aapse pakka karke |
| P2-6 | App ke saath pehla saajha run, preview par, TEST account se | Random sawaal; 4 level; tags |

### 4.3 Phase 3

- Matched ki ginti aur "naam wali jodi" (pehle manzoor plan: `plan/plan_2027_jan_matched.md`).
- Matched ki supply app ko; Matched paper; rehearsal shift.
- `GET /api/shift-papers`: app ke shape mein list. **Naya:** `levels` (4 ginti), `first` (pehle attempt ka score aur rank), `of`, `maximum`, `note`, `notice`, `tile`.
- Super Admin ki "Final check" screen.
- **Naya (aapka shabd, 29 Nov):** Matched ke kai mock, kai shift ke sawaal mila kar; ek mock mein zyada se zyada 75.

### 4.4 High chance (naya, kisi phase mein nahi)

App ka note mil gaya (`memory/APP_HIGH_CHANCE_HANDOFF_2026-11-29.md`). Sawaal aap denge. Abhi kuch bana nahi; phase aap tay karenge.

| Website ko kya banana hai | Baat |
| --- | --- |
| Super Admin mein jagah, har subject ke liye | PDF (sawaal aur solution) upload; tags ki Excel; list ka kram; subject ka "khula" switch (Off se shuru) |
| Darwaza 1: kaun sa subject taiyaar hai | Sabke liye ek jaisa jawab; har subject ki ginti |
| Darwaza 2: ek subject ke sawaal | Bina option, bina jawab; chapter ke naam ke saath |
| Darwaza 3: mock banana | Teen tarah: teeno subject barabar (3 se 75); ek subject random (1 se 75); khud chune hue (1 se 75) |
| Paper | +4 / −1 / 0; zyada se zyada 75 sawaal aur 180 minute; naye sawaal pehle; rank nahi; Dream College meter mein nahi; `test_kind` = `high_chance` |

- Samay: Physics 2.4, Chemistry 1.6, Maths 3.2 minute prati sawaal; 180 par ruk jata hai, ginti nahi ghat-ti. (Student Choice ke paper par yeh rok aaj nahi hai.)
- App ki file ke 5 chhote sawaal (B se F) par aapka jawab baki hai; har ek ka default us file ke Part 11 mein likha hai.
- Banega chhote pockets mein, switch Off se: pehle Super Admin ki jagah, phir darwaza 1 aur 2, phir darwaza 3, phir ek TEST run.

---

## 5. Deploy hone par live par kya hoga (abhi kuch nahi hua)

| Kya | Kab | Asar |
| --- | --- | --- |
| **Chapter-wise test ka samay ratio se** (28 Nov ka manzoor kaam, is plan ka nahi) | Server ke pehle start par, ek baar, apne aap | Live ke JEE Main chapter test ka samay badlega: Physics 2.4, Chemistry 1.6, Maths 3.2 minute prati sawaal, zyada se zyada 180. Purana samay har test par likha rehta hai; chalte attempt ki ghadi nahi badalti. App ne 29 Nov ko live par har chapter test 60 minute padha; isse lagta hai ki yeh abhi live par nahi gaya (maine live khud nahi dekha) |
| Level ke 2 switch ki setting, har press ka record | Sirf aapke press par | Off rahe to students ke liye kuch nahi badalta |
| Matched ke card par level ka naam dobara banna | Matched ka pehla page ya "Level aur Tags" pehli baar khulne par, ek baar | Koi score nahi badalta. Purane farq-note band hote hain, delete nahi |
| Analysis ki saved copy (14 din) | Switch On ho aur student apna Analysis khole | Paper, attempt, score, rank nahi badalte |
| Analysis ke version number | — | Phase 1 ne nahi badhaye (18–19 Nov se wahi). Purane Analysis apne aap dobara nahi bante |
| Server start par Phase 1 ka apna koi kaam | — | Koi nahi (code padh kar) |

**Dhyan:** deploy alag-alag hisson mein nahi hota. Preview mein jo kuch bina deploy ke pada hai, sab ek saath jata hai: yeh Phase 1, Student Choice ka Random sawaal (switch Off), 2027 Jan Attempt ka Phase 1, Matched (Super Admin), chapter-wise ka samay. Live par aaj kya hai: hissa 00.

---

## 6. Aapke faisle (har ek ke saath sujhav)

**Faisla 1 se 5 ke jawab aa gaye (hissa 00). Faisla 6 se 10 abhi khule hain.**

| # | Faisla | Vikalp | Sujhav |
| --- | --- | --- | --- |
| 1 | App ke 2 level field website kab jode | (a) Phase 1 mein, pocket 3 pass hone ke baad; (b) Phase 2 mein | (a): app ka store build inhi par khada hai |
| 2 | "Moderate / Tough" ki jagah "Medium / Hard" | (a) sirf card wale paper par; (b) har paper par, PYQ aur BITSAT bhi; (c) kahin nahi | (a): PYQ aur BITSAT aaj jaise rehte hain |
| 3 | "Zyada" ka niyam | (a) app wala: chance ×2, ginti pakki nahi, naye sawaal pehle; (b) website ka bana: kam se kam aadhe | (a) |
| 4 | Chapter ki pakki ginti website banaye | haan (Phase 2) / nahi | haan |
| 5 | High chance | (a) pehle app se note; (b) aap khud batayein sawaal kahan se; (c) abhi nahi | (a) |
| 6 | Chapter ka naam bina number ("Redox Reactions") | haan / number ke saath | haan (plan mein pehle se) |
| 7 | AITS ka jo din hua nahi, uska sawaal Matched ya chip mein | nahi / haan | nahi (plan mein pehle se) |
| 8 | Tag ki list final | — | Aapka jawab abhi nahi aaya |
| 9 | Bache hue test database ki safai | — | Baad mein, naam ki list ke saath |
| 10 | Preview mein chapter-wise test wapas laana (saajha run ke liye) | (a) aap Library se wapas laayein; (b) naya upload; (c) abhi nahi | (c) abhi nahi: pehle Phase 1 ki jaanch alag test database par band ho. Saajha run se pehle (a) ya (b) |

---

## 7. Super Admin: aap kab kya dabate hain

Pehli guide ka hissa 9 jaisa hai waisa hi lagu hai (Matched › Upload → 4 level ki ginti → Jod banao → Level aur Tags ke switch → ek TEST paper → "deploy"). Is file se 3 baatein judti hain:
1. "Level aur Tags" ka switch On karne se pehle K1 se K7 pass hone chahiye.
2. Student Choice ke "Random sawaal" aur "Chapter weightage" ke switch faisla 3 ke baad hi On karein, warna app aur website alag vaada dikhayenge.
3. Asli Excel wali jaanch (preview mein Excel lagana aur "Jod banao") alag kadam hai, aapke kehne par.

---

## 8. APP KE CHAT MEIN PASTE KARNE LAYAK

# JEELIVE.AI website → app: reply to the three files of 29 Nov 2026 (evening)

(Answers "JEELIVE_Random_Sawaal_Handoff.md" with Part 10, "JEELIVE_Tags_Pipeline_Handoff.md" with the four levels, and "JEELIVE_2027_Jan_Attempt_Note.md" with `levels`. The three are saved word for word on the website side. Nothing below is on live jeelive.ai.)

### 8.0 Status, plainly

| | |
| --- | --- |
| Live jeelive.ai | Unchanged. Nothing of this is deployed |
| Website's preview | The four levels in the analysis are built behind two owner switches, both Off; not yet verified by a run. Random sawaal Parts 1 to 9 are built and tested, switches Off |
| Not built | `questions[].level`, `compare.by_level`, `exact` / `shuffle_exact`, the tags door, `GET /api/shift-papers`, the Matched doors, anything for "High chance" |
| Owner's decisions (29 Nov, evening) | 8.1 point 3: yes, in the website's Phase 1. 8.3: your "Zyada" rule and `exact`, in the website's Phase 2. 8.5: he gives the High chance questions himself |

### 8.1 The four levels in the analysis

1. **Accepted:** `questions[].level` (`easy`, `medium`, `hard`, `extreme`) and `compare.by_level`, exactly as your Part 1.2. The website's limits stay on the website.
2. **What the preview sends today for a paper whose switch is On** (read from the code; the run is still to come):

| Field | Value |
| --- | --- |
| `questions[].difficulty`, `difficulty.all`, `by_subject[].levels`, `compare.by_difficulty[].level` | only the four old keys. Extremely hard is counted in `tough`; a question without a joined card is `moderate` |
| `questions[].difficulty_source` | `"card"`, with its words in `copy.level_sources.card` = "card se" |
| `difficulty.sources` | `{ "card": N }`; N counts only the questions with a joined card, so it can be smaller than the paper |
| `difficulty.unlock` | `null` (not null only on a mixed paper that still has a students'-result question not rated) |
| `difficulty.leak`, `difficulty.tough_solved` | on the old keys, as you wrote |
| `questions[].band`, `difficulty.bands`, `copy.bands`, `compare.by_band` | the website's own pages read these. They stay beside the old keys. **The app can ignore them** |
| any score of a card | never sent |

3. **To be added in the website's Phase 1, after its level suite has passed (the owner's decision, 29 Nov)** (one small step, inside the same switches, so Off stays byte for byte as today):
   - `questions[].level` on every question of such a paper. On a mixed paper (a Misfire Mock with PYQ questions) a students'-result question gets `medium` for `moderate` and `hard` for `tough`; a question not rated has no `level`.
   - `compare.by_level[] { level, you, them }` for the levels the paper has.
   - `copy.levels.moderate` = "Medium" and `.tough` = "Hard" on such a paper. PYQ and BITSAT papers keep today's words (the owner's decision, 29 Nov).
4. A paper whose switch is Off, and every PYQ and BITSAT paper: no `level`, three rows, as today.
5. Two questions for you:
   - Your point 6 asks for the source `paper`. The website sends `card`, with its words in `copy.level_sources.card`, which your point 6 allows for a new source. Please confirm that the phone students hold today prints those words ("N sawaal card se"). If it does not, the website sends `paper`.
   - Are extra fields in the analysis (`band`, `difficulty.bands`, `copy.bands`, `compare.by_band`) passed over without harm by both phones and by your server?

### 8.2 Chapter name and the tags door

Accepted as written (your Parts 4 and 7), without the `band` tag: the level reaches the phone through the analysis only. Both are the website's Phase 2. Today `GET /api/question-tags/<set_id>` answers 404, and a chapter test's `questions[].topic` is still empty.

### 8.3 Student Choice "Random sawaal"

**Parts 1 to 9: built and tested on the preview, switches Off.** Door A sends `shuffle` only as the JSON value `true` while the owner's switch is On (else the key is absent). Door C takes `mode: "shuffle"` with `counts`, `chapters`, `request_key`; every check is made again on the website; new questions first, then the ones had longest ago; never a refusal for repeats; the paper is a `pick` paper (`test_kind` "choice", order, minutes rounded up, one paper for one key, the daily limit). Small differences, as told before: the website's own 422 sentences (for example "Ek paper me zyada se zyada 75 sawaal ho sakte hain."), and a chapter can hold a few more questions than door B lists.

**Part 10: differences today**

| Your file | Website's preview today |
| --- | --- |
| `shuffle_more` on door A | sent only while both owner switches are On |
| `more`: every question of a marked chapter has twice the chance; the count is not promised; new first wins (10.4, your default D) | `more` is read, but by another rule: the marked chapters of a subject give a **fixed number**, the larger of half the subject's count (rounded up) and the 2 : 1 share. New-first then chooses inside each side. So the weightage comes before new-first |
| an id in `more` that is not in `chapters` is left out; all random chapters marked = plain random | the same |
| `shuffle_exact` on door A | not built; never sent |
| `exact` on door C | not built. The body is strict: an unknown key answers 422. So please send `exact` only after door A says `shuffle_exact` |

**Decided by the owner (29 Nov): your rule stands.** In its Phase 2 the website builds 10.3 and 10.4 as written (weights 2 and 1, drawn without putting back, among the new questions first; exact counts; your 422 sentences) behind its own switches, and sends the count of 2,000 drawn papers that 10.7 asks for. Until then the preview keeps the rule of the table above, switches Off.

### 8.4 2027 Jan Attempt

The note is accepted. Today `GET /api/shift-papers` answers 404; the website's own doors are `GET /api/attempt-papers/jan-2027/status` (no sign-in, `{ live, count }`) and `GET /api/attempt-papers/jan-2027` (signed in).

| Your field | Website |
| --- | --- |
| `shift` | made from the paper's date and shift (`2027-01-21-s1`), the same id as Matched. Phase 3 |
| `set_id`, `count`, `minutes`, `attempt`, `latest_result_id`, `attempt_count` | there today in the website's own list, in the website's shape (`id` in place of `set_id`; `attempt` carries `id`, `status`, `started_at`, `deadline`, `score`). Your shape at your door: Phase 3 |
| `source` `"memory"` / `"official"` | today `origin` `"memory"` / `"nta"`; your words at your door. Phase 3 |
| `of`, `maximum`, `updated_at`, `title`, `note`, `tile`, `notice`, answering without sign-in | Phase 3 |
| **`levels`** | sent only for a paper whose level sheet the owner has applied and whose switch is On (the sheet is Phase 2, the door Phase 3). The four numbers are the levels that paper's own analysis shows; a question without a row in the sheet is counted under `medium`. Keys `easy`, `medium`, `hard`, `extreme`. Without a sheet: left out, so no strip |
| `first { score, maximum, rank, n }` | Phase 3. The website's class statistics already keep one entry a student, the first released attempt (read from the code; not run for these papers) |
| `test_kind` `"shift"` | Phase 3 (today `"pyq"`) |

### 8.5 "High chance questions" (PHY 100, CHEM 100, MATHS 100)

Your note "JEELIVE_High_Chance_Handoff.md" was read from branch App (commit f0bd6a6, 29 Nov 2026) and is saved word for word on the website side. **Nothing is built: the three doors answer 404 on live and on the preview.**

| Your part | Website |
| --- | --- |
| 2, 3, 4 (the three doors) | not started |
| 5, 6 (the paper, the minutes) | not started. Read against the website's code: a made paper of today is cut at no minute (Student Choice), so the 180-minute cut is new for this kind; `"high_chance"` has to join the kinds the website leaves out of class figures and rank (today `choice` and `misfire`) |
| 7 (putting the questions up) | not started |
| 11, question A | **answered by the owner (29 Nov):** he gives the questions himself. A place in Super Admin for each subject: a PDF with the questions and their solutions, and the tags in an Excel. So the list is not picked from questions the website already has |
| 11, questions B to F | not answered by the owner yet; your defaults are noted |

The website has not fixed a date for this work. It will write again before it builds, with any sentence of 4.3 it words differently.

### 8.6 The result's share screen

As far as the website knows, nothing is asked of it for this screen. Please say so if a link, a picture or a count is expected from the website.

### 8.7 Order of the first shared runs (TEST accounts, the website's preview first)

1. The website's preview is not ready for a shared run today: it has no Live chapter-wise test (all 78 are in the Library there) and the owner's Excel is not imported, so Student Choice has no chapter to tick and no paper has a card level. The owner puts both in place first. Earlier the website wrote that the run can start "as soon as the owner turns the two switches On"; that was not enough, and is corrected here.
2. One TEST chapter-wise test with the "Chapter-wise" switch On: your checks of Part 10 (after 8.1 point 3 is in).
3. Random sawaal: your Part 7 run, after the owner turns the switches On in the preview.
4. Tags door, Matched and shift papers: in their phases, each first on a TEST paper.

### 8.8 Not checked on the website side

A real phone. Any run against the app. The owner's real Excel on the preview. The level behaviour itself (its suite is written and has not been run). Everything marked Phase 2 or Phase 3 is a contract, not code.

---

## 9. Kya check hua, kya nahi (seedha)

**Is baar check hua (sirf padh kar ya ginti dekh kar)**
- App ki teeno files poori padhi gayin aur purani copy se milayi gayin.
- 84 / 84 wala log `tests/matched_iso246.py` ka hai (29 Nov 15:02 UTC).
- Analysis ke version Phase 1 ne nahi badhaye. Matched ka "card dobara padhna" Matched ke pehle page se bhi chalta hai. Purani "Tough questions you cracked" wali line kisi screen mein judi nahi hai, students ko nahi dikhti.
- Preview par 3 darwaze 404 dete hain: tags, Matched, shift-papers.
- Nayi test file ka syntax theek hai (chalayi nahi gayi).
- Preview ka database isi pod ke andar chalta hai (address `localhost`), live se alag.

**Nahi hua**
- Phase 1 ki ek bhi vyavahaar wali jaanch nahi chali. Koi screenshot, koi PDF render, koi testing agent run nahi.
- App ke saath koi saajha run nahi. Asli phone nahi. Asli Excel preview par nahi.
- Live par aaj kya chal raha hai: baad mein bina login padha gaya (hissa 00). Live ka database kaun sa hai, yeh pata nahi.
- High chance: kuch bana nahi (note padha gaya: hissa 00).

---

## 10. Agle agent ke liye: kaam kahan pada hai

- Manzoor plan: `/app/plan/plan.md`. Is file ka hissa 4.1 uske kadam 0 se 8 ka taaza roop hai (K3b aur K4b naye, Owner ki "haan" ke baad).
- Test (chali nahi): `/app/backend/tests/levels_iso271.py`. Chalane ka tareeka: `cd /app/backend && bash tests/runners/solo.sh python -u tests/levels_iso271.py`. Iske bache test database ke naam: `/root/p2/kept_test_dbs.txt`. Pehle se pada `tejas_isolated_book170_f0b5013d` nahi hatana.
- App ki files: `memory/APP_RANDOM_SAWAAL_HANDOFF_V2_2026-11-29.md`, `memory/APP_TAGS_PIPELINE_HANDOFF_V2_4LEVELS_2026-11-29.md`, `memory/APP_2027_JAN_ATTEMPT_NOTE_V2_LEVELS_2026-11-29.md`. Kachchi copy: `/root/app_notes/2026-11-29b/`. High chance ka note aur app ki nayi kaam-list: `memory/APP_HIGH_CHANCE_HANDOFF_2026-11-29.md`, `memory/APP_WEBSITE_WORK_LIST_V2_2026-11-29.md`.
- Level ka code: `backend/tejas/levels.py`, `matched_rubric.py`, `analysis_build.py` (`with_bands`, `band_tables`), `analysis_api.py` (`on_card_levels`), `analysis_rules.py` (`FOLD`, `UNFOLD`), `analysis_pdf.py`.
- Random sawaal ka code: `backend/tejas/choice_shuffle.py` (`draw` mein "zyada" ka niyam), `request_contracts.py` (`ChoicePaperPayload`: anjaan field = 422).
- 2027 Jan Attempt ki list: `backend/tejas/attempt_papers.py`.
- Phase 3 ka draft, abhi nahi chhuna: `matched_pairs.py`, `MatchedPairs.js`, `matched_pairs_iso268.py`, `ui_matched_pairs268.py`, `pairs_ui.sh`.
