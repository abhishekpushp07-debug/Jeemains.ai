# Matched + Tag Bank — AITS JEE Main ke har sawaal ka ek pakka card, asli JEE Main paper se milaan

AITS ke 3,750 sawaalon ka ek hi pakka "Tag Card" banta hai: aapki dono AI files (ChatGPT aur Claude) se, aapke formula se, aur aapki manzoori se. Yeh card hamesha ke liye save rehta hai.
Exam ke din asli paper usi format me tag hota hai, AITS se milaya jata hai, aur aapki manzoori ke baad students ko Matched dikhta hai, website aur app dono par.

## Kiske liye
- **Owner (Super Admin):**
  - tag files daalta hai, jhagde wale tag tay karta hai
  - asli paper upload karta hai
  - match pass karke publish karta hai
- **Students (website + app):**
  - 28 Jan 2027 se Matched dekhte hain
  - baad me har sawaal ki analysis me tag bhi dekhte hain

## Core features aur experience

### 1. Ek sawaal ka pakka card ("JLive Tag Card")
Har AITS sawaal (aur aage har asli paper ka sawaal) ka ek hi card, ek hi format me.

**A. Pehchaan:**
- Subject, Mock ID, Question ID (Mock + chhapa hua Q no.), MCQ / Numerical
- Teen chapter–topic–subtopic: Primary, Secondary, Third

**B. 22 score tag (har ek 0–100), aapki list ke hisaab se:**

| # | Tag | # | Tag |
| --- | --- | --- | --- |
| 1 | Difficulty | 12 | Directness |
| 2 | Concept depth | 13 | Time demand |
| 3 | Reasoning load | 14 | Shortcut value |
| 4 | Execution load | 15 | Chapter integration |
| 5 | Recall demand | 16 | Historical chapter significance |
| 6 | Interpretation | 17 | Internal repeat strength |
| 7 | Trap risk | 18 | Precision and constraints |
| 8 | Numerical emphasis | 19 | Numerical entry |
| 9 | Graph presence | 20 | Taxonomy evidence |
| 10 | Visual presence | 21 | Printed key alignment |
| 11 | Graph reasoning | 22 | Search evidence completeness |

**C. Difficulty server khud nikalta hai, aapke formula se:**
- Difficulty = Round((25·C + 24·R + 21·E + 10·F + 10·I + 10·T) / 100)
  - C = Concept depth, R = Reasoning, E = Execution, F = Recall, I = Interpretation, T = Trap
- Band:

| Score | Band |
| --- | --- |
| 0–40 | Easy |
| 41–55 | Easy to medium |
| 56–65 | Medium |
| 66–75 | Medium to hard |
| 76–80 | Hard |
| 81–85 | Hard to extremely hard |
| 86–100 | Extremely hard |

- File me likhi Difficulty sirf milaan ke liye rakhi jati hai. Formula se alag ho to us row par nishaan lagta hai.

**D. Milaan ke 10 khaane (sirf matching ke liye):**
- Chapter, Topic, Mukhya subtopic, Doosra idea, Mukhya formula, Saath ka formula, Hal ka raasta, Nirnayak kadam, Kya maanga hai, Sawaal ki banavat.
- Kyun alag: 22 score tag batate hain sawaal kitna kathin aur kis tarah ka hai. Woh yeh nahi batate ki do sawaal "wahi" hain. Do alag sawaalon ki Difficulty 60 ho sakti hai. "Wahi sawaal hai ya nahi", yeh in 10 khaano se tay hota hai.

**E. Baaki jaankari (admin me dikhti hai):**
- Claude wali file ke extra khaane: NCERT alignment, JEE 2027 match potential, PYQ repetition, Concept gist, Skill, Class, answer key, book aur page.

**F. Har value ke saath likha rehta hai:**
- kahan se aayi: Aap / ChatGPT file / Claude file / hamara AI
- kab aayi

### 2. Dono file kaise use hongi (aapka sawaal: "kaun sa daalu ya dono?")
**Dono daalo. Har file ek "Source" banti hai, aur asli file hamesha ke liye save rehti hai.**
- **Source A = ChatGPT wali "Super Admin Bank":** mukhya source. Aapka 22-tag format isi me hai.
- **Source B = Claude wali "Tag Cards":** doosri raay. Iske jo khaane 22 me se kisi se milte hain, woh us khaane me baith jate hain.

