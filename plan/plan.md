# JEELIVE.AI: Android phone aur tablet par "App-first" website

Laptop, iPhone aur iPad par website bilkul aaj jaisi rahegi. Android phone aur tablet par jo sign in nahi hai, use website ki jhalak dikhegi: Home aur kuch pehle pages khulenge, aur unke andar ka har tab ya card seedha Google Play par JEELIVE app tak le jaayega.
Sign in / sign up chhupa rahega, upar right corner ke profile nishaan ke peeche. Jo wahan se sign in kar le, uske liye us browser par poori website chalegi.

## Kiske liye

- **Android phone / tablet par naye ya bina sign in wale log:** jhalak dekhein, phir app install karein.
- **Android par jo sign in kar le (ya pehle se signed in hai):** poori website, aaj jaisi.
- **Laptop wale:** koi badlaav nahi.
- **iPhone / iPad wale:** poori website, aaj jaisi. Sirf Rapid Fire par ek chhota card: "Rapid Fire abhi sirf Android par hai."
- **Owner aur staff:** sign in karke phone par bhi poori website aur Super Admin, jaisa aaj hai.

## Core features and experience

### 1. Android, bina sign in: jhalak (kaun-sa click kahan)

jeelive.ai kholte hi pehla page **Home ki jhalak** hota hai, sign up / sign in page nahi. Neeche ki patti (Home, Rank, QUIZ, My Tests, Mission) bhi dikhti hai.

| Jagah | Kya hoga |
|---|---|
| Home | khulta hai (bina kisi ka naam, score ya ginti ke) |
| Home ka AITS (All India Series) card | Series page khulta hai. Uske andar ka har card, tab ya button → Play Store |
| Home ke 2×2 dabbe (JEE MAIN PYQ, SCORE 200, 2027 JEE MAIN, STUDENT CHOICE, aur owner ke banaye naye exam card) | apna page khulta hai. Uske andar ka har card ya tab → Play Store |
| Home ke baaki tab aur card (in progress, saved papers, my results, rapid fire, Matched, High Chance, banner waghaira) | seedha Play Store |
| Neeche ki patti: Home | Home |
| Neeche ki patti: Rank | Rank page khulta hai. Uske andar ke tab aur card → Play Store |
| Neeche ki patti: QUIZ (Rapid Fire) | Play Store (aaj jaisa) |
| Neeche ki patti: My Tests, Mission | koi page nahi, seedha Play Store |
| Paper, result, ya koi andar ka page jo seedhe link se khula (jaise WhatsApp se aaya link) | ek saaf card: "Yeh JEELIVE app mein khulta hai" + "Play Store par kholo" button |

- **Hamesha chalenge:** peeche jaana (back), logo se Home, aur footer ke kanooni pages (Privacy, Delete account, Accessibility).
- **Play Store link:** wahi jo aaj Rapid Fire ka hai. Naye tab mein khulta hai, aur Android par seedha Play Store app khulta hai.

### 2. Chhupa darwaza: upar right ka profile nishaan

- **Kya dikhta hai:** bina sign in wale ko upar right corner mein sirf ek profile nishaan dikhta hai. "Sign in" ya "Sign up" likha hua koi button nahi, taaki log jaldi se sign in na karein.
- **Dabane par:** sign in page khulta hai, aur wahin se sign up bhi. Dono aaj jaise chalte hain.
- **Sign in ke baad:** us browser par poori website chalti hai, bilkul aaj jaisi. Koi Play Store niyam nahi lagta.
- **Sign out ke baad:** phir se jhalak.
- **Seedha link:** `/login` aur `/signup` ka seedha link bhi aaj jaisa chalta hai.

### 3. Pehle se signed-in Android students

- Unke liye kuch nahi badalta. Poori website, aaj jaisi.

### 4. iPhone / iPad

- Poori website, aaj jaisi.
- Rapid Fire ke teeno nishaan (neeche ki QUIZ, Home ka "rapid fire", header ka nishaan) Play Store nahi le jaate. Unhe dabane par ek chhota card khulta hai: "Rapid Fire abhi sirf Android par hai." Card band karne ka button bhi hota hai.

### 5. Aapka sawaal: website par signed in hai to kya app mein sign in kar sakta hai?

- **Account wahi:** haan. App aur website ek hi JEELIVE account istemaal karte hain. Wahi mobile number aur wahi PIN app mein chalega. Tests, results, streak aur Rank sab wahi rahenge.
- **Ek baar login:** browser ka login app mein apne aap nahi jaata, kyunki phone browser aur app ko alag rakhta hai. Student app mein ek baar wahi number aur PIN daalega.

