# JEELIVE.AI app: agla kadam (Matched ka naya roop, My Tests ki ginti, website ke liye screenshots, live jaanch)

Website live ho chuki hai aur uski taraf ka saara kaam app ke liye taiyaar hai. Ab app ko website ka bana hua Matched ka naya data
dikhana hai, My Tests ke har chip par ginti dikhani hai, website ko maangi hui screenshots deni hain, aur asli website par TEST accounts se jaanch karni hai.

(Pichhla plan, yaani paper ke beech Solution button ke 18 pockets, poora ho chuka hai. Uska hisaab test_result.md aur PRD.md mein hai.)

## Kiske liye
- **JEE Main ke students**, jo Matched mein dekhte hain ki naye 2027 paper ka sawaal pehle kahan aa chuka tha, aur jo My Tests mein apne papers dhoondhte hain.
- **Owner**, jise website team ko screenshots bhejni hain aur naye build se pehle sab kuch asli website par jaancha hua chahiye.

## Mukhya features aur anubhav

### 1. Matched ka naya roop (website ke poore database se match)
- **Headline:** shift ke upar website ki apni headline dikhegi, jaise "4 mein se 2 sawaalon ki aatma pehle se hamare app par thi". Jahan headline aati hai, wahan purana AITS wala vakya uski jagah nahi aayega.
- **4 tak milte-julte sawaal:** har JEE sawaal ke neeche 4 tak milte-julte sawaal honge, sabse kareeb wala pehle, jaisa website bhejti hai.
- **Naam aur %:** har match par uska naam aur website ka score, jaise **"Twin · 92%"**, "Same concept · 64%". Naam waise hi rahenge jaise website likhti hai:
  Same question, Twin, Mirror, Close variant, Same concept, Same subtopic, Same topic, Same chapter.
- **"Yeh sawaal yahan bhi hai":** har match ke neeche woh saari jagah jahan wahi sawaal aaya tha, sabse purani pehle. Section ka naam (AITS, PYQ, High Chance, Chapter-wise, Bloodline, Wing Fire, Mocks) aur label dikhega, jaise "AITS Mock 12 · Q 5".
- **PYQ ka niyam:** 2025/2026 ke PYQ sirf is "yahan bhi hai" list mein dikhenge, kabhi asli paper ya shift ki list mein nahi. App ka server ye niyam pehle se maanta hai: sirf 2027 aur aage ki shift asli paper hai.
- **Bina badlaav:** purane tareeke se publish hui AITS shifts (jinme headline ya jagah ki list nahi hoti) bilkul waisi hi dikhengi jaisi aaj dikhti hain. 2-minute wali pipeline, Matched mock, sawaal kholna aur jawab sab waise hi rahenge.
- **Adhoori jaankari:** website ki taraf se adhoori ya galat jaankari aayi to woh hissa nahi dikhega, aur baaki screen aaj jaisi rahegi.

### 2. My Tests ki ginti
- **Har chip par ginti:** Completed aur In progress mein "Sab · Chapter-wise · Student Choice · Score 200 · PYQ…" wale har chip par uski ginti, jaise "Chapter-wise 2". Ye ginti website deti hai, aur search, exam aur date ke filter ke hisaab se badalti hai.
- **Naya chip:** "Score 200" ka chip aur uska naam saaf likha hoga.
- **Ginti na aaye to:** kisi chip ki ginti na aaye to woh 0 dikhayega. Website ginti hi na bheje to chips aaj jaise bina ginti ke rahenge. Saved tab mein ginti nahi hogi.

### 3. Website ke liye screenshots ka link
- **Ek chhota preview page:** aap use phone par kholenge aur har tasveer dabakar save kar lenge, phir website job mein upload kar denge.
- **Tasveerein:** Dream College meter (dream college chuna hua), Solution sheet, Get Ready ka toggle, paper mein Solution button, aur Score 200, Bloodline, Wing Fire aur BITSAT ki andar wali screens.
- **Kahan dikhega:** ye page sirf preview par hoga. App ke andar kisi student ko kabhi nahi dikhega.

### 4. Asli website par jaanch, sirf TEST accounts se (9000004281 / 9000004282)
- **Solution button:** paper shuru hote hi, Start wale jawab se, pehle sawaal par button aana. Kholna, band karna, ek sawaal par jawab pakka hona, 10 minute ka khatam hona, paper ki ghadi rukna, 00:00 par apne aap submit, aur result par "Solution dekha" ka nishaan.
- **Chapter-wise:** TEST account par ek mock banana, use Start karna, aur "Mere High chance mocks" mein uska Resume / Result dikhna.
- **Score 200 tags:** live app ke server se Wing Fire / Bloodline ke result par chips aana.
- **My Tests ki ginti:** live website se ginti aana.
- **Report:** website ke liye ek chhota sa paste-ready jawab, ki kya chala aur kya nahi.