**Kaun si value upar (har khaane ke liye):** Aapka haath ka badlaav > Source A > Source B > hamara AI. Neeche wala kabhi upar wale ko nahi badalta.

**Pehchaan (chapter, topic, subtopic):**
- A aur B ek jaise hon to "pakka".
- Alag hon to sawaal "Aap dekhiye" list me jata hai, dono saath dikhte hain. Aap A, B ya apna likha chun lete ho.
- Jab tak aap tay na karo, card par A dikhta hai, par milaan dono me dhoondhta hai. Isse tag ke jhagde se koi match nahi chhootta.

**Score tag:**
- Pakki value A ki. B ki value bagal me dikhti hai.
- 20 se zyada ka farq ho to nishaan lagta hai.
- Difficulty A ke 6 khaano se formula se banti hai.

**B ke khaane 22 me kahan baithte hain:**

| Claude file ka khaana | 22 me kahan |
| --- | --- |
| Concept complexity | Concept depth |
| Calculation load | Execution load |
| Formula / memory dependence | Recall demand |
| Trap / silly-mistake risk | Trap risk |
| Theoretical – Numerical | Numerical emphasis |
| Graph involved | Graph presence |
| Figure / diagram dependence | Visual presence |
| Time demand | Time demand |
| Shortcut available | Shortcut value |
| Multi-concept mixing | Chapter integration |
| Chapter significance | Historical chapter significance |
| Same topic / chapter in 50 mocks | Internal repeat strength |
| Style (MCQ / NUM) | Numerical entry |

- B me 8 khaane nahi hain: Reasoning, Interpretation, Graph reasoning, Directness, Precision, Taxonomy evidence, Printed key alignment, Search evidence. Yeh sirf A se aate hain (ya hamare AI se).
- B ka "Level /100" A ki formula wali Difficulty se milaya jata hai. Band me 2 ya zyada ka farq ho to nishaan.

**Dono AI kitna milte hain (bina AI, muft):**
- Har subject aur chapter ke liye: chapter kitne % mile, band kitne % mile, score me ausat farq kitna.
- Isse aapko pata chalta hai ki tag par kitna bharosa karein. (Claude ne khud likha: doosre model se chapter 97% mila, level 5–6 point neeche.)

### 3. File ki row ko hamare sawaal se jodna
- **Chabi:** Mock no. + chhapa hua Q no. → website par us AITS sawaal ka record.
- **Taale:** subject same hona chahiye. File me answer key ho (Claude wali me hai), to woh hamari key se milni chahiye. Na mile to row "Nahi judi" list me jati hai, wajah ke saath. Isse galat number wali row galat sawaal par nahi baithti.
- **Paper abhi upload nahi hua:** row "Paper ka intezaar" me save rehti hai. Us din ka paper upload hote hi apne aap jud jati hai.
  - Isliye tag aaj hi daal sakte ho, chahe website par AITS ke paper abhi na hon.
- **Wahi file dobara daalna:** sirf badli hui values badalti hain. Purani values itihaas me rehti hain. Aapke haath ke badlaav kabhi nahi mit-te.

### 4. "Book ki galtiyan" list
- Files ke notes aur taalon se mile shaq ek list me, sawaal ke link ke saath.
- Claude ne yeh bataya hai:
  - Mocks 01, 03, 05, 06, 07, 12 ka Q45: options (B) aur (D) chhapai me kate hue
  - Mock 30 Q57 ki key (technetium wala) par shaq
  - Mock 43 Q51 ki key (copper complex wala) par shaq
- Aap inhe purane "Fix" se theek karte ho. Koi answer key apne aap nahi badalti.
- Mock 01 = Day 1 (9 Dec). Iska Q45 us din se pehle dekh lena chahiye.

### 5. "Yaad" hamesha ke liye
- Card, dono source, aapke faisle, match aur manzoori: sab website ke database me save hote hain.
- Naya session, naya agent, deploy aur app: sab yahi padhte hain.
- Kisi bhi samay poora bank Excel me download kar sakte ho (pakka card + dono source). Yeh aapki apni copy hai.
- Har AITS sawaal ki picture se padhai sirf ek baar hoti hai. Milaan saved shabdon aur saved card par chalta hai, picture dobara nahi padhi jati.

