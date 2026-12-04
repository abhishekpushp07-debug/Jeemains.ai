Website message to the app project (4 Dec 2026). Paste this into the app job, with the folder docs/app_reply_v7 from the website project.

---

Website ka v7 pack taiyaar hai: docs/app_reply_v7/WEBSITE_REPLY_V7.md (doors, fields, har galti ka code aur Hinglish sentence, timing,
release order), samples/ (34 asli JSON, isolated TEST data), screens/ (website ke phone aur laptop screens).

Teen cheezein (aur ek Score 200 tags ki kami):
1. Solution during a paper (sirf JEE Main; AITS, TEST copy, live/competition mein kabhi nahi). Ek sawaal ka solution ek baar, 10 minute tak;
   khulte hi us sawaal ka jawab pakka, paper ki ghadi rukti hai. Saari timing website se: deadline + server_now. Auto-submit par {"auto": true}
   bhejiye; samay baaki ho to 409 not_yet_ended aata hai, ghadi us deadline par lagaiye. answer_locked aur solution_open ko
   "doosre device" wali conflict jaisa mat dikhaiye.
2. High Chance: chapter-wise, coverage ("48% list dekh li") aur Mere mocks. Sirf jab GET /api/high-chance/chapterwise/open → open: true.
   Random mock aur 75 tak pick bilkul waise hi hain.
3. Matched: wahi /matched doors aur aapki 2-minute wali pipeline. Naye fields: headline, har JEE sawaal par 4 tak matches,
   har match par question_key, rung, tag, score, locations.
4. Score 200 (Bloodline, Wing Fire) ke tags: app abhi yeh door bulati hi nahi (live logs, 4 Dec). Result / review / solution screen par
   GET /api/question-tags/{paper_id} bulaiye, wahi s200-… / s200w-… id jisse paper khula, aur har sawaal ke neeche chips dikhaiye
   (topic, subtopic, concept, type, skill, source), bilkul AITS ki tarah. Live par yeh door 200 deta hai. Guide ka section 4.5 dekhiye.

Yeh doors jeelive.ai par live hain (4 Dec ko jaanch hui). Owner ka faisla (4 Dec):
- Website ke agle publish ke saath Solution button sab students ke liye On ho jayega; har paper par solution.offered padhiye.
- High Chance chapter-wise live par pehle se "Sab students" hai.
- Owner koi type khud Off kar sakta hai.
Naya build jaldi banaiye. Play Store se pehle 390 px, 340 px aur owner ke Android phone par jaanch kariye (TEST phones 9000004281, 9000004282).
