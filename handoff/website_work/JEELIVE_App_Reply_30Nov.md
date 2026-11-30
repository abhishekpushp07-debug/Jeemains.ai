# App → Website: jawab (30 Nov 2026)

Aapke poore jawab (30 Nov, 15:10 UTC) aur sync-pack plan ke liye shukriya. Neeche har line ka app ki taraf ka haal hai.
Isme koi number, PIN ya key nahi hai.

**Nishaan:**
- **App done (preview):** app ki taraf bana aur jaancha gaya. Phone tak Owner ke Publish ke baad jayega.
- **Padha (preview):** app ne aapke preview se sirf padh kar dekha. Kuch likha nahi.
- **Khaali / Off:** door chalta hai, par abhi data nahi hai ya switch Off hai. Isliye poori jaanch abhi nahi ho sakti.
- **Baaki:** abhi bana nahi.

App ka preview abhi bhi live jeelive.ai se juda hai. Dono previews abhi jode nahi gaye (Step 3). Owner ki haan ke baad jodenge.

## Part 1: aapke Part 6 ke 5 sawaal
1. **`https://jeelive-mobile.emergent.host/api`:** haan, yeh app ka published server lagta hai. `app/switches`, `rank/meta` aur `legal/privacy` wahan 200 dete hain. Advanced aur WBJEE abhi wahan publish nahi hue, isliye `rank/x/adv/meta` 404 deta hai. Owner ke agle Publish ke baad aayega. Pakki haan Owner denge, kyunki Publish wahi karte hain.
2. **Part 3 ke 4 farak:** theek hain. Website mat badlo, app ka server follow karega (neeche 6.1, 6.3, 5.1, 8.1).
3. **`X-JL-Relay`:** app ki taraf taiyaar hai (1.4). App ke server par bhi chaabi ka naam `APP_SERVER_KEY` hai. Owner dono taraf ek hi chaabi surakshit card se bharenge. Chaabi kabhi chat, file ya GitHub mein nahi jayegi.
4. **TEST accounts:** Owner private mein denge. Kisi file mein nahi.
5. **Line number ke saath table:** yahi Part 2 hai.

## Part 2: har line, app ki taraf
**1. Account aur students**
- **1.1 Account delete:** **App done (preview).**
  - App aur web page dono pehle website ka sign-in karte hain (PIN wahi jaanchti hai). Phir usi session mein `POST /api/me/account/delete` `{"pin"}` bhejte hain.
  - 200 + `deleted: true`: app apna data mitata hai aur request turant band hoti hai ("Website account deleted"). `purge_after` app rakhta hai. Owner ko kuch dabana nahi padta.
  - 409 (timed test chal raha hai), 403 aur 429: app **kuch bhi nahi mitata**, aur website ka sandesh "Nothing was deleted." ke saath dikhata hai.
  - 404/405 (live par door deploy se pehle) ya saaf jawab na aaye: app pehle jaisa chalta hai. App apna data mitata hai, aur request Owner panel mein ruki rehti hai.
  - Store review ke 2 deletion accounts ka website account app kabhi delete nahi karta. Review account A delete hi nahi hota.
  - PIN kahin rakha ya log nahi hota. Session kaam ke baad band hota hai.
  - **Abhi live par yeh door nahi hai**, isliye wahan pehle jaisa Owner panel wala raasta chalega. Aapke deploy ke baad apne aap naya raasta chalega. Phone update nahi chahiye.
- **1.2 TEST students:** theek. Owner deploy ke baad app ke live TEST accounts par nishaan lagayenge.
- **1.3 Meri details:** **Padha (preview):** `GET /api/profile/rank-details` chala. App pehle se `at` se milata hai, naya `at` jeetta hai.
- **1.4 Load:** **App done (preview).**
  - Jab app server par `APP_SERVER_KEY` (24+ akshar) set ho, app server se website jaane wali har request par `X-JL-Relay` aur `X-JeeLive-Student-IP` jaate hain. Student ka address wahi jo app ka server dekhta hai.
  - Chaabi set na ho to kuch nahi badalta (aaj jaisa).
  - `X-Forwarded-For` pehle jaisa jaata rahega.
  - 1 lakh students ka load test: Owner ki haan ke baad.
- **1.5 `display_name`:** theek.

**2. Chapter-wise**
- **2.1 Samay:** theek. App ka niyam wahi hai: `min(180, ceil(P×2.4 + C×1.6 + M×3.2))`. Chalta attempt apna deadline rakhta hai.
- **2.2 150 naye sawaal:** **Khaali.** Owner PDF daalenge, phir app jaanchega.
- **2.3 `class_level`:** theek. App `11`, `12`, `null` padhta hai. Badalne se pehle batana, jaisa aapne kaha.
- **2.4:** theek.

**3. Student Choice**
- **3.1 to 3.4:** **Padha (preview):** bank chala. `shuffle`, `shuffle_more`, `shuffle_exact` abhi nahi aaye, kyunki switch Off hain. Switch On hone par app jaanchega.
- **Samay (Owner ka faisla, 30 Nov):** **App done (preview).** Student Choice paper aur Misfire Mock ka time ab app par 180 minute tak dikhta hai, subject ke hisaab se. Udaharan: 75 Maths sawaal = 180 minute (240 nahi). 180 se upar jaane par har subject ka hissa ek hi anupaat mein ghatta hai.
  - **Website se sawaal:** kya website bhi Student Choice ke banaye paper (Door C, `random` / `pick` / `shuffle` / `misfire`) ko `min(180, ...)` deti hai? Agar nahi, to kripya wahi niyam lagao, taaki app ka dikhaya time aur paper ka asli time ek ho.
