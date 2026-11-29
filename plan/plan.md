# AITS ka level, tags aur app ki supply: 4 level, card wala level, ek control page, guide, badle hue 150 sawaal, aur 2027 ke asli paper ka level

AITS aur chapter-wise sawaalon ka level unke card (Excel ke score) se aata hai aur 4 naamon mein dikhta hai: Easy, Medium, Hard, Extremely hard. Score aur Excel jaise hain waise rehte hain.
Super Admin mein ek hi page se level aur tags ke saare switch sambhalte hain. Saath mein website aur app ki guide banti hai, aur do raaste tay hote hain: AITS ke badle hue 150 Chemistry sawaal, aur 2027 ke asli paper (memory-based / NTA) ka level.

## Kiske liye
- **Owner (Super Admin):** level, tags, switch, Jod, upload aur final check.
- **Students:** result ke Analysis mein har sawaal ka level. Website par 4 level; app par naye build ke baad 4 level, purane phone par 3 naam.
- **App team:** guide, jisme likha hai website kya deti hai aur app ko kya karna hai.
- **Agla agent (fork ke baad):** hissa 0 mein likhi haalat se kaam uthata hai. Hissa 1 se 7 pehle se manzoor faisle hain; unme kuch nahi badla.

## Core features aur experience

### 0. Abhi ki haalat: kya ban gaya, kya baki (fork se pehle)

**Update, 29 Nov 2026 17:15 UTC (is hisse ki kuch baatein ab purani hain):** test file se drop wali line hata di gayi (file abhi bhi chali nahi). 84 / 84 wala log `tests/matched_iso246.py` ka hai (29 Nov 15:02 UTC). Analysis ke version Phase 1 ne nahi badhaye. App ki 3 nayi files, 6 farq, baki kaam ke kadam K0 se K8 aur Owner ke faisle: `memory/MASTER_GUIDE_BAKI_KAAM_AUR_APP_SYNC_2026-11-29.md`.


**Update, 29 Nov 2026 20:30 UTC:** Owner ke jawab aa gaye. App ke level field Phase 1 mein (jaanch pass hone ke baad). "Medium / Hard" sirf AITS aur chapter-wise par. "Zyada ×2" app ke niyam se aur pakki ginti, dono Phase 2 mein. High chance ke sawaal Owner dega (Super Admin mein subject-wise PDF aur tags ki Excel). Abhi koi kaam shuru nahi hota; Owner pehle guide padhega. Badle hue 150 par Owner ka naya shabd (apne chapter mein, warna "Organic Mix 1 / 2 / 3", 50-50) hissa 7 ke "Diagram Set" se naya hai. Poori baat: `memory/PRD.md` sabse upar, aur master guide ka hissa 00.

**Live database (jeelive.ai) par seedha jawab**
- Is session mein kuch deploy nahi hua. Live jeelive.ai ka database na badla gaya, na chhua gaya.
- Preview ka database live se alag hai. Jitna record mein hai, agent ne use sirf padha (ginti aur haalat dekhne ke liye); khud kuch likha ya hataya nahi. Pehle ki jaanch alag test database par chali thi.
- Session ke ant mein ek nayi test file bani. Woh ek baar bhi chali nahi, isliye usse bhi kuch nahi badla.
- Phase 1 ka poora code sirf preview mein hai. Live par woh tabhi jata hai jab Owner "deploy" likhe.

**Deploy hone par live database mein kya likha jayega (plan ke hisaab se, pehle se tay)**

| Kya | Kab | Kya nahi hota |
| --- | --- | --- |
| Level aur Tags ke do switch ki setting aur har press ka record | Sirf Owner ke press par | Switch Off rahe to students ke liye kuch nahi badalta |
| Matched ke card par level ka naam aur "A–B farq" ka nishaan dobara banta hai, card ke apne score se | Ek baar, jab Level aur Tags ka page pehli baar khulta hai (Matched ke page se bhi chalta hai ya nahi, dekhna baki) | Koi score nahi badalta. Purane farq-note band hote hain, delete nahi |
| Analysis ki saved copy (14 din ki) dobara banti hai | Jab switch On ho aur student apna Analysis khole | Paper, attempt, score, rank, result nahi badalte |

**Phase 1 ke 5 pocket: haalat**

| Pocket | Kya bana hai (sirf preview) | Kya pakka hua | Kya baki |
| --- | --- | --- | --- |
| 1. Guide | Ek paste-ready file (313 lines) | Poori padhi gayi | Hissa 5 ki table se ek-ek row milana; "bana hua" aur "sirf contract" ka farq har hisse mein sahi likha ho |
| 2. Matched mein 4 level | Card, grid, filter, export, pehle page ki ginti, A–B farq (2 ya zyada level), purane 7-band note band karna | Ek purane log mein 84 mein se 84 jaanch pass. Yeh kis suite ka log hai, pakka nahi | Us suite ko pehchanna aur ek baar dobara chalana; purani ummeed "41 = Easy to medium" ab "41 = Medium" honi chahiye |
| 3. Level aur Tags + Analysis ka jawab | Page, AITS aur Chapter-wise ke switch (Off se shuru), "Medium" maane gaye sawaalon ki wajah wali list, har press ka record; card ka level Analysis mein; purane 3 naam ke saath naye 4-level fields; Compare; 150 ka suraksha niyam; 14 din ki saved copy | Server chalu hai; bina login ke page 401 deta hai; website compile hoti hai | Vyavahaar ki ek bhi jaanch nahi chali. Uski test file likhi hai par chali nahi |
| 4. Website ki screens | Difficulty, Qs by Qs, Solutions, Compare, report PDF | Sirf code padha gaya | Screen par dekhna (desktop aur 390 px); PDF ko Off aur On dono mein render karke dekhna |
| 5. Purani cheezon ki jaanch | Kuch nahi | Kuch nahi | Shuru nahi hui |

