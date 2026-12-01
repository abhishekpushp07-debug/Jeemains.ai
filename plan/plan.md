# JEELIVE.AI: live par test ki taiyaari (Score 200 + "Aage ke AITS", number 7004186276)

Website live par deploy ho chuki hai. Owner live par apne number 7004186276 se Score 200 aur aane wale AITS din ke paper test karna chahte hain. Baaki sab ke liye AITS 9 Dec se hi khulega.
Website ne "Aage ke AITS" bana diya hai (abhi preview par). App mein iske liye Home par ek chhoti patti aur ek chhota screen banega, aur website ko ek saaf jawab jayega.

## Kiske liye

- **Owner:** live par asli phone se, ek TEST number par, AITS ke aane wale paper aur Score 200 ka poora test.
- **Asli students:** 9 Dec se pehle unhe kuch naya nahi dikhta. Unka schedule, leaderboard aur rank waise hi rehte hain.
- **Website team:** app ka saaf jawab: kya ho chuka hai, aur "Aage ke AITS" ke liye app ko kya chahiye.

## Core features and experience

### 1. "Aage ke AITS" (website ka design, app ki taraf)

**Website par kya bana hai (unka bayaan):**
- Super Admin › Students mein, TEST account par "Aage ke AITS" button.
- Jis account par dono nishaan lage hon (TEST + Aage ke AITS), woh aane wale AITS din ka paper ek private "TEST · …" copy mein de sakta hai.
- Asli paper, din, schedule, baaki students aur rank nahi badalte. Copy normal test list mein nahi dikhti.
- Nishaan hatate hi page aur copy dono agle hi call se band ho jaate hain.

**Kisko dikhega:**
- Sirf us account ko jis par owner ne dono nishaan lagaye hon.
- Kisi aur student ko, na app mein na website par, 9 Dec se pehle kuch nahi dikhta.

**App mein kya banega:**
- **Home par patti:** All India card (ya uski patti) ke theek neeche, "Aage ke AITS · TEST".
  - Website jab tak "is account ke paas pass hai" na kahe, patti bani hi nahi hoti.
  - Pass hat jaaye to agli baar Home khulte hi patti chali jaati hai.
- **Chhota screen:**
  - Aane wale AITS din, har din ke saath "TEST copy banao / kholo".
  - Copy waise hi khulti hai jaise har paper: paper page → get-ready → timer → result → analysis.
  - Har jagah "TEST ·" naam saaf dikhta hai.
- **Copy kahin aur nahi ginti:** Dream meter mein nahi, Home ke All India card ke din / streak mein nahi, My Tests mein nahi.
- **Pass band ho jaye to:** screen ya paper khulne par "Yeh TEST pass ab band hai" dikhta hai, koi error ya khaali screen nahi.

**Kya is copy se nahi jaancha ja sakta:**
- AITS leaderboard aur din ka streak (copy private hai). Yeh 9 Dec ko asli din par jaanchenge.
- Home ka All India card us number par bhi "Starts 9 Dec" hi kahega. Yeh sahi hai.

### 2. Website ki "C" list: app ki taraf ka haal

| # | Website ne kaha | App mein haal |
| --- | --- | --- |
| C-1 | Website ke naam apnao | **Ho chuka** (1 Dec) |
| C-2 | Weightage door, retry par wahi key, mana ka message jaisa ka taisa | **Ho chuka.** Ek baar aur jaanch (pocket 4) |
| C-3 | "Weightage Precised Mock #n · Mock 07 recipe" | **Ho chuka** |
| C-4 | Bank ID | `source_evidence.score200.qid` kaafi hai. **B-2 ki zaroorat nahi** |
| C-5 | Phone par asli test | Live par banks aane ke baad (Phase 2) |
| C-6 | Dream meter aur rank se bahar | **Ho chuka** |
| C-7 | Server ya naya build? | Score 200 aur "Aage ke AITS" naye screens hain: **app deploy + nayi Android build.** Aage sirf naam ya shape badle to sirf deploy |
| C-8 | Wing Fire 598 bana 597 figure | Owner page par ek line ka note (pocket 2) |

### 3. Website se app ko kya chahiye (jawab mein jayega)

1. **`06_TEST_PASS_AITS.md` GitHub par.** Abhi `main` par nahi hai. Website project mein "Save to GitHub" dabana hoga.
2. **Pass ka door:**
   - Pass na ho to ek saaf "nahi" (jaise 403/404), taaki app patti hi na banaye.
   - Pass ho to aane wale din, har din ki copy ka `paper_id`, aur copy ki attempt ka haal.
3. **Copy par ek saaf nishaan** (jaise `test_kind` ya `test_pass: true`), taaki app use Dream meter aur baaki ginti se bahar rakhe.
4. **Copy ki attempt kahin aur na aaye:** `series/all-india-jee/history`, `streak` aur `my/tests` mein nahi. Warna 9 Dec ko Home us number par Day 1 ko "Completed" dikha sakta hai.
5. **Copy ka result:** turant khule, ya asli din jaisa 11:59 PM tak band rahe? Website jo tay kare, app wahi dikhayega. Bas door mein likha ho.
6. **Website ki apni kami:** copy page par peeche ka link "Back to JEE Main tests" ki jagah /test-pass par le jaaye.