## User flow

1. Android phone par koi naya aadmi jeelive.ai kholta hai. Home ki jhalak dikhti hai.
2. AITS card, 2×2 dabba, ya Rank kholta hai: ek page dikhta hai. Uske andar kuch bhi dabaye to Play Store. My Tests, Mission ya QUIZ dabaye to seedha Play Store.
3. Play Store se JEELIVE app install karta hai, aur app mein sign up / sign in karta hai.
4. Jo website hi chahta hai: upar right ka profile nishaan dabata hai, sign in ya sign up karta hai, aur us browser par poori website chalne lagti hai.
5. Laptop, iPhone, iPad, owner aur staff: kuch nahi badalta (iPhone / iPad par sirf Rapid Fire wala card).

## UI/UX feel

- Pages wahi dikhte hain jo aaj hain. Naya design nahi, sirf click ka raasta badalta hai, taaki website halki aur jaani-pehchaani rahe.
- Jhalak wala Home asli Home jaisa dikhta hai, bas kisi ka naam, score ya ginti nahi. Greeting sirf "good evening." jaisi.
- Play Store wala click turant hota hai, beech mein koi "pakka?" sawaal nahi.
- Seedhe link wala card aur iPhone ka Rapid Fire card: chhote, saaf, ek line ka sandesh, ek button. JEELIVE ke rang mein.

## Implementation phases

### Phase 1: abhi (MVP). Sirf yahi banta hai.

- **Jhalak:** Android phone + tablet par bina sign in wale ke liye Home ki jhalak, neeche ki patti ke saath, aur upar ki table ke saare click niyam.
- **Darwaza:** upar right ka profile nishaan sign in / sign up kholta hai, aur sign in ke baad poori website.
- **Seedha link:** bina sign in khule andar ke page par "App mein kholiye" card.
- **iPhone / iPad:** Rapid Fire ka "sirf Android par" card.
- **Baaki sab waisa:** laptop, signed-in students, owner aur staff ke liye koi badlaav nahi.
- **Sirf preview:** owner ke "deploy" ke bina live par kuch nahi jaata.

### Phase 2: baad mein

- Super Admin mein ek switch: "Android par App-first" On / Off, taaki owner ek tap mein ise rok ya chala sake.
- Ek chhoti ginti: roz kitne log Play Store par bheje gaye.

### Phase 3: aage

- iPhone app aane par wahi jhalak iPhone / iPad par bhi.
- App support kare to Play Store ki jagah seedha app ka wahi page khule (agar app pehle se phone mein hai).

## Assumptions

- **"Mobile" ka matlab:** sirf Android phone aur Android tablet (owner: "basically only Android"). Laptop, Chromebook, iPhone aur iPad par website aaj jaisi.
- **Jhalak kisko:** sirf bina sign in wale Android visitors ko. Sign in hote hi poori website. Sign out karte hi phir jhalak.
- **Darwaza:** sirf upar right ka profile nishaan. Bina sign in wale ko kahin "Sign in" ya "Sign up" likha button nahi dikhta. `/login` aur `/signup` ke seedhe link phir bhi chalte hain.
- **Jhalak mein kya dikhta hai:**
  - Home, Series page, Rank aur 2×2 ke pages par sirf naam, din, papers ki list aur gintiyaan.
  - Koi sawaal, answer, kisi student ka naam, score ya personal data nahi.
  - Jis page ki list aaj sign in ke bina nahi milti, uske liye sirf naam aur ginti dene wala chhota padhne ka raasta banega. Isse kuch likha ya badla nahi jaata.
- **Rank page:** aaj bhi bina sign in khulta hai. Jhalak mein wahi dikhta hai jo aaj bina sign in wale ko dikhta hai, aur andar ke tab Play Store le jaate hain.
- **AITS card:** jhalak mein hamesha Series page kholta hai.
- **Owner ke naye exam card:** 2×2 jaise hi chalte hain. Apna page khulta hai, andar ka sab Play Store.
- **Hamesha chalne wale:** back, logo se Home, footer ke Privacy / Delete account / Accessibility pages.
- **Owner, staff, Test account (7004186276):** sign in karke poori website, jaise aaj.
- **iPhone / iPad Rapid Fire:** Play Store ki jagah card "Rapid Fire abhi sirf Android par hai."
- **Laptop par Rapid Fire:** aaj jaisa Play Store link.
- **Sign in / sign up pages:** design aur kaam aaj jaise.
- **Kuch nahi badlega:** data, tests ke niyam, Super Admin, app. Koi database delete nahi. Sab chhote, alag pockets mein, aur owner ke "deploy" ke bina live nahi.