Phase 1 abhi **poora nahi** hai aur **pakka nahi** hua. Koi screenshot, koi PDF render, koi testing agent run is session mein nahi hua.

**Jo adhoora ya saaf nahi hai**
1. Nayi test file ke ant mein test database drop karne wali line hai. Owner ka faisla: woh line hatai jaati hai, file ke **pehli baar chalne se pehle**. Plan mode mein file badalna band tha, isliye line abhi wahin hai.
2. Nayi test file ki har ummeed (ginti, level, wajah) code padh kar haath se nikali gayi hai; chala kar nahi dekhi. Jo jaanch fail ho, uski wajah pehle nikalti hai: code galat hai ya ummeed. Bina wajah na code badla jata hai, na test.
3. Nayi test file mein yeh jaanch abhi nahi hain: AITS paper ka attempt (AITS switch On); 150 ka suraksha niyam paper wali taraf se; BITSAT aur 2027 Jan Attempt ka paper dono switch On par bhi waisa hi rahe; Jod "purana" hone par page ki patti; woh purana attempt jisme paper ki kism likhi nahi.
4. Backend lint: 6 files mein 45 note (analysis_api 12, analysis_build 2, analysis_pdf 1, levels 4, matched_api 25, matched_store 1). Inme se kitne Phase 1 se pehle ke hain, pata nahi. Frontend lint ek baar galat tareeke se chala aur fail hua; uska koi nateeja nahi hai.
5. Purani "insights" wali line "Tough questions you cracked … 35% or fewer students": dekhna hai ki card wale paper par yeh students ko dikhti hai ya nahi.
6. Analysis ke do version number (3 aur 2): dekhna hai ki Phase 1 ne inhe live wale se aage badhaya hai ya nahi. Badhaya ho to deploy ke baad har purana Analysis agli baar khulne par dobara banega (sirf saved copy).
7. Matched ka "card dobara padhna" Level aur Tags ke page se chalta hai, yeh dekha gaya. Matched ke apne page se bhi chalta hai ya nahi, dekhna baki.
8. PRD aur changelog mein is session ki haalat abhi nahi likhi (plan mode mein likhna band tha).
9. Preview ka data: Matched ke 0 card, Jod ke 0 record; 78 chapter test archived hain (delete nahi hue). Isliye preview ke Level aur Tags page par Chapter-wise ki ginti 0 dikhti hai. Yeh galti nahi hai.
10. Pehle ka bacha hua test database `tejas_isolated_book170_f0b5013d` pada hai.
11. Deploy par server ke start hote hi Phase 1 ka koi apne aap chalne wala kaam (naya index ya ek-baar wala badlav) hai ya nahi, dekhna baki. Upar ki table sirf woh batati hai jo code padh kar dikha.

**Agent ke liye: kaam kahan pada hai**
- Nayi test (chali nahi): `/app/backend/tests/levels_iso271.py`. Ek samay mein ek hi suite: `/app/backend/tests/runners/solo.sh`.
- Guide: `/app/memory/WEBSITE_APP_GUIDE_LEVELS_TAGS_SUPPLY_2026-11-29.md`. Phase 3 ka pehle manzoor plan: `/app/plan/plan_2027_jan_matched.md`. Test ke login: `/app/memory/test_credentials.md`.
- Backend (`/app/backend/tejas/`): `levels.py`, `matched_rubric.py`, `matched_cards.py`, `matched_store.py`, `matched_api.py`, `analysis_api.py`, `analysis_build.py`, `analysis_rules.py`, `analysis_pdf.py`.
- Frontend (`/app/frontend/src/`): `features/admin/levels/LevelAurTags.js`, `features/admin/levels/LevelRows.js`, `features/admin/matched/MatchedLevels.js`, `components/LevelChip.js`, `levels.css`, `components/analysis/Difficulty.js`, `QsByQs.js`, `CompareBody.js`, `SolutionInsight.js`.
- Purane log (Phase 1 ka saboot nahi): `/root/p2/at_reg_question_names256.log` (19 / 19), `/root/p2/at_reg_question_records_iso254.log`, dono 28 Nov ke.
- Phase 3 ka draft, abhi nahi chhuna: `matched_pairs.py`, `MatchedPairs.js`, `matched_pairs_iso268.py`, `ui_matched_pairs268.py`, `pairs_ui.sh`.

