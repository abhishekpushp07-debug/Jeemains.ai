# Rapid Fire: iPad aur chhote laptop ka header button, halka warm-up, aur app team ke liye note

Website par Rapid Fire ka button ab un screens par bhi aayega jahan header mein abhi nahi dikhta: iPad, chhote laptop aur Android tablet.
Saath mein, laptop aur iPhone par Rapid Fire pehli baar thoda jaldi khulega, aur app team ko ek saaf note jaayega ki website kya bana rahi hai aur app se kya chahiye.

## Kiske liye
- **iPad, chhote laptop aur Android tablet par sign-in kiye students.** Header mein Rapid Fire ka seedha button paayenge.
- **Laptop, desktop, iPhone aur iPad ke sign-in kiye students.** Rapid Fire pehli baar khulne mein kam intezaar karenge.
- **Owner.** Note app team ko aage bhejenge.

## Mukhya features aur anubhav

### 1. Beech wali screens (768–1023 px) ke header mein Rapid Fire button
- Ye wahi "RAPID FIRE" button hai jo badi screen (1024 px aur upar) ke header mein pehle se hai, bas jagah ke hisaab se fit kiya hua.
- **iPad aur chhota laptop:** button usi tab mein app ka browser Rapid Fire kholta hai, bilkul desktop jaisa.
- **Android tablet:** button Google Play naye tab mein kholta hai, waise hi jaise Android par Rapid Fire ki baaki jagahein.
- **Android phone, seedha ya tircha pakda hua:** bilkul pehle jaisa. Header mein koi badlaav nahi.
- 1024 px aur badi screens, aur 767 px tak ke phone: koi badlaav nahi.
- Header mein se koi doosra item nahi hatega, aur header ek hi line mein rahega.

### 2. Halka warm-up (laptop, desktop, iPhone, iPad)
- Sign-in kiye student ka page khulne ke thodi der baad website chupchaap Rapid Fire ke server se connection jod leti hai. Isse pehla tap thoda jaldi khulta hai.
- **Kya nahi hoga:** koi card download nahi hoga, koi data nahi bheja jaayega, aur sign-in share nahi hoga.
- Android par aur bina sign-in wale visitors ke liye kuch nahi hoga.
- Ye website ki apni speed ko nahi chhedta, kyunki ye page poora khulne ke baad hota hai.
- Fayda chhota hai: pehli baar khulne par second ka ek hissa. Asli tezi (cards browser mein rakhna) app team ka kaam hai, aur wo note mein maanga gaya hai.

### 3. App team ke liye note (Hinglish, owner aage bhejenge)

**Unke sawaal ka seedha jawab:**
- Website **apna Rapid Fire nahi bana rahi**, sirf button aur link deti hai. Ye app team ke apne sujhaav jaisa hi hai.
- Link ka pata: `https://jeelive-mobile.emergent.host/api/arena`. Ye usi tab mein khulta hai, aur website koi data nahi bhejti.
- Link ki jagahein:
  - Header button
  - iPhone ka QUIZ gola
  - Home ka Rapid Fire card aur "For you" item
  - Landing page ka card
  - Result ka "Revise in Rapid Fire"
- Android ke liye Play Store pehle jaisa hi hai.

**Rapid Fire ke liye app se maang:**
1. Sign-in page par "Back to jeelive.ai" link.
2. iPhone aur laptop par Rapid Fire seedha khule, match link ki zaroorat na ho. App team ne ise khud apna bacha kaam bataya hai.
3. Game ke end ka "app download karo" card iPhone aur laptop par sahi baat kahe. Website ka apna sandesh: "JEELIVE.AI app abhi sirf Android par hai."
4. Cards pehli baar khulne ke baad browser mein rahein, taaki agli baar turant khule.
5. Asli iPhone aur laptop par ek poora game khelkar jaanch.
6. Rapid Fire ka pata na badle. Badle to website ko pehle bata dein.
7. Inke live hone par owner ko bata dein, taaki website dobara jaanch kare.

