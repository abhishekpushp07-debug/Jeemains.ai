# Stories 2.0: har 12 ghante nayi, chamakdaar, aur har slide ek kaam ki jagah le jaaye

Home ki naukon stories ek zinda, rangeen row banengi. Har 12 ghante har story naye roop mein aayegi, aur har slide par do button honge: ek uske feature ka shortcut, ek Rank tool.
Jin teen ke feature abhi bane nahi hain (COMEDK Mocks, WB Mocks, JEE Advanced Mock), woh bhi poori rangeen, tasveer wali stories banengi. Unme exam ki tareekh aur Rank / cutoff ke rasta hoga, grey kabhi nahi.

## Kiske liye
- **Students**, jo Home par ek tap mein apne kaam ki jagah pahunchna chahte hain: agla paper, adhoora mock, dost, ya rank aur cutoff.
- **Owner**, jo owner Stories page se kram, naam aur on/off tay karta hai. Ab woh coming-soon exams ki official tareekh bhi likhega.

## Mukhya features aur anubhav

### 1. 12 ghante ka edition: kab, kaise, aur kya badlega
- **Ek ghadi, sabke liye:** naya edition raat 12:00 aur dopahar 12:00 (India time) par shuru hoga.
  - Edition ka number hamara server batayega, usi jawab mein jo stories ka kram pehle se laata hai. Koi nayi request nahi.
  - Phone server se apni ghadi ka farq yaad rakhega. Galat ghadi wala phone ya offline phone bhi sahi edition dikhayega.
  - Edition kabhi peeche nahi jaayega.
- **Ring:**
  - Naye edition mein naukon rings phir chalengi, coming-soon samet.
  - Story khulte hi us edition ke liye "dekhi hui" (patli, shaant ring) ho jaayegi, aur agle edition par phir nayi.
  - Aaj ka "ek baar khola to hamesha grey" khatam.
- **Home khula ho tab 12 baje:** rings wahin, usi pal phir chal padengi. Page reload nahi hoga, kuch uchhlega nahi. App background se lautne par turant jaanch hogi.
- **Story dekhte-dekhte 12 baje:** jo story chal rahi hai, woh beech mein nahi badlegi. Naya edition agli baar kholne par.
- **Owner ke badlaav:**
  - Owner kisi story ko coming-soon se live kare to woh usi pal "nayi" ho jaayegi.
  - Sirf naam badalne se ring nahi badlegi.
- **Kram:** hamesha owner ka hi rahega. Dekhi hui stories peeche nahi khiskengi, taaki row angoothe ke neeche kabhi na hile.

### 2. Har story ka ek pakka dhaancha (zyada se zyada 4 slides, lagbhag 20 second)
1. **Hero slide (hamesha):** feature ka sabse bada asli number aur uski chhoti jhalak.
2. **"Tumhara agla kadam" (sirf jab kuch adhoora ho):** adhoora paper ya mock, "jahan chhoda tha wahin se". Ye rotation se upar hai: student ka apna kaam pehle.
3. **Spotlight (har edition badlegi):** us story ke apne pool se ek sub-feature.
   - Jis cheez ka data student ke paas nahi, woh chhod kar agli li jaayegi.
   - Pool mein do ya zyada cheezein hon to lagaataar do editions mein wahi nahi aayegi.
4. **Rank slide (hamesha aakhri):** is edition ka Rank tool.

**Har story ka spotlight pool** (sirf wahi jo app mein aaj sach mein hai):

| Story | Spotlight pool |
|---|---|
| Friends | Online dost · Tumhara Friend Code · Gang · Kisi dost ko 1v1 challenge |
| JEE PYQs | Sabse naye papers · Saal-wise ginti · "Aaj ka paper" (ek shift) · Kitne kiye |
| BITSAT | Agla mock · Kitne kiye / baaki · Full mock ka pattern |
| Bloodline, Wing Fire | Agla mock · Best score vs Target · "Apna naya paper" (weightage mock) |
| Chapter-wise | Physics → Chemistry → Maths baari-baari · Kitne chapters baaki |