### 1. Chaar level (score wahi, Excel wahi)

| Level | Score (0–100) |
| --- | --- |
| Easy | 0–37 |
| Medium | 38–50 |
| Hard | 51–59 |
| Extremely hard | 60–100 |

- Score ka formula aur kisi sawaal ka score nahi badalta. Excel ka format nahi badalta; Excel dobara nahi banani.
- Excel mein likha purana band (7 naam) waise hi rakha jata hai, "Excel mein likha" ke naam se. Website ka level hamesha score se nikalta hai.
- Aaj ki Excel (Source A, 3,750 sawaal) mein 60 ya usse upar ke sawaal 55 se 198 ke beech hain (lagbhag 1.5% se 5%). Har level ki exact ginti Matched ke pehle page par dikhti hai.
- Super Admin › Matched mein card, grid, filter aur export 4 level mein.
- Source B (Claude) ka apna score aur apna likha band waise hi dikhta hai. "A aur B ke level mein farq" dono score ko isi 4-level niyam se dekh kar banta hai: 2 ya zyada level ka farq jaanch ki list mein jata hai.
- 7 band ke hisaab se bane purane farq-note jo ab lagu nahi, "4 level ke baad lagu nahi" likh kar band hote hain. Kuch delete nahi hota.

### 2. Card wala level, Analysis mein
- **Kin sawaalon par:** AITS (All India) ke paper ke sawaal aur JEE Main chapter-wise ke sawaal. Student Choice ke paper aur Misfire Mock inhi sawaalon se bante hain, isliye wahan bhi.
- **Kab se:** pehle student se. Doosre students ke attempt ka intezaar nahi.
- **Card kaise judta hai:** sawaal par chhapa pata ("AITS Mock NN / Qxx") wahi ho aur us copy par 3 taale khulein: subject, MCQ / numerical, printed key. Chapter-wise sawaal ko level AITS paper upload hone se pehle bhi mil jata hai.
- **Card na jude (card nahi, ya taala band):** level **"Medium"**. Super Admin ki list mein woh sawaal wajah ke saath dikhta hai. AITS aur chapter-wise ke sawaal ka level students ke result se kabhi nahi banta.
- **PYQ, BITSAT:** aaj jaisa (students ke result se; Easy / Moderate / Tough). Kuch nahi badalta.
- **2027 Jan Attempt ke paper:** jab tak Owner ki level sheet nahi lagti, aaj jaisa. Sheet lagne ke baad card se (hissa 6).
- **Website par kahan:** Difficulty tab (4 row), Qs by Qs, Solutions ke upar ki line, Compare ki "Difficulty par Accuracy", report PDF.
- **"Level kahan se aaya" ki line:** sirf card wale sawaal gine jaate hain ("N sawaal: sawaal ke card se"). "Medium" maane gaye sawaal par students ko koi alag line ya nishaan nahi dikhta; unki ginti sirf Super Admin mein hai. "Students ke result se pakka hoga" wali line in sawaalon par nahi aati.
- **Leak:** Easy sawaal jo galat hue ya chhoote (aaj jaisa). **"Hard aur Extremely hard sawaal jo aapne nikale":** ek list.

### 3. "Level aur Tags": ek control page (Super Admin)
Super Admin ke menu mein apna naam: **Level aur Tags**. JEE Main ke har "ghar" ki ek row; sab yahin se sambhalta hai.

| Sawaal ka ghar | Level kahan se | Switch | Row par kya dikhta hai |
| --- | --- | --- | --- |
| AITS (All India) | Card se (Excel) | On / Off | Kitne sawaal ka level card se, kitne "Medium" maane gaye, kitne mock abhi website par nahi |
| Chapter-wise | AITS ke card se, Jod ke raaste | On / Off | Wahi ginti; "dekhne wali list" ka link |
| Student Choice, Misfire Mock | Apne sawaal ke ghar se | Level ka alag switch nahi | Ek line: "Level Chapter-wise ke switch ke saath chalta hai". Student Choice ke apne maujooda switch aur page jaise hain waise. |
| 2027 Jan Attempt | Owner ki level sheet se; tab tak students ke result se | On / Off (Phase 2) | Har paper: sheet lagi / nahi lagi, kitne sawaal mile |
| PYQ Papers, BITSAT | Students ke result se | Switch nahi | Sirf jaankari |

- Har switch shuru mein **Off**. On hone par us ghar ke purane result bhi naya level dikhate hain; score, rank, attempt aur paper nahi badalte. Off karne par sab pehle jaisa.
- Har press ka record rehta hai: kisne, kab.
- Page ke upar ek patti: Excel kab lagi, Jod kab bana aur taaza hai ya purana, aur seedhe link: Matched › Upload, Jod, "dekhne wali list".
- Jod ki screen ka purana switch ("AITS ke analysis mein chapter ke naam") apni jagah rehta hai. Is page par uski haalat aur link dikhta hai.
- Phase 2 mein isi page par "Tags students ko" ka switch aur "Badle hue sawaal" ki ginti judti hai.

### 4. App mein 4 level