**Baaki features ke liye app se maang:**
1. Dream aur Mission ke liye unka server live par jawab de raha hai, ye pakka karna. Preview mein abhi 503 aata hai.
2. Bheed wali jaanch (website aur app ka traffic saath) hosting ka jawab aane ke baad milkar.

Note mein students ke contact wala hissa nahi hoga, owner ke kehne par.

## User flow
1. iPad ya chhote laptop par student sign-in karta hai.
2. Header mein "RAPID FIRE" dikhta hai. Tap karne par usi tab mein app ka browser Rapid Fire khulta hai, jahan app ka sign-in (mobile + PIN) aata hai aur phir game.
3. Android tablet par wahi button Google Play naye tab mein kholta hai.
4. Laptop ya iPhone par sign-in kiye student ke liye background mein connection pehle se jud jaata hai, isliye button dabane par Rapid Fire jaldi khulta hai.
5. Owner note padhkar app team ko bhejte hain. App team apne kaam karke batati hai, aur phir Phase 2 shuru hota hai.

## UI/UX ka ehsaas
- Koi naya design nahi. Wahi button, wahi rang, wahi icon jo desktop header mein hai.
- Header ek line mein rahega, koi item jagah se nahi khisakega, aur page load hone par kuch uchhlega nahi.
- Sabse patli chaudai par jagah kam padi to button sirf icon dikhayega. Uska naam "Rapid Fire" screen reader aur hover par bana rahega.

## Kaam ke phases

### Phase 1, MVP: ab banega
- Beech wali screens ke header ka Rapid Fire button (Android phone ko chhodkar).
- Laptop, desktop, iPhone aur iPad ke liye halka warm-up.
- App team ke liye note.
- Live hona owner ke publish se.

### Phase 2: app team ke kaam live hone ke baad
Website ki taraf se browser Rapid Fire ki sirf dekhne wali (read-only) dobara jaanch:
- Kya wo bina match link ke seedha khulta hai.
- Kya "Back to jeelive.ai" link maujood hai.
- Kya game ke end ka card iPhone aur laptop par sahi baat kehta hai.

Zaroorat ho to website ke Rapid Fire card ka chhota text app ke hisaab se milaya jaayega.

### Phase 3: owner ke faisle par, har ek alag plan mein
- Apple dialog ka akela shabd "hai." doosri line par na jaaye.
- Result page ke blur Safari par halke karna, sirf tab jab asli iPhone par atkaav dikhe.
- App team ki list ke website wale ruke kaam:
  - Asli High Chance mocks
  - Likha hua AI Solution sample
  - Live par test-pass ka door

## Maan li gayi baatein (bina pooche liye faisle)
- **Android phone ki pehchaan:** jiske browser mein "Mobile" likha ho. Wo seedha ho ya tircha, uska header bilkul pehle jaisa rahega. Android tablet (jiske browser mein "Mobile" na ho) par button dikhega.
- **Sign-in:** header button sirf sign-in kiye students ko dikhega, jaise desktop par aaj hai.
- **Chaudai:** beech wali screen ka matlab 768 se 1023 px.
- **Patli screen:** jagah kam ho to icon-only button chalega; koi doosra header item nahi hatega.
- **Warm-up:** sirf sign-in kiye, non-Android students ke liye, page khulne ke baad. Iska fayda chhota maana gaya hai, bada daawa nahi.
- **Note:** Hinglish mein hoga, owner khud bhejenge, aur website app team se seedha baat nahi karegi.
- **Publish ka samay:** app team ke mutabik unka browser Rapid Fire abhi sirf match link wale doston ke liye chalta hai. Isliye website ka Rapid Fire publish karna tab behtar hai jab app team "seedha khule" wala kaam live kar de. Ye faisla owner ka hai.
- Dream, Mission, Android contracts aur baaki features ke code mein koi badlaav nahi.