**Kabhi khaali nahi:**
- Number 2.5 second mein na aayein, ya padhne mein galti ho: wahi dhaancha bane hue card ke saath, dono button samet.
- Naya student, koi activity nahi: "pehla kadam" wali baat. Jaise "Pehla paper shuru karo", ya "Apna Friend Code bhejo".

### 3. Do button, har slide par, bina kisi apvaad ke
- **Aam slide par:**
  - **Upar (bada):** us slide ka feature ya sub-feature, jaise "Wapas shuru karo", "Mock 4 shuru karo", "Physics chapters", "Gang kholo".
  - **Neeche:** is edition ka Rank tool, jaise "Cut off dekho", "Rank predict karo".
- **Rank slide par:** upar Rank tool, neeche story ka mukhya feature. Har slide par dono rehte hain.
- **Lambai:** button ka label ek line, lagbhag 22 akshar tak, 340 chaudi screen par bhi poora dikhe.
- **Dabane par:**
  - Story band ho kar seedha wahi jagah khulegi. Wahan se Back = Home, jaisa aaj.
  - Upar swipe = upar wala button, jaisa aaj.
- **Jagah na mile to:** jaise paper khatam ho gaya ya hat gaya, us feature ki apni main screen khulegi. Kabhi khaali ya galat screen nahi.
- **Ungli button par:** slide ruki rahegi, aur button dabana "agli slide" nahi ginega.

### 4. Rank tool ki rotation, exam ke hisaab se
- **JEE Main wali stories** (Friends, JEE PYQs, Bloodline, Wing Fire, Chapter-wise): Rank predictor → Cut off → Target marks → College predictor → College compare → Dream college.
- **JEE Advanced aur WBJEE:** Rank tab mein unke apne tools.
- **BITSAT aur COMEDK:** Rank tab mein inka aaj ek hi tool hai (college predictor). Inke Rank slide ki baat har edition badlegi, jaise "Apne score se college dekho" ya "Pichhle saal ka closing rank dekho".
- **Niyam:**
  - Tool edition aur story ki jagah se tay hoga. Ek hi edition mein paas-paas ki stories alag tool dikhayengi.
  - Koi story lagaataar do editions mein ek hi tool nahi dikhayegi, jahan tool ek se zyada hon.
- **Rank seedha sahi jagah:**
  - Story se khulne par Rank tab usi tool (aur exam) par khulega, us tak scroll kiya hua. Student ki bhari hui details pehle jaisi bhari rahengi.
  - Seedha Rank tab kholne par sab bilkul pehle jaisa.

### 5. Teen coming-soon stories: poori, rangeen, kaam ki
- **3 slides, har ek 5 second:**
  1. **Tasveer, "IT'S COMING SOON", exam ka naam aur tareekh.**
  2. **"Abhi kya karein":** us exam ka college predictor aur pichhle saal ka cutoff.
  3. **Rank slide.**
- **Tareekh ke chaar haal** (India ki tareekh se, kabhi minus mein nahi):

| Haal | Kya dikhega |
|---|---|
| Announce nahi hui | "Exam date abhi announce nahi hui" |
| Announce ho gayi | "23 May 2027 · Sunday", bada "167 din baaki" |
| Exam ka din | "Aaj exam hai — all the best!" |
| Exam ke baad | "Exam ho gaya — ab cutoff aur college dekho" |

- **Kaun si tareekh:**
  - JEE Advanced 2027: 23 May 2027, official site se, pehle se bhari.
  - WBJEE 2027 aur COMEDK 2027: "announce nahi hui", jab tak owner official tareekh na likhe. Koi tareekh andaaze se nahi.
- **Owner page:** har coming-soon story ke liye tareekh, official source ka link (chahe to), aur "hatao". Saving par hi badlega.
- **Button:**
  - Dono button us exam ke Rank tools kholenge, kyunki mocks abhi bane nahi.
  - Mocks banne par owner story ko live karega, aur woh feature slides dikhayegi (Phase 3).

