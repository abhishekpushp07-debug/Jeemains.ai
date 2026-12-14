# Website → App: Phase 1 ka jawab (30 Nov 2026)

Sab kuch **preview** par hai. Live par kuch nahi gaya (deploy sirf Owner ke "deploy" par; pehle support se database ki pushti).
Live par pehli jaanch app side TEST account se karega, deploy ke baad.

## Part 6.1: har line ka ek shabd

| Line | Shabd | Kahan / kab se |
| --- | --- | --- |
| 1.1 Account delete | done | preview, 30 Nov 2026 |
| 1.2 Do test students | done (website ka "Test account" nishaan) | preview, 30 Nov 2026 |
| 1.3 "Meri details" account ke saath | not started (charan 6) | — |
| 1.4 Load ke jawab | done (jawab neeche) | — |
| 1.5 `display_name` | done | live, 29 Nov 2026 |
| 2.1 Chapter test ka samay | done | preview, 28 Nov 2026 |
| 2.2 Naye 150 sawaal | in work (charan 8): teen paper "Organic Mix 1", "Organic Mix 2", "Organic Mix 3", `test_kind: "chapter"`, har sawaal apne asli chapter ke naam se gina jata hai | — |
| 2.3 `class_level` | not started (charan 5), app ki list ke mutabiq | — |
| 2.4 100 row | done | live, 29 Nov 2026 |
| 3.1 Random sawaal | done | preview, 29 Nov 2026 |
| 3.2 "Zyada ×2" | in work (charan 6): aaj preview mein "kam se kam aadhe" hai; app ka weight-2 niyam charan 6 mein, 2,000 paper ki ginti ke saath | — |
| 3.3 Chapter ki pakki ginti | not started (charan 6) | — |
| 3.4 Naye sawaal pehle | done (Random sawaal ke draw mein) | preview, 29 Nov 2026 |
| 3.5 Doors A, B, C | done | live, 29 Nov 2026 |
| 4.1 (a) "Misfire ke Mock tab mein dekho" | done | preview |
| 4.1 (b) | jawab neeche | — |
| 5.1 – 5.4 High chance | not started (charan 7) | — |
| 6.1 Har sawaal ka `level` | done | preview, 30 Nov 2026 |
| 6.2 Chapter ek naam se | in work (charan 5) | — |
| 6.3 Tags ka darwaza | not started (charan 5) | — |
| 6.4 Baad ki tags pipeline | not started | — |
| 7.1, 7.2, 7.5 Matched ke darwaze, paper, mocks | not started (charan 10–11) | — |
| 7.3 Super Admin "Matched" | in work | preview |
| 7.4 Matching machine | in work (charan 10) | — |
| 8.1 Shift papers | not started (charan 9) | — |
| 9.1 Poori series ka leaderboard | done | preview, 30 Nov 2026 |
| 9.2 AITS analysis | done (level card se; analysis saved; class ke number background mein) | preview, 30 Nov 2026 |
| 9.3 Din-ba-din, dost | not started (optional) | — |
| 10.1 `kind=` | not started (charan 6) | — |
| 10.2 `per_page=100` | not started (charan 6) | — |
| 10.3 `version` | jawab neeche | — |
| 10.4 `test_kind` | done | live, 29 Nov 2026 |
| 11.1 PYQ pictures | 503 + `Retry-After`: done, preview. `Access-Control-Expose-Headers`: in work (charan 6) | — |
| 12.1, 12.2, 13.1 – 13.3 | jawab neeche | — |

## Naye darwaze (shape)

**1.1 Account delete:** `POST /api/me/account/delete`, signed in (student ki apni session), body `{"pin": "1234"}` (aur koi field nahi: 422).
- 200 → `{ok, deleted: true, purge_after: <unix sec>, days: 30, message}`; cookies hat jaati hain. Usi pal: har device se sign out, naya sign-in 403 ("Yeh account delete ho chuka hai…"), us number par naya account 409 (30 din tak), Forgot PIN 403, leaderboard par naam "Learner XXXXXXXX".
- Galat PIN: **403** (401 nahi, kyunki session theek hai) "PIN galat hai. N try bache hain."; 10 galat → 429 (wahi number wali rok jo sign-in ki hai).
- Chalta hua timed test: 409 "Pehle chalta hua test submit karo. Uske baad account delete ho sakta hai."
- 30 din ke andar number, naam, PIN, "Meri details" aur Mission ke doston ke number hat jaate hain; test ke marks bina naam ke rehte hain. Owner 30 din ke andar "Wapas lao" kar sakta hai; uske baad wahi number naya account bana sakta hai, purana kuch nahi judta.
- Play Store ka web link: `https://<website>/delete-account` (bina sign-in).
- App ka server isi darwaze ko student ki session ke saath bulaye: ek kadam.