| Phone | Kya dikhta hai | Kisko kaam karna hai |
| --- | --- | --- |
| Purana app (aaj wale phone) | Wahi 3 row: Easy = Easy, Moderate = Medium, Tough = Hard + Extremely hard | Kisi ko nahi. Website purane naam waise hi bhejti rehti hai. |
| Naya build | 4 row: Easy, Medium, Hard, Extremely hard | App team: Difficulty screen, Qs by Qs, Solutions aur Compare naye fields padhein. |

- Naye fields purane fields ke saath aate hain; purane kabhi nahi badalte: `questions[].band`, `difficulty.bands` (order, all, by_subject), `copy.bands`, `compare.by_band`. Band ke 4 key: `easy`, `medium`, `hard`, `extremely_hard`.
- Jis paper mein `difficulty.bands` nahi aata (PYQ, BITSAT), app purani 3 row hi banata hai.
- Score ka number students ko nahi bheja jata.
- 7 band wala purana prastav wapas liya gaya hai; guide yeh saaf likhti hai.

### 5. Guide (website + app)
Ek file, app ke chat mein copy-paste ke layak. Har hisse mein: website kya deti hai (darwaza, field, misaal), app ko kya karna hai, aaj kya bana hai aur kya nahi, aur pehli jaanch kaise hogi.

| Hissa | Guide mein kya likha hoga | Website ka kaam kis phase mein |
| --- | --- | --- |
| Matched ki supply | Shift ki list aur ek shift ka data, Matched paper (`test_kind` "matched"), sawaal par "JEE Main mein aaya" ka pointer, pictures ke khule link, rehearsal shift | Phase 3 |
| Student Choice | Door A, B, C; Random sawaal (`shuffle`) aur "zyada" (`more`); app ke saath pehla saajha run | Bana hua (preview, switch Off); run Phase 2 |
| Analysis: level aur tags | Purane 3 key jaise hain; naye 4-level fields; tags ka darwaza (topic, subtopic, concept, sawaal ka type, level, notes); website ki screens | Level Phase 1; tags Phase 2 |
| 2027 Jan Attempt | Paper ki list app ke shape mein, shift id (`2027-01-21-s1`), `test_kind` "shift", adhoore paper ka samay, pehle attempt ka rank, Home tile ka switch, paper ka level aur tags | Level sheet Phase 2; baaki Phase 3 |
| Super Admin final check | Kram se checklist: Excel import ki ginti, 4 level ki ginti, Jod taaza, "Level aur Tags" ke switch, 150 ki list, ek TEST paper, har JEE shift ke baad ke kadam, "deploy" | Checklist Phase 1; apni screen Phase 3 |
| Chapter-wise | Chapter ka naam (ek hi spelling), level, topic / subtopic ke tags | Level Phase 1; naam aur tags Phase 2 |

### 6. 2027 ke asli paper (memory-based / NTA) ka level aur tags

**Owner ke kadam:**

| Kadam | Kahan | Kya hota hai |
| --- | --- | --- |
| 1. Paper upload | Master › JEE Main › 2027 Jan Attempt, jaise aaj | Draft → Fix → Live. Paper Matched mein apne aap pahunchta hai. |
| 2. Level sheet | Usi paper ki row par "Level sheet" | Wahi Excel format. Row ki pehchaan sawaal ka number. Pehle dry run: kitni rows, kitne sawaal mile, kahan subject / MCQ-numerical / printed key alag hai. |
| 3. Lagao | Wahi | Har sawaal ka apna card banta hai: score, level, chapter / topic / subtopic. Paper, key, attempt aur score nahi badalte. |
| 4. Sudhaar | Sawaal ke card par | Ek sawaal ka score ya tag haath se badla ja sakta hai, ya nayi sheet dobara lagai ja sakti hai. Owner ka badlav sheet se upar rehta hai. |
| 5. Switch | Level aur Tags › 2027 Jan Attempt | On: is section ke jin paper par sheet lagi hai, unka level card se dikhta hai. |

**Phir kahan pahunchta hai:**

| Jagah | Kaise |
| --- | --- |
| Website ka Analysis | Wahi 4 level ki screens (hissa 2). |
| App | Wahi analysis ka jawab jo aaj jata hai: purane 3 naam ke saath naye 4-level fields. Koi naya darwaza nahi. |
| Tags (topic, subtopic, concept) | Tags ke darwaze se, paper ki apni id par (Phase 2 ka tags wala hissa). |
| Matched (Super Admin) | Jodi ki screen par asli sawaal ka level bhi dikhta hai. |

**Niyam:**
- Sheet nahi lagi: us paper ka level students ke result se, aaj jaisa (3 naam).
- Sheet lagi, par kisi sawaal ki row nahi ya taala band: woh sawaal "Medium".
- Sheet paper ke Live hone se pehle ya baad, kabhi bhi lag sakti hai. Baad mein lage to purane result bhi naya level dikhate hain.
- NTA paper naya paper hai: uski apni sheet lagti hai. Memory-based ki sheet NTA par apne aap nahi chadhti.
- Sheet ke ID wale column mein shift aur sawaal likha ho (jaise `2027-01-22-s1-Q07`) to website jaanchti hai ki sheet isi shift ki hai.
- Students ko dikhne wale tag sirf sheet se (ya Owner ke badlav se) aate hain. AI ka padha hua Matched ke andar jodi banane ke liye rehta hai.