## User flow
1. Student Home kholta hai. Row mein is edition ki har nayi story ki ring chal rahi hai.
2. Ring tap karne par story poori screen par khulti hai.
   - Slide 5 second mein aage badhti hai.
   - Tap daayein / baayein = aage / peeche, dabaakar rakho = ruko, side swipe = agli story, neeche swipe = band.
3. Upar wala button student ko us kaam par le jaata hai. Neeche wala Rank tab ko usi tool par kholta hai.
4. Rank slide ke baad agli story apne aap shuru hoti hai. Aakhri story ke baad viewer band hota hai.
5. Dopahar 12 / raat 12 baje rings phir chalti hain, aur har story mein naya spotlight aur naya Rank tool hota hai.
6. Exam ki tareekh announce hone par owner use likhta hai, aur coming-soon story usi pal tareekh aur ulti ginti dikhane lagti hai.

## UI/UX ka ehsaas: "jewel-box"
- **Jo pasand hai, woh nahi chhua jaayega:**
  - Home ki row aur uski oonchai.
  - Lagaataar chalti, paanch-rang wali Instagram jaisi ring, uski gloss aur kone se kone ki roshni.
  - Viewer ka cube-turn aur saare gestures.
- **Page:** har story ki apni gehri, do-rang wali duniya (kaala nahi), aur do bade, dhundhle roshni ke gole jo bahut dheere tairte hain. Koi chaand, nadi ya nazara nahi.
- **Hero card (Rank tab ke jewel tiles ki family):**
  - Badi, gol kone wali chamakdaar tile, story ke rangon mein kone se kone tak.
  - Upar ke aadhe par gloss, aur har ~3.6 second ek roshni ki lakeer kone se kone tak.
  - Kinaare par story ke rangon ki patli chalti dhaar.
  - Bada number (56–64 size, bhaari font) jo 0 se ginti karta hua aata hai.
  - Neeche kaanch jaisi 2–3 lines, rangeen bindu ke saath: jaise naye papers, ya online dost.
- **Rank slide:** card us tool ke apne jewel rang mein, jo Rank tab mein hai: maroon, indigo, teal, blood red, gold ya violet. Kone mein heera. Student ko turant lage "ye Rank hai".
- **Coming-soon slide:**
  - Upar ~45% par tasveer, gol kono ke saath, neeche page ke rang mein ghulti hui.
  - Uske neeche "IT'S COMING SOON" ek sunehri, chamakti pill mein, halki chingaariyon ke saath.
  - Exam ka naam bade akshar mein, aur tareekh ya ulti ginti sabse bade number mein.
- **Teen nayi rangeen duniyayein** (chhe live stories ke rang jaise hain waise rahenge):
  - COMEDK: kesariya → gehra narangi.
  - WB: emerald → gehra hara.
  - Advanced: shahi violet → sona.
  - Row mein inke chehre bhi isi rang ke honge, aur "JALDI" badge sunehra hoga.
- **Button:**
  - Upar: 56 ooncha, story ke rang mein bhara pill, gehra text aur teer.
  - Neeche: 48 ooncha pill, Rank tool ke jewel rang mein, chhote heere ke saath.
  - Dono poori chaudai mein, angoothe ki pahunch mein, phone ke neeche ke safe hisse ke upar.
- **Chaal:**
  - Slide aate hi card 12 point upar uth kar 220 ms mein ubharta hai.
  - Number 600 ms mein ginti karte hain, aur roshni ki lakeer chalti hai.
  - Phone "kam motion" maange to sab sthir. Kamzor phone par apne aap shaant ho jaata hai, jaise Rank ke tiles mein aaj hota hai.
- **Halka aur tez:**
  - Chhe live stories mein koi tasveer nahi, sab bana hua.
  - Number unhi reads se aate hain jo Home pehle se garam rakhta hai, isliye story turant khulti hai.
  - Teen tasveerein, har ek lagbhag 60 KB tak, ek baar aakar phone par rakh li jaayengi. Tab tak ek rangeen bana hua scene dikhega, kabhi khaali dibba nahi.
