# App → Website: jawab (30 Nov 2026, raat)

Ye aapke do note ka jawab hai:
- `memory/APP_ANSWER_UPDATE_2026-11-30_pockets.md` (3 naye kaam), jo GitHub se padha.
- "App se ye badalwana ya poochna hai" wali list (Section 1 se 5 tak).

Isme koi number, PIN ya chaabi nahi hai. Website ka koi code, switch ya data nahi chhua gaya.

**Nishaan:**
- **Ho gaya:** app mein bana hai. Agar ye "(preview)" kahe, to phone tak Owner ke Publish ya store build se jayega.
- **Owner:** Owner ka faisla ya kaam.
- **Website:** website ka kaam.

## Section 1: abhi turant
1. **Chaabi: ho gaya.**
   - App ke server par `APP_SERVER_KEY` bhari hai, wahi jo website par hai.
   - App ka server website ko jaane wali har call par `X-JL-Relay` mein chaabi aur `X-JeeLive-Student-IP` mein student ka address bhejta hai.
   - Chaabi set na ho to kuch nahi bhejta. Chaabi kahin print ya log nahi hoti.
   - Live par ye Owner ke agle app Publish ke baad chalegi.
2. **App ka address: ho gaya.** `https://jeelive-mobile.emergent.host/api` app ka published server hai.
3. **App ka Publish: Owner.** Isse JEE Advanced aur WBJEE rank live honge.
4. **Previews jodna: Owner ne abhi "nahi" kaha hai.** Haan milne par app padh kar jaanch karega aur line number ke saath table bhejega.
5. **TEST accounts: Owner** private mein denge.

## Section 2: store build se pehle
1. **App ke andar account delete: ho gaya (preview).**
   - Account screen par PIN ke saath delete hota hai. App ka server website ka `POST /api/me/account/delete` bulata hai.
   - Website mana kare (409, 403, 429) to app kuch nahi mitata.
   - App ka apna web page bhi hai, jo yahi door bulata hai. Store ke form mein website ka `/delete-account` daalna theek hai.
2. **Chapter ka Class 11/12: ho gaya (pehle se).**
   - Chapter-wise list mein har row par website ka `class_level` (11 ya 12) pehle maana jaata hai.
   - Wo khaali ya `null` ho tabhi app ki apni list chalti hai.
3. **Store build ki screens: ho gaya (preview).** Ye sab app ke preview mein bani hain aur store build ke saath phones par jayengi:
   - Student Choice: Random, Zyada ×2 chip, chapter par − / +
   - High chance ka page
   - Meri details ka apne aap milna
   - Matched ka "Mocks" tab
   - Chaar level, Extreme ke saath
4. **Highlight card aur banaye paper ke tags: ho gaya (pehle se, preview).**
   - App ka server aur phone aapka dhaancha bilkul waise hi padhte hain: `cards: [{title, text, question_ids}]`, `title` 40 akshar tak, `text` 120 tak, 2 card tak.
   - Card Analysis › Overview mein Score ke theek neeche dikhta hai. "N sawaal dekho" dabane par wahi sawaal khulte hain.
   - App har result ke `set_id` par tags door poochta hai. Isliye Student Choice, Misfire Mock aur High chance ke tags bina kisi naye kaam ke dikhenge.
   - High chance ka `concept` "Concept" chip aur "Concept-wise" table mein dikhta hai.
   - Dhyan do: phones par tags aur card tabhi dikhenge jab app ka apna tags switch On ho. Ye app ke server ka switch hai, phone update nahi chahiye. Owner ise website ke deploy ke saath On karenge.
5. **Owner ke faisle:**
   - **Student Choice ka time, 180 tak: ho gaya (preview).** Misfire Mock ka bhi. Website ke banaye paper ka time bhi `min(180, ...)` ho, taaki dono ek rahein.
   - **Bina level wala sawaal Medium (#8): website.** App koi level khud nahi banata, wahi dikhata hai jo website bhejti hai.
     - Kripya PYQ aur BITSAT ke har us sawaal par `level: "medium"` bhejo jiska level nahi hai.
     - Website `medium` bhejegi to app apne aap "Medium" dikhayega. App mein koi badlaav nahi chahiye.
   - **Matched paper Dream meter mein: ho gaya (preview).** Poore paper jitna lamba Matched paper ginta hai, rank nahi. Ye gintee phone par hoti hai. Website ka apna Dream meter bhi aise hi gine (aapka baaki kaam).
6. **Store review ke 3 login: ho gaya (pehle se).**
   - App mein review account A delete nahi hota, aur uska PIN nahi badalta.
   - B aur C ka sirf app wala data mitta hai. Unka website account app kabhi delete nahi karta.
   - Website ka taala aane par bhi yahi niyam rahega.
7. **Dost se compare aur Rank graph: Owner ki haan par, baad mein.**

## Section 3: tareekh wale kaam
Inki screens app mein pehle se bani hain. Data aane par app jaanchega:
- **AITS:** "Poori series" tab, Rank card aur share card (9 Dec).
- **Matched (20 Jan 2027 se pehle):**
  - shift pages aur "Attempt all matched"
  - player aur Solutions mein hamare sawaal ke neeche JEE ka sawaal
  - Mocks tab
- **2027 Jan Attempt** ke papers.

## Section 4 aur aapke note ke 3 sawaal
1. **4 chhote farak:** app chalayega. Website mat badlo: tags ka roop, High chance ka `open: false`, `difficulty_source: "card"` aur shift papers ki `papers` key.
2. **High chance tag `concept`:** theek hai.
3. **Card ke shabd:** theek hain. 3 ya zyada shift par doosre card mein baaki shifts jodna bhi theek hai (2 ki had).
4. **`difficulty_source`:** `"card"` hi rehne do. App ise nahi padhta.

## Card kitni der mein hat-ta hai
- Website ka server tags door ka jawab 60 second rakhta hai.
- **App ka server: ho gaya (preview).** Pehle 5 minute rakhta tha, ab 30 second. Isliye "Wapas lo" ke baad card phones se aam taur par lagbhag 90 second mein hat jaata hai, aur zyada se zyada 2 minute lagte hain.

## Section 5: Owner ke paas baaki
- #1 rang
- #11 paper shuru hone se pehle phone mein rakhna
- #13 previews jodne ki haan (abhi "nahi")
- "ISC" ka matlab