### 6. Hamara AI tagger (usi format me)
Kab chalta hai: asli paper ke liye, aur jahan dono file me kuch khaali ho.

**Niyam kahan se:** AI ko wahi niyam diye jate hain: 22 tag ki paribhasha, formula, band, aur AITS se bani chapter–topic–subtopic list. Isse ek hi baat ke do naam nahi bante.

**Use se pehle jaanch:**
- 60 AITS sawaal (har subject ke 20), jinke A aur B tag pehle se hain, hamare AI se tag karwaye jate hain.
- Screen par dikhta hai ki AI kitna mila, jaise "chapter 96% mila, level ±6".
- Aap theek maano tabhi asli paper par AI chalta hai.

**Kharcha:** har run se pehle call ki ginti dikhti hai. "Chalao" / "Roko".

**Milaan ke 10 khaane:**
- Jin AITS sawaalon ke yeh khaane kisi file me nahi hain, unke liye hamara AI ek baar bharta hai (poori AITS par ~3,750 call, ek hi baar).
- Aap apne AI se yeh 10 khaane bhi sheet me bharwa do, to yeh kharcha bachta hai.

### 7. Exam ke din ka paper
- **Dhancha:** Attempt 1 (January) / Attempt 2 (April) → tareekh → Shift 1 / Shift 2 → "Yaad wala" ya "NTA wala".
- **Upload:** PDF ya likh kar. NTA wale ke saath key.
- **AI ka kaam:** paper padhta hai aur har sawaal ka poora solution likhta hai.
- **Tag teen tarah se:**
  - aap usi format ki sheet do (apne ChatGPT / Claude se bhi bana sakte ho)
  - hamara AI lagaye
  - ya dono, aapka upar
- **Haalat ki line:** Upload hua → Padha ja raha hai (75 me 40) → Tag → Milaan → Manzoori baaki → Publish.

### 8. Milaan
Har asli sawaal ke liye:
1. **Ummeedvar (bina AI, turant):**
   - Usi subject ke AITS sawaal liye jate hain, jinke Primary / Secondary / Third chapter–topic–subtopic mile.
   - Dhoondh A, B aur aapke, teeno tag me hoti hai.
   - Saath me shabdon ki khoj, aur milaan ke 10 khaano ki ginti.
   - MCQ / Numerical ek ho, picture / graph ho, yeh sahayak nishaan hain.
2. **Doosra jaal (AI):** usi chapter ke AITS cards ki chhoti list. AI aise sawaal pakadta hai jinka tag alag shabdon me likha gaya.
3. **Gehri jaanch (AI):**
   - Asli sawaal poora diya jata hai, AITS ka saved card, saved shabd aur saved solution saath.
   - Har jodi ke 10 khaane matlab se jaanche jate hain, har khaane ki wajah ke saath. Isse X / 10 aata hai.
4. **Doosri raay:** doosri company ka model alag se jaanchta hai. Dono maanein to "pakka", ek maane to "shaq wala".

- **Match ka niyam (pehle tay):** 10 me 7 ya zyada. Aap 8 kar sakte ho.
- 22 score tag match tay nahi karte. Woh dono sawaalon ke saath dikhte hain (kathinai, time, trap).
- **Gate (aapke 7 gate ka sujhav):** abhi baat-cheet me hai. Aap ke tay karne ke baad hi yahan likha jayega.

### 9. Manzoori, Publish, NTA
**Manzoori ki screen:**
- Baayin taraf asli sawaal, daayin taraf AITS ka (Day, Q no.).
- Har jodi par X / 10, mile aur na mile khaane, "pakka" ya "shaq wala", aur dono ka Difficulty band.

**Button:**
- Har jodi par "Pass" aur "Hatao"
- "Chune hue pass karo", "Sab pass karo", "Sab pakke pass karo"
- "Khud jodo"
- Seema 7 ya 8

**Filter:** subject, pakke, shaq wale, aur bina match ke sawaal.

**Publish:**
- Publish ke bina students ko kuch nahi dikhta.
- "Wapas lo" chhupata hai. Publish hui shift kabhi delete nahi hoti.