### 7. Badle hue 150 Chemistry sawaal (50 mock × 3)

**Aaj website kaise kaam karti hai (padh kar dekha):**
- Har sawaal ka ek pata hai: "AITS Mock NN / Qxx". AITS paper ka sawaal aur chapter-wise ka sawaal ek record par tabhi judte hain jab kism, jawab aur subject wahi hon aur shabd 80% milein.
- Chapter-wise purane sawaalon se bana hai. Naye AITS PDF upload hote hi in 150 pate par paper ka sawaal (naya) aur chapter-wise ka sawaal (purana) alag niklenge. Website inhe jodti nahi; yeh Owner ki "dekhne wali list" mein jaate hain. Koi test, attempt ya result nahi badalta.
- Do cheezein adhoori rehti hain. (a) AITS ke un 3 sawaalon par chapter ka naam nahi aata. (b) Excel ke purane tag us pate ke naye sawaal par galti se chadh sakte hain, agar printed key ka akshar sanyog se wahi ho (lagbhag 4 mein 1). Isliye ek suraksha niyam Phase 1 mein hi lagta hai.

**Seedhe jawab:**

| Sawaal | Jawab |
| --- | --- |
| AITS ke naye PDF | Seedhe upload hote hain (AITS abhi upload nahi hue). Supabase mein kuch badalna nahi. |
| Purane 150, chapter-wise mein | Jaise hain waise rehte hain. Koi nahi chhoota. |
| Naye 150: naya chapter ya apne chapter mein? | Usi chapter ke naam se **naya chhota test** banta hai, jaise "Aldehydes, Ketones and Carboxylic Acids · Diagram Set". Purane test ke andar nahi jaate, kyunki Live test ke sawaal kabhi nahi badalte (us par purane attempt aur result hain). |
| Student Choice aur analysis mein | Student Choice ki chapter list mein chhota test apni alag line mein dikhta hai. Analysis mein purane aur naye dono ek hi chapter ki row mein gine jaate hain (Phase 2). |
| PDF kahan dena hai | Super Admin › Master › JEE Main › Chapter-wise › Upload PDF, wahi jagah. "Replace" nahi chun-na. Agent ko dene ki zaroorat nahi. |
| 150 rows ki sheet kahan | Super Admin › Matched › Upload mein naya khaana "Badle hue sawaal ki sheet" (Phase 2). |
| Purane 150 ke tag | Excel ki purani rows purane sawaal ki hain. Woh purane chapter-wise sawaal ke saath "purana version" card ban kar rehti hain. Excel nahi badalti. |
| Naye 150 ke tag | Nayi sheet se. AITS ka sawaal aur naye chhote chapter test ka sawaal ek hi card se level aur tag lete hain. |
| Matched ki ginti | AITS mock ke 75 mein naye sawaal gine jaate hain. Purane 150 Matched ki ginti mein nahi aate. |

**Chhota chapter PDF kaisa ho:**
- Wahi format jo baaki chapter-wise books ka hai; answer key (aur solution) usi PDF mein.
- Har sawaal par "Source: AITS Mock NN / Qxx" (naye mock mein us sawaal ka number), aur uske neeche "CH NN / chapter ka naam", akshar-ba-akshar wahi jo maujooda chapter-wise mein hai.
- Chapter ki heading mein naam ke baad "· Diagram Set", taaki students dono test alag pehchaan sakein.

**Sheet kaisi ho:** wahi Excel format, sirf 150 rows, AITS ID wahi (AITS-MNN-QXX).

**Suraksha niyam (Phase 1):** jis pate par paper ka sawaal aur chapter-wise ka sawaal alag niklein, wahan card kisi par nahi chadhta. Dono "Medium" dikhte hain (card na judne ka wahi aam niyam). Purane tag naye sawaal par kabhi nahi jaate. Agar Phase 2 kabhi na bane, yahi haalat hamesha rah sakti hai aur kuch nahi toot-ta.

**Poora raasta (Phase 2):**
1. Jod ki screen par naya hissa "Badle hue sawaal": har mock ke pate aur ginti. Ummeed: 150, sab Chemistry, har mock mein 3. Ginti alag ho to saaf dikhta hai ki kuch aur bhi badla hai.
2. Owner "Inhe purana version maano" dabata hai (ek saath ya mock-wise; "Wapas lo" bhi). Purana chapter-wise sawaal apne alag record par chala jata hai ("AITS Mock NN / Qxx · purana"). Naya AITS sawaal aur naya chapter-wise sawaal ek record par jud jaate hain.
3. Sheet pehle dry run mein padhi jaati hai: 150 rows, har mock mein 3, sab Chemistry, pate "Badle hue sawaal" ki list se milte hon. Lagne par purani row "purana version" card par jaati hai aur nayi row chalu card par.
4. Naye sawaal ka level nayi sheet se; purane sawaal ka level uske apne purane score se.