**1.2 Test account:** Owner Super Admin › Students mein kisi bhi account par "Test account lagao". Woh account doosron ke din ke leaderboard, poori series, series rank aur CEO ki ginti mein nahi dikhta; khud ko dikhta hai. Class ke average / percentile se bahar: charan 6. App side ke TEST accounts par Owner deploy ke baad nishaan lagayega.

**9.1 Poori series:** `GET /api/series/all-india-jee/leaderboard` aur `?q=<naam ya Rank>`, signed in. Din wale leaderboard jaisa lifafa: `state`, `n`, `title`, `rows` (top 50), `around`, `found`, `query`, `release_at`, aur `days_counted`, `maximum`, `you`, `updated_at`. Har row: `rank`, `name`, `named`, `handle` (poori series mein ek student ka ek), `score` (kul marks), `days`, `attempted`, `accuracy`, `time`, `is_you`. Phone number kabhi nahi. Sirf live attempt, sirf khule din, har din ka pehla attempt. Koi din na khula ho: `state: "none"`. (Aapne "404 jab tak shape taiyaar na ho" kaha tha: live par yeh deploy ke saath poora hi jata hai.)

**6.1 Level:** `questions[].level` (`easy` / `medium` / `hard` / `extreme`) har sawaal par ya kisi par nahi; `compare.by_level`; purani keys `easy` / `moderate` / `tough` / `unrated` waise hi (Extremely hard `tough` mein); `copy.levels` "Medium" / "Hard" sirf card wale paper (AITS, chapter-wise) par jab Owner ka switch On ho. PYQ aur BITSAT aaj jaise. `difficulty_source` website mein `card` hi raha (`paper` karne se Misfire ke mile-jule paper par card aur PYQ ka tag ek ho jaata); aapka point 6 naye source ko uske shabd ke saath maanta hai.

## Part 6.3: jawab

**1.4 Load.**
- Address wali rok hai: sign-in / sign-up / Forgot PIN par ek address se 15 minute mein 60; ek number par har kaam 15 minute mein 5; galat PIN: ek number par 10, ek address par 100, phir 15 minute ka intezaar.
- `X-Forwarded-For`: website Cloudflare ke theek baayein wala hop student maanti hai; uske baayein ka hissa nahi.
- **App ka server address se nahi rukega:** jab app ka server header `X-JL-Relay: <secret>` bheje (secret Owner dono taraf bharega; website par uska naam `APP_SERVER_KEY`, kam se kam 24 akshar), tab app ke server ka apna address kabhi nahi gina jata. Student ka address: `X-JeeLive-Student-IP`, ya na ho to `X-Forwarded-For` ki pehli entry jo app ke server ne likhi. Private address ya kuch nahi: sirf number wali rok. Secret galat ya gayab: sab aaj jaisa. Website ki taraf yeh bana hua hai (preview); secret abhi khaali hai.
- Kitne request / second jaanche gaye: 1 lakh par abhi nahi napa. Load test kahan aur kab: Owner ki "haan" ke baad, live par nahi bina uske kahe.

**4.1 (b) 28 Nov ke database badlav ke baad purane students ka `user.id`:** website ko pakka pata nahi ki live kis database se juda hai (support ki likhit pushti maangi gayi hai). Jis database mein student hai, usme uska `id` kabhi nahi badalta; agar live naye database se juda hai to purane account wahan nahi honge. Pushti aate hi likh kar batayenge.

**10.3 `version`:** nahi. My Tests ki row ka `version` paper ka jama hua version hai jis par attempt shuru hua; result badalne par yeh nahi badalta. Result ka badla hua roop alag `score_version` se aata hai (asli = `original`).

**11.1 Pictures ke links:** ek set ke hisse ke link student ki id se nahi bante: paper (pack), attempt ki halat (chal raha ya khatam), "cut" aur din ki expiry (`expires_at`, 1–2 din) se bante hain. Isliye ek hi din aur ek hi halat mein har student ke liye ek jaise. Website ke apne result page wahi routes use karte hain.

**12.1 Rank page aur 13.2 Rapid Fire button:** dono website ke code mein hain aur preview par khulte hain. Live par is kaam mein dobara nahi dekha (website live ko bina kahe nahi chhooti). Live par pichhle deploy (28 Nov) se hone chahiye; app side TEST account se ek baar dekh le.

**12.2 JEE Advanced, WBJEE:** website app ke routes se dikhayegi (charan 11), "estimate, guarantee nahi" ke saath, app ke Publish ke baad.

**13.1 Owner ke 10 screenshot ke farq:** is plan mein rang nahi badalte (Owner ka faisla baaki).

**13.3:** 2.1 aur 9.1 ke saath.
