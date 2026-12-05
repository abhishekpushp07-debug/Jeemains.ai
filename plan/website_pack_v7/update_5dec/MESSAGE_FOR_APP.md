Website message to the app project (4 Dec 2026, night, after the website's publish). Paste this into the app job, with the folder
docs/app_reply_v7 from the website project (Save to GitHub first).

---

Website ka v7 pack: docs/app_reply_v7/WEBSITE_REPLY_V7.md (doors, fields, har galti ka code aur Hinglish sentence, timing, release
order), samples/ (34 asli JSON, isolated TEST data), screens/ (website ke phone aur laptop screens).

Website 4 Dec raat publish ho gayi. Live par aaj (4 Dec, 21:05 UTC) jaancha:
- Score 200 tags: GET /api/question-tags/{paper_id} Bloodline aur Wing Fire dono par 200 deta hai, 75 mein se 75 sawaalon par
  chheh chips: topic, subtopic, concept, type, skill, source (type aur skill aaj raat bhare gaye; `updated_at` aage badha hai, isliye
  apna cache isi `updated_at` se taaza kariye).

Aapko yeh chaar cheezein banani hain:
1. Score 200 (Bloodline, Wing Fire) tags: app abhi yeh door bulati hi nahi (live logs, 4 Dec: Score 200 ke liye ek bhi call nahi).
   Result / review / solution screen par GET /api/question-tags/{paper_id} bulaiye, wahi s200-… / s200w-… id jisse paper khula
   (attempt ka set_id), aur har sawaal ke neeche chips dikhaiye, bilkul AITS / High Chance ki tarah. Guide section 4.5.
2. Solution during a paper (sirf JEE Main; AITS, TEST copy, live/competition mein kabhi nahi). Owner ke niyam se publish ke saath
   sab students ke liye On; har paper par solution.offered padhiye (owner koi type khud Off kar sakta hai). Ek sawaal ka solution
   ek baar, 10 minute tak; khulte hi us sawaal ka jawab pakka, paper ki ghadi rukti hai. Saari timing website se: deadline +
   server_now. Auto-submit par {"auto": true} bhejiye; samay baaki ho to 409 not_yet_ended aata hai, ghadi us deadline par lagaiye.
   answer_locked aur solution_open ko "doosre device" wali conflict jaisa mat dikhaiye.
3. High Chance: chapter-wise, coverage ("48% list dekh li") aur Mere mocks. Sirf jab GET /api/high-chance/chapterwise/open ->
   open: true (live par "Sab students"). Random mock aur 75 tak pick bilkul waise hi hain.
4. Matched: wahi /matched doors aur aapki 2-minute wali pipeline. Naye fields: headline, har JEE sawaal par 4 tak matches, har match
   par question_key, rung, tag, score, locations. Niyam (5 Dec): real paper sirf 2027 (aur aage) ke attempt ke hote hain; 2025 aur
   2026 ke PYQ hamara database hain, isliye woh match ki jagah (locations mein section "PYQ") dikhte hain, kabhi real paper ki tarah
   nahi. App mein PYQ ko "real paper" ya shift ki list mein mat dikhaiye.

Kuch nahi badla aapke liye: login / PIN, attempts, answers, results, Rapid Fire aur baaki saare doors aur unke jawab waise hi hain.
Website par jaldi naye public SEO pages aayenge (jee-main/free-mock-tests, pyq, chapter-wise, bitsat, 2027, about); woh sirf website
ke hain, koi app door nahi badlega.

Naya build jaldi banaiye. Play Store se pehle 390 px, 340 px aur owner ke Android phone par jaanch kariye (TEST phones 9000004281,
9000004282). Jo build phone par khul kar jaancha na gaya ho, use sab students ke liye zaroori mat banaiye.