**Kitna kaam, kitna jokhim:** Phase 2 mein 3 chhote pocket. Students ke test, attempt, result, AITS paper aur purane chapter test nahi chhue jaate. Badlav sirf Jod ke record aur Matched ke card mein hota hai, dono Super Admin ke andar. Asli jaanch tab poori hoti hai jab preview mein ek naya AITS mock, chhota chapter PDF aur sheet upload ho.

## User flow
**Agla agent, fork ke baad (Phase 1 ko band karna):**
1. Hissa 0 padhna. Naya code likhne se pehle nayi test file se drop wali line hatana.
2. Ek pocket uthana, uski jaanch chalana, har fail ki wajah nikalna, pakka hone par hi agla pocket.
3. Ant mein Owner ko seedhi report: kya pakka hua, kya nahi, aur "asli Excel par nahi dekha gaya". Deploy nahi.

**Owner, Phase 1 ke baad:**
1. Guide ki file milti hai; app ke chat mein paste hoti hai.
2. Super Admin › Matched: har card par 4 mein se ek level; pehle page par har level ki ginti.
3. Asli data par dekhna alag kadam hai, Owner ke kehne par: Excel ko preview ke Matched › Upload mein lagana aur "Jod banao" dabana. Phase 1 iska intezaar nahi karta.
4. Super Admin › Level aur Tags: "Chapter-wise" ka switch On; ek chapter test ka result khol kar Difficulty tab dekhna. Phir "AITS" ka switch.

**Owner, AITS upload ke waqt:**
1. Naye 50 mock PDF: Master › JEE Main › All India Test Series, jaise aaj.
2. "Jod banao". 150 pate "dekhne wali list" mein aate hain; yeh sahi hai.
3. In 150 par AITS ka sawaal aur purana chapter-wise sawaal "Medium" dikhte hain.

**Owner, Phase 2 mein (150):**
1. Chhota chapter PDF upload; chhote test Draft → Live.
2. "Jod banao" → "Badle hue sawaal" → "Inhe purana version maano".
3. 150 rows ki sheet upload → dry run → lagao.

**Owner, JEE Main shift ke din (Phase 2 ke baad):**
1. 2027 Jan Attempt mein paper upload → Fix → Live.
2. Usi row par "Level sheet" → dry run → lagao.
3. Level aur Tags › 2027 Jan Attempt ka switch On (ek hi baar).
4. NTA aane par: naya paper, uski apni sheet.

**Student:** Result → Analysis → Difficulty: 4 level ki row, har level par sahi / galat / chhode. Qs by Qs mein har sawaal par level ka chip.

## UI/UX feel
- Level ke rang har jagah wahi: Easy hara, Medium amber, Hard naarangi, Extremely hard gehra laal.
- Difficulty tab ka dhancha aaj jaisa; row 3 se 4 hoti hain.
- "Level aur Tags" page: ek ghar ki ek row, daayein switch, neeche chhoti ginti ki line. Ek nazar mein dikhe kya On hai aur kya Off.
- Super Admin mein Master / Matched jaisa hi look; Hinglish shabd; har row par seedhi haalat ki line.
- Desktop aur 390 px phone dono par bina side-scroll.

## Implementation phases
Har phase chhote, alag pockets mein banta hai. Ek pocket doosre ko nahi chhoota. Deploy sirf Owner ke "deploy" likhne par.

**Phase 1: Guide, 4 level, control page, card wala level (code likha ja chuka hai; jaanch baki; abhi yahi band hota hai).**
- Pocket 1: guide (sirf document).
- Pocket 2: chaar level Matched ke card, grid, filter, export, ginti aur A–B farq mein.
- Pocket 3: "Level aur Tags" page (AITS aur Chapter-wise ke switch, Off se shuru) aur card wala level Analysis ke jawab mein: "Medium" ka niyam, purane phone ke 3 naam, naye 4-level fields, 150 ka suraksha niyam.
- Pocket 4: website ki screens: Difficulty, Qs by Qs, Solutions, Compare, report PDF.
- Pocket 5: purani sab cheezon ki dobara jaanch (PYQ, BITSAT, AITS, Student Choice, Misfire, Matched, 2027 Jan Attempt).

Phase 1 ka baki kaam, isi kram mein. Ek kadam poora aur pakka, tab agla:

