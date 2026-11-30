# Website → App sync pack, aur Owner ke 30 Nov ke faisle website par

Ek pack jo app team ko batata hai ki website Owner se tags aur level kis roop mein leti hai, andar kya banati hai, aur app ko kya deti hai. Saath mein har feature ki checklist, Owner ke 30 Nov ke faisle, aur GitHub par ek pata jahan naya aur purana har note milta hai.
Uske baad website par wahi faisle chhote aur alag pockets mein lagte hain, taaki website aur app ek jaisa chalein.

## Kiske liye
- **Owner:** pack GitHub par save karke app ko bhejte hain. Aage ki tag sheets khaali Excel namune se bharte hain.
- **App team:** isse analysis, tags, Matched aur time ki screens banati hai, bina andaaze ke.
- **Agla agent:** ek hi pate (README) se jaanta hai ki kaunsa note latest hai aur kaunsa faisla tay hai.

## Core features aur experience

### 1. Tags aur level ka poora format (main note)
Teen hisse, ek hi raaste mein: **Owner se → website ke andar → app tak.**

**a. Owner se kya liya jaata hai (input).** Har file ke liye: kahan upload hoti hai, kaunsi sheet, kaunse column zaroori aur kaunse optional, sawaal se pehchaan kaise judti hai, pehle dry run phir "Lagao".
- **Source A workbook:** "Question Tags" aur "Search Evidence".
- **Source B workbook:** "Cards".
- **Engine Pack:** 3 CSV.
- **150 wali sheet:** naye Chemistry sawaal.
- **High chance ki tags Excel.**
- **2027 Jan Attempt aur NTA paper ki level sheet.**
- **Asli JEE paper (Matched):** PDF, Excel nahi.
- **Kiski baat chalti hai:** Owner ka badlav → Source A → Source B.

**b. Website andar kya banati hai.**
- Score /100 se 4 level: Easy 0–37, Medium 38–50, Hard 51–59, Extremely hard 60–100.
- Card tabhi judta hai jab 3 taale khulein: subject, MCQ/numerical, printed key. Card na jude to "Medium".
- Badle hue sawaal par purana card nahi lagta.
- Jo student tak kabhi nahi jaata: score ka number, andar ki ratings, Search Evidence.

**c. App ko kya milta hai (output).** Har field ka naam, kis door mein, kis switch se khulta hai, aur kab nahi aata:
- **Analysis aur result:** `questions[].level`, `topic`, purani 4 keys, `compare.by_level`, `copy.levels`, `difficulty_source`, `has_chapters`, chapters aur weak rows.
- **Tags door:** 6 tag, 3 note, 2 `matched`.
- **Matched:** shift ke items.
- **2027 Jan Attempt:** `levels`.
- **Level ka asar:** High chance, Student Choice aur Misfire par.
- **AITS:** din ka niyam (tags result khulne ke baad).
- **Chapter row par `class_level`:** app ab website ka label maanta hai. Preview par yeh label aata hai, live par website ke deploy ke baad aayega.