**NTA wala aane par:**
- Us shift ka poora kaam dobara chalta hai.
- Pehle pass hue match "pehle se manzoor" nishaan ke saath aate hain, ek tap se pass.
- NTA wala publish hote hi yaad wala students se apne aap hat jata hai (record me rehta hai).

**Hit tracker:**
- Publish ke baad bank ki Excel me "Hit in JEE Main 2027? (Y/N)" aur "Matched real question (date, shift, Q no.)" apne aap bhar jate hain.
- Yeh wahi khaane hain jo aapki Claude wali sheet me hain.

### 10. Students ko kya dikhega (website + app)
- **Card:** 28 Jan 2027, raat 12 baje IST se Home ka AITS card Matched ban jata hai. Kuch publish na hua ho to "Matched jald aa raha hai".
- **Matched page:**
  - attempt → tareekh → shift
  - 75 me kitne match, subject-wise ginti
  - paper "Yaad wala" hai ya "NTA wala"
- **Har sawaal ki line:** "Day 12 · Q14 · 8 / 10", mile hue khaane, dono ka Difficulty band.
- **Sawaal kholne par:** asli aur AITS saath-saath, dono ke solution, 10 khaano ki list.
- **Practice paper:** har shift ka ek paper, matched AITS sawaalon se. +4/−1/0, time subject ke niyam se. Rank, class, compare aur Dream meter me nahi ginta.
- **Analysis me tag (baad me, switch ke peeche):** AITS, chapter-wise aur Student Choice ki har sawaal wali analysis me Difficulty band, Time demand, Trap risk wagairah. Website aur app dono par, kyunki teeno ka sawaal ek hi record hai.
- **AI aur bheed:** student ke kholne par koi AI nahi chalta. Publish ke samay jama nateeja dikhta hai.

## User flow
**Owner, ab:**
1. Super Admin › AITS › Matched Admin › "Tag files".
2. ChatGPT wali file → Source A. Claude wali file → Source B.
3. Report dekho: kitni row judi, kitni "Paper ka intezaar", kitni "Nahi judi" (wajah ke saath).
4. "Dono AI kitna mile" dekho.
5. "Aap dekhiye" me jhagde tay karo.
6. "Book ki galtiyan" Fix me theek karo.

**Owner, AITS ke din (9 Dec se):** din ka paper upload (jaise aaj) → us mock ki saved rows apne aap jud jati hain.

**Owner, January se pehle:** hamare AI ki jaanch (60 sawaal) dekho → theek lage to switch On.

**Owner, exam ke din:**
1. Tareekh, shift aur "Yaad wala" chuno, paper upload karo.
2. Tag do: sheet, AI, ya dono.
3. Milaan chalao.
4. Manzoori screen par pass karo, phir Publish.

**Owner, NTA ke baad:** NTA wala upload → "pehle se manzoor" pass → Publish.

**Student:** Home card → Matched → shift → sawaal → asli aur AITS saath-saath → practice paper.

## UI/UX feel
- Super Admin ki baaki screens jaisa saaf, kaam ka look.
- Har row par seedhi haalat ki line, aur lambe kaam par progress bar.
- Source ke chhote rangeen nishaan: Aap / A / B / AI.
- A aur B saath-saath, farq wale khaane highlight.
- Hinglish shabd.
- Student page app ke showcase jaisa. Desktop aur 390 px phone dono par theek.

## Implementation phases
Har phase chhote, alag packets me banta hai. Ek packet doosre ko nahi chhoota, aur har packet poori jaanch ke baad hi aage badhta hai. Deploy sirf aapke "deploy" likhne par.

**Phase 1 — Tag Bank (abhi banega).** Isme koi AI call nahi, aur students ko kuch nahi dikhta.
- Super Admin › AITS › Matched Admin (sirf AITS JEE Main)
- Pakka card ka format, aapka formula aur 7 band
- Dono file Source A / B ki tarah upload. Asli file save, har khaana padha jata hai, B ke khaane 22 me baithte hain
- Har row ko AITS sawaal se jodna (taalon ke saath). "Paper ka intezaar" aur paper aate hi apne aap judna
- "Dono AI kitna mile" report, "Aap dekhiye" list, aapka haath ka badlaav, kaun si value upar ka niyam
- "Book ki galtiyan" list, poore bank ka Excel download