| Kadam | Kya | Band hone ki shart |
| --- | --- | --- |
| 0 | Nayi test file: drop wali line aur upar likha "dropped at the end" hatana; PDF ka output `/tmp` ki jagah `/root` ke andar; purana `utcnow` hatana. Is session ki haalat PRD aur changelog mein likhna. | Sirf test aur document badle; app ka koi code nahi |
| 1 | Pocket 3: nayi test file akeli chalana | Har jaanch pass, ya har fail ki likhi hui wajah aur uska sudhaar |
| 2 | Pocket 3: hissa 0 ki soochi (3) wali kami ki jaanch jodna | AITS paper, BITSAT, 2027 Jan Attempt, Jod "purana", purana attempt: sab par nateeja likha ho |
| 3 | Pocket 2: 84 / 84 wala suite pehchan kar dobara chalana; "41 = Medium" | Pass, aur suite ka naam report mein |
| 4 | Pocket 4: alag test database par chalte app mein Level aur Tags, Difficulty, Qs by Qs, Solutions, Compare dekhna (desktop aur 390 px); report PDF Off aur On dono render karke dekhna | Koi side-scroll nahi; card wale paper par "Students ke result se" wali koi line nahi; PDF ke page aankh se dekhe gaye |
| 5 | Lint: sirf Phase 1 ki chhui lines | Un lines par koi note nahi; purani lines jaisi thin waisi |
| 6 | Pocket 5: purane suites ek-ek karke | Naya fail koi nahi. Jo pehle se fail the, woh alag gine jaate hain aur chhue nahi jaate |
| 7 | Testing agent, poore context ke saath | Uski report ka har note band |
| 8 | Pocket 1: guide ko hissa 5 ki table se milana; Owner ko report | Report mein saaf: kya pakka, kya nahi, "asli Excel par nahi dekha gaya" |

**Phase 2: 2027 paper ki level sheet, badle hue 150, chapter-wise aur tags.**
- 2027 Jan Attempt ke paper ki level sheet aur uska switch.
- "Badle hue sawaal" Jod mein; 150 rows ki sheet; purane 150 ka asli level.
- Chapter test ke Analysis aur result mein chapter ka naam; har jagah ek hi spelling.
- Tags ka darwaza app ke liye aur website par tags (chip, Topic-wise table); pehle ek TEST paper; switch Off se shuru.
- Student Choice ke Random sawaal ka app ke saath saajha run (preview).

**Phase 3: Matched, 2027 Jan Attempt ki app supply aur final check.**
- Matched ki ginti (naam wali jodi, match %, bar, jaanch ki mez), pehle manzoor plan jaisi: plan/plan_2027_jan_matched.md. Isme woh 242 pate bhi jahan Source A aur Source B chapter alag bolte hain.
- Matched ki supply app ko; Matched paper; rehearsal shift.
- 2027 Jan Attempt ki supply app ko.
- Super Admin ki "Final check" screen.

## Assumptions
**Is session mein Owner ke faisle:**
- Nayi test file se test database drop karne wali line hatai jaati hai. Us test ka database har run ke baad pada rehta hai; uska naam ek list mein likha jata hai. Safai sirf Owner ke kehne par.
- Asli Excel wali jaanch (preview mein Excel lagana aur "Jod banao") abhi nahi hoti. Phase 1 alag test database ki jaanch par band hota hai. Asli Excel wali jaanch baad mein, alag se, Owner ke kehne par.
- Kaam chhote aur poore pockets mein. Ek pocket ka kaam doosre ko nahi chhoota. Jaldi nahi. Jo ban chuka hai use bahut sambhal kar.

**Fork ke liye, bina pooche liye gaye faisle:**
- Purane test suites badle nahi jaate. Woh ant mein sirf apna banaya hua throw-away test database hatate hain (naam "tejas_isolated_" se shuru, aur asli database se alag hone ki jaanch ke baad), jaise pehle ke har iteration mein. Asli database ko woh nahi chhoote.
- Naye test ke bache hue database jama hote jaate hain. Zyada hone par preview dheema ho sakta hai; tab Owner se naam ki list ke saath safai ki ijazat maangi jaati hai.
- Pehle se pada `tejas_isolated_book170_f0b5013d` nahi hataya jata.
- Preview ke 78 archived chapter test wapas chalu nahi kiye jaate.
- Screens ki jaanch alag test database par chalte app mein hoti hai, kyunki preview mein card nahi hain.
- Lint mein sirf Phase 1 ki chhui lines theek hoti hain. Poori file par auto-fix nahi chalta.
- Jo purani jaanch Phase 1 se pehle bhi fail thi (login / PIN ki 6 purani ummeedein, aur 2–3 aur), woh Phase 1 ka fail nahi maani jaati aur login ka code nahi chhua jata.
- Switch dabane ke baad har server par asar aane mein 30 second tak lag sakte hain.
- Phase 1 "poora" tab likha jata hai jab kadam 0 se 8 band hon. Tab bhi report mein rehta hai ki asli Excel par level nahi dekha gaya.

**Level:**
- 60 Extremely hard mein hai; Hard 51 se 59 tak (Owner: "60 extremely hard ke liye").
- Seema badalna ek number ka badlav hai; score nahi badalta.
- Card na jude to students ko sirf "Medium" dikhta hai, koi alag line nahi (Owner ka faisla). Ginti sirf Super Admin mein.
- Purane phone par: Easy = Easy, Moderate = Medium, Tough = Hard + Extremely hard.
- Analysis ki salah (Score Potential, "agle 3 kaam", Leak) inhi 3 naamon par chalti hai, taaki website aur purane phone ek hi baat kahein.
- Level sawaal ke ghar se tay hota hai, paper se nahi.
- Misfire Mock mein agar PYQ ka sawaal ho, to uska level students ke result se aata hai (aaj jaisa) aur 4 level ki table mein is naam se dikhta hai: Moderate = Medium, Tough = Hard.

