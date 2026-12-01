# JEELIVE.AI: supply chain ki jaanch, website se phone tak (sirf jaanch, koi supply machine nahi)

Sawaal, paper aur result website banati hai. App unhe le kar dikhata hai aur jawab wapas website ko deta hai. Is plan mein sirf yeh jaancha jaayega ki yeh lena-dena paanch hisson mein bina kami ke chalta hai: AITS, Matched, Misfire, Bloodline aur Wing Fire.
App ki taraf koi nayi supply machine nahi banegi: na sawaal banane wali, na upload wali, na paper jodne wali. High Chance ki jaanch owner se poochh kar, sabse aakhir mein.

## Kiske liye

- **Owner:** saboot ke saath saaf ho ki website jo bhejti hai, woh phone tak poora aur sahi pahunchta hai, aur phone ka jawab website tak sahi lautta hai.
- **Students:** 9 Dec (AITS) aur Score 200 par koi sawaal na chhoote, picture na gaayab ho, score galat na ho.
- **Website team:** unki supply mein jo kami mile, woh ek saaf jawab file mein.

## Core features and experience

### 1. Supply chain ki kadiyan (har hisse mein yahi jaanchi jaayengi)

1. **Website bhejti hai:**
   - din / mock / shift ki list
   - paper ke sawaal
   - options, pictures aur numerical ka type
   - timer ka samay (website ka deadline)
2. **App ka server aage badhata hai:**
   - kuch kat-ta, badalta ya rukta to nahi
   - sahi account ke saath jaata hai
3. **Phone dikhata hai:**
   - utne hi sawaal, usi kram mein
   - har subject sahi
   - pictures aur zoom
   - timer website ke samay se
4. **Jawab wapas jaate hain:**
   - har jawab website mein save hota hai
   - minus aur 0 wale numerical bhi
   - chhod kar lautne par wahi attempt Resume hota hai
5. **Website jaanch kar lautati hai:**
   - score (+4 / −1 / 0)
   - solution aur chapter analysis
   - phone par wahi jo website par
   - dono jagah ek hi score

### 2. Har hisse mein kya dekha jaayega

- **AITS:**
  - 50 din ki list aur "Starts 9 Dec".
  - Din ka paper website par laga hai ya nahi.
  - Leaderboard, streak aur 11:59 PM ka result lock: aaj jitna dikh sakta hai.
  - "Aage ke AITS" ka door: bina pass wale account par kuch na aaye.
  - TEST copy ki supply: tab, jab owner kisi TEST account par dono nishaan lagaye.
- **Matched:**
  - Website ki shifts app tak aati hain ya nahi.
  - Shift ka paper khulta hai ya nahi.
  - Result mein "matched-with" dikhta hai ya nahi.
  - Khaali haalat mein phone par kya dikhta hai.
- **Misfire:**
  - Papers ke galat / chhoote sawaal website ki Misfire list mein, aur wahi list phone par.
  - Misfire mock website banati hai; phone par woh poora khulta hai.
  - Result ke baad list sahi badalti hai.
  - Sirf TEST account …4282 par.
- **Bloodline aur Wing Fire (banks live par hain):**
  - 24 mocks, 6 phase, Mock 1–24 ka kram.
  - Har mock mein 75 sawaal: har subject mein 20 MCQ + 5 numerical, 180 minute.
  - Ek-ek mock TEST account par poori kadiyon se.
  - WF-06-23 ka figure.
  - Weightage Precised Mock: phone sirf website se maangta hai; banta website par. Agar switch On hai to ek paper maang kar dekha jaayega.
- **Saath mein:**
  - Score 200 aur TEST copy, Dream meter / rank mein na gine.
  - Khatam papers ki offline copy bhi wahi dikhaye jo website ne bheja.

### 3. Problem list

- **Ek file, hisse-wise:** AITS, Matched, Misfire, Bloodline, Wing Fire. High Chance baad mein.
- **Har problem ke saath:**
  - kaun si kadi tooti
  - student ko kya dikhta hai
  - galti kiski hai: website / app ka server / phone / owner ka kaam
  - gambhirta: 🔴 sawaal ya score galat ya rasta band, 🟠 galat ya uljha dikhta hai, 🟢 chhoti baat
  - saboot