## User flow

**Aage ke AITS (owner, 7004186276):**
1. Owner live Super Admin mein 7004186276 par "Test account lagao", phir "Aage ke AITS" dabate hain.
2. Phone par Home → All India card ke neeche "Aage ke AITS · TEST" patti dikhti hai.
3. Patti → aane wala din → "TEST copy banao" → paper page → Start.
4. Test dete hain, beech mein chhod kar Resume, phir Submit.
5. Result, solution aur analysis dekhte hain.
6. "Aage ke AITS hatao" dabane par patti aur copy dono band.

**Score 200 (owner):**
1. Live Super Admin: upload → dry run → "Lagao" → gallery pass → Live.
2. Home → SCORE 200 → Bloodline → Mock 1 → Start. Ismein jaanchna hai:
   - picture aur zoom
   - negative aur 0 wala numerical
   - Resume aur Submit
   - result, nau hisson wala solution, chapter analysis
3. Ek Weightage Precised Mock banana.
4. Website par wahi attempt khol kar dono jagah ek hi score dekhna.

## UI/UX feel

- **Patti:** All India card jaisi hi, par chhoti aur shant. Ek "TEST" chip ke saath, taaki galti se asli din na lage.
- **Screen:** app ki maujooda list jaisa: din, tareekh, aur ek button. Koi naya rang ya bhaari animation nahi.
- **Har likhai Hinglish mein, seedhi:** "Aane wale AITS din ka TEST copy. Asli din, rank aur leaderboard par koi asar nahi."

## Implementation phases

### Phase 1: abhi (preview). Sirf yahi abhi banta hai.
Har pocket alag hai. Ek pocket doosre ko nahi chhoota.
- **Pocket 1: website ko jawab** (ek file). Ismein:
  - C list ka haal
  - B-2 ki zaroorat nahi
  - B-1 (DNA se tags) ke liye haan
  - "Aage ke AITS" ke liye upar ki 6 baatein
  - Score 200 upload ke waqt logs dekhna
- **Pocket 2: Wing Fire figure note**, owner page par (C-8).
- **Pocket 3: "Aage ke AITS" patti + screen.** Yeh `06_TEST_PASS_AITS.md` GitHub par aane ke baad, website ke asli door padh kar hi banega. Ek bhi door andaze se nahi.
- **Pocket 4: C-2 ki jaanch.** Mana ka message shabd-ba-shabd dikhta hai, retry par wahi key.
- **Is phase mein nahi:** deploy, build, live par likhna.

### Phase 2: owner ke "deploy" ke baad (live)
- **Deploy:** website (Aage ke AITS ke saath) aur app, phir nayi Android build.
- **Owner:**
  - 7004186276 par dono nishaan
  - Score 200 banks upload, gallery pass, Live
- **Owner aur main:** test karenge. Main kya jaanchunga:
  - 7004186276 par patti, screen, aur ek TEST copy (owner ko batakar)
  - Score 200 apne TEST accounts (…4281, …4282) se
- **Mil kar:** website par shuru karo, phone par Resume karo, dono jagah ek hi score.
- **Nishaan hatane ki jaanch:** patti aur copy band ho jaate hain.
- Koi kami mile to chhota alag pocket, phir dobara deploy.

### Phase 3: baad mein
- iPhone (Apple keys, iOS build)
- Score 200 ki rank aur Dream ginti
- "Dost ko bulao"
- Class 11 mock
- Score 200 ka upload bhi asli machine se: sirf owner ke kehne par. Website ki salah abhi jaisa hai waisa rakhne ki hai.

## Assumptions

- **9 Dec se pehle kisi aur ko kuch nahi dikhta.** Sirf us account ko jis par owner dono nishaan lagaye. Asli AITS schedule sabke liye 9 Dec se.
- **Patti** Home par All India card (ya uski patti) ke theek neeche, sirf pass wale account par.
- **Pehle ka idea chhod diya:** "series ka schedule us number ke liye pehle se shuru dikhana" ab nahi chahiye. Website ne alag copy ka saaf tareeka chuna hai. Isliye "schedule har account ka apna" wala pocket bhi hata diya.
- **TEST copy** Dream meter, streak, My Tests aur leaderboard mein nahi ginti.
- **Is number se kaun test karega:** owner aur main dono.
  - Copy ka asli test owner khud denge.
  - Main pehle sirf dekhunga, aur copy banana ya Start karna owner ko batakar hi.
- **Score 200 ke banks** owner live par dobara daalenge. Tab tak har mock "Coming soon".
- **BITSAT** app mein owner ka chhota baby-pink tab hi rehta hai.
- **Kaam ke niyam wahi:**
  - chhote, alag pockets
  - purana kuch nahi tootta
  - database se kuch delete nahi
  - website ka code, switch ya data nahi chhua jaata
  - asli students ke account se kuch nahi likha jaata
  - owner ke "deploy" ke bina koi deploy ya build nahi