- **Sabke liye:**
  - Screen reader story ka naam, slide ka title aur dono button padhega.
  - Har likha hua apne rang par saaf padha jaaye.
  - Har button 44 point se bada.

## Kaam ke teen phase

**Phase 1, MVP (abhi): paanch alag pockets.**
1. **12 ghante ke editions:** ghadi, ring ka phir chalna, aur "dekhi hui" sirf us edition tak.
2. **Rank kisi bhi tool aur exam par seedha khule.** Seedha kholne par Rank tab bilkul pehle jaisa.
3. **Har story ka dhaancha:** hero, agla kadam, spotlight aur Rank slide, do button har slide par, aur edition ke hisaab se rotation.
4. **Chhe live stories ka "jewel-box" roop.**
5. **Teen coming-soon stories:** rangeen duniya, tasveer, tareekh ke chaar haal, Rank / cutoff button, aur owner ka tareekh wala khana.

Har pocket sirf apni jagah chhuega, aur apni jaanch ke baad hi agla shuru hoga.

**Phase 2:**
- Owner, owner page se, apne extra story cards likh sake: title, ek line, button kahan le jaaye, aur kin editions mein dikhe.
- Owner teeno tasveerein bina naye build ke badal sake.

**Phase 3:**
- COMEDK, WB ya Advanced ke mocks bante hi owner unhe live kare, aur woh baaki chhe jaisi feature slides dikhayein.
- Owner page par dikhe ki kaunsi story aur kaunsa button sabse zyada dabaya gaya.

## Assumptions (jo faisle maine khud liye)
- **Edition:** raat 12 / dopahar 12 (India time), sabke liye ek saath, server ki ghadi se.
- **"Dekhi hui":** story kholte hi maani jaayegi, jaise Instagram. Poori dekhna zaroori nahi.
- **Kram:** owner ka hi rahega. Dekhi hui stories peeche nahi jaayengi.
- **Slides:**
  - Har story mein zyada se zyada 4 slides.
  - Coming-soon slides bhi 5 second chalengi (aaj 3 second chalti hain).
  - Adhoora kaam hamesha rotation se pehle aayega.
- **Do button + Rank slide:** aapne dono chune, isliye har slide par dono button, aur ant mein Rank slide.
- **BITSAT / COMEDK:** inke Rank slide ki baat badlegi, tool nahi (Rank tab mein inka ek hi tool hai).
- **Coming-soon button:** dono Rank tools kholenge. Koi "mujhe batana" button nahi.
- **Tasveerein:**
  - Teen tasveerein, sirf exam ki duniya se: exam hall mein students, OMR sheet aur pencil, trophy ya medal, engineering college ka gate.
  - Inke andar koi likha hua nahi hoga. Saare shabd app khud likhega, taaki har screen par saaf dikhein.
  - Gemini Nano Banana se ek baar banengi, Emergent LLM key par. Emergent Object Storage mein rahengi aur hamare server se aayengi.
  - Pehle bani chaand, nadi aur nazaron wali tasveerein istemaal nahi hongi.
- **Tareekh:**
  - JEE Advanced 2027 ki official tareekh 23 May 2027.
  - WBJEE aur COMEDK "announce nahi hui", jab tak owner na likhe. Ulti ginti India ki tareekh se.
- **Rang:** chhe live stories ke apne rang wahi rahenge. Sirf teen coming-soon ko nayi rangeen duniya milegi.
- **Baaki sab waisa hi:**
  - Kram, naam aur on/off par owner ka control.
  - Har feature jise button kholte hain.
  - Browser arena mein stories band.
  - Database se kuch delete nahi.
- **Jaanch:**
  - Sirf TEST accounts istemaal honge.
  - Har pocket ke baad poore test 390 aur 340 par. Ek bhi fail hua to kaam wahin rukega.
  - Aapke publish kiye bina kuch live nahi jaayega.