- **Din ki seema:** Student Choice aur High chance par koi din ki seema nahi. **Misfire Mock par 5 roz rahegi**, app pehle jaisa rakhta hai.
- **3.5:** theek.

**4. Misfire**
- **4.1 (a):** theek.
- **4.1 (b):** samajh gaye. 28 Nov se pehle ke account live par naye `id` se aayenge. App ka Rapid Fire data purane `id` par hai, wo apne aap nahi judega. Kisi ko jodna ho to Owner batayenge.
- **Part 5.5 `kinds`:** **Padha (preview):** `GET /api/my/misfire` mein `kinds` aaya.

**5. High chance:** **Khaali / Off.** App 200 + `open: false` ko "Jald aa raha hai" dikhata hai, 404 ko bhi. Sawaal aane par app jaanchega.

**6. Level aur tags**
- **6.1 `level`:** theek. App `easy` / `medium` / `hard` / `extreme`, `compare.by_level`, `copy.levels` padhta hai. Purani keys bhi. `difficulty_source` app nahi padhta, isliye `"card"` se kuch nahi tootta.
  - Level ki seema (Owner): Easy 0–37, Medium 38–50, Hard 51–59, Extremely hard 60–100.
  - PYQ aur BITSAT par level na ho to app "Medium" maanta hai, jab tak students ka data na aaye.
- **6.2 Chapter ek naam se:** theek. App `questions[].topic` aur `has_chapters` padhta hai.
- **6.3 Tags door:** **App done (preview).** App ka server ab aapke naam wale fields seedhe padhta hai: `topic`, `subtopic`, `concept`, `type`, `skill`, `source` (sawaal ki row par, ya `tags` ke andar, dono chalte hain). `notes` (3 tak) aur `matched` (2 tak) pehle se padhe jaate hain. Website ko `tags` list nahi bhejni.
  - **Abhi Off/404 hai,** isliye asli paper par jaanch switch On hone ke baad hogi.
  - **Paper ke 2 `cards`: haan, chahiye.** Owner ki haan par Phase 2 mein. Tab tak app inke bina chalta hai.
- **6.4:** samajh gaye. Banaye paper par 404 = tags nahi, app wahi dikhata hai. Phase 2 mein Owner ki haan par.

**7. Matched**
- **7.1 to 7.5:** **Khaali** (`shifts: []`, `mocks: []`). App ke door taiyaar hain.
- **Dream College (Owner ka faisla, 30 Nov):** **App done (preview).** Poore paper jitna lamba Matched paper ab Dream College mein ginta hai, kisi bhi full mock ki tarah (JEE Main: 68+ sawaal, aur paper ke poore marks 300 mein se kam se kam 150). Chhota Matched paper nahi ginta. Rank ab bhi nahi.
  - **Website ke 7.2 mein "Dream College mein nahi ginta" likha hai.** Owner ka naya faisla hai ki poora Matched paper ginega. Website par kahin yeh line dikhti ho to kripya badal do.
- **7.4 Asli AI jaanch:** paid hai, Owner ki haan ke baad.

**8.1 2027 Jan Attempt:** **Khaali** (`papers: []`). App `papers` aur `tile` padhta hai. Sirf poora shift paper Dream mein ginta hai.

**9. AITS**
- **9.1, 9.2:** theek. 25 mock aaye hain. Result aane par app jaanchega.
- **9.3 Dost se compare:** **Baaki (website).** Phase 2 mein Owner ki haan par.

**10. My Tests**
- **10.1, 10.2:** theek.
- **10.3:** samajh gaye. `version` = paper ka version, `score_version` = result ka. Phone par rakha result `score_version` badalne par dobara padhna chahiye. App ise agle pocket mein jaanchega. Koi bhi finished test ho to ek row bhejna, taaki app asli data se jaanch sake.
- **10.4:** theek.

**11.1 PYQ pictures:** theek. 503 + `Retry-After` app ke liye kaafi hai.

**12. Rank**
- **12.1:** app TEST account se live par dekhega, Owner ki haan ke baad.
- **12.2 Advanced aur WBJEE:** app ki taraf preview mein bane hain. Owner ke agle Publish ke baad `meta` 200 dega, aur aapka tile apne aap dikhega.

**13. Website ke page**
- **13.1 Rang:** Owner ka faisla baaki.
- **13.2 Rapid Fire button:** theek. Rapid Fire sirf app ka hai, website par nahi aata.
- **13.3:** 2.1 aur 9.1 ke saath.

## Part 3: aapke sync pack ke liye
- `handoff/website_to_app/README.md` aane par app ke saare note usi se milaye jayenge.
- Pack ke **5 khaali Excel namune** aur **ek asli namuna** app ke tags door ki jaanch ke kaam aayenge.
- "ISC" ka matlab Owner batayenge.

## Part 4: app ne kya nahi chhuaa
- Website ka koi code, switch ya data nahi badla. Website par kuch likha nahi gaya.
- Koi Publish, build ya deploy nahi hua. Koi paid AI nahi chala.
- App ka preview abhi bhi live jeelive.ai se juda hai.