**Phase 2 — AI aur exam ka din (20 Jan 2027 se pehle).**
- Hamara AI tagger usi format me, 60 sawaal ki jaanch ke baad
- AITS ke milaan ke 10 khaane (jahan file me nahi)
- Asli paper ka upload (yaad wala / NTA wala), tag (aap / AI / dono)
- Milaan ke chaaron kadam, manzoori ki screen, Publish / Wapas lo
- NTA aane par yaad wala hatna

**Phase 3 — Students aur app (28 Jan 2027 se pehle).**
- Home card ka badalna, website ka Matched page
- App ke raaste, app ke maange roop me (`GET /api/matched`, `GET /api/matched/<shift>`)
- Har shift ka practice paper
- Analysis me 22 tag (switch, shuru me Off)
- Hit tracker, April (Attempt 2)

## Assumptions
**Dono file:**
- "JEE_Main_2027_AITS_Super_Admin_Bank.xlsx" = ChatGPT wali (22 tag). "AITS_JEE_Main_2027_Tag_Cards.xlsx" = Claude wali (27 tag). Claude ki PDF me wahi data hai jo uski sheet me, isliye sirf sheet li jayegi.
- Claude wali sheet aaj padhi ja saki: "Cards" sheet me 3,750 rows. Usme Subject, 3 chapter–topic–subtopic, Level /100 aur band, tag 13–27, Concept gist, Answer key, Book, Question / Solution page, aur hit tracker ke khaane hain.
- **ChatGPT wali sheet (5 MB) aaj mere file reader se nahi khuli.** Uske khaane aapke message se liye hain: Subject, Mock ID, Question ID, 3 chapter–topic–subtopic, 22 score. Phase 1 ka pehla packet ise poora padhega. Khaane alag nikle to wahi packet ruk kar aapko batayega.
- **Final tag book (PDF):**
  - Aap chat me de sakte ho, ya Phase 1 ke baad seedha Matched Admin me upload kar sakte ho.
  - Machine par code se padhi jayegi, wahi tareeka jisse website ki PDF machine AITS aur chapter books padhti hai. Badi file se dikkat nahi.
  - Saath me Excel bhi ho, to import Excel se hoga aur PDF se uski jaanch.
  - Sirf PDF ho, to har card ke khaane PDF se nikal kar report dikhegi: kitne card padhe, kitne adhoore.
- **ChatGPT ki "Question Atlas" PDF bhi abhi nahi padhi ja saki** (plan ke waqt sirf online reader chalta hai, aur woh badi file par fail hua). Phase 1 ka pehla packet PDF aur dono Excel machine par download karke poore padhega, aur bataega ki Excel me sab hai ya nahi.

**Tag aur niyam:**
- Aapka formula aur 7 band pakke hain. File me likhi Difficulty se pakki value nahi banti.
- Kaun si value upar: aap > A (ChatGPT) > B (Claude) > hamara AI.
- Milaan ke 10 khaane guide wale hain. Match ka niyam 7 / 10 (pehle tay), aap 8 kar sakte ho.
- 22 score tag match tay nahi karte, sirf saath dikhte hain.

**Kya nahi badalta:**
- Mock, key, time, rank, analysis, LiveSeries ya chapter-wise tests me kuch nahi.
- Koi answer key apne aap nahi badalti.

**AITS ke paper:**
- Website par AITS ke paper abhi upload nahi hue (28 Nov ko live par 0 taiyaar).
- Tag aaj se save ho sakte hain. Paper aate hi apne aap judte hain.

**AI:**
- Hamara AI platform ki AI key (Emergent Universal Key) par chalta hai, roz ki seema ke saath. Har run se pehle ginti dikhti hai.
- Doosri raay doosri company ke model se.

**Baaki:**
- Abhi sirf AITS JEE Main. Doosri AITS ka apna section baad me.
- Saari "yaad" database me hai, chat me nahi. Excel download aapki backup copy hai.
- Students ko AITS ke AI-likhe solution nahi dikhte. Asli paper khud test ki tarah nahi diya jata.