- **Website ki kami** jawab file mein. Jo website preview par theek ho chuki hai par deploy baaki hai, woh alag likhi jaayegi.

### 4. Agar app ki taraf kami mile

- **Sirf lene aur dikhane wala hissa** theek hoga: jahan app website ka bheja kuch chhod deta hai, galat dikhata hai, ya jawab galat lautata hai.
- **Ek hisse ka sudhaar ek alag chhota pocket**, phir usi hisse ki dobara jaanch.
- **Saanjhe screens ka sudhaar** (paper page, timer, result, analysis) pehle list mein aayega, owner ki haan ke baad hi hoga.
- **Koi supply machine nahi:** sawaal, paper ya bank app mein kabhi nahi banega.

## User flow

1. AITS se Wing Fire tak, har hisse ki kadiyan TEST accounts se jaanchi jaati hain.
2. Har hisse ke baad uski problem list.
3. App ki lene / dikhane wali kami usi hisse ke pocket mein theek hoti hai. Website ki kami jawab file mein jaati hai.
4. Paanchon poore hone par High Chance ke liye owner se sawaal.
5. Owner ke "deploy" ke baad sudhaar live, nayi Android build, phir asli phone par wahi kadiyan.

## UI/UX feel

- **Report seedhi Hinglish mein:** har problem ek-do line ki, gambhirta ke rang ke saath.
- **App ka design jaisa hai waisa:** kuch naya nahi dikhega, sirf toota hissa juda hoga.

## Implementation phases

### Phase 1: abhi (preview + live website, TEST accounts). Sirf yahi abhi banta hai.
- AITS → Matched → Misfire → Bloodline → Wing Fire: supply chain ki jaanch aur hisse-wise problem list.
- App ki lene / dikhane wali kami ka sudhaar, hisse-wise, alag pocket mein.
- Website ke liye ek jawab file.
- **Is phase mein nahi:**
  - koi supply machine
  - High Chance
  - deploy ya build
  - owner ka number ya asli students

### Phase 2: owner se poochh kar, aur owner ke kaam ke baad
- **High Chance:** owner se poochh kar usi tareeke se jaanch. Website ka naya upload abhi deploy nahi hua.
- **"Aage ke AITS":** owner kisi TEST account par dono nishaan lagaye, phir TEST copy ki supply ki jaanch.
- **Live aur phone:** owner ke "deploy" ke baad sudhaar live, nayi Android build, aur asli phone par pictures, keyboard, notifications.

### Phase 3: asli din par
- **9 Dec, AITS ka Day 1:** leaderboard, streak, 11:59 PM ka result.
- **JEE Main ki pehli shift:** Matched ka apne aap aana.
- **iPhone:** Apple keys aur iOS build.

## Assumptions

- **"Supply chain perfect hai na" ka matlab:** website → app ka server → phone → wapas website, har kadi bina kami ke. App mein sawaal ya paper banane wala kuch nahi banega.
- **Live par:** website ka naya hissa (Aage ke AITS, Score 200) deploy ho chuka hai, aur Score 200 ke banks Live hain (owner ka jawab). High Chance ka naya upload aur website ke 1 Dec ke baaki sudhaar abhi sirf website preview par hain.
- **TEST accounts …4281 / …4282 par** paper start karna, jawab dena, submit karna aur ek Weightage Precised Mock maangna theek hai. Misfire ka "Samajh gaya" bhi sirf inhi par badlega.
- **7004186276 ko is phase mein nahi chhua jaayega.** Owner bhi isi se preview dekhte hain.
- **Score 200 ka mock poora 180 minute nahi chalega:** zaroori sawaal jaanch kar jaldi Submit.
- **Production app ka server andar se nahi dekha ja sakta:** sirf bahar se dikhne wale jawab, ya deploy-side jaanch.
- **High Chance** ko Phase 1 mein chhua tak nahi jaayega.
- **Kaam ke niyam wahi:**
  - chhote, alag pockets
  - purana kuch nahi tootta
  - database se kuch delete nahi
  - owner ke "deploy" ke bina koi deploy ya build nahi