**Control page aur switch:**
- Page ka naam "Level aur Tags", Super Admin ke menu mein alag. Sirf JEE Main ke liye.
- Level ke switch ghar ke hisaab se: AITS aur Chapter-wise (Phase 1), 2027 Jan Attempt (Phase 2). Student Choice aur Misfire ke paper chapter-wise ke sawaalon se bante hain, isliye unka level Chapter-wise ke switch ke saath dikhta hai; level ka teesra switch nahi banta. PYQ aur BITSAT ka koi switch nahi.
- Student Choice aur Misfire mein kuch nahi badalta: unke apne maujooda switch (Sawaal khud chunna, Random mock, Random sawaal, Chapter weightage, Misfire), paper banana, samay aur result jaise hain waise.
- Naya level tabhi students ko dikhta hai jab us ghar ka switch On ho.
- Jod ki screen ka purana switch apni jagah se nahi hilta.

**2027 ke asli paper ka level:**
- Level Owner ki sheet se aata hai, usi Excel format mein; AI level nahi banata.
- Level 6 score se nikalta hai, AITS jaisa. 6 score na hon par sheet mein "Difficulty /100" ho, to wahi number liya jata hai.
- Sheet paper ki apni row par upload hoti hai (Matched › Upload mein nahi), taaki paper aur uski sheet ek hi jagah rahein.
- Yeh hissa Phase 2 mein sabse pehle banta hai, kyunki pehla JEE Main shift 20 Jan 2027 ko hai (app ke note ke hisaab se).

**App ke note ke faisle:**
- Phone ki Difficulty screen 4 level dikhayegi (Owner: "App bi 4 level dikhayega"); yeh badlav app team apne store build se pehle karti hai.
- Chapter ka naam (Phase 2): Analysis aur result mein ek chapter ka ek hi naam, bina number ke: "Redox Reactions". Aaj Student Choice ke paper mein "Redox Reactions" aur Misfire Mock mein "08 Redox Reactions" aata hai, jisse ek chapter ki do row ban jaati hain. Chapter test ka apna title list mein jaisa hai waisa rehta hai.
- Students ko dikhne wale tag: level, topic, subtopic, concept, sawaal ka type; notes mein trap, shortcut, nirnayak kadam. Score ke number aur card ki andar ki jaanch wale score nahi.
- AITS ke jis din ka paper abhi hua nahi, uska sawaal students ko Matched mein ya kisi chip mein nahi dikhta; us din ka result aane ke baad hi. Super Admin ki ginti mein woh gina jata hai.
- PYQ aur BITSAT: students wala logic (Owner ka faisla). Tag ki list Excel jaisi hi final.
- App jo naam maangta hai, website apne darwaze par wahi naam deti hai; website ke andar ke naam nahi badalte.

**2027 Jan Attempt ki app supply (Phase 3):**
- Adhoore (memory-based) paper ka samay: Maths 3.2, Physics 2.4, Chemistry 1.6 minute prati sawaal, upar round; poora paper 180 minute.
- Rank maujooda rank wale darwaze se, sirf pehle attempt ka. Agar aaj PYQ paper par rank nahi banta, to shift paper ke liye yeh Phase 3 mein joda jata hai (app ki screen isi par bani hai). Yeh pehle plan ki line "koi naya rank nahi banta" se alag hai.
- Zyada sawaal ya NTA paper = naya paper; purana chhupta hai, kuch delete nahi hota.

**Badle hue 150:**
- Naye mock mein 3 badle hue sawaal usi number par hain jahan purane the; baaki 72 sawaal akshar-ba-akshar wahi.
- Chhote test ka naam "· Diagram Set" ke saath; samay maujooda niyam se (Chemistry 1.6 minute prati sawaal).
- Naye 150 ke liye Source B (Claude) ki row nahi hogi; card nayi sheet se chalta hai. AI in 150 ke tag nahi banata.
- Purane 150 ke purane attempt aur result jaise hain waise rehte hain.
- 150 ka poora raasta Phase 2 mein hai. Phase 2 AITS Day 1 (9 Dec) ke baad bane to bhi kuch nahi toot-ta: har mock ke 3 sawaal "Medium" dikhte hain aur un par chapter ka naam nahi aata.

**Jo nahi badalta:**
- PYQ, BITSAT, Student Choice ke teeno raaste, Misfire, login / PIN, tracking, CEO dashboard. 2027 Jan Attempt ke paper Phase 1 mein nahi chhue jaate.
- Kisi sawaal ka score, kisi student ka score ya rank, koi attempt, koi paper.
- Production ka data. Jaanch alag test database par hoti hai, kabhi asli database par nahi. Phase 1 mein paid AI nahi chalta.
- Preview mein bina deploy ke pade hain: is plan ka Phase 1 (4 level, Level aur Tags, card wala level), 2027 Jan Attempt ka Phase 1, aur Student Choice ka Random sawaal + "zyada" (switch Off). Matched ki naam wali jodi ka draft juda nahi hai aur uski ek jaanch fail hai; woh Phase 3 mein dobara uthta hai.