**d. Jahan website apna dhaancha rakhti hai (Owner ka faisla).** Har ek ka sahi roop likha hota hai:
- Tags naam wale fields hain, list nahi.
- `difficulty_source` card wale paper par `"card"` aata hai.
- High chance door 1 par 404 ki jagah `open: false`.
- Shift list ki key `papers` hai.
- Tags ki list website ki hai, app usi se milata hai (Owner ka jawab #9).

**e. Jo abhi nahi bana (sirf likha jaata hai):** banaye paper ke tags, har paper ke 2 "cards", dost se compare.

### 2. Har level aur tag ka matlab
- **Website ke apne:** 4 level, 6 tag (topic, subtopic, concept, type, skill, source) aur 3 note (Trap, Shortcut, Nirnayak kadam).
- **Owner ki Excel se:** dono Excel ka har rating aur tag column. Source A ki /100 ratings aur Source B ke tag column.
- Har ek ka ek line mein matlab: student ko dikhta hai, ya sirf Super Admin aur machine ke kaam aata hai.
- Column files se padh kar likhe jaate hain. Koi column chhoda nahi jaata.

### 3. Ek asli namuna
- Banta kaise hai: preview ke ek asli AITS card aur uske asli paper ki **copy** se, alag test database mein, website ke apne code se.
- Namune mein teen jawab:
  - tags door ka poora jawab
  - analysis ka level aur topic wala hissa
  - ek Matched shift item ka dhaancha
- Har field ke saath ek line ki wo kahan se aaya. Preview ka data aur switch nahi chhue jaate.

### 4. Khaali Excel namune (Owner ke liye)
- Paanch namune: Source A, Source B, 150 wali sheet, High chance tags, aur 2027 Jan Attempt / NTA ki level sheet.
- Har namune mein sahi column naam, ek bhari hui misaal row, aur zaroori/optional ka nishaan.
- Har namuna website ke apne dry run se jaancha jaata hai, aur "ready" dikhna chahiye.

### 5. Owner ke 30 Nov ke faisle (ek jagah, "tay" ke nishaan ke saath)
| # | Faisla | Tay | Kahan lagta hai |
| --- | --- | --- | --- |
| 1 | Student Choice ka time | 180 tak. Har sawaal subject ke hisaab se: Physics 2.4, Chemistry 1.6, Maths 3.2 minute | Website aur app dono |
| 2 | Chapter test ka sabse kam time | Alag se koi nahi: sawaal × subject ka time, 180 tak | Pehle se aisa hai |
| 3 | Matched paper aur Dream meter | Ginta hai, agar poore paper jitna lamba ho. Rank ab bhi nahi | App ka server ginta hai |
| 4 | Roz ki had | Student Choice aur High chance par koi had nahi. **Misfire Mock par roz 5 rehti hai** | Website |
| 5 | Class 11 mock | Abhi nahi. Sabse aakhir mein, yaad ki list mein | — |
| 6 | Website par sab features | Rapid Fire ko chhod kar sab. Jo kahin bhi bane, dono jagah dikhe | Checklist (hissa 6) |
| 7 | Website par Class 11/12 tabs | Haan | Website |
| 8 | PYQ aur BITSAT ka level | Jahan level nahi, wahan Medium, jab tak students ke jawab level tay na karein | Website aur app dono |
| 9 | Tags ki list | Website ki list hi dono taraf | Pack (hissa 1d) |
| 10 | Website se Rapid Fire bina PIN | Abhi nahi. Button Google Play kholta rahega | — |
| — | Store review ke 3 login | Website par bhi taala lagta hai (hissa 7) | Website |
| — | Account delete par row | Abhi tak koi jawab nahi, isliye jaisa hai waisa: number aur naam mitte hain, row rehti hai. Website ka apna delete bhi isi tarah chalta hai | Website aur app dono |

- **Abhi Owner ke paas baaki:** #1 rang, #11 (paper shuru hone se pehle phone mein rakhna), #13 (previews jodna). Yeh app ke store build se pehle chahiye. Pack mein inhe "baaki" likha jaata hai.
- App ka mehmaan "Quick Play" wala idea app ka apna sawaal hai. Pack mein likha jaata hai ki Rapid Fire ka data app ke server par hai, aur uske liye website ka koi door nahi badalta.

### 6. Feature sync checklist ("kuch chhoota to nahi")
Har feature ki ek row: website par naam, app par naam, door, haal (live / preview / nahi bana), switch, aur kis note mein detail.

**Features:**
- **Account:** delete, TEST, review login, Meri details, `display_name`, app server ki pehchaan
- **Chapter-wise:** samay, Class 11/12 aur uske tabs, Organic Mix, 100 row
- **Student Choice:** Sawaal khud chuno, Random mock, Random sawaal, Zyada ×2, Pakki ginti, naye pehle, time
- **Misfire Mock** aur uski had
- **High chance** (100 Physics, 100 Chemistry, 100 Maths)
- **Level aur Tags**, PYQ/BITSAT ka Medium
- **Matched:** shift, paper, mocks, machine, Dream meter
- **2027 Jan Attempt**
- **AITS:** poori series ka leaderboard, analysis, mere din
- **My Tests**, PYQ pictures
- **Pictures:** `asset_revision`, Picture badlo
- **BITSAT 142** ka bonus
- **Rank:** Advanced aur WBJEE app se, website unhe padhti hai
- **Rapid Fire button**, Cut off PDF
- **CEO dashboard:** app ki student rows aur website ka signups door. Ek student dono taraf se do baar na gina jaye.

**Saath mein:**
- Upar ek table: kaunsa data website ka hai aur kaunsa app ka.
- Har feature ke liye "website par bana → app mein dikhe" aur "app mein bana → website par dikhe" ka haal, Rapid Fire chhod kar.
- Checklist ko app ki 42 line, app ke 30 Nov ke message aur website ke har purane note se milaya jaata hai.
- Jo kami mile, woh alag gini jaati hai aur Owner ki haan ke liye likhi jaati hai. Chupke se nahi banti.

### 7. Store review ke 3 login: website par taala (Phase 2)
- Super Admin › Students mein naya nishaan **"Review login"**, do roop mein:
  - **Poora taala (login A):** PIN badalna, Forgot PIN aur account delete, teeno band.
  - **Delete chalu (login B, C):** PIN badalna aur Forgot PIN band, account delete chalu.
- Pehchaan account ki id se. Number aur PIN kisi file, code ya GitHub mein nahi likhe jaate.
- Teeno par "Test account" bhi lagta hai, taaki leaderboard aur ginti se bahar rahein.
- Live par yeh nishaan deploy ke baad Owner khud lagate hain.

### 8. GitHub par ek pata
Website ke project mein naya folder `handoff/website_to_app/`:
- `README.md`: har file ka naam, kis cheez ke liye, tareekh, aur nishaan "LATEST" ya "PURANA (iski jagah …)".
- `01_JAWAB_42_LINE.md`: aaj ka poora jawab, naya roop.
- `02_TAGS_LEVEL_FORMAT.md`: hissa 1 aur 2.
- `03_OWNER_FAISLE_30NOV.md`: hissa 5. Isme app ka note `handoff/website_work/JEELIVE_Owner_Decisions_30Nov.md` (app ke GitHub par) naam se joda jaata hai.
- `04_FEATURE_SYNC_CHECKLIST.md`: hissa 6.
- `namuna/` aur `excel_namune/` folder.

Purane note `memory/` mein jaise hain waise rehte hain. README unka pata aur haal batata hai, kuch hataya ya badla nahi jaata.

"Save to GitHub" ke baad pata: `<aapka website repo>/handoff/website_to_app/README.md`, usi branch par jo aap chunte ho.

## User flow
**Owner**
1. Plan manzoor karte hain.
2. Pack banta hai; chat mein chhota saar aur GitHub ka pata milta hai.
3. "Save to GitHub" karke app ki chat mein README ka link bhejte hain.
4. App ka jawab website ki chat mein bhejte hain.
5. "Phase 2 chalu" kehte hain; website par faisle ek-ek pocket mein lagte hain.
6. Deploy ke baad Super Admin › Students mein teen review login par "Review login" aur "Test account" lagate hain.

**App team**
1. README → `02_TAGS_LEVEL_FORMAT.md` → namuna → `03_OWNER_FAISLE_30NOV.md` padhti hai.
2. Apni screens aur time ka niyam website se milati hai.
3. Jahan farak ho, line number ke saath likh kar batati hai.

**Student (Phase 2 ke baad)**
1. Student Choice mein 75 Maths sawaal → paper 180 minute ka, app aur website dono par.
2. Chapter-wise page par Class 11 aur Class 12 ke tabs.
3. PYQ ke jis sawaal ka level nahi, us par "Medium".

## UI/UX feel
- Pack Hinglish mein, chhote waakya. Door aur field ke naam bilkul code jaise, English mein. Har hissa numbered, tables ke saath, phone par bhi padhne layak.
- Class 11/12 ke tabs website ke maujooda chapter-wise page ke andar, usi look mein. Page dobara design nahi hota.
- Review login ka nishaan Students page par "Test account" ke paas, usi tarah ka.
- Baaki koi nayi screen nahi.

## Implementation phases
**Phase 1 (abhi): pack**
- Hisse 1 se 6 aur 8.
- Website ka code, switch, data, deploy aur paid AI: kuch nahi badalta.
- Jaanch:
  - namuna website ke apne code se banta hai
  - Excel namune dry run mein "ready"
  - checklist app ki 42 line, app ke 30 Nov ke message aur har purane note se milayi jaati hai

**Phase 2 (Owner ke "Phase 2 chalu" par): faisle website par, ek-ek alag pocket**

| Pocket | Kya | Jo nahi badalta |
| --- | --- | --- |
| a | Student Choice aur Misfire Mock ka time: 180 tak, subject ke hisaab se | Pehle bane paper aur chalte attempt ka time |
| b | Student Choice aur High chance par roz ki had nahi | Misfire Mock ki 5 |
| c | Chapter-wise page par Class 11/12 tabs | Chapter list aur uska kram |
| d | PYQ aur BITSAT par bina level wale sawaal "Medium" | Purani 4 keys; jahan students se level bana hai |
| e | Matched paper par website ka koi "Dream mein nahi" nishaan ho to app ke niyam se milana | Matched ka rank nahi |
| f | Store review login ka taala (hissa 7) | Baaki students ka sign-in, Forgot PIN, delete |
| g | Checklist mein mili kamiyan | Sirf woh jin par Owner ne haan kaha |

- Har pocket ki apni jaanch hoti hai, aur pass hone par hi agla pocket chalta hai.
- Pack mein har pocket ka haal "preview par bana" likha jaata hai.

**Phase 3 (Owner ki haan aur "deploy" ke baad)**
- 3 bachi cheezein: banaye paper ke tags, har paper ke 2 cards, dost se compare.
- Live par app ke saath TEST account se har door ki jaanch.
- Purane plan ka bacha Charan 12.
- Class 11 mock, sabse aakhir mein (#5).

## Assumptions
- Purana manzoor 12-charan plan akshar-ba-akshar `plan/plan_12_charan_approved_2026-11-30.md` mein rakha hai. Charan 12 usi se chalta hai.
- Pehle tay hua tha ki Student Choice ka paper 180 par nahi katega. Owner ke jawab #1 ne woh default badal diya.
- Misfire Mock ko bhi wahi time niyam milta hai, kyunki app ne apne Misfire Mock (bina internet wale) mein yahi lagaya hai aur Misfire Mock unhi sawaalon se banta hai. Owner chahein to Misfire Mock ka time aaj jaisa reh sakta hai.
- "Koi had nahi" ko Student Choice aur High chance ki roz ki had maana gaya hai. Misfire Mock ki 5 Owner ke jawab se rehti hai.
- #8: app ko naye field `level` mein `medium` jaata hai. Purani 4 keys aaj jaisi rehti hain, taaki purane phone na tootein.
- #3: Dream meter app ka server ginta hai. Website ki taraf sirf koi ulta nishaan ho to wahi badalta hai.
- Teen review login par "Test account" bhi lagta hai, taaki unke 3 test leaderboard aur ginti mein na aayein.
- Review login ka nishaan sirf Owner laga ya hata sakte hain. App ka apna taala waisa hi rehta hai.
- Owner ke jawab ke mutabiq farak hone par website apna dhaancha rakhti hai. 3 bachi cheezein abhi sirf note mein hain.
- "20 level aur 10 tag" ka matlab liya gaya: Owner ki dono Excel ke saare rating aur tag column.
- Asli namuna alag test database mein banta hai, kyunki preview mein Jod abhi nahi bana.
- Kisi file mein koi number, PIN ya secret nahi hota. Review login ke number aur PIN sirf Owner aur stores ke paas rehte hain. Website preview ka link likha jaata hai.
- `memory/APP_ANSWER_FULL_2026-11-30.md` waise hi rehta hai. Naya roop `01_JAWAB_42_LINE.md` mein jaata hai.
- GitHub repo aur branch ka naam website ko pata nahi, isliye pata repo ke andar ke path se diya jaata hai.