## User flow
- **Matched:** student Matched kholta hai aur ek 2027 shift chunta hai. Upar headline dikhti hai. Kisi sawaal ko kholne par JEE ka sawaal, phir 4 tak milte-julte sawaal "Twin · 92%" ke saath, aur har ek ke neeche "Yeh sawaal yahan bhi hai" ki list.
- **My Tests:** student My Tests kholta hai aur chips par ginti dekhta hai. "Chapter-wise 2" dabane par wahi 2 papers aate hain.
- **Owner aur screenshots:** owner ko link milta hai, woh phone par kholta hai, tasveerein save karke website job mein bhej deta hai.

## UI/UX ka ehsaas
- **Matched:** aaj ke Matched cards jaisa hi saaf look. Naam aur % ek chhoti pill mein ho, aur "Yeh sawaal yahan bhi hai" halki, chhoti list ho, taaki sawaal padhne mein rukawat na aaye.
- **My Tests:** ginti chip ke andar chhote, halke ank mein ho. Chip ka rang aur jagah nahi badlegi.
- **Screen ki chaudai:** sab kuch 390 px aur 340 px chaudi screen par bina kate text ke dikhe.

## Kaam ke teen phase

**Phase 1 (abhi, MVP): chhe alag pockets.** Har pocket sirf apni jagah chhuega, kisi doosre pocket ya pehle ke kaam ko nahi.
1. **Matched: headline.** Sirf shift ke upar ki ek line. Jahan headline nahi hai, wahan aaj jaisa hi.
2. **Matched: 4 matches aur "Naam · %".** Sirf match wale hisse ki ek chhoti pill. Sawaal, options, jawab aur "Attempt all matched" bilkul waise hi.
3. **Matched: "Yeh sawaal yahan bhi hai".** Har match ke neeche ek alag chhota hissa, sirf padhne ke liye.
4. **My Tests: ginti aur Score 200 chip.** Sirf chips ke andar ka ank aur ek naya naam. List, filter aur tabs waise hi.
5. **Screenshots ka preview link.** App ke bahar ek alag page. App ki kisi screen ko nahi chhuega.
6. **Asli website par jaanch, TEST accounts se,** aur website ke liye paste-ready jawab. Isme koi code nahi badlega.

Har pocket ke baad us pocket ki apni jaanch hogi, phir pehle ke saare test (Solution, Get Ready, Chapter-wise, Matched, tags) dobara chalenge, 390 px aur 340 px dono par. Ek bhi fail hua to kaam wahin rukega aur aage nahi badhega.

**Phase 2:**
- Naya Android build aur owner ke phone par jaanch: Solution sheet ka Back button aur swipe, app peeche (background) ho tab 45 second par apne aap paper shuru hona, tags, Chapter-wise aur Matched ka naya roop.
- Ye sab theek ho tab Play Store.

**Phase 3:**
- Website jab nakli nahi, asli AI solution ka namuna bheje, tab Solution sheet mein AI wala hissa jaanch kar chalu karna.
- Har chapter par "itne High chance sawaal dekh liye" ka chhota nishaan.
- Security jaanch ki "jaldi theek karo" wali kamiyan theek karna (aapki ijaazat ke baad).

## Assumptions (jo faisle maine khud liye)
- **Website ki publish:** website live ho chuki hai (aapne bataya). App ko website mein koi naya code nahi chahiye.
- **Matched ka score:** 0–100 ka score poore number mein dikhega, jaise 92%. Website kisi match par score na bheje to sirf naam dikhega.
- **4 se zyada match:** website ne 4 se zyada bheje to bhi app sirf pehle 4 dikhayega, usi kram mein jisme website ne bheje.
- **"Yeh sawaal yahan bhi hai" ki list:** Phase 1 mein sirf dikhegi, dabane par koi paper nahi khulega, taaki galti se koi test shuru na ho.
- **Jagah ki ginti:** ek hi jagah do baar aaye to ek hi baar gini jayegi. Section ke naam waise hi rahenge jaise website bhejti hai.
- **Purani shifts:** jin shifts mein headline nahi hai, unmein aaj wala AITS vakya hi rahega.
- **My Tests ki ginti:** sirf website ki ginti dikhegi. App apne aap kuch nahi ginega, sivaay phone par bane Offline Misfire ke, jo aaj bhi list mein alag judte hain.
- **Screenshots:** preview ki hain (Android jaisa web view), asli phone ki nahi. Asli phone ki screenshots Phase 2 ke build ke baad hi milengi.
- **Live jaanch:** sirf TEST accounts par hogi. TEST account par jo papers aur mocks banenge, woh rehne diye jayenge, kuch delete nahi hoga.
- **Website ka apna kaam app nahi chhuega:** teen Guides articles upload karna, ya website ke 790 purane test DB hatana. Ye app ke liye zaroori nahi. In par faisla aapka hai, aur app ko inki zaroorat nahi.
- **Saare switches:** koi bhi switch (Solution, Chapter-wise, tags) app khud nahi badlega. Jo website kehti hai, app wahi maanta hai.
