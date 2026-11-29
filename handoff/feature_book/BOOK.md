# JEELIVE.AI — Student Choice, Matched, Misfire, Rapid Fire and one account: the website hand-off

For the JE Live website agent and the JE Live super admin. Written by the app side on 30 Nov 2026. Version 8.

The app side's final hand-off to jeelive.ai. The app's two new features, Student Choice and Matched: what a student sees, what the website has to build, what the super admin does after every JEE Main shift, every field, every limit, every sentence on screen. Then the three things that keep the website and the app one: Misfire (with Offline Misfire and the website's Misfire Mock, new in version 5), Rapid Fire in a browser, and one account. Then how the two sides work together: every door of the website the app uses, and how a change to one is agreed. And what has not been checked yet. Version 6 added JEE Main · 2027 Jan Attempt, every shift as its own mock (Part 8). New in version 7: question tags (Part 9): a question is tagged once and every paper that carries it shows the tags, with no app update for a new tag.

# Part 0 — Read this first

### Owner ke liye (short)

- Yeh **website ko dene wala hand-off, version 8** hai (30 Nov 2026). Version 7 ki saari baatein isme hain; **naya kya hai**, woh theek neeche ke box mein hai.
- **Naya (30 Nov), version 8:** chaar naye Part. **High chance** (Part 10: JEE Main page par har subject ke 100 important sawaal aur unke random mock), **Random sawaal, Zyada ×2 aur chapter ki apni ginti** (Part 11), **chaar levels aur tags pipeline** (Part 12), aur **Rank mein JEE Advanced + WBJEE, Matched ke Mocks, My Tests ke sections, Rapid Fire ka "PEN DOWN"** (Part 13). Website ko kya banana hai, har Part ke "Status" table mein likha hai.
- **Naya (29 Nov): sawaalon ke tags** (Part 9). Super admin ka AI ek sawaal ko ek baar tag karega (topic, type, NCERT ki line, JEE Main mein aaya ya nahi…); woh sawaal jis bhi paper mein ho (AITS, chapter-wise, Student Choice, Misfire Mock), uske Analysis aur Solutions mein wahi tags dikhenge. Phone sirf 5 "shapes" jaanta hai; naya tag bina app update ke dikhega. Website ko **ek naya door** banana hai aur chapter-wise papers ke Analysis mein level aur chapter bhejna hai (Part 9.3, 9.4). App mein bana hua hai aur students ke liye **band** hai, jab tak ek TEST paper live par check na ho.
- **Naya (29 Nov): JEE Main · 2027 Jan Attempt** (Part 8). Home par COMEDK ki jagah "2027 JAN ATTEMPT" tile; har shift (20–24 aur 28 Jan, din mein do) ka paper apna mock: pehle memory based, phir NTA official. Har paper ka apna All India rank aur Rank Card. Website ko **ek list door** aur papers banane hain (Part 8.3–8.6); dates, tile ke words aur expected rank app ke server par hain. Matched ke liye do nayi baatein: `test_kind` "matched", aur wahi shift ids (Part 8.8).
- **Production:** is book ke bante waqt wahan koi banawati (sample) shift nahi mila.
- Isme chheh cheezein hain: **Student Choice** (Part 1), **Matched** (Part 2), **Misfire** (Part 4: website ka hi, app sirf dikhata hai), **browser wala Rapid Fire** (Part 5: app ka, website sirf link lagati hai), **ek hi account** (Part 6: website ya app, kahin bhi sign up karo, dono jagah wahi phone + PIN chalta hai; yeh pehle se aisa hi hai), aur **saath kaam karne ke niyam** (Part 7, naya: app website ke kaun-kaun se darwaze use karta hai, aur website koi darwaza badalne se pehle kya kare, taaki students ke phone mein app kabhi na toote).
- **Student Choice aaj chalta hai**: student chapters tick karta hai (naam likh kar dhoondh bhi sakta hai) aur har chune chapter ka poora test deta hai. Sawaal JEE Main ke chapter-wise sawaal hi hain; alag bank nahi hai.
- **Naya rang (26 Nov):** Student Choice ke upar ka card result page jaisa gehra laal, aur Physics / Chemistry / Maths ke chamakte rangeen tabs (laal, amber, teal). Neeche ke cards safed hi hain. Banaye paper ke subject-wise minute ab hamesha total ke barabar judte hain.
- **Sawaal khud chunna aur random mock abhi band hain** ("Jald aa raha hai"). Website teen darwaze banayegi (Part 1.6), tab yeh dono app update ke bina khul jayenge.
- **Time ka ratio** (25 Maths = 80 min, 25 Physics = 60 min, 25 Chemistry = 40 min) banaye hue paper par lagega. Poore chapter test abhi 60 min ke hi hain; unka time sirf website badal sakti hai. Aapka faisla (26 Nov): unhe bhi yahi ratio, par **zyada se zyada 3 ghante** (Part 1.8).
- **Dream College meter**: chapter test aur Student Choice paper kabhi nahi ginte, chahe kitne bhi lambe hon.
- **Matched**: app taiyaar hai. Super admin har shift ke baad matched sawaal daalega aur unka ek asli paper banayega. Home ka Matched card **pehla asli shift publish hote hi, usi din** aa jayega; AITS ke bache dinon mein All India series us card ke theek neeche ek bar ban jaati hai. (Koi shift na ho to bhi 28 Jan 2027 se card aa jayega.)
- **Misfire**: website aur app ka Misfire ek hi hai (website ka). Website agent ko Part 4.4 ki 6 baatein check karni hain. All India Rapid ka "Misfires" tab Rapid Fire ka apna hai, alag.
- **Naya (28 Nov): Offline Misfire** (Part 4.7). Misfire ka "Mock" tab ab "Offline Misfire" hai: apni galtiyon ka mock phone par, bina internet bhi (phone par rakhe papers se). Yeh website ka paper kabhi nahi banta; sahi jawab internet aate hi website par "Samajh gaya" ho jaate hain. **Website ko kuch nahi banana.**
- **Naya (28 Nov): website wala Misfire Mock** (Part 4.8). App mein bana hua hai, par **band** hai: jab tak website door A mein `"misfire": true` nahi bhejti, students ko kuch nahi dikhega. Website ko paper banana hai (door C, `mode: "misfire"`), list aur result mein "Samajh gaya" ki ginti deni hai: Part 4.8 ki baatein.
- **Rapid Fire browser mein**: app ke server par chalta hai; website ko sirf "Rapid Fire" button / link lagana hai, code nahi lena (Part 5). **27 Nov ko mila:** production mein iske icons khaali dibbe dikh rahe hain (icon ki file Publish ke saath gayi hi nahi thi). Preview par theek kar diya gaya tha; yeh 28 Nov ke Publish ke saath gaya. Production mein aaj kya dikhta hai, woh Part 0.2 mein hai (book bante waqt padha gaya).
- **Students tak kab:** 26 Nov ke Publish (14:40 UTC) mein version 3 tak ka saara kaam server par pahunch gaya (pehli shift wala rule, AITS bar, 3 ghante wala sentence, naya rang, 26 Nov wala browser Rapid Fire). Aapka agla Publish 28 Nov ko hua: Offline Misfire ke banne ke baad, website wale Misfire Mock se pehle. Production mein aaj kya hai, woh is book ke bante waqt padha jaata hai (Part 0.2). Screens phone mein tabhi badalti hain jab naya app build install ho. Website wale Misfire Mock ka switch (door A ka `misfire`) agle Publish ke saath jayega.
- Website agent ko yeh PDF (ya saath ki `BOOK.md`) dena hai. Super admin ke kaam ke hisse: Part 1.11, Part 2.8, Part 2.9 aur Part 6.5.

### New in version 8 (30 Nov 2026): all that a reader of version 7 needs

1. **High chance questions** (Part 10): three doors for the JEE Main page's 100 important questions a subject and their random mock (3–75 questions, equal by subject, the owner's time rule, no Dream College). The app shows "Jald aa raha hai" until the website's doors answer.
2. **Random sawaal, Zyada ×2 and a chapter's own count** (Part 11): one word and one mode more in Student Choice's doors A and C.
3. **The four levels and the tags pipeline** (Part 12): Easy 0–37, Medium 38–50, Hard 51–59, Extremely hard 60–100, decided by the website; what to send for chapter-wise tests, Student Choice and the AITS → Matched chain.
4. **Part 13:** Rank's JEE Advanced and WBJEE (nothing to compute; routes to call), Matched's Mocks tab (send `mocks`; 75 at most, 25 a subject), `test_kind` on every My Tests row, Rapid Fire's new start words, and the owner's decision on chapter questions.

### New in version 7 (29 Nov 2026): all that a reader of version 6 needs

1. **Question tags** (Part 9, new). The super admin's AI tags a question once; every paper that carries it shows the tags in its Analysis and Solutions, in five shapes the app already has (chip, table, highlight card, note, the JEE Main question it matched). **The website builds one new door** (Part 9.4, with the JSON) **and sends level and chapter in the analysis of every paper** (Part 9.3). Which tags exist can change later with no app update. Built, and switched off for students until one TEST paper is checked on live.
2. **Two optional lines on the 2027 Jan Attempt screen** (Parts 8.3 and 9.7): `note` on a paper's row, `notice` at the top level. **Matched:** every item carries `n` (Part 9.7).
3. **"July 2027" replaces "June 2027":** no app update is sent before July 2027.
4. Rules 31 and 32 are new in Part 0.4. Part 7.5 names the new door. Everything else says what version 6 said.

### New in version 6 (29 Nov 2026)

1. **JEE Main · 2027 Jan Attempt** (Part 8, new). Every JEE Main shift of 20–24 and 28 Jan 2027 as its own mock: a Home tile in COMEDK's place, a screen of the 12 shifts, each shift's paper (memory based, then NTA official) with its own All India rank and a Rank Card. **The website builds one list door and the papers** (Part 8.3 to 8.6, with the JSON); the dates, the tile's words and the expected JEE Main rank live on the app's server. From 1 March 2027 the same tile carries the April session.
2. **Matched: two new points** (Part 8.8): `test_kind` exactly `"matched"` on its paper, attempt, result and My Tests rows (a Matched paper never counts in the Dream College meter); and the 2027 Jan Attempt uses the same shift ids. Before the first real shift: one rehearsal shift with the card switched off.
3. Rules 29 and 30 are new in Part 0.4. Parts 7.2 and 7.5 name the new door. Everything else says what version 5 said.

### New in version 5 (28 Nov 2026)

1. **Offline Misfire** (Part 4.7, new). Misfire's "Mock" tab is now "Offline Misfire": a mock of the student's own Misfire questions on the phone, also with no internet, from the papers the phone keeps. It is never a paper on the website. A right answer becomes "Samajh gaya" through the website's own Misfire doors when the line is back. **Nothing for the website to build**; three things to keep as they are.
2. **The Misfire Mock made by the website** (Part 4.8, new). Built in the app and **shut** until door A says `"misfire": true`. The website makes the paper with door C (`mode: "misfire"`), lists every one with `GET /my/misfire/mocks`, and says in its result how many questions went to "Samajh gaya". The website and the app agreed every door, answer and sentence on 28 Nov 2026; Part 4.8 has them all, with the JSON.
3. Rules 27 and 28 are new in Part 0.4. Part 7.2 and Part 7.5 name the Misfire Mock's doors.
4. The owner published again on 28 Nov 2026, after Offline Misfire was built and before the Misfire Mock was (Part 0.2). Everything else says what version 4 said.

### New in version 4 (27 Nov 2026)

1. **Where things stand has changed** (Part 0.2). The owner published on 26 Nov 2026 (live at 14:40 UTC): the app's server in production now has everything of version 3. What is still only on the preview is said there, row by row.
2. **Rapid Fire in a browser** (Part 5.2). In production its icons are empty boxes: the icon font never reached production. Found on 27 Nov 2026 and mended on the preview; students get it with the owner's next Publish. The same new copy rests its decoration and its celebrations on a slow device. **Nothing for the website to do.**
3. **Part 7 is new: working together.** Every door of the website the app uses (66, checked against the app's code when this book is built), how the app's server reaches the website, **what the website must not change without telling the app side**, how a change is agreed, and the doors the app already asks for (among them the whole-series leaderboard of the All India series).
4. **Two more rules in Part 0.4** (25 and 26): never a redirect or an HTML page on an API door; tell the app side before a door changes.
5. **A made-up sample is never shown outside the app's own workspace** (Part 2.12). Before, this was only a rule for people; since 27 Nov 2026 the app's server keeps it by itself.
6. Parts 1, 4 and 6 say what they said in version 3. In Part 2 only the lines about production and about the samples changed.

## 0.1 What is in this hand-off

Two new features, three things the website must know so that the website and the app stay one, and (new in version 4) how the two sides work together:

**Student Choice** (Home's fourth tile, marked NEW). The student goes through the JEE Main chapter-wise questions his own way.

- **Today:** tick chapters in Physics, Chemistry and Maths (a search box finds any chapter by name), then take each ticked chapter's whole test, one after another.
- **Later, when the website can make such papers:** see the ticked chapters' questions **without options**, tick the ones wanted and get **one paper** made of them (75 questions at most); or ask for a **random mock** of N questions.

**Matched.** After every JEE Main shift, the questions of that shift that matched JE Live's own questions are shown side by side: the JEE Main question, and under it the question of ours it matched. Open to everyone, signed in or not. A signed-in student attempts all of ours in one **real paper** ("Attempt all matched"); a person without an account is asked to sign up first. On Home, the All India series card gives its place to the Matched card as soon as the first shift is published; for its remaining days the series is a bar right under that card.

**Misfire** (Part 4). Every wrong or left question of a finished paper, to be solved again. **It is the website's own**; the app shows it as it comes. The website agent checks six points so the two stay the same. New in version 5: **Offline Misfire** (Part 4.7), the phone's own practice mock of those questions, also without internet; and the **Misfire Mock** (Part 4.8), the website's paper of them, built in the app and waiting for the website's switch.

**Rapid Fire in a browser** (Part 5). The app's game also runs in any browser from the app's own server. **It is the app's**; the website only links to it.

**One account** (Part 6). Signing up or signing in, in the app or on the website, is the same account: the website's. **It already works so**; the website keeps its sign-in doors and its student ids as they are.

**Working together** (Part 7). Every door of the website the app uses, how the app's server reaches the website, and how a change to a door is agreed. An app in a student's phone cannot be changed without a new build, so the website must know what the app reads.

## 0.2 Where things stand on 30 Nov 2026

| What | State | Waits for |
| --- | --- | --- |
| Student Choice: Home tile, first screen, chapter list, chapter search, the ticked chapters' whole tests | **Works.** The app's server in production has it since 26 Nov 2026 (the screens: see the note under this table) | nothing |
| Student Choice: a chapter's questions without options, one paper of ticked questions | Built in the app, **closed** (shown under "Jald aa raha hai") | the website: doors A, B and C (Part 1.6) |
| Student Choice: random mock | Built in the app, **closed** | the website: doors A and C |
| Whole chapter tests timed by the 80 / 60 / 40 ratio, three hours at most | **Not true yet**: every chapter test has 60 minutes | the website: new minutes on 81 sets (Part 1.8) |
| Dream College meter never counts a chapter test or a Student Choice paper | **Works** in the app | the website: `test_kind` "choice" on made papers (Part 1.9) |
| Matched: public pages, sign-up sheet, the way back after sign-in, Home card, sign-in bar, the JEE question under ours | **Built.** In production the list is **empty** and the card is **off** | the website and the super admin: the admin page, the real paper, two public doors (Part 2.4) |
| Matched card on Home and the bar on the sign-in screen | **Off in production:** no shift is published. They come on by themselves **when the first shift is published**, and on **28 Jan 2027** (India time) at the latest | the first published shift (Part 2.6) |
| The first-shift rule of the card, and the All India bar under the Matched card | **In production's server since the Publish of 26 Nov 2026** (live at 14:40 UTC). The bar is a screen: a phone shows it with an app build made after that Publish | new app builds (whether one was made was not checked by the app side) |
| Student Choice's new colours (dark-red top cards, glossy subject tabs) and a made paper's subject minutes that add up to its time | **Published on 26 Nov 2026** (Part 1.2). Screens: with an app build made after that Publish | new app builds |
| Misfire | **Works:** the app shows the website's own Misfire, plus paper-wise tabs | the website: the checks of Part 4.4 |
| Offline Misfire: the phone's own practice mock of Misfire questions, also with no internet | **Built and checked on the preview on 28 Nov 2026**, and in the owner's Publish of that day. Screens: with an app build made after it | nothing from the website (Part 4.7) |
| Misfire Mock made by the website | **Built on the preview on 28 Nov 2026, shut:** no student sees it while door A does not say `"misfire": true`. The app's side of the switch reaches production with the owner's next Publish | the website: Part 4.8 |
| Rapid Fire in a browser (`…/api/arena` on the app's server) | **Works** in production, from the newest copy (built on 27 Nov 2026). Its icons are drawn in production | nothing; the website: a link (Part 5.3) |
| A made-up sample is never shown outside the app's own workspace | **Built on 27 Nov 2026** (Part 2.12); in the owner's Publish of 28 Nov 2026 | nothing |
| One account for the website and the app | **Works:** the app signs up and signs in only through the website's own doors | nothing new; the website keeps those doors (Part 6.3) |
| The website's doors the app uses (Part 7) | **Listed and checked against the app's code** when this book is built | the website: read Part 7.4 before changing one |
| JEE Main · 2027 Jan Attempt: Home tile, the screen of 12 shifts, the cards, the Rank Card (Part 8) | **Built and checked on the preview on 29 Nov 2026** (made-up sample shifts there only). Reaches students with the owner's Publish and the store build | the website: the list door and the papers (Part 8.3 to 8.6) |
| Matched: `test_kind` "matched", the same shift ids (Part 8.8) | **Built in the app** on 29 Nov 2026 | the website: Part 8.8 |



"In production" here means: the app's own server in production answers these addresses (checked on 30 Nov 2026, Part 3.7). The owner published on 26 Nov 2026 (live at 14:40 UTC; the one before at 05:33 UTC the same day), with everything of version 3 of this book, and again on 28 Nov 2026, after Offline Misfire (Part 4.7) was built and before the Misfire Mock (Part 4.8) was. What production answers today is read when this book is built (the rows above and Part 3.7). The Misfire Mock's switch on the app's server reaches production with the next Publish. **Screens reach a student only with a build:** a phone keeps the screens of the build installed on it until a newer build is installed. Whether an app build was made after that Publish was not checked by the app side.

## 0.3 Who does what

| Who | Student Choice | Matched |
| --- | --- | --- |
| **The website agent** (builds jeelive.ai) | Three doors: A the switch, B a chapter's questions without options, C make the paper (Part 1.6). New minutes on the chapter-wise sets (Part 1.8). `test_kind` on results and on the My Tests list (Part 1.9) | The super admin's "Matched" page (2.4a). One real paper per shift (2.4b). Two public read doors (2.4c) |
| **The super admin** (runs jeelive.ai) | Nothing new today. Publishing or hiding a chapter-wise test changes Student Choice within a few minutes (Part 1.11). Later: the switch of door A | After every JEE Main shift: enter the matched questions, check them, make the paper, publish (Part 2.8). Publishing the first shift is what puts Matched on Home; the card also has a switch |
| **The app side** | Built; the app's server is deployed (the screens: Part 0.2). Follows the website by itself: no new app build when a door opens | Built; the app's server is deployed (the first-shift rule: in production since the Publish of 26 Nov 2026; the All India bar: with app builds made after it, Part 0.2). Copies the website's shifts every 2 minutes: no new app build when shifts arrive |
| **The owner** | Decides the open points of Part 3.8 | Decides the open points of Part 3.8 |

| Who | Misfire (Part 4) | Rapid Fire in a browser (Part 5) | One account (Part 6) |
| --- | --- | --- | --- |
| **The website agent** | The six checks of Part 4.4; tells the app side the `kind` of Student Choice and Matched papers. Offline Misfire: nothing to build (Part 4.7). The Misfire Mock: Part 4.8, then the switch | A "Rapid Fire" button / link. Nothing else: never a copy of its code | Keeps the sign-in doors, their fields and every student's `id` as they are (Part 6.3) |
| **The super admin** | Nothing | Nothing | Deletes a website account by hand when the app's owner panel lists a request (Part 6.5) |
| **The app side** | Shows the website's Misfire. Its one practice of its own is Offline Misfire, on the phone, never a website paper (Part 4.7). The Misfire Mock is built and waits for the switch (Part 4.8) | Owns it; builds the browser copy again after screen changes | Uses only the website's accounts |
| **The owner** | — | Publishes the app | — |

**Working together (Part 7).** The website agent reads Part 7.4 before changing a door that Part 7.2 lists, and tells the app side first when the change is not a free one. The app side keeps the list true: the build of this book checks it against the app's code.

## 0.4 Thirty-two things nobody must get wrong

1. **Student Choice has no question bank of its own.** Its questions ARE the JEE Main chapter-wise questions. A chapter in Student Choice is a chapter-wise test of the website, under that test's own id. Do not build a second bank.
2. **A question listed for choosing never carries its options, its answer or its solution** (door B). Options appear only inside the paper.
3. **A made paper has at most 75 questions. Never 90.**
4. **Marking: right +4, wrong −1, left 0.**
5. **Time comes from the subjects:** every Mathematics question brings 3.2 minutes, Physics 2.4, Chemistry 1.6; the sum is rounded **up** to a whole minute (25 Maths = 80 min, 25 Physics = 60, 25 Chemistry = 40; 25 + 25 + 25 = 180). **A whole chapter test** follows the same ratio and is **never longer than 180 minutes** (Part 1.8); a made paper is not cut.
6. **The same `request_key` must give the same paper** (door C). A retry never makes a second paper.
7. **`test_kind` is exactly `"choice"`** on a made paper and on its result. The Dream College meter decides by it.
8. **A random mock is split exactly as Part 1.6 says** (equally; one or two left over go to Physics, then Chemistry). The app shows that split and its time to the student before the paper exists.
9. **Door A answers 200 (open) or 404 (closed). Never 401 or 403 to a signed-in student, never 5xx.** A 5xx there takes the whole of Student Choice down for every student until it stops.
10. **An answer is either plain JSON or the website's envelope `{ "data": …, "error": null, "meta": { "api_version": … } }`.** An envelope without `meta` is not opened, and the answer is then read as empty.
11. **Matched: never delete a published shift.** Take it back; publish it again to bring it back.
12. **Matched: `updated_at` changes on every edit, and the list and the shift's own document carry the same number.** Otherwise a correction never reaches the app, or the app's server reads that shift again and again.
13. **Pictures.** In a Matched shift: plain https links that open without sign-in and never expire. In door B: https links that open without cookies for at least 24 hours.
14. **Matched: the button "Attempt all matched" appears only when the shift has `paper_id` AND at least one of ours has `question_id`** (that question's id inside the paper).
15. **The Matched paper is marked +4 / −1** (the card on the shift says so and counts its marks as questions × 4), and timed by the rule of point 5.
16. **Subjects are written exactly `Physics`, `Chemistry`, `Mathematics`.** Anything else is shown without a subject and cannot be filtered.
17. **Every option of a question must have words, or none of its options is shown.** One missing option would move the letters.
18. **Samples stay on the preview.** Made-up shifts and made-up chapters are for the owner's eyes there only. Never write them into production. (Since 27 Nov 2026 the app's server also keeps this by itself: outside its own workspace it never shows one, Part 2.12.)
19. **The fields of the chapter-wise catalogue listed in Part 1.5 are in use.** Do not rename or drop one without telling the app side.
20. **The first real run is on a test setup.** The first door answered and the first shift published are the first true end-to-end runs: tell the app side before students see them.
21. **Misfire is the website's.** Nobody builds a second Misfire. Keep the `/my/misfire…` answers and the item id `<attempt id>:<question id>` as they are (Part 4).
22. **Rapid Fire is the app's.** The website links to `…/api/arena` and never copies Rapid Fire's code, cards or data (Part 5).
23. **One account.** An account made in the app IS a website account. Never a second user list; never a second account for one phone number (Part 6).
24. **A student's `id` never changes**, not on a PIN change, not ever: the app's coins, friends and ranks hang on it (Part 6.3).
25. **An API door never answers with a redirect or an HTML page.** The app's server does not follow a redirect, and an HTML page is never shown to a student. Trouble is said as JSON: a status, `error.message` in plain words, `Retry-After` when there is one (Part 7.3).
26. **Tell the app side before a door of Part 7.2 changes.** A new field is always safe. A renamed or removed field, another address or method, or another meaning of a status is not: phones keep old app builds for months (Part 7.4).
27. **Offline Misfire is the phone's; the Misfire Mock is the website's.** An Offline Misfire mock is never a set, an attempt or a result on the website (Part 4.7). A Misfire Mock always is one, with `test_kind` exactly `"misfire"` (Part 4.8). Neither may make a second Misfire item for a question that already has one.
28. **`"misfire": true` in door A only when all of Part 4.8 is ready.** The app opens Misfire's "Mock" tab on every phone within about 2 minutes of reading it.
29. **A published shift paper's questions never change** (Part 8.5). More questions, or NTA's official paper, is a new paper with a new `set_id`; a key correction re-scores the same paper. Nothing is deleted.
30. **`test_kind` is exactly `"shift"` on a 2027 Jan Attempt paper and `"matched"` on a Matched paper**, on the paper's page, the attempt, the result and My Tests rows. The Dream College meter and the My Tests label decide by it (Parts 8.4 and 8.8).
31. **Tags are kept on the question, not on a paper** (Part 9). One question, one set of tags, given by every paper that carries it. Send only what students may read: a paper's tags are open to anyone once listed, so for a paper that still gives a rank they are listed only after its result is released.
32. **Add, never change.** A door or a field keeps its name and shape; new information is a new field or a new door (Part 9.6). Phones get no app update before July 2027.

## 0.5 How to read this book

- **Website agent:** Part 1.5 to 1.9 and 1.13 (Student Choice), Part 2.3 to 2.7 and 2.11 (Matched), **all of Parts 4, 5, 6, 7, 8 and 9** (Misfire, Rapid Fire in a browser, one account, working together, the 2027 Jan Attempt, question tags), then Part 3 as a reference. The JSON in the grey boxes is also in the `examples` folder of the download; every example in it was run through the app server's own code when this book was built.
- **Super admin:** Part 0, Part 1.2 (what students see), Part 1.11, Part 2.2, above all **Part 2.8 (what to do after every shift)** and **Part 2.9 (mistakes and what the student would see)**, Part 6.5 (deleting an account), and **Part 8.9 (2027 Jan Attempt: what to do after every shift)**.
- **Pictures** are from the app's web preview, at a phone's size, taken on 26 Nov 2026. The Matched pictures show three **made-up sample shifts** that exist on the preview only. The pictures of question picking and the random mock (Part 1.7) show **made-up questions marked "(Sample)"**, with the browser answering in place of the website's doors that do not exist yet.

## 0.6 Words used in this book

| Word | Meaning |
| --- | --- |
| the website | jeelive.ai and its API (`https://jeelive.ai/api/…`), where papers, attempts, results and accounts live |
| the app | the JE Live phone app |
| the app's server | the app's own small server (`…/api/…` of the app). It passes the student's requests on to the website and adds a few read-only pages of its own (the chapters of Student Choice, the Matched pages, the switches) |
| a door | one address (endpoint) of the website's API |
| a set, a paper | one test on the website. A chapter-wise test is a set whose `test_kind` is `chapter` |
| an attempt | one student's go at a paper: started, saved, submitted, marked |
| the catalogue | the website's list of an exam's tests: `GET /api/exam-navigation/jee-main/catalogue` |
| a shift | one sitting of JEE Main: a day and a shift number. Its id is written `2027-01-25-s1` |
| ours | a question of JE Live's own (from the All India series, the chapter-wise tests and so on) that a JEE Main question matched |
| the envelope | the website's usual wrapper round an answer: `{ "data": …, "error": null, "meta": { "api_version": "1" } }` |
| to tick | to choose a chapter or a question by tapping it |
| the ratio | the owner's time rule: 25 Maths = 80 minutes, 25 Physics = 60, 25 Chemistry = 40 |
| Offline Misfire | the app's practice mock of a student's own Misfire questions, kept on the phone; also with no internet (Part 4.7) |
| a Misfire Mock | a paper the website makes of a student's own open Misfire questions, `test_kind` `"misfire"` (Part 4.8) |
| a new build | a new version of the app that students must install. Everything in this book is made so that the website's future work needs **no** new build. The app side's own changes (Part 0.2) do need the owner's Publish, and the screens need new builds |

# Part 1 — Student Choice

## 1.1 What it is, and what the owner decided

Student Choice is **another way to reach the JEE Main chapter-wise questions the website already has**. In the owner's words: the questions come from the JEE Main chapter-wise bank, not from anywhere else; Student Choice is "only navigation and choices".

| Decision of the owner | Date | Where it shows |
| --- | --- | --- |
| The questions are the JEE Main chapter-wise questions. No separate bank. A chapter = a chapter-wise test, under that test's own id | 26 Nov 2026 | Part 1.5 |
| Until the website can make a paper: **"Abhi chapter tests, baad mein sawaal chunna"** (chapter tests now, question picking later) | 26 Nov 2026 | Part 1.2 and 1.7 |
| A made paper has **at most 75 questions** (not 90) | 26 Nov 2026 | Part 1.4 |
| Marking **+4 / −1**; the list for choosing shows **only the question, never its options** | 26 Nov 2026 | Part 1.4 and 1.6 |
| Time: **80 minutes for 25 Maths questions, 60 for 25 Physics, 40 for 25 Chemistry**. "Isi ratio me time dena. Bata bhi dena" (give time in this ratio, and tell the student) | 26 Nov 2026 | Part 1.4; the app shows the rule on Student Choice's first screen |
| A large Student Choice paper (68 questions or more) counts for the Dream College meter: **"Nahi, kabhi nahi"** (never) | 26 Nov 2026 | Part 1.9 |
| A search box so that a student finds any chapter by name in seconds | 26 Nov 2026 | Part 1.3 |
| Whole chapter tests follow the 80 / 60 / 40 ratio too, **once the website allows changing their time** | 26 Nov 2026 | Part 1.8: a change on the website, not done yet |
| Colour at the top only: the top card of each Student Choice screen **dark red like the result page's score card**, the subjects as **glossy tabs** (Physics red, Chemistry amber, Maths teal); the cards below stay white | 26 Nov 2026 | Part 1.2 |

What Student Choice must never do: make up an attempt, a result or a paper on the phone. Every test a student takes from Student Choice is a real paper of the website, with the website's own player, deadline, result, analysis and solutions.

## 1.2 What a student gets today, screen by screen

- Picture `shots/s01_home_tile.jpg`: 1. Home: the STUDENT CHOICE tile, fourth in "Practice"
- Picture `shots/s02_landing.jpg`: 2. First screen of Student Choice
- Picture `shots/s03_soon_and_time.jpg`: 3. The same screen, lower: what is coming, and the time rule
- Picture `shots/s04_chapters.jpg`: 4. Step 1: the chapters of one subject

**1. Home.** Under "Practice", after the website's exam tiles (JEE MAIN, BITSAT, COMEDK today), the fourth tile is **STUDENT CHOICE**, with the line "apne chapters chuno" and a NEW mark. It opens Student Choice. Only a signed-in student sees Home.

**2. First screen** ("Student Choice", small line "Apne chapters, apni marzi").

- At the top, a **dark-red card** like the result page's score card (a gloss, a glass shine from corner to corner, a coloured edge): the small line "JEE MAIN · CHAPTER-WISE SAWAAL", the title "Apne chapters, apni marzi.", one sentence, and three facts read from the website, in clear glass chips: how many chapters, how many questions, the marking. On 30 Nov 2026: **81 chapters, 3750 sawaal, +4 / −1**.
- The cards below stay white; their icons are red on soft pink.
- Card **"Chapters chuno"**: "Physics, Chemistry aur Maths ke chapters tick karo. Har chune chapter ka poora test milega: ek-ek karke do." When chapters are already ticked it adds "3 chapters chune hue hain".
- Card **"Aapke chapter tests"** (only when at least one chapter is ticked): straight to the ticked chapters' tests.
- Card **"Jald aa raha hai"** (coming soon): "Sawaal khud chunna" and "Random mock", each with a sentence, and "Khulte hi yahin dikhega, app update kiye bina."
- **"Banaye hue paper ka time"**: Physics 25 sawaal = 1 hr; Chemistry 25 sawaal = 40 min; Maths 25 sawaal = 1 hr 20 min; and the sentence "Har sawaal apne subject ka time laata hai, isliye chhota paper chhota time paata hai. 25 + 25 + 25 sawaal = 3 hr. Yeh time aapke banaye paper par lagega (sawaal chunna aur random mock). Poore chapter test ka time uske page par likha hota hai (abhi 1 hr)."
- Pulling the screen down reads everything again.

**3. Step 1 of 2, "Chapters chuno".**

- A search box on top ("Chapter ka naam likho…"), Part 1.3.
- Three **glossy tabs**, built like My Tests' tabs: Physics (red), Chemistry (amber), Maths (teal). Each shows how many chapters are ticked in it.
- One row per chapter, in the website's order: its number and name ("1. Units, Dimensions and Errors") and "68 sawaal · 64 MCQ · 4 numerical". A tap ticks or unticks it. A ticked row wears its subject's colour: a soft wash, a coloured edge and a coloured tick. Chapters can be ticked in one, two or all three subjects, as many as wanted.
- The bar at the bottom: "3 chapters chune" and "3 tests · 165 sawaal", and the red button **"Tests dekho"**. With nothing ticked the button is off and the bar says "Kam se kam ek chapter tick karo".
- The ticks are kept **on the phone, for that account**: they are still there the next day. They are not sent to any server (Part 1.10).

- Picture `shots/s05_search.jpg`: 5. Search: "therm" finds chapters in two subjects
- Picture `shots/s06_search_near_spelling.jpg`: 6. A wrong spelling still finds the chapter
- Picture `shots/s07_chapters_ticked.jpg`: 7. Three chapters ticked, one in each subject
- Picture `shots/s08_chapter_tests.jpg`: 8. Step 2: the ticked chapters' tests, with the student's own state

**4. Step 2 of 2, "Aapke chapter tests".**

- On top, the same **dark-red card**: "STUDENT CHOICE · AAPKE CHAPTER TESTS", "3 chapter tests · 2 ho gaye" (how many of them this student has finished), and three counts side by side: **Ho gaye** (finished), **Chal rahe** (in progress), **Baaki** (left). Until the student's states have been read, the counts show "–".
- The tests under their subject, in the website's order. Each row: the chapter's number in a circle of its subject's colour, its name, then "68 Q · 60 min · +4/-1 · 272 marks" (all four read from the website), and the student's own state of that test:

| The student's state of that test (from the website) | The row shows | A tap opens |
| --- | --- | --- |
| never started | **Start** (red) | the paper's usual page (picture 9) |
| started, not submitted | "In progress" and **Resume** (yellow, as My Tests' "In progress") | the attempt, where it was left |
| submitted | "Completed" and **Result** (baby pink, as My Tests' "Completed") | its result |

- A test that is in progress is always resumed, never started a second time: until the student's states have been read, a row cannot be tapped.
- **"Chapters badlo"** at the bottom goes back to step 1.

- Picture `shots/s09_paper_page.jpg`: 9. "Start" opens the paper's usual page. From here nothing is special

**5. From "Start" on it is an ordinary paper.** The page says "JEE MAIN · CHAPTER PRACTICE", the number of questions, the minutes, the marks, the marking, "Before you start", and "Start attempt". Then the 60-second get-ready, the player, submit, the result, the analysis, the solutions. It is **the same set** as in the website's Chapter-wise section: the same attempt shows in My Tests (in progress, completed) and in the Chapter-wise list, on the website and in the app.

**The colours, in short.** Only the top card of each screen, the subject tabs, a ticked row, a test's number and its button carry colour; every other card stays white. They are the app's own (its theme, the result page's dark red, My Tests' tabs and badges): the website does not need to copy them. On a phone that cannot keep up, the app's Smooth Mode draws the shine plain.

**What Student Choice adds today,** plainly: one place where the chapters of all three subjects can be ticked and searched, a list of only the student's own chapters with where he stands in each, and the time rule told in advance. It adds no new paper and no new question.

## 1.3 The chapter search

The box on step 1 looks in **all three subjects at once**, with every letter typed, on the phone itself (no request is made). Each result says its subject. A tap on a result ticks it; the typed name and the keyboard stay, so several can be ticked one after another; dragging the list puts the keyboard away.

| What is typed | Finds | How |
| --- | --- | --- |
| `therm` | Thermal Properties of Matter, Thermodynamics, Thermodynamics and Thermochemistry | a word of the name starts so |
| `p block` | p-Block Elements | every typed word must fit a word of the name |
| `goc`, `ktg`, `wep`, `aod` | General Organic Chemistry, Kinetic Theory of Gases, Work Energy and Power, Application of Derivatives | the first letters of the name's words (small words such as "and", "of" may be left out) |
| `com` | Centre of Mass, Momentum and Collisions | the first letters start so |
| `organic`, `pblock` | General Organic Chemistry, p-Block Elements | the letters are inside the name (3 letters or more) |
| `3d`, `shm`, `emi`, `emw`, `nlm`, `pnc` | Three-Dimensional Geometry, Oscillations, Electromagnetic Induction, Electromagnetic Waves, Laws of Motion, Permutations and Combinations | six short names students use that the titles do not hold. **They are written in the app**: if the website renames those chapters, these six simply stop finding them |
| `kinametics`, `probablity`, `matrix` | Kinematics, Probability, Matrices and Determinants | a near spelling, **only when nothing fits as typed**: the same first letter, one slip (two in a long word). The list is then headed "Is naam ka chapter nahi mila. Milte-julte naam:" |
| `zzzz` | nothing: "Is naam ka chapter nahi mila", "Spelling dekh lo, ya subject se chapter chuno." and the button "Search hatao" | |

Results are ordered best fit first; equal fits stay in the website's order (Physics, Chemistry, Maths). The count line reads "3 chapters mile · teeno subjects mein dhoonda". The search uses only the chapters' **titles** as the website gives them: a new chapter is searchable as soon as it is in the list.

Checked on 30 Nov 2026: 55 searches against the 81 real chapter names all give the expected chapters (`node /app/tests/choice_search_check.js`); 2000 searches take about 33 thousandths of a second on the build machine.

## 1.4 The owner's rules for a made paper

These rules apply to a paper **made** in Student Choice (chosen questions, or a random mock). The app shows them to the student before the paper exists; **the website must apply them** when it makes the paper (door C).

| Rule | Value |
| --- | --- |
| Most questions in one paper | **75** |
| Fewest | 1 chosen question; a random mock: 3 (one a subject) |
| Right answer | **+4** |
| Wrong answer | **−1** |
| Left | 0 |
| Full marks | questions × 4 |
| Time a Mathematics question brings | **3.2 minutes** (25 questions = 80 minutes) |
| Time a Physics question brings | **2.4 minutes** (25 questions = 60 minutes) |
| Time a Chemistry question brings | **1.6 minutes** (25 questions = 40 minutes) |
| The paper's time | the sum over all its questions, rounded **up** to a whole minute |
| Order of the paper | Physics, then Chemistry, then Mathematics |

Worked examples (every row was computed by the app server's own function when this book was built):

| The paper | Minutes its questions bring | The paper's time | Full marks |
| --- | --- | --- | --- |
| 25 Physics + 25 Chemistry + 25 Maths | 60 + 40 + 80 = 180 | **3 hr** | 300 |
| 10 Physics + 10 Chemistry + 10 Maths | 24 + 16 + 32 = 72 | **1 hr 12 min** | 120 |
| 25 Maths | 80 | **1 hr 20 min** | 100 |
| 25 Physics | 60 | **1 hr** | 100 |
| 25 Chemistry | 40 | **40 min** | 100 |
| 5 Physics | 12 | **12 min** | 20 |
| 1 Chemistry | 1.6, rounded up to 2 | **2 min** | 4 |
| 1 Physics + 1 Chemistry + 1 Maths | 2.4 + 1.6 + 3.2 = 7.2, rounded up to 8 | **8 min** | 12 |
| 3 Physics + 2 Chemistry + 2 Maths | 7.2 + 3.2 + 6.4 = 16.8, rounded up to 17 | **17 min** | 28 |
| 20 Physics + 15 Chemistry + 10 Maths | 48 + 24 + 32 = 104 | **1 hr 44 min** | 180 |
| 75 Maths | 240 | **4 hr** | 300 |

How the app writes a time: under an hour "45 min"; from an hour "1 hr", "1 hr 12 min", "3 hr".

The website may **lower** the top of 75 (door A, `max_questions`), may add a top per subject (`max_per_subject`), and may send other minutes per question (`minutes_per_question`); the app obeys and shows them. It can never raise the top above 75: a larger number is ignored.

## 1.5 What the app reads from the website today

Nothing new is needed for what works today. The app's server reads the website's own chapter-wise catalogue:

```
GET https://jeelive.ai/api/exam-navigation/jee-main/catalogue?kind=chapters&subject=Physics&q=&page=1
        (and subject=Chemistry, subject=Mathematics; every page of each)
```

- **Who reads:** the app's server, as the signed-in student who asked (only that student's `access_token` cookie is sent). The answer is the same for every student, so one student's read serves all the others.
- **How often:** every page of the three subjects (8 reads today: a page holds 12 chapters) plus one read of door A, **at most once every two minutes for each process of the app's server**, however many students are browsing. Nothing is read while nobody is in Student Choice. Phones never make these reads for the chapter list.
- **What is kept:** the list is held in the server's memory for two minutes (and answers for up to two minutes more while a fresh copy is read behind). Nothing about any student is kept from it. Nothing is written to any database.

**The fields in use.** Of every row of `items`, and of the page itself:

| Field | Used for | A row is left out, or shown differently, when |
| --- | --- | --- |
| `id` | the chapter's id = the set's id; "Start" opens `/set/<id>` | it is not 6 to 80 letters, digits, `-` or `_` |
| `test_kind` | must be `chapter` | it is anything else: left out |
| `chapter_subject` | must be the subject that was asked for | it differs: left out |
| `status` | must be `published` | it is anything else: left out |
| `live_enabled` | must not be `false` | it is `false`: left out |
| `title` | the chapter's name. A leading chapter number ("01 ") is taken off | it is empty: left out |
| `chapter_number` | the number shown before the name (1 to 999) | missing: the name is shown without a number |
| `count` | "68 sawaal" (a whole number, 1 to 5000) | 0 or missing: left out |
| `types.mcq`, `types.integer` | "64 MCQ · 4 numerical" | both missing: that part of the line is not shown |
| `rules.minutes` | "60 min" on the test's row. A value that is not whole is shown rounded **down** (163.2 shows 163) | missing: "Untimed" |
| `rules.correct`, `rules.wrong`, `maximum` | "+4/-1 · 272 marks" on the test's row | one is missing: the chapter can be ticked but has **no test row** in step 2 |
| `pages` (of the page) | how many pages to read (12 at most for a subject) | missing: only the first page is read |
| `attempt` (of a row) | read **by the phone**, with the student's own session, from the same list: `{ id, status, resumable, result_available }` → Start, Resume or Result | missing or `null`: "Start" |

- The app shows a subject's first 120 chapters at most.
- **Half a list is never shown:** if one page of one subject fails, the student sees "Sawaal abhi load nahi ho paaye. Dobara try karo." with a retry, not two subjects out of three.
- If the first page of a subject answers **404** (the owner has hidden the chapter-wise section), that subject has no chapters. With all three empty the first screen says "Chapters abhi nahi mile".
- The student's own state of the tests is read by the phone from `GET /api/exam-navigation/jee-main/catalogue?kind=chapters&subject=…&q=&page=…`, only for the pages that hold ticked chapters: the same request the app's Chapter-wise screen makes.

## 1.6 What stays closed until the website builds it: three doors

**Why the app cannot do it alone.** The website hands out a paper's questions only inside a started attempt (`GET /attempts/<id>`, `/attempts/<id>/assets/…`), and it has no way to make a set out of a list of question ids. Checked with a signed-in student on 26 Nov 2026: `sets/<id>/questions`, `sets/<id>/preview`, `my/sets/<id>/questions`, `choice/bank` and `choice/chapters/<id>/questions` all answer 404. The questions, their cut pieces, their keys and their solutions all exist on the website; only the doors are missing.

All three doors are for a **signed-in student**, with the website's usual cookie session. An answer may be plain JSON or the usual envelope; **an envelope must carry `meta`** (point 10 of Part 0.4).

| Door | Address | Opens in the app |
| --- | --- | --- |
| **A** the switch | `GET /api/choice/bank?exam=jee-main` | says which ways are open: "Sawaal khud chuno" (`pick`) and "Random mock" (`random`) |
| **B** a chapter's questions | `GET /api/choice/chapters/<set id>/questions?page=1` | the list of questions without options (needed for `pick`) |
| **C** make the paper | `POST /api/choice/papers` | "Paper banao" and "Random mock banao" |

Doors A and C are enough for the random mock. Question picking needs all three.

### Door A — the switch

```
GET /api/choice/bank?exam=jee-main
```

```json
{
  "pick": true,
  "random": true,
  "max_questions": 75,
  "max_per_subject": null,
  "minutes_per_question": { "Physics": 2.4, "Chemistry": 1.6, "Mathematics": 3.2 }
}
```

| Field | Type | Meaning | When it is missing or wrong |
| --- | --- | --- | --- |
| `pick` | true or false | doors B and C (mode `pick`) work: the app opens "Sawaal khud chuno" | not `true`: closed |
| `random` | true or false | door C (mode `random`) works: the app opens "Random mock" | not `true`: closed |
| `max_questions` | whole number 1 to 75 | lowers the top of a made paper | missing, 0, more than 75, or not a whole number: 75 |
| `max_per_subject` | whole number 1 to 75, or `null` | a top for every subject (for example 25) | missing or `null`: no top per subject |
| `minutes_per_question` | three numbers, each 0.5 to 10 | minutes a question of each subject brings | a subject missing or out of range: that subject's default (2.4, 1.6, 3.2) |

Rules of door A:

- **404 = both ways closed.** That is today's answer, and it is a correct answer. Each way can be opened on its own; send `false` to close one again.
- **Never 401 or 403 to a student whose session is good, and never 5xx.** On 401 or 403 the app renews the student's session and asks once more; if the door refuses again the student is told to sign in again. On 5xx the whole chapter list fails with "Sawaal abhi load nahi ho paaye. Dobara try karo.", for every student, also for the chapter tests that work today.
- **Do not send `subjects`.** The chapters come from the chapter-wise catalogue (Part 1.5). (If a list `subjects` is sent, in the shape of the first note of 26 Nov, its chapters are shown **instead of** the catalogue's, their ids go to door B, and both ways count as open unless `pick` or `random` is sent as `false`. That list has no tests, so step 2's chapter tests disappear with it. Not recommended.)
- It is read by the app's server only, at most once every two minutes for each server process (Part 1.5), never by phones.
- **How fast a change shows:** the app's server holds the answer for two minutes. A student who opens Student Choice, or pulls the first screen down, usually has the new ways within 2 to 4 minutes of the door changing. No new app build, for every app version that contains Student Choice.

### Door B — a chapter's questions, without options

```
GET /api/choice/chapters/<id of the chapter-wise test>/questions?page=1
```

The id is the set id of the chapter-wise test (the `id` of its catalogue row). Example: `4b4ff9a5-85ba-5325-83cd-60f2994acc57` is "01 Units, Dimensions and Errors". The questions are that test's questions, in its order.

```json
{
  "chapter": { "id": "4b4ff9a5-85ba-5325-83cd-60f2994acc57", "title": "Units, Dimensions and Errors", "subject": "Physics" },
  "pages": 2,
  "items": [
    {
      "id": "q-4b4ff9a5-001",
      "number": 1,
      "type": "mcq",
      "text": "The dimensional formula of Planck's constant is",
      "stem": []
    },
    {
      "id": "q-4b4ff9a5-002",
      "number": 2,
      "type": "integer",
      "text": "",
      "stem": [
        { "url": "https://files.jeelive.example/pieces/q-4b4ff9a5-002-q1.webp?expires=1800950400&sig=EXAMPLE", "w": 506.5, "h": 47 }
      ]
    }
  ]
}
```

| Field | Type and limit | Meaning |
| --- | --- | --- |
| `chapter.id`, `chapter.title`, `chapter.subject` | the same id; text to 120 characters; exactly Physics, Chemistry or Mathematics | named on the first page; the app shows the catalogue's own title |
| `pages` | whole number, 1 to 6 | how many pages there are. **At most 6 pages are read and at most the first 300 questions of a chapter are kept**, so 50 questions a page is a good size (the largest chapter today has 103). Without `pages` only page 1 is read |
| `items[].id` | 6 to 80 letters, digits, `-` or `_` | the question's id. **Stable.** It is sent back to door C. A question whose id does not fit is left out |
| `items[].number` | whole number 1 to 9999 | its number in the chapter test; shown as "Q 1" |
| `items[].type` | `mcq` or `integer` | shown as MCQ or NUMERICAL. Anything else is taken as `mcq` |
| `items[].text` | to 3000 characters; maths in `$…$` | a typed question's words. `""` for a picture question. Longer text is cut at 3000 |
| `items[].stem` | list of `{ "url", "w", "h" }`, at most 4 | a picture question: **only the question's own piece or pieces**, in order |
| `stem[].url` | https, no spaces, **at most 900 characters** | a longer link is cut at 900 characters and will not open |
| `stem[].w`, `stem[].h` | positive numbers (print points, as in a paper's pieces: the file holds 2 pixels a point) | both or neither. Without them the app measures the picture when it arrives (the list then moves a little) |

Rules of door B:

- **Never send options, the answer, the solution, or anything else about the question.** The app's server drops everything except the fields above, but it must not leave the website at all.
- A question needs `text` or at least one stem picture; otherwise it is left out.
- A question that appears twice (the same id on two pages) is listed once.
- **Picture links:** https; they must open on a phone **without cookies** (a signed link is right); they must stay good for **at least 24 hours** after the answer is given. WebP if there is one. The app's server keeps a chapter's answer for 5 minutes (and may answer from it for up to 5 more while it reads a fresh copy), and every student is served from that copy; a phone keeps it while the app is open.
- The answer is the same for every student. The app's server reads it as the asking student (only the `access_token` cookie is sent).
- **404** for a chapter that does not exist or has no question to choose: the student sees "Is chapter ke sawaal abhi yahan nahi khul paaye. Doosra chapter chuno, ya thodi der mein dobara dekho."
- 401 or 403: the app renews the session and asks once more. 5xx: "Sawaal abhi load nahi ho paaye. Dobara try karo."

### Door C — make the paper

```
POST /api/choice/papers
```

It is the student's own request. It arrives through the app's server exactly like `POST /api/sets/<id>/start` does today: the student's cookies, `Content-Type: application/json`, **no CSRF header and no browser Origin**. Whatever lets `sets/<id>/start` through for the app must let this through.

Chosen questions:

```json
{ "exam": "jee-main", "request_key": "0b6f6d2e-6c1c-4c0e-9a35-0c5f4f0d9b11", "mode": "pick",
  "question_ids": ["<id>", "<id>", "<id>"] }
```

Random mock:

```json
{ "exam": "jee-main", "request_key": "5d2a0a6e-0e0b-4f61-8a76-2f0f3c1f7a55", "mode": "random", "count": 30 }
```

Answer, 200 or 201 (plain, or in the envelope with `meta`):

```json
{ "set_id": "<the new paper's id>" }
```

`set_id` must be 6 to 80 letters, digits, `-` or `_`; anything else and the student is told "Paper ban nahi paaya. Dobara try karo." The app then opens `GET /api/my/sets/<set_id>` (the paper's page) and the student starts it with `POST /api/sets/<set_id>/start`, as for any paper.

**What the app has already made sure of before it asks**

| Mode | The app guarantees |
| --- | --- |
| `pick` | 1 to 75 ids (or to `max_questions`), no id twice, never more than `max_per_subject` of one subject; every id came from door B; the ids are sorted: Physics, Chemistry, Mathematics; inside a subject by the catalogue's chapter order, then by the question's number |
| `random` | `count` is a whole number from 3 to the smaller of `max_questions` and three times what the smallest subject can give (its question count, or `max_per_subject`) |
| both | `request_key` is a fresh UUID for each new ask. **Every retry of the same ask** (the same ids, or the same count, while the student stays on that screen) **carries the same key** |

The website must check all of it again: the app is not to be trusted.

**What the website does**

**`request_key`.** The same key = the same paper. A retry (slow network, double tap) returns the **same** `set_id` and never makes a second paper.

**Checks.** 1 to 75 questions. Mode `pick`: every id is a question of a published JEE Main chapter-wise test; no id twice. Mode `random`: `count` from 3 to 75. `max_per_subject` if one is set. **A request that fails a check: 422**, with one plain sentence in `error.message` (or `detail`): the app shows that sentence to the student as it is.

**Mode `pick`.** The paper has exactly these questions. Order: Physics, then Chemistry, then Mathematics; inside a subject as in a JEE Main paper (single-correct first, then numerical). The order the app sends is a fine order to keep otherwise.

**Mode `random`.** Split `count` equally over Physics, Chemistry and Mathematics; one or two left over go to Physics, then Chemistry. **The app shows this split and its time to the student before the paper is made, so the website must use exactly this split:**

| `count` | Physics | Chemistry | Mathematics | The paper's time | Full marks |
| --- | --- | --- | --- | --- | --- |
| 3 | 1 | 1 | 1 | 8 min | 12 |
| 4 | 2 | 1 | 1 | 10 min | 16 |
| 5 | 2 | 2 | 1 | 12 min | 20 |
| 10 | 4 | 3 | 3 | 24 min | 40 |
| 11 | 4 | 4 | 3 | 26 min | 44 |
| 15 | 5 | 5 | 5 | 36 min | 60 |
| 30 | 10 | 10 | 10 | 1 hr 12 min | 120 |
| 31 | 11 | 10 | 10 | 1 hr 15 min | 124 |
| 45 | 15 | 15 | 15 | 1 hr 48 min | 180 |
| 50 | 17 | 17 | 16 | 2 hr | 200 |
| 60 | 20 | 20 | 20 | 2 hr 24 min | 240 |
| 74 | 25 | 25 | 24 | 2 hr 57 min | 296 |
| 75 | 25 | 25 | 25 | 3 hr | 300 |

Inside a subject pick at random across **all** its chapter-wise chapters, about 4 single-correct to 1 numerical (JEE Main: 20 + 5), as far as the questions allow.

**If a subject has no published chapter-wise test at all,** the app splits the count over the subjects that have one (two subjects: equally, one left over goes to the first; the fewest it then asks for is 2). The website must split the same way, or refuse with 422 and a plain sentence. With all three subjects present, as today, the table above is the whole rule.

**The paper** is an ordinary set, owned by this student, not listed in any catalogue, never shown to another student:

| Attribute | Value |
| --- | --- |
| `title` | something short, for example "Student Choice · 30 Q · 26 Nov". It is shown in My Tests and on the result |
| `exam` | "JEE Main" |
| `test_kind` | **`"choice"`**, exactly. The paper's page then says "Student Choice", and the Dream College meter never counts it (Part 1.9) |
| `rules` | `{ "correct": 4, "wrong": -1, "skipped": 0, "minutes": <the rule of Part 1.4, rounded up> }` |
| `count`, `maximum` (count × 4), `subjects`, `types` | as for every set |
| every question | keeps its own subject (the player's subject tabs and the analysis use it), its pieces, its answer key and its solution, exactly as in the chapter-wise test it came from |

**From here it is a normal paper:** the paper's page, attempt, autosave, deadline, result, analysis, solutions, AI solutions, My Tests (in progress, completed), retry.

**What the student sees for each answer of door C**

| The website answers | The student sees |
| --- | --- |
| 200 or 201 with a good `set_id` | the new paper's page. After a paper of chosen questions, all ticks are cleared |
| 404 or 405 (today) | "Paper banana abhi jeelive.ai se jud raha hai. Thodi der mein yeh khul jayega; aapke chune sawaal yahin rahenge." The ticks stay |
| 422, 409, 429 or another 4xx with `error.message` | that sentence, as written by the website. The ticks stay |
| 401 | the app renews the session and sends the same request again, with the same key |
| 5xx, or a technical text | "The website is not answering right now. Your saved work is safe. Please try again in a moment." The ticks stay |
| 200 without a usable `set_id` | "Paper ban nahi paaya. Dobara try karo." |

**Suggestions from the app side** (these are **not** the owner's rules; settle them with the owner before building):

- In a random mock, prefer questions this student has not had in an earlier Student Choice paper.
- A limit on how many papers a student may make in a day (for example 20): answer 429 with a plain sentence.
- Papers that were made and never started could be removed after a few days; a started one stays like any attempt.
- A paper belongs to one student, so a leaderboard has nobody to compare with; leave it out, as for chapter practice.

## 1.7 How the closed ways open by themselves, and what the student then sees

The screens are already in the app. The day door A answers `"pick": true` or `"random": true`, they appear without a new build:

- the first screen's title becomes "Apna paper, apni marzi." and its small line "Apna paper khud banao";
- the facts become "75 sawaal tak", "+4 / −1", "time subject ke hisaab se";
- with `pick`: the card "Chapters chuno" becomes **"Sawaal khud chuno"**, step 2 becomes the question list, and the card "Aapke chapter tests" is no longer shown on the first screen (the chapter tests stay in the Chapter-wise section);
- with `random`: the card **"Random mock"** appears;
- "Jald aa raha hai" keeps only what is still closed, and goes away when both are open.

The four pictures below were taken with **the browser answering in place of doors A and B** (made-up questions marked "(Sample)"); nothing was changed on any server, and no paper was made.

- Picture `shots/s10_later_landing.jpg`: 10. First screen with both ways open
- Picture `shots/s11_later_random_mock.jpg`: 11. Random mock: only the number is asked
- Picture `shots/s12_later_questions.jpg`: 12. Step 2: questions without options
- Picture `shots/s13_later_review.jpg`: 13. "Paper banao": the paper's make-up before it is made

**Random mock** (a sheet on the first screen). "Bas ginti batao. Sawaal Physics, Chemistry, Maths se barabar aur mile-jule aayenge, JEE Main ke paper ki tarah." A number box that starts at 30, quick buttons 15, 30, 45, 60, 75, the split subject by subject with each subject's time, the whole paper's questions and time, and one line: "Poore 120 marks · sahi +4, galat -1, chhoda 0 · time 1 hr 12 min". A number outside the range shows "3 se 75 ke beech ginti likho." and the button is off. **"Random mock banao"** sends door C; the new paper's page opens.

**Sawaal chuno** (step 2 of 2, after ticking chapters).

- Glossy tabs for the subjects that have a ticked chapter (Physics red, Chemistry amber, Maths teal), each with how many questions are chosen in it; under them pills for that subject's ticked chapters.
- The chapter's name and "Maths · 12 sawaal · yahan sirf sawaal hain, options paper mein milenge".
- One card per question: a tick, "Q 1", MCQ or NUMERICAL, and the question's words or its picture. **No options.** A tap ticks it.
- At the end of a chapter: "Agla chapter: …".
- The bar: "7 / 75 sawaal", "17 min · 28 marks", and **"Paper banao"**.
- The 76th tap is refused: "75 sawaal ho gaye: ek paper mein isse zyada nahi. Koi hatao, tab naya chuno." With a top per subject: "Physics ke 25 sawaal ho gaye. Koi hatao, tab naya chuno."
- Unticking a chapter in step 1 takes its chosen questions out too.
- **"Paper banao"** opens the sheet "Aapka paper": the make-up subject by subject, "Poore 28 marks. Sahi jawab +4, galat -1, chhoda hua 0. Paper Physics, Chemistry, Maths ke order mein banega; result, analysis aur solutions har paper ki tarah milenge.", then **"Haan, paper banao"** (sends door C) and "Aur sawaal chuno".
- The chosen questions are kept while the app is open (going back and forth between the steps loses nothing); they are not kept after the app is closed.

**The make-up adds up (since 26 Nov 2026).** The paper's minutes are shared out between its subjects in whole minutes that add up to exactly the paper's time: each subject first gets its whole minutes, then the minute or two left over go to the subjects with the largest remainders (picture 13: 7 + 3 + 7 = "17 min"; before, each row was rounded up on its own and showed 8 + 4 + 7). The total is what door C must give; the rows are only how the app shows it.

## 1.8 Whole chapter tests by the 80 / 60 / 40 ratio, three hours at most: a change on the website

The owner asked: "Make whole chapter tests follow the 80/60/40 time ratio once the website allows changing their time". Shown what the ratio alone gives (some tests longer than four hours), he added on 26 Nov 2026: **a longest time of three hours.** **The app cannot do it.** An attempt's deadline is the website's, taken from the set's `rules.minutes`. **Not done yet:** on 30 Nov 2026 every JEE Main chapter-wise test has 60 minutes, whatever its length.

**What to change on the website**

- For every published JEE Main chapter-wise set (`test_kind` "chapter"):
  `rules.minutes` = (the set's `count`) × (the minutes a question of its `chapter_subject` brings), rounded **up** to a whole minute, **and never more than 180**. Physics 2.4, Chemistry 1.6, Mathematics 3.2.
- Keep it true: when a chapter's question count changes, its minutes change with it.
- A new attempt gets the new time. **An attempt that is already running keeps the deadline it has.**
- A whole number of minutes, please: the app's pages show `rules.minutes` as it is.

**What it gives, chapter by chapter** (counts as on 26 Nov 2026; today's 60 minutes → by the rule; where the three hours hold a test back, what the ratio alone would give is in brackets):

### Physics: 2.4 minutes a question (30 tests, 1250 questions)

| No. | Chapter | Questions | Today | By the rule |
| --- | --- | --- | --- | --- |
| 1 | Units, Dimensions and Errors | 68 | 60 min | **164 min** |
| 2 | Kinematics | 66 | 60 min | **159 min** |
| 3 | Laws of Motion | 46 | 60 min | **111 min** |
| 4 | Work, Energy and Power | 42 | 60 min | **101 min** |
| 5 | Centre of Mass, Momentum and Collisions | 17 | 60 min | **41 min** |
| 6 | Rotational Motion | 60 | 60 min | **144 min** |
| 7 | Gravitation | 40 | 60 min | **96 min** |
| 8 | Mechanical Properties of Solids | 29 | 60 min | **70 min** |
| 9 | Fluids | 31 | 60 min | **75 min** |
| 10 | Surface Tension | 22 | 60 min | **53 min** |
| 11 | Thermal Properties of Matter | 16 | 60 min | **39 min** |
| 12 | Thermodynamics | 52 | 60 min | **125 min** |
| 13 | Kinetic Theory of Gases | 41 | 60 min | **99 min** |
| 14 | Oscillations | 27 | 60 min | **65 min** |
| 15 | Waves and Sound | 30 | 60 min | **72 min** |
| 16 | Electrostatics | 76 | 60 min | **180 min** (183) |
| 17 | Capacitors | 30 | 60 min | **72 min** |
| 18 | Current Electricity | 55 | 60 min | **132 min** |
| 19 | Magnetic Effects of Current | 62 | 60 min | **149 min** |
| 20 | Magnetism and Matter | 7 | 60 min | **17 min** |
| 21 | Electromagnetic Induction | 34 | 60 min | **82 min** |
| 22 | Alternating Current | 35 | 60 min | **84 min** |
| 23 | Electromagnetic Waves | 41 | 60 min | **99 min** |
| 24 | Ray Optics and Optical Instruments | 74 | 60 min | **178 min** |
| 25 | Wave Optics | 49 | 60 min | **118 min** |
| 26 | Dual Nature of Matter and Radiation | 45 | 60 min | **108 min** |
| 27 | Atoms | 35 | 60 min | **84 min** |
| 28 | Nuclei | 30 | 60 min | **72 min** |
| 29 | Semiconductors and Logic Gates | 56 | 60 min | **135 min** |
| 30 | Experimental Skills | 34 | 60 min | **82 min** |

### Chemistry: 1.6 minutes a question (24 tests, 1250 questions)

| No. | Chapter | Questions | Today | By the rule |
| --- | --- | --- | --- | --- |
| 1 | Mole Concept and Stoichiometry | 68 | 60 min | **109 min** |
| 2 | Atomic Structure | 52 | 60 min | **84 min** |
| 3 | Classification of Elements and Periodicity | 45 | 60 min | **72 min** |
| 4 | Chemical Bonding and Molecular Structure | 65 | 60 min | **104 min** |
| 5 | Thermodynamics and Thermochemistry | 59 | 60 min | **95 min** |
| 6 | Chemical Equilibrium | 31 | 60 min | **50 min** |
| 7 | Ionic Equilibrium | 28 | 60 min | **45 min** |
| 8 | Redox Reactions | 16 | 60 min | **26 min** |
| 9 | Solutions | 47 | 60 min | **76 min** |
| 10 | Electrochemistry | 56 | 60 min | **90 min** |
| 11 | Chemical Kinetics | 56 | 60 min | **90 min** |
| 12 | p-Block Elements | 54 | 60 min | **87 min** |
| 13 | d- and f-Block Elements | 72 | 60 min | **116 min** |
| 14 | Coordination Compounds | 88 | 60 min | **141 min** |
| 15 | Purification and Characterisation of Organic Compounds | 57 | 60 min | **92 min** |
| 16 | General Organic Chemistry | 103 | 60 min | **165 min** |
| 17 | Hydrocarbons | 58 | 60 min | **93 min** |
| 18 | Haloalkanes and Haloarenes | 46 | 60 min | **74 min** |
| 19 | Alcohols, Phenols and Ethers | 32 | 60 min | **52 min** |
| 20 | Aldehydes, Ketones and Carboxylic Acids | 60 | 60 min | **96 min** |
| 21 | Amines and Diazonium Salts | 57 | 60 min | **92 min** |
| 22 | Biomolecules | 56 | 60 min | **90 min** |
| 23 | Principles Related to Practical Chemistry | 42 | 60 min | **68 min** |
| 24 | Miscellaneous (beyond the current syllabus) | 2 | 60 min | **4 min** |

### Mathematics: 3.2 minutes a question (27 tests, 1250 questions)

| No. | Chapter | Questions | Today | By the rule |
| --- | --- | --- | --- | --- |
| 1 | Sets and Relations | 38 | 60 min | **122 min** |
| 2 | Functions | 54 | 60 min | **173 min** |
| 3 | Basic Algebra (Inequalities, Modulus, Logarithms) | 13 | 60 min | **42 min** |
| 4 | Trigonometric Ratios, Identities and Equations | 40 | 60 min | **128 min** |
| 5 | Complex Numbers | 48 | 60 min | **154 min** |
| 6 | Quadratic Equations | 49 | 60 min | **157 min** |
| 7 | Permutations and Combinations | 53 | 60 min | **170 min** |
| 8 | Binomial Theorem | 50 | 60 min | **160 min** |
| 9 | Sequences and Series | 75 | 60 min | **180 min** (240) |
| 10 | Straight Lines | 50 | 60 min | **160 min** |
| 11 | Circles | 44 | 60 min | **141 min** |
| 12 | Parabola | 23 | 60 min | **74 min** |
| 13 | Ellipse | 36 | 60 min | **116 min** |
| 14 | Hyperbola | 28 | 60 min | **90 min** |
| 15 | Limits | 29 | 60 min | **93 min** |
| 16 | Statistics | 29 | 60 min | **93 min** |
| 17 | Probability | 51 | 60 min | **164 min** |
| 18 | Matrices and Determinants | 86 | 60 min | **180 min** (276) |
| 19 | Inverse Trigonometric Functions | 24 | 60 min | **77 min** |
| 20 | Continuity and Differentiability | 41 | 60 min | **132 min** |
| 21 | Application of Derivatives | 37 | 60 min | **119 min** |
| 22 | Indefinite Integration | 15 | 60 min | **48 min** |
| 23 | Definite Integration | 73 | 60 min | **180 min** (234) |
| 24 | Area under Curves | 45 | 60 min | **144 min** |
| 25 | Differential Equations | 70 | 60 min | **180 min** (224) |
| 26 | Vector Algebra | 67 | 60 min | **180 min** (215) |
| 27 | Three-Dimensional Geometry | 82 | 60 min | **180 min** (263) |

**What the rule does**

- Of the 81 tests, **70 get longer**, **11 get shorter**, and none stays at 60 minutes.
- **7 tests are held at 3 hours**; the ratio alone would give them more: Matrices and Determinants (4 h 36 min); Three-Dimensional Geometry (4 h 23 min); Sequences and Series (4 h 00 min); Definite Integration (3 h 54 min); Differential Equations (3 h 44 min); Vector Algebra (3 h 35 min); Electrostatics (3 h 03 min).
- **So no chapter test is longer than a full mock (180 minutes).** The student's session, the autosave and the attempt's picture links (`GET /attempts/<id>/assets/links`) need to last no longer than they already do for a full mock, plus the get-ready minute.
- **11 tests become shorter than today's 60 minutes:** Miscellaneous (beyond the current syllabus) 4 min; Magnetism and Matter 17 min; Redox Reactions 26 min; Thermal Properties of Matter 39 min; Centre of Mass, Momentum and Collisions 41 min; Basic Algebra (Inequalities, Modulus, Logarithms) 42 min; Ionic Equilibrium 45 min; Indefinite Integration 48 min; Chemical Equilibrium 50 min; Alcohols, Phenols and Ethers 52 min; Surface Tension 53 min.
- 12 chapter tests have 68 questions or more. (These are the ones an older app version counted for the Dream College meter: Part 1.9.)

- **The longest time is for whole chapter tests only.** A paper the student makes (Part 1.6) keeps the plain ratio: 75 Mathematics questions get 240 minutes, and the app shows the student that time before the paper exists. Do not cut a made paper unless the owner says so (Part 3.8); the app would have to change with it.
- The owner has not asked for a shortest time. If he does, it is again only `rules.minutes` on the website; the app shows whatever is set.
- It is the same set as in the Chapter-wise section, so that section, on the website and in the app, shows the new time too.

**What the app does with it. Nothing else is needed from the website.**

- Every app version, also older ones: the paper's page shows the set's `rules.minutes` when it is opened; the Chapter-wise list shows the list's minutes; the player runs on the attempt's own deadline.
- Student Choice's list of chapter tests shows each test's minutes from the catalogue (Part 1.5), a few minutes behind at most.
- Student Choice's first screen says today "Poore chapter test ka time uske page par likha hota hai (abhi 1 hr)". **On the day every chapter test has its time by the rule** (the ratio, 180 at most; a minute's rounding apart at most) **the sentence changes by itself** to "Poore chapter test ko bhi isi hisaab se time milta hai: jitne sawaal, utna time (zyada se zyada 3 hr)." With the ratio alone, without the 180, the sentence does not change: the rule is the two together. (The words about three hours are in the app version on the preview since 26 Nov 2026.)
- Checked on 26 Nov 2026 on the web preview, with the catalogue answered in the browser: with the rule's times (81 tests, the longest 180 minutes, the shortest 4) the sentence changed; with the ratio alone (the longest 276) it did not. **Not checked** against the real website (nothing is changed there yet).

## 1.9 The Dream College meter

**The owner's decision (26 Nov 2026):** a chapter test and a Student Choice paper **never** count as a full mock for the Dream College meter, however long they are.

- **The rule in the app:** a JEE Main paper counts as a full mock when it has 68 questions or more and 150 marks or more, **and its `test_kind` is not `chapter` and not `choice`**. Before 26 Nov the kind was not looked at, and a long chapter test was counted.
- **Where the app reads the kind:** `test_kind` of `GET /api/attempts/<id>/results`. "chapter" is there today. **A made Student Choice paper must carry `test_kind` "choice" on the set AND on its result.**
- **A chapter test that an older app version had already counted** is taken out when the student opens that result in an app version with this work. The account remembers it (up to 200 such papers), so no phone and no app version can put it back.
- **Please also put `test_kind` on every item of `GET /api/my/tests`** (the items have none today). A phone that signs in for the first time reads that list to find the student's full mocks; without `test_kind` it opens the paper's page (`GET /api/my/sets/<set_id>`) for every long paper in the list, up to 12 extra reads, once. A paper whose kind cannot be read is left out until its result is opened.
- **Known:** app versions that students had before this work keep counting long chapter tests until they update.
- **The Matched paper is not on the never-count list.** It was not asked for, and a shift's Matched paper is far below 68 questions. See the open points, Part 3.8.

## 1.10 What is stored where

| What | Where | For how long |
| --- | --- | --- |
| The ticked chapters | on the phone, for each account (up to 300 ids) | until unticked. A new phone, or the app installed again, starts with none. After a paper of chosen questions is made, all ticks are cleared |
| The ticked questions | in the app's memory | while the app is open |
| The chapter list (with door A's answer) | the app server's memory; the phone's own copy | server: 2 minutes (answers up to 2 more while it reloads). Phone: shown at once from its copy, read again every time the screen opens |
| A chapter's questions (door B) | the app server's memory; the phone's memory | server: 5 minutes (answers up to 5 more while it reloads). Phone: while the app is open |
| The student's state of the chapter tests | read by the phone from the website | read again when the screen comes back to the front, and on pull-down |
| Anything about a student's choice on the app's server | **nothing is stored** | |
| A made paper, its attempt and its result | the website | like every paper |

Who may ask the app's server for the chapter list: a signed-in student only. The request carries a short pass (15 minutes) that the app's server gives only for a session the website has verified; anything else gets 401.

## 1.11 The super admin's part in Student Choice

**Today there is nothing new to operate.** Student Choice shows what the website's Chapter-wise section has. These actions on the website change Student Choice by themselves, within about four minutes:

| What the super admin does on the website | What happens in Student Choice |
| --- | --- |
| publishes a new JEE Main chapter-wise test | it appears as a chapter of its subject, at its place in the website's order, and can be searched by its title |
| takes a chapter-wise test back (not published, or live off) | it leaves the list. A student who had ticked it simply no longer has it in his tests; nothing breaks |
| renames a chapter-wise test | the new name shows and is searched. (Six short search names are written in the app: Part 1.3) |
| changes its questions | the counts ("68 sawaal · 64 MCQ · 4 numerical") follow |
| changes its minutes or marking | the test's row follows ("60 min · +4/-1 · 272 marks") |
| hides the whole Chapter-wise section | the first screen says "Chapters abhi nahi mile" and offers the button "Chapter-wise tests" |

**When the doors exist** the super admin (or whoever holds the switch of door A) decides: question picking on or off; random mock on or off; a lower top than 75; a top per subject; other minutes per question. A change shows within 2 to 4 minutes, with no app update.

**What to tell a student who asks**

| The student asks | The answer |
| --- | --- |
| "Sawaal khud kyun nahi chun sakta?" | That part is coming ("Jald aa raha hai"). Today the whole test of every chosen chapter can be taken. It will open in the app by itself, without an update |
| "Chapter test 60 minute ka hi kyun hai?" | The time rule on the first screen is for a paper made in Student Choice. A whole chapter test has the time written on its page: 60 minutes today. (Once the website sets the new times: by the same ratio, three hours at most) |
| "Mere chune hue chapters gayab ho gaye." | The ticks are kept on the phone, for the account. A new phone or a fresh install starts empty; a chapter the website took back leaves the list |
| "Kya yeh Dream College meter mein ginta hai?" | No. Chapter tests and Student Choice papers never count; only full mocks do |
| "Student Choice ke sawaal alag hain kya?" | No. They are the JEE Main chapter-wise questions; the attempts are the same ones as in the Chapter-wise section and My Tests |

## 1.12 What happens when…

| Situation | What the student sees | Why |
| --- | --- | --- |
| The website does not answer, or answers 5xx, while the chapter list is read | "Sawaal abhi load nahi ho paaye. Dobara try karo." with a retry. If the phone has the list from before, it stays on screen | the app's server answers 503 and keeps nothing of a failed read |
| The student's website session has run out | nothing: the app renews it and asks again, once | 401 with the code `website_session` |
| The student is signed out | Student Choice cannot be reached: Home is for signed-in students | |
| One page of one subject fails | the whole list fails with a retry | half a list is never shown |
| A ticked chapter is no longer published | it is not listed and not counted | only chapters the list still has count |
| A ticked chapter's test is in progress | "In progress" and **Resume** | a test in progress is never started twice |
| The student's states cannot be read | the rows show no button and cannot be tapped; an error with a retry is shown | |
| The page of step 2 is opened with nothing ticked | the app goes back to step 1 | |
| The 76th question is ticked | it is refused, with the sentence of Part 1.7 | the owner's top |
| Door C is asked twice for the same paper (double tap, slow network) | one paper | the same `request_key` |
| Door A opens while a student is in step 2's chapter tests | on the next read, step 2 becomes the question list for him | the list says which ways are open |
| Door A closes again | the ways go back under "Jald aa raha hai"; the chapter tests are back in step 2 | |
| A question's picture link has expired | "Is sawaal ki picture load nahi hui." in place of the picture | links must live 24 hours |

## 1.13 Checks for the website agent

Run these on a test setup, signed in as a test student (`-b` = that student's cookies).

**Door A**

- `curl -s -b cookies.txt "https://<website>/api/choice/bank?exam=jee-main"` → 200 with `pick` and `random`; no `subjects`.
- The same without cookies → 401 is fine (the app's server always sends the student's cookie).
- Closed → 404.

**Door B**

- For the set id of a chapter-wise test: 200; `items[].id` stable between two calls; **no** `options`, `answer`, `correct`, `solution` or key of any kind anywhere in the answer.
- Every `stem[].url` opens in a private browser window (no cookies), and still opens the next day.
- `pages` is right; the last page is not empty; page `pages + 1` answers 404 or an empty list.
- A set id that is not a chapter-wise test → 404.

**Door C**

- The same body sent twice → the same `set_id`, one set made.
- `question_ids` with 76 ids, with a repeated id, with an id that is not a chapter-wise question, `count` 2, `count` 76 → 422 with a plain sentence.
- The made set: `test_kind` "choice"; `rules` +4 / −1 / 0; `minutes` as Part 1.4 (check 3 Physics + 2 Chemistry + 2 Mathematics = 17; 10 + 10 + 10 = 72; 25 Mathematics = 80); `maximum` = count × 4; questions in the order Physics, Chemistry, Mathematics.
- Random: `count` 10 → 4 + 3 + 3; 11 → 4 + 4 + 3; 75 → 25 + 25 + 25.
- `GET /api/my/sets/<set_id>` and `POST /api/sets/<set_id>/start` work for the owner of the paper and for nobody else.
- After submitting: `GET /api/attempts/<id>/results` carries `test_kind` "choice"; the paper is in My Tests.

**Then, with the app** (tell the app side first): the first screen shows the open ways within 2 to 4 minutes; a paper of chosen questions and a random mock are made, started, submitted; the result shows no Dream College meter.

## 1.14 Not checked, and known small things

**Not checked**

- Anything on a real phone: the lists, the keyboard over the search box and the random sheet, the safe areas. Everything was walked in the app's web preview, at a phone's size.
- Doors A, B and C: they do not exist. The question list and "Paper banao" were walked against made-up typed questions only, **never with picture questions** (the real chapter-wise questions are pictures).
- A chapter test started from Student Choice by the app side (the button was never pressed in a test; it opens the same page the Chapter-wise section opens).
- The rule's times against the real website, and any attempt longer than 180 minutes (a whole chapter test never is; a made paper can be: 75 Mathematics questions get 240 minutes).

- The new colours (26 Nov 2026) on a real phone and on a slow Android phone. They were walked in the web preview only, 390 and 320 points wide, with no sideways scrolling.

**Known small things, not changed**

- The six short search names are fixed in the app (Part 1.3).
- The Student Choice tile has no switch: taking it off Home needs a new app build (Part 3.4).

**Changed on 26 Nov 2026:** the subjects' minutes in a paper's make-up now add up to exactly the paper's time (Part 1.7); before, they could add up to a minute or two more.

# Part 2 — Matched

## 2.1 What it is, and what the owner decided

After a JEE Main shift, some of its questions turn out to be the same as, or very close to, questions JE Live had already given its students. **Matched shows them**: the JEE Main question, and under it the question of ours it matched, with where ours was asked and how close the match is.

| Decision of the owner | Date | Where it shows |
| --- | --- | --- |
| When the All India series is over, Home's All India card turns **by itself** into the card "Matched: JEE Mains questions matched with ours" | 25 Nov 2026 | Part 2.6 |
| **Sooner than that:** the card turns to Matched **on the day of JEE Main's first shift itself**, as soon as that shift is published. For the series' remaining days the All India series is **a simple bar right under the Matched card**, above the four exam boxes | 26 Nov 2026 | Part 2.2 (picture 10), Part 2.6 |
| The list shows the JEE question and ours on one card, **without options**, with the tabs "Question" and "Solution" | 25 Nov 2026 | Part 2.2 |
| Real counts and what matched. "Attempt all matched" opens a **real paper** of the website; nothing is made up or marked on the phone | 26 Nov 2026 | Part 2.4b |
| Looking is open to everyone. **Attempting needs an account:** a person without one is asked to sign up (free) and comes back to the same shift | 26 Nov 2026 | Part 2.2 |
| The look: sun yellow into orange, a golden cup, fireworks | 26 Nov 2026 | the pictures below |

**Not built, and not part of the app:** the machine or the people who compare a JEE Main paper with our questions. The app shows whatever the super admin publishes. What counts as a match is the academic team's judgement; the pages are public, so a claim made there is made to everyone.

## 2.2 What a student sees, screen by screen

The pictures show **three made-up sample shifts** (22 and 24 Jan 2027) that exist on the app's preview only.

- Picture `shots/m08_home_card.jpg`: 1. Home with the Matched card in the All India card's place
- Picture `shots/m01_signin_bar.jpg`: 2. The sign-in screen with the Matched bar
- Picture `shots/m02_matched_page.jpg`: 3. The Matched page: month, day, shift
- Picture `shots/m03_shift_top.jpg`: 4. A shift: its count, its paper, the button

**1. Home's card** (only while the switch of Part 2.6 is on). Under the title "Matched with JEE Main" (with "view all"), in the place of the All India series card: "JEE MAIN", how many shifts ("3 SHIFTS"), the word MATCHED, the line "JEE Mains questions matched with ours", the cup and the fireworks, two facts ("11 questions matched", "24 Jan · Shift 1, latest shift") and the button **"See matched questions"**. Before the first shift is published it says "JEE Main ke har shift ke baad yahan woh questions aayenge jo hamare questions se match hue." and the button reads "Open Matched".

**The All India series under the card** (picture 10; built on 26 Nov 2026, in app builds made after the Publish of that day). While the series still has days left, a dark bar sits right under the Matched card, above the four exam boxes. Its small line reads "ALL INDIA SERIES · DAY 46 / 50"; its big line says what the day has for the student: "Live today · Start today's test", "In progress · Resume", "Completed · View result", "Completed · Results at 11:59 PM", "Awaiting paper", "Starts closed", "Day ended"; before the series begins "50 DAYS" and "Starts 9 Dec". **One tap does what the big card's button did:** today's test page, the running attempt, its result, or the series hub. From the day after the series' last day the bar is gone, and the series and its practice archive are reached from "all india series" under Explore on Home (that chip is always there). An app version from before the bar shows the Matched card alone.

**2. The sign-in screen** shows a Matched bar while the same switch is on: MATCHED, the line, and "Dekho". A person without an account can open Matched from it.

**3. The Matched page** ("Matched", small line "JEE Main"). Open to everyone.

- The top card: how many questions matched in how many shifts ("11 questions matched in 3 shifts").
- When shifts of more than one month exist: a pill for each month with its count ("Jan 2027", "Apr 2027"). With one month, its name.
- The days, newest first ("SUN, 24 JAN"); under a day its shifts in order (1, then 2).
- A shift's row: "SHIFT 1", "6 of 75 matched" with a bar, and a chip for each subject with its count ("Physics 2", "Chemistry 2", "Maths 2"). Without `asked` it reads "6 matched", with no bar.
- Before the first shift: "Pehla shift hote hi yahan aayega", "JEE Main ke har shift ke baad yahan woh questions dikhenge jo hamare questions se match hue: unka question, aur uske saamne hamara."

**4. A shift's page** ("Shift 1 · Fri, 22 Jan", small line "JEE MAIN 2027": the day, the shift and the year are read from the shift's id). Open to everyone.

- **The top card.** The big count: "6 of 75 questions matched with ours" with a bar. Then the paper's three facts: **"7 questions"**, **"28 marks"**, **"+4 / −1 marking"**. The 7 is how many of **our** questions are in the shift's paper: one JEE question may have matched more than one of ours (here 6 JEE questions matched 7 of ours). The marks are that number × 4.
- The line above the button: signed out "Dekhna sabke liye khula hai. Paper attempt karne ke liye free account banao."; signed in "Hamare woh sawaal jo JEE Main mein match hue, ek paper mein. Timer, result, analysis aur solutions: har paper ki tarah."
- The button **"Attempt all matched"**. A shift that has no paper yet shows no facts and no button, only "Is shift ke matched sawaalon ka paper jald yahan khulega."
- "KAUN SA SAWAAL KISSE MATCH HUA", then pills "All 6", "Physics 2", "Chemistry 2", "Maths 2" (only when the shift has more than one subject), then one card per matched question, in the order of the JEE paper.

- Picture `shots/m04_question_card.jpg`: 5. One matched question: the JEE question, the seal, ours
- Picture `shots/m05_solution_tab.jpg`: 6. The Solution tab opens both solutions
- Picture `shots/m06_signup_sheet.jpg`: 7. Without an account: the sheet
- Picture `shots/m07_signup_screen.jpg`: 8. Sign-up, with the note; afterwards back on the shift

**5. A matched question's card.**

- The top strip: "Q4" (its number in the JEE paper), the subject, the chapter.
- Two tabs: **Question** and **Solution**.
- The panel "JEE MAIN 2027 · Fri, 22 Jan · Shift 1": the JEE Main question, its words and pictures, **without options**.
- The seal between the two: how close the match is, in capitals ("SAME CONCEPT", "SAME QUESTION"). With no tag it reads "MATCHED".
- The panel "HAMARA QUESTION · AITS Day 12 · Q 7": our question, and where it was asked, **without options**. When the JEE question matched more than one of ours, each has its own seal and panel (four at most).
- **Solution** opens, for the JEE question and for ours: "SAHI JAWAB" (the right option's words, or the answer as written) and "SOLUTION" (the worked solution and its pictures). A question that came with only its answer says "Iska likha hua solution abhi nahi hai; sahi jawab upar diya hai."; one that came with neither says "Is question ka solution abhi nahi aaya."
- A tap on a picture makes it twice as wide (it then slides sideways); a picture that did not load says "Picture load nahi hui. Dobara try karo".

**6. "Attempt all matched".**

- **Without an account:** the sheet "Sign up karke attempt karo": "Matched sawaal dekhna sabke liye khula hai. Inhe paper ki tarah attempt karne ke liye (timer, result, analysis aur solutions ke saath) free account banao: sirf mobile number aur PIN." with **"Free account banao"** and "Mera account hai · Sign in". The sign-in screen then carries the note "Account banao ya sign in karo. Uske baad Matched paper attempt kar sakte ho." **After signing up or in, the student is back on the same shift**, and taps the button again.
- **Signed in:** the shift's real paper opens: its usual page ("JEE MAIN · MATCHED PAPER" when the paper's kind is `matched`), "Start attempt", the 60-second get-ready, the player, submit, the result, the analysis, the solutions, My Tests. Nothing about this paper is special in the app, except one thing:

- Picture `shots/m09_under_ours_in_solutions.jpg`: 9. In the paper's solutions: the JEE question our question matched, with its own answer and solution
- Picture `shots/m10_home_series_bar.jpg`: 10. Home while the All India series still has days: its bar under the Matched card, then the four exam boxes. (Taken before the series began, so the bar says when it starts)

**7. The JEE question under ours.** In the player, under each of our questions, a panel "JEE MAIN 2027 MEIN AAYA · 22 Jan · Shift 1 · Q4" shows the JEE Main question it matched, **without options and without its answer**. In the solutions after submitting, the same panel also shows the JEE question's answer and solution (picture 9). An ordinary paper shows nothing of this and asks nothing extra (Part 2.7).

## 2.3 One document per shift: every field

Everything Matched shows comes from **one document per shift**. The website publishes it (Part 2.4c); the app's server copies it and hands the app only what the app can draw. **Anything that does not fit is left out and not counted; it can never break a screen.**

```json
{
  "id": "2027-01-25-s1",
  "asked": 75,
  "updated_at": 1800860400,
  "paper_id": "b7c1d2e3-4f50-4a61-9b72-8c93d0e1f2a3",
  "items": [
    {
      "n": 12,
      "subject": "Physics",
      "chapter": "Kinematics",
      "jee": {
        "text": "A particle is projected with speed $u = 20\\,\\text{m/s}$ at $30^\\circ$ above the horizontal. Taking $g = 10\\,\\text{m/s}^2$, its time of flight is",
        "options": ["1 s", "2 s", "3 s", "4 s"],
        "correct": "B",
        "solution": "$T = \\dfrac{2u\\sin\\theta}{g} = \\dfrac{2 \\times 20 \\times \\frac{1}{2}}{10} = 2\\,\\text{s}$."
      },
      "ours": [
        {
          "text": "A ball is thrown with speed $u = 40\\,\\text{m/s}$ at $30^\\circ$ above the horizontal ($g = 10\\,\\text{m/s}^2$). Its time of flight is",
          "options": ["2 s", "4 s", "6 s", "8 s"],
          "correct": 2,
          "solution": "$T = \\dfrac{2u\\sin\\theta}{g} = \\dfrac{2 \\times 40 \\times \\frac{1}{2}}{10} = 4\\,\\text{s}$.",
          "source": "AITS Day 12 · Q 7",
          "tag": "Same concept",
          "question_id": "q-aits12-007"
        }
      ]
    },
    {
      "n": 41,
      "subject": "Chemistry",
      "chapter": "Mole Concept and Stoichiometry",
      "jee": {
        "text": "The number of moles of oxygen atoms in 0.5 mol of $\\text{Al}_2(\\text{SO}_4)_3$ is ____.",
        "answer": "6",
        "solution": "One formula unit has $3 \\times 4 = 12$ oxygen atoms, so $0.5 \\times 12 = 6$ mol."
      },
      "ours": [
        {
          "text": "The number of moles of oxygen atoms in 0.25 mol of $\\text{Al}_2(\\text{SO}_4)_3$ is ____.",
          "answer": "3",
          "solution": "$0.25 \\times 12 = 3$ mol.",
          "source": "AITS Day 31 · Q 52",
          "tag": "Same concept",
          "question_id": "q-aits31-052"
        },
        {
          "text": "",
          "images": [ { "url": "https://files.jeelive.example/matched/2027-01-25-s1/q41-ours-2.png", "w": 1200, "h": 380 } ],
          "answer": "(C)",
          "solution_images": [ { "url": "https://files.jeelive.example/matched/2027-01-25-s1/q41-ours-2-solution.png", "w": 1200, "h": 520 } ],
          "source": "Chapter test · Mole Concept · Q 14",
          "tag": "Same question",
          "question_id": "q-chap-mole-014"
        }
      ]
    },
    {
      "n": 68,
      "subject": "Mathematics",
      "chapter": "Probability",
      "jee": {
        "text": "Two fair dice are thrown. The probability that the sum of the numbers is 7 is",
        "options": ["$\\dfrac{1}{6}$", "$\\dfrac{1}{12}$", "$\\dfrac{5}{36}$", "$\\dfrac{7}{36}$"],
        "correct": 1,
        "solution": "6 of the 36 equally likely results add up to 7, so the probability is $\\dfrac{6}{36} = \\dfrac{1}{6}$."
      },
      "ours": [
        {
          "text": "Two fair dice are thrown. The probability that the sum of the numbers is 8 is",
          "options": ["$\\dfrac{1}{6}$", "$\\dfrac{5}{36}$", "$\\dfrac{1}{9}$", "$\\dfrac{7}{36}$"],
          "correct": "B",
          "solution": "5 of the 36 results add up to 8, so the probability is $\\dfrac{5}{36}$.",
          "source": "AITS Day 44 · Q 70",
          "tag": "Same concept",
          "question_id": "q-aits44-070"
        }
      ]
    }
  ]
}
```

(The ids and the picture links in the example are made up.)

**The shift**

| Field | Type and limit | Meaning | When it is missing or wrong |
| --- | --- | --- | --- |
| `id` | `YYYY-MM-DD-sN`: the exam day in India, `-s`, the shift number 1 to 9 | the day, the shift number and the year shown everywhere are read from it | not exactly this shape (`2027-1-25-s1`, `2027-01-25-S1`, `…-s10`), or not a real date: **the whole shift is ignored** |
| `asked` | whole number 1 to 300 | how many questions the shift's paper had (75) | missing, or smaller than the number of matched questions: "18 matched" is shown instead of "18 of 75 matched", with no bar |
| `updated_at` | unix seconds | the moment of the last change. **Change it on every edit** | missing: the app's server reads the shift again every 10 minutes instead of only when it changed |
| `paper_id` | 6 to 80 letters, digits, `-` or `_` | the id of the shift's real paper (Part 2.4b) | missing, or no question of ours carries a `question_id`: no button, "paper jald yahan khulega" |
| `items` | list, the first 150 are read | **only the questions that matched**. The app counts them: that count is the "18" of "18 of 75" | empty: the shift shows "0 of 75 matched" and "Is shift mein koi match nahi mila" |

**One matched question** (an entry of `items`)

| Field | Type and limit | Meaning | When it is missing or wrong |
| --- | --- | --- | --- |
| `n` | whole number 1 to 300 | the question's number in the JEE paper: "Q12" on the card, and the order of the cards | missing: the card has no number and comes after the numbered ones, in the order written |
| `subject` | exactly `Physics`, `Chemistry` or `Mathematics` | the subject on the card, the pills, the chips on the shift's row | anything else ("Maths", "physics"): the question is shown and counted, but without a subject and outside every subject pill |
| `chapter` | text to 80 characters | shown next to the subject | missing: nothing is shown there |
| `jee` | a question (below) | the JEE Main question | missing, or it has neither words nor a picture: **the whole entry is left out and not counted** |
| `ours` | a list of 1 to 4 questions (below) | the question or questions of ours it matched | none that can be shown: **the whole entry is left out and not counted**. More than 4: the first 4 |

**A question** (the JEE one, and each of ours)

| Field | Type and limit | Meaning | When it is missing or wrong |
| --- | --- | --- | --- |
| `text` | to 6000 characters; maths in `$…$` (TeX), as in the website's typed questions | the question's words | longer text is cut. `""` is fine when there is a picture |
| `images` | list of `{ "url", "w", "h" }` or of plain links; the first 6 good ones | the question's pictures. `url`: **https**, no spaces, **to 600 characters**, opens **without sign-in**, **never expires**. `w`, `h`: whole numbers of pixels, both or neither | http, or a link with a space: that picture is dropped. A longer link is cut and will not open. Without `w` and `h` the page moves a little when the picture arrives |
| `options` | list of texts, to 6, each to 1500 characters | the options in order (A, B, C, D). **In the list they are never drawn**; they give the words of the right answer | **one empty option: none is kept**, and `correct` is lost with them. Then give the answer in `answer` |
| `correct` | the right option's place from 1 (`2`), or its letter (`"B"`) | which option is right | outside the options: ignored |
| `answer` | text to 300 characters | the right answer in words, for a question without option texts: `"8"`, `"(C)"` | missing, and no `correct`: no "SAHI JAWAB" |
| `solution` | to 6000 characters; maths in `$…$` | the worked solution | missing, and no solution picture: one of the two sentences of Part 2.2, point 5 |
| `solution_images` | as `images` | pictures of the solution | as `images` |

**Only on a question of ours**

| Field | Type and limit | Meaning | When it is missing or wrong |
| --- | --- | --- | --- |
| `source` | text to 80 characters | where ours was asked: "AITS Day 12 · Q 7" | missing: only "HAMARA QUESTION" |
| `tag` | text to 40 characters | how close the match is, shown in capitals on the seal: "Same question", "Same concept" | missing: the seal says "MATCHED" |
| `question_id` | 6 to 80 letters, digits, `-` or `_` | **this question's id inside the shift's real paper** (`questions[].id` of `GET /api/attempts/<id>`) | missing or wrong: the question is in the list, but it is not counted in the paper's "7 questions" and the JEE question does not appear under it in the player and the solutions |

A question needs `text` or at least one picture. **Both the JEE question and ours should come with their answer (`correct` or `answer`) and their solution (`solution` or `solution_images`):** every question has a Solution tab.

**What the app's server makes of the example above** (this is exactly what a phone receives from `GET /api/matched/2027-01-25-s1`; the questions are shortened here):

```
{"id": "2027-01-25-s1", "day": "2027-01-25", "shift": 1, "asked": 75, "matched": 3, "paper_id": "b7c1d2e3-4f50-4a61-9b72-8c93d0e1f2a3", "paper_questions": 4, "subjects": [{"name": "Physics", "n": 1}, {"name": "Chemistry", "n": 1}, {"name": "Mathematics", "n": 1}], "updated_at": 1800860400,
  "items": [
    … the first matched question …,
    {
      "n": 41,
      "subject": "Chemistry",
      "chapter": "Mole Concept and Stoichiometry",
      "jee": {
        "text": "The number of moles of oxygen atoms in 0.5 m…",
        "options": [],
        "images": [],
        "correct": null,
        "answer": "6",
        "solution": "One formula unit has $3 \\times 4 = 12$ oxyge…",
        "solution_images": []
      },
      "ours": [
        {
          "text": "The number of moles of oxygen atoms in 0.25…",
          "options": [],
          "images": [],
          "correct": null,
          "answer": "3",
          "solution": "$0.25 \\times 12 = 3$ mol.",
          "solution_images": [],
          "source": "AITS Day 31 · Q 52",
          "tag": "Same concept",
          "qid": "q-aits31-052"
        },
        {
          "text": "",
          "options": [],
          "images": [
            {
              "url": "https://files.jeelive.example/matched/2027-0…",
              "w": 1200,
              "h": 380
            }
          ],
          "correct": null,
          "answer": "(C)",
          "solution": "",
          "solution_images": [
            {
              "url": "https://files.jeelive.example/matched/2027-0…",
              "w": 1200,
              "h": 520
            }
          ],
          "source": "Chapter test · Mole Concept · Q 14",
          "tag": "Same question",
          "qid": "q-chap-mole-014"
        }
      ]
    },
    … the third matched question …
  ]
}
```

- `matched` = the entries that could be shown. `asked` is sent only when it is at least `matched`.
- `paper_id` is sent only when at least one of ours has a `question_id`; `paper_questions` = how many **different** `question_id` the shift has.
- `subjects` = the count for each of the three subjects, in the order Physics, Chemistry, Mathematics; a subject with none is left out.
- `correct` is sent as the option's place **from 0**; `qid` is the `question_id`.
- The list of all shifts (`GET /api/matched` of the app's server) is the same rows without `items`, newest first, with `total` = all matched questions of all published shifts. At most 200 shifts are listed.

## 2.4 What the website must have: three things

### 2.4a The super admin's page "Matched"

For every JEE Main shift the super admin enters (or imports) the questions of that shift that matched ours.

| On the page | What it is |
| --- | --- |
| The shift | the exam's day in India and the shift number (1 to 9). Its id is made from them: `2027-01-25-s1` |
| `asked` | how many questions the shift's paper had (75) |
| For each matched question | its number in the JEE paper; subject (one of the three, chosen from a list, not typed); chapter; the JEE Main question (words or pictures, its options if it has any, its right answer, its solution) |
| For each of ours it matched (1 to 4) | the question picked **from our own bank** (so that its id is known); where it was asked (`source`); how close the match is (`tag`); its answer; its solution |
| **Make the paper** | one button. It makes ONE ordinary paper of all our matched questions of the shift (2.4b), writes its id into the shift (`paper_id`) and each question's id inside that paper next to the question (`question_id`) |
| **Publish / take back** | a published shift is in the first door's list; a shift taken back leaves it. Nothing is deleted |
| **Home's card** | a switch with three positions: auto, on, off (Part 2.6) |

What the page should refuse or warn about **before** it lets a shift be published (each of these is silently dropped or shown wrongly by the app otherwise: Part 2.9):

- a subject that is not exactly one of the three;
- a JEE question or one of ours with neither words nor a picture;
- an option left empty while others are filled;
- a right answer that is not one of the options;
- a question with no answer at all, or with no solution (a warning);
- a picture that is not https, or does not open without sign-in (the page can try the link without cookies);
- more than 150 matched questions, more than 4 of ours for one question, text over the limits of Part 2.3;
- `asked` smaller than the number of matched questions;
- a paper that is missing, or one of ours without its `question_id` (a warning: that question is then only in the list).

And on every save of a published shift: **`updated_at` becomes the current time**, in the shift's document and in the list.

### 2.4b The real paper of a shift

An ordinary paper, like every mock. Nothing new is needed in the player or the result.

| Attribute | Value |
| --- | --- |
| Who can open it | **every signed-in student**: `GET /api/my/sets/<paper id>` answers for all of them, and `POST /api/sets/<paper id>/start` starts it, exactly like any other paper |
| `title` | for example "Matched · JEE Main 25 Jan 2027 · Shift 1" |
| `exam` | "JEE Main" |
| `rules` | **correct +4, wrong −1, skipped 0** (the shift's card says "+4 / −1" and counts the marks as questions × 4). `minutes`: the owner's rule by subject: every Mathematics question 3.2 minutes, Physics 2.4, Chemistry 1.6, the sum rounded up to a whole minute |
| `test_kind` | **`"matched"`** if a new kind is easy: the paper's page then says "Matched paper". Any existing kind also works, but the page then says what that kind says ("Full mock"; with `chapter`: "Chapter practice") |
| Catalogue | it need not be listed anywhere: the app opens it by its id |
| Its questions | all our matched questions of the shift, each once. Each keeps its subject, its pieces, its key and its solution |
| From there | attempts, autosave, deadline, result, analysis, solutions, My Tests: as for every paper |

**The one thing that matters most:** the id every question has **inside this paper** (`questions[].id` of `GET /api/attempts/<id>`, and the question ids of `GET /api/attempts/<id>/results`) must be written next to that question in the shift, as `question_id`. That is how the app finds the JEE Main question to show under it. It is also what switches the button on, and what the card counts as "7 questions". The attempt and the result must carry the paper's id as `set_id`, as they do for every paper today.

**Keep the paper and the shift in step.** If a matched question is added to a published shift later, either the paper gets it too (and the question its `question_id`), or it stays in the list only. Do not take a question out of a paper students have already attempted.

### 2.4c Two public read doors

No sign-in: the Matched pages are public. **The app's server reads them, not the phones.** Every 2 minutes it asks the first; it asks the second only for a shift that is new or has changed.

**The list**

```
GET /api/matched
```

```json
{
  "card": "auto",
  "shifts": [
    { "id": "2027-01-25-s2", "updated_at": 1800882000 },
    { "id": "2027-01-25-s1", "updated_at": 1800860400 }
  ]
}
```

| Field | Meaning |
| --- | --- |
| `shifts` | **only the published shifts.** A list is required: with anything else the app's server changes nothing. Each entry: the shift's `id` and its `updated_at` (an entry may also be just the id) |
| `shifts[].updated_at` | **the same number as `updated_at` inside that shift's document.** The app's server compares the two: when they differ it reads the shift again |
| `card` | optional: `"auto"`, `"on"` or `"off"` = the super admin's switch for Home's card (Part 2.6). Any other value is ignored |

**One shift**

```
GET /api/matched/2027-01-25-s1          404 when it is not published
```

The document of Part 2.3 (`id`, `asked`, `updated_at`, `paper_id`, `items`).

Rules of the two doors:

- Plain JSON, or the usual envelope **with `meta`**.
- **Pictures in a shift:** plain https links that open **without sign-in** and **do not expire**. Not the signed links of a paper: the app's server keeps its copy of a shift until the shift changes. A question of ours that exists only as cut pictures: give its question picture or pictures in `images`, its answer in `answer`, and its solution picture or pictures in `solution_images`.
- Limits read by the app: 200 shifts, 150 matched questions a shift, 4 of ours for one question.
- Until the doors exist they answer 404 and nothing changes in the app. That is the state on 30 Nov 2026.

## 2.5 How the shifts reach the app

The app's server keeps its own copy of every shift, in its own database, so the Matched pages stay up and fast while the website is busy. One pass runs **every 2 minutes**, in every process of the app's server:

1. It asks the list (`GET /api/matched` of the website). If the answer is not a list of shifts (404, an error, something else), **nothing is changed** and what the app has keeps being shown.
2. For every shift of the list it decides whether to read the shift's document:

| The app's server reads a shift's document when | Otherwise |
| --- | --- |
| it does not have the shift yet | it is not read |
| it has it, but hidden (the shift was taken back and is published again) | |
| the list's `updated_at` differs from the one in its copy | |
| the list sends no `updated_at` and its copy is older than 10 minutes | |

3. **At most 20 shifts are read in one pass.** A first load of 50 shifts arrives over three passes (about 6 minutes).
4. A shift that was read is written into the copy as published. A document that is not a shift (a wrong id) is skipped and tried again on the next pass.
5. A shift the app's server has from the website, and the list **no longer names**, is **hidden** (never deleted). Publishing it again brings it back.
6. If the list carries `card`, that word is written as Home's card switch (Part 2.6).

Why point 12 of Part 0.4 matters: when a shift's own `updated_at` and the list's are not the same number, that shift looks changed on every pass. It is read again every 2 minutes for ever, and with more than 20 such shifts the ones further down the list are **never** read.

**How long a change takes to reach a student**

| Step | At most |
| --- | --- |
| the website's change is picked up by the next pass | 2 minutes |
| the app's server answers the phone from its own short memory | 1 minute (sometimes 2, when hardly anyone is asking) |
| the phone, or a cache on the way, holds the answer | 1 minute |
| **together** | **usually within 3 minutes, about 5 at the outside**. The student sees it on opening the page, on coming back to it, or on pulling it down |

Only shifts that came from the website are ever hidden by the copy. A shift written into the app's database by hand (as the preview's samples are) is left alone, unless the website publishes a shift with the same id: then the website's shift takes its place. **A sample is shown only by the app's own preview** (Part 2.12): a server in production never lists one.

## 2.6 Home's card and the sign-in bar: when they are on

One switch decides both: Home's Matched card (in the All India series card's place) and the Matched bar on the sign-in screen. **They are also the only ways into Matched:** with the switch at `off`, no student can reach the Matched pages from the app, even when shifts are published.

| The switch says | Meaning |
| --- | --- |
| `auto` | on **as soon as one shift is published** (the owner, 26 Nov 2026: on the day of JEE Main's first shift itself). "Published" means the shift is in the app server's list (`GET /api/matched` of the app's server), so about 5 minutes after the super admin publishes it. **And in any case from the day after the All India series' last day**, India time, also with no shift: the app's server reads that day from the website's own schedule (`last_date` of `GET /api/series/all-india-jee`) every 15 minutes and remembers it. On 30 Nov 2026 the website says the series runs **9 Dec 2026 to 27 Jan 2027**, so with no shift at all the card comes on at 00:00 on **28 Jan 2027**. If the only published shift is taken back while the series still runs, the All India card comes back |
| `on` | on now, whatever is published and whatever the dates are |
| `off` | never, also when shifts are published |

**The All India series while Matched has its place.** For the series' remaining days it is a bar right under the Matched card (Part 2.2, picture 10). There is no switch for the bar: the app shows it while the series' own `today` is not past its `last_date` (both from `GET /api/series/all-india-jee`), and drops it the day after. If the website moves the series' last day, the bar and the card's latest day move with it.

**Where this rule is.** The first-shift rule and the bar were built on 26 Nov 2026. **The rule is in production's server since the owner's Publish of that day** (live at 14:40 UTC); the bar is a screen, and a phone shows it with an app build made after that Publish. Before the exam session, ask the app side to confirm on production that publishing a shift turns the card.

**Who holds the switch,** strongest first:

1. **The super admin, through the website:** `card` in the list door (Part 2.4c). When the website sends it, the app's server takes it over on every pass (every 2 minutes).
2. **The last word written in the app's database** (the row `matched:card`). It stays in force when the website sends no `card`. The app side can write it by hand, signed `by: "owner"`; a `card` from the website overwrites it within 2 minutes. **A word that nobody signed counts only on the app's own preview** (the samples' switch is such a word, Part 2.12): in production it is passed over.
3. **The word in the app server's code:** `auto`. Used when nothing else is set, which is how production is meant to run.

**How fast a phone follows:** the app's server learns the switch within about 3 minutes, and a newly published shift within about 5. A phone asks when the app is opened, and again when it is brought back after half an hour or more; it remembers the last answer, so the right card is there from the first moment of the next launch, also without a network.

**Good to know**

- **With `auto` nothing has to be switched by hand:** publishing the first shift is what puts Matched on Home. If that shift is published late, the card turns late.
- **To put Matched on Home before any shift is published** (the card and the page then say that matches will appear after every shift, Part 2.2), set `on`.
- **If a new series is later run under the same address:** while a shift is published the Matched card stays, and the bar comes back for that series' days. With no shift published, `auto` shows the All India card again until that series ends.
- **A phone with an app version from before 26 Nov 2026's work** follows the same switch but has no bar: it shows the Matched card alone, and the series is reached from "all india series" under Explore.

## 2.7 The JEE question under ours, in the player and the solutions

- The phone keeps a small list of **papers it knows to be Matched papers**: the `paper_id` of every shift it has shown (Home's card, the Matched page, a shift's page), up to 300.
- When a paper is opened in the player or in the solutions and its id (`set_id` of the attempt or the result) is on that list, the phone asks the app's server once: `GET /api/matched/paper/<paper id>` → the published shift whose paper this is. For each question on screen it looks for the one of ours whose `question_id` is that question's id, and shows the JEE question that matched it.
- In the player: the JEE question without options and without its answer. In the solutions: with its answer and its solution.
- **An ordinary paper costs nothing:** its id is not on the list, so nothing is asked and nothing is shown.
- When two shifts name the same paper, the newer shift is used. When the shift is taken back, the panel is gone.
- **A limit to know:** a phone that has never shown Matched (a new phone that opens the paper straight from My Tests) does not know the paper is a Matched paper, and shows the paper without the panels until Home's card or a Matched page has been on its screen once.

## 2.8 The super admin's runbook

The exact buttons are the website's own (Part 2.4a). This is what has to be true, in order.

**Once, before the exam session**

1. The website's Matched page, the paper maker and the two doors have been run on a test setup together with the app side (Part 2.11). The first shift ever published is the first true end-to-end run.
2. Home's card (Part 2.6): **leave the switch at `auto`.** The owner decided on 26 Nov 2026 that Matched takes the All India card's place on the day of JEE Main's first shift: with `auto`, publishing the first shift does it, and the All India series stays as a bar under the card until its last day. Nothing is switched by hand. **Before the session, ask the app side to confirm that production has this rule** (it arrives with the owner's next Publish of the app; without it `auto` waits for 28 Jan 2027 and `on` would be needed).
3. With the owner: fix the wording of `source` and `tag` once, and keep to it (below).
4. The app side hides the preview's made-up sample shifts before the first real shift.

**After every JEE Main shift**

| Step | What to do | What must be true afterwards |
| --- | --- | --- |
| 1 | Open a new shift: the exam's day (India date) and the shift number | its id reads `2027-01-25-s1`: four digits, two, two, `-s`, one digit |
| 2 | Enter how many questions the paper had (`asked`: 75) | |
| 3 | For each question that matched: its number in the JEE paper, subject (from the list of three), chapter, the JEE question with its right answer and its solution | words or a picture; an answer; a solution |
| 4 | For each of ours it matched (1 to 4): pick it from our bank; write where it was asked and how close the match is; its answer and solution | the question is the right one from the bank; `source` and `tag` in the agreed wording |
| 5 | Go through the check list below for every question | |
| 6 | Press "Make the paper" | the paper has as many questions as there are different questions of ours in the shift; +4 / −1; its minutes follow the subject rule; every one of ours shows its `question_id` |
| 7 | Open the paper as a test student | the paper's page opens; the questions and their keys are right |
| 8 | Publish | the shift is in the first door's list |
| 9 | Look at it in the app within about 5 minutes | the row's count, every card (both tabs), the three facts on the top card, the button, the paper; the JEE question under ours in the solutions. **After the first shift of the session also:** close the app and open it again; Home shows the Matched card, and the All India bar under it |

**The check list for one matched question**

- The JEE question is word for word what was asked in that shift, with the right question number.
- Ours really is the question named in `source`, and the `tag` says honestly how close the two are.
- The subject is one of the three, from the list.
- Both questions have their right answer and their solution.
- Every option has words (or none is entered and the answer is written in `answer`).
- Every picture opens in a private browser window (no sign-in), and is a file that will stay where it is.
- Maths is written in `$…$` like in the website's typed questions.

**Wording to keep the same on every shift** (the app shows these as they are written)

| Field | Use | Length |
| --- | --- | --- |
| `source` | where ours was asked, the test and the question number: "AITS Day 12 · Q 7", "Chapter test · Kinematics · Q 14" | 80 characters |
| `tag` | how close, in two or three words. Shown in capitals on a yellow seal: "Same question", "Same concept" | 40 characters |

**Afterwards**

- **A correction:** change the shift and save. `updated_at` must change (the page does this by itself). The app shows the correction within about 5 minutes.
- **Taking a shift back:** unpublish it. It leaves the app within about 5 minutes. **Never delete it.** Publishing again brings it back.
- **Home's card:** `auto`, `on` or `off` on the same page. With `auto` the first published shift turns the card on by itself. A phone follows the next time the app is opened.

## 2.9 Mistakes, and what the student would see

| What went wrong | What the app shows |
| --- | --- |
| The subject is written "Maths", "physics", "PHY" | the question is shown and counted, but with no subject on its card, in no subject pill and in no subject chip |
| One option is left empty | none of that question's options is kept. If the right answer was given as an option's place, **the right answer is lost too**: no "SAHI JAWAB" unless `answer` is filled |
| `correct` names an option that is not there ("E" with four options) | no "SAHI JAWAB" unless `answer` is filled |
| A picture link is http, or has a space in it | that picture is not shown at all |
| A picture link needs sign-in, or has expired | "Picture load nahi hui. Dobara try karo" in place of the picture |
| A picture link is longer than 600 characters | it is cut and does not open |
| The JEE question has neither words nor a picture, or none of ours can be shown | **the whole question disappears** and the count drops ("6 of 75" becomes "5 of 75") |
| `asked` is smaller than the number of matched questions | "18 matched", without "of 75" and without the bar |
| More than 4 of ours for one question | the first 4 |
| More than 150 matched questions in a shift | the first 150 entries |
| `n` is missing | the card has no question number and comes after the numbered ones |
| The shift's id has another shape (`2027-1-25-s1`, `…-S1`, `…-s10`) | the shift is not shown at all |
| `paper_id` is there, but no question of ours has a `question_id` | no button: "Is shift ke matched sawaalon ka paper jald yahan khulega." |
| A `question_id` is not the question's id inside the paper | the button works, but the card's "7 questions" may be wrong, and the JEE question does not appear under that question in the player and the solutions |
| The paper is not marked +4 / −1 | the shift's card says "+4 / −1" and counts the marks as questions × 4; the paper's own page says otherwise |
| The paper is not open to every signed-in student | "Attempt all matched" leads to the paper's page with the website's error |
| `updated_at` was not changed after an edit | the edit does not reach the app |
| The list's `updated_at` and the shift's own are different numbers | the app's server reads that shift again every 2 minutes, for ever; with more than 20 such shifts, later ones are never read |
| A shift is published with no matched question | a row "0 of 75 matched", and on its page "Is shift mein koi match nahi mila" |
| Text longer than the limits of Part 2.3 | it is cut at the limit |
| A question has no solution | the Solution tab says "Is question ka solution abhi nahi aaya." (or, with only the answer, "Iska likha hua solution abhi nahi hai; sahi jawab upar diya hai.") |
| Two shifts name the same paper | the newer shift's questions are shown under that paper's questions |

## 2.10 What happens when…

| Situation | What happens |
| --- | --- |
| The website is slow or down | the Matched pages keep working: they are answered from the app server's own copy. New shifts and corrections wait until the website answers again |
| The website's list door answers 404, an error, or something that is not a list of shifts | nothing is changed in the app |
| The app's server restarts | nothing is lost: the shifts, the card's word and the series' last day are in its database |
| A shift is taken back while a student is reading it | on the next read: "Yeh shift ab yahan nahi hai." It is gone from the list |
| A person without an account taps "Attempt all matched" | the sign-up sheet; after signing up or in, back on the same shift |
| A link to a shift that is not published is opened | "Yeh shift ab yahan nahi hai." |
| The phone has no network | Home shows the card the phone last knew. A list read less than 10 minutes ago is shown; otherwise "Matched abhi load nahi ho paaya. Dobara try karo." |
| The first shift is published (or the series ends) while a student has the app open | Home changes when the student comes back to the app after half an hour or more, or opens it afresh: the phone asks for the switch again then |
| The card is on and no shift is published (`on`, or the series is over) | the card and the page say that matches will appear after every shift |
| The switch is `off` and shifts are published | nobody can reach Matched from the app (Part 2.6) |
| The only published shift is taken back while the series still runs (`auto`) | Home goes back to the All India card, at each phone's next app launch |
| The series' last day has passed | the All India bar under the Matched card is gone; the series and its archive are under Explore |
| A phone has an app version from before the All India bar | the Matched card alone; the series is under Explore |
| The paper is opened on a phone that never showed Matched | the paper works; the JEE questions are not shown under ours (Part 2.7) |

## 2.11 Checks for the website agent

On a test setup. `<website>` is the website's API, `<app server>` the app's server that reads it (tell the app side which one).

**The two doors** (no cookies)

- `curl -s https://<website>/api/matched` → 200; `shifts` holds only published shifts, each with `id` and `updated_at`.
- `curl -s https://<website>/api/matched/2027-01-25-s1` → 200, the document of Part 2.3; its `updated_at` is the same number as in the list. A shift that is not published → 404.
- Every picture link of the shift opens in a private browser window.

**The paper** (as a signed-in test student)

- `GET /api/my/sets/<paper_id>` → 200 for any student; `rules` +4 / −1 / 0; `minutes` by the subject rule; `test_kind` "matched".
- Start it. `GET /api/attempts/<id>` → `set_id` is the `paper_id`; the `questions[].id` are exactly the shift's `question_id`s, no more and no fewer.
- Submit it. `GET /api/attempts/<id>/results` → the same `set_id` and question ids.

**Through the app's server** (2 to 5 minutes after publishing)

- `curl -s https://<app server>/api/matched` → the shift is in `shifts`.
- `curl -s https://<app server>/api/matched/2027-01-25-s1` → **`matched` equals the number of questions entered** (lower = something was left out: Part 2.9); **`paper_questions` equals the number of questions in the paper**; the numbers in `subjects` add up to `matched`; `paper_id` is the paper.
- `curl -s https://<app server>/api/matched/paper/<paper_id>` → the same shift.
- Change a question and save → the change is there within 5 minutes. Unpublish → 404 within 5 minutes. Publish again → back.
- Set `card` to `on` → `curl -s https://<app server>/api/app/switches` → `"matched": true` within about 3 minutes. `off` → `false`. `auto` → `true` while a shift is published (unpublish the last one → `false` within about 5 minutes, as long as the series has not ended); with none, by the series' date.

**Then in the app:** the page, the shift, a card's two tabs, the sign-up sheet, the paper, the JEE question under ours in the player and in the solutions.

## 2.12 Limits, what was not checked, and the samples on the preview

**What the app cannot show without a new build**

- video solutions; a picture that needs sign-in;
- more than 4 of ours for one JEE question;
- a subject other than Physics, Chemistry, Mathematics (it shows, without a name and without a pill);
- one paper across several shifts (the button is per shift);
- marking other than +4 / −1 on the shift's card;
- a way into Matched while the card's switch is off.

**Not checked**

- Anything on a real phone. Everything was walked in the app's web preview, at a phone's size.
- **One real shift going all the way from the website to a phone:** the two doors and the real paper do not exist yet. The copy of the website's shifts has automated tests against a stand-in for the website.
- **The JEE question under ours while a paper is being solved** (that needs a started attempt). It was seen in the solutions of a finished paper.
- Signing up from the sheet to the end. The sheet, the sign-up form with its note, and the way back to the shift after **signing in** were walked.
- A shift with pictures: the sample shifts are typed questions.
- **The All India bar on a real day of the series:** the series begins on 9 Dec 2026. On the preview the bar was seen before the series ("50 DAYS", "Starts 9 Dec", a tap opens the series hub) and, with the browser answering the schedule as a day of the series, as "DAY 46 / 50", "Live today · Start today's test" (at a phone's usual width and at a narrow one). Its tap into a paper was not pressed.
- **The card turning on with the first shift, against production:** the rule is covered by automated tests of the app's server; on the preview the card is switched `on` by hand, so `auto` was not watched there.

**The samples on the preview** (30 Nov 2026)

- Three made-up shifts are published on the **preview's** database, for the owner's eyes: `2027-01-22-s1` (6 matched questions), `2027-01-22-s2` (3), `2027-01-24-s1` (2). So that the button and the JEE question under ours can be seen, the first one names a real paper of the website as a stand-in (the chapter test "01 Sets and Relations").
- Home's card is switched `on` by hand on the preview. (With the samples published it would be on under `auto` too, by the first-shift rule.)
- They are taken back with `python3 backend/tests/matched_sample.py hide` (and shown with `show`). Nothing is deleted. The tool refuses to write into a database that is not the workspace's own.
- **A sample never leaves the workspace (since 27 Nov 2026).** The app's server shows a shift marked `sample: true`, and follows the samples' own switch, only when it is the workspace's own server (its database runs on the same machine). Any other server, production above all, leaves them out of the list, answers 404 for their pages and their paper, and does not turn Home's card for them, **whatever its database holds**. Checked by `backend/tests/test_samples_stay_home.py`, also against the preview's own database read the way production would read it: 3 samples kept in, no shift given out, the card off.
- **Production has none of this** (checked, Part 3.7). The day the website publishes a real shift with the id of a sample, the website's shift takes the sample's place.

# Part 3 — Reference

## 3.1 Every address

**The app's own server** (the app calls these; base address: the app's server, then `/api`)

| Address | Who may call | What it gives | Other answers |
| --- | --- | --- | --- |
| `GET /api/choice/bank` | a signed-in student (a short pass in the `Authorization` header) | the chapters of the three subjects with their tests, the owner's rules, `pick` / `random`, and `misfire` (Part 4.8: `true` only when door A says exactly `true`) | `{ "ready": false, "misfire": … }` when there is no chapter at all; 401 without a pass; 401 with the code `website_session` when the website wants a fresh session; 503 when the website does not answer |
| `GET /api/choice/chapters/<id>` | a signed-in student | door B's questions in the shape the app draws; everything else dropped | 404 no questions to choose; 401; 503 |
| `POST /api/jl/choice/papers` | the student's own session | passed on to the website's door C as it is | the website's own answer |
| `GET /api/matched` | everyone | all published shifts, newest first, without their questions; `total` | |
| `GET /api/matched/<shift id>` | everyone | one shift with its questions | 404 not published; 422 an id of another shape |
| `GET /api/matched/paper/<paper id>` | everyone | the published shift whose real paper this is | 404 |
| `GET /api/app/switches` | everyone | `{ "pictures": …, "matched": true or false }`: whether Home shows the Matched card | |
| `DELETE /api/rf/dream/mocks/<attempt id>` | a signed-in student | takes a paper that is no full mock out of that account's Dream College meter, for good | |

**The website: doors in use today** (nothing to build; do not change their fields without telling the app side). These are the ones the two new features lean on. **The whole list of the website's doors the app uses is in Part 7.2.**

| Door | Used for |
| --- | --- |
| `GET /api/exam-navigation/jee-main/catalogue?kind=chapters&subject=…&q=&page=…` | the chapters of Student Choice (the app's server), and the student's own state of each test (the phone). Fields: Part 1.5 |
| `GET /api/my/sets/<id>` | the paper's page; also the paper's `test_kind` for the Dream College meter |
| `POST /api/sets/<id>/start` | starting a paper |
| `GET /api/attempts/<id>` | the player: `set_id`, `questions[].id` |
| `GET /api/attempts/<id>/results` | the result: `set_id`, the question ids, `test_kind` |
| `GET /api/my/tests` | My Tests; the Dream College meter's first read on a new phone |
| `GET /api/series/all-india-jee` | `today` and `last_date`: the All India bar shows under the Matched card until `last_date`; the day after it, Home's card turns to Matched also when no shift is published |
| the sign-in and session doors | unchanged |

**The website: doors to build**

| Door | For | Part |
| --- | --- | --- |
| `GET /api/choice/bank?exam=jee-main` | Student Choice: the switch | 1.6, door A |
| `GET /api/choice/chapters/<set id>/questions?page=N` | Student Choice: a chapter's questions without options | 1.6, door B |
| `POST /api/choice/papers` | Student Choice: make the paper | 1.6, door C |
| `GET /api/matched` | Matched: the list of published shifts, and the card's switch | 2.4c |
| `GET /api/matched/<shift id>` | Matched: one shift | 2.4c |
| `"misfire": true` in door A; door C with `mode: "misfire"`; `GET /api/my/misfire/mocks` | the Misfire Mock | 4.8 |

And three changes to what exists: `rules.minutes` of the chapter-wise sets (Part 1.8); `test_kind` "choice" and "matched" on those papers and their results; `test_kind` on the items of `GET /api/my/tests` (Part 1.9). For the Misfire Mock also `test_kind` "misfire", and `misfire: { understood, total }` in its result (Part 4.8).

## 3.2 Every number

**Student Choice**

| Number | Value |
| --- | --- |
| Most questions in a made paper | 75 (the website may lower it, never raise it) |
| Fewest in a random mock | 3 |
| Marking | +4, −1, 0 |
| Minutes a question brings | Mathematics 3.2, Physics 2.4, Chemistry 1.6; the sum rounded up |
| Longest time of a whole chapter test (the owner's rule; the website sets it) | 180 minutes. A made paper is not cut (75 Mathematics questions: 240) |
| Other minutes per question the website may send | 0.5 to 10 each |
| A top per subject the website may send | 1 to 75 |
| Random mock: number box and quick buttons | starts at 30; buttons 15, 30, 45, 60, 75 |
| Chapters shown for one subject | 120 |
| Pages of the catalogue read for one subject | 12 |
| A chapter: its question count; its number; its title | 1 to 5000; 1 to 999; 120 characters |
| A chapter's test: marks; right; wrong; minutes | 1 to 20000; 1 to 20; −20 to 0; 1 to 1000 |
| Door B: pages read; questions kept; pictures of a question | 6; 300; 4 |
| Door B: a question's words; a picture link; an id | 3000 characters; 900 characters; 6 to 80 characters |
| The app's server keeps the chapter list | 2 minutes (and answers 2 more while it reads a fresh copy) |
| The app's server keeps a chapter's questions | 5 minutes (and answers 5 more while it reads a fresh copy) |
| The student's pass for the app's server | 15 minutes, renewed by the app |
| Ticked chapters kept on a phone | 300 |
| Search: letters typed; words used | 60; 8 |
| Dream College meter: a full mock (JEE Main) | 68 questions or more and 150 marks or more, and not a chapter test or a Student Choice paper |

**Matched**

| Number | Value |
| --- | --- |
| Shifts listed | 200 |
| Matched questions read in a shift | 150 |
| Of ours for one JEE question | 4 |
| Options; pictures; solution pictures of a question | 6; 6; 6 |
| Words: question; an option; answer; solution | 6000; 1500; 300; 6000 characters |
| Words: source; tag; chapter | 80; 40; 80 characters |
| A picture link | 600 characters, https |
| Question number in the JEE paper; `asked` | 1 to 300; 1 to 300 |
| Shift number | 1 to 9 |
| An id (paper, question) | 6 to 80 letters, digits, `-` or `_` |
| The copy of the website's shifts | every 2 minutes; 20 shifts read in one pass; a shift without `updated_at` read again every 10 minutes |
| The series' last day | read every 15 minutes (2 minutes after a miss) |
| The card's switch in the app's database | read again at most once a minute |
| The app's server keeps each Matched answer | 1 minute (and answers 1 more while it reads a fresh copy) |
| A phone asks for the switch | when the app is opened, and when it comes back after 30 minutes or more |
| Matched papers a phone remembers | 300 |
| Marks on the shift's card | questions × 4 |

## 3.3 Where data is kept

**The app server's database**

| Where | What |
| --- | --- |
| collection `matched_shifts` | one document per shift: `_id` (the shift's id), `published`, `asked`, `updated_at`, `paper_id`, `items`; `source: "website"` and `synced_at` on a shift copied from the website; `sample: true` on the preview's made-up shifts |
| `rf_meta`, row `matched:card` | Home's card: `on`, `off` or `auto`, and `by`: who wrote it (`website`, `owner`, or `sample` for the preview's samples). Outside the app's own preview only a word by `website` or `owner` counts |
| `rf_meta`, row `matched:aits_last_day` | the All India series' last day, as last read from the website |
| `rf_meta`, row `choice:sample` and collection `choice_sample` | **preview only:** made-up chapters and questions for walking the question-picking screens. Off. Production has no such row |
| `rf_dreams`, field `dropped` | papers taken out of a student's Dream College meter (up to 200 for an account) |

Nothing about Student Choice is written anywhere on the app's server: no chapter, no question, no student's choice.

**The phone**

| Key | What |
| --- | --- |
| `choice.chapters.<account id>` | the ticked chapters of that account |
| `matched.on` | the last answer of the card's switch |
| `matched.papers` | the ids of the Matched papers this phone has seen |
| the phone's short copies of the chapter list and of the Matched list | shown at once when a screen opens, then read again |

## 3.4 Switches and ways back

| To do this | Do this | Who | How fast |
| --- | --- | --- | --- |
| Close question picking, or the random mock | door A: `"pick": false` or `"random": false` (or 404 for both) | the website | 2 to 4 minutes |
| Lower the top of a made paper, cap a subject | door A: `max_questions`, `max_per_subject` | the website | 2 to 4 minutes |
| Take one chapter out of Student Choice | take that chapter-wise test back on the website | the super admin | about 4 minutes |
| Empty Student Choice | hide the Chapter-wise section: the tile stays and says "Chapters abhi nahi mile" | the super admin | about 4 minutes |
| Take the Student Choice tile off Home | **there is no switch:** a new app build | the app side | a new build |
| Turn Home's Matched card and the sign-in bar on or off | `card` in the website's list door; or the row `matched:card` in the app's database, written with `by: "owner"`, when the website sends no `card` | the super admin; the app side | about 3 minutes, then at each phone's next app launch |
| Take one shift back | unpublish it on the website | the super admin | about 5 minutes |
| Take a shift back when the website cannot | set `published` to `false` on its document in `matched_shifts` (a shift the website still lists comes back on the next pass) | the app side | 1 to 2 minutes |
| Stop the JEE question showing under ours for a paper | take the shift back, or take the `question_id`s out and save | the super admin | about 5 minutes |
| Hide the preview's samples | `python3 backend/tests/matched_sample.py hide`; `python3 backend/tests/choice_sample.py hide`. (A server that is not the workspace's own never shows them anyway: Part 2.12) | the app side | 1 to 2 minutes |

None of these needs an app update, except taking the tile off Home.

## 3.5 Every sentence a student can read

**Student Choice**

| Where | Words | When |
| --- | --- | --- |
| Home tile | STUDENT CHOICE · apne chapters chuno · NEW | always |
| First screen, top | Student Choice · JEE MAIN · CHAPTER-WISE SAWAAL · Apne chapters, apni marzi. | today |
| | Apna paper, apni marzi. (small line: Apna paper khud banao) | when a way of making a paper is open |
| First screen, text | JEE Main ke chapter-wise sawaal, aapke chune chapters ke hisaab se. Result, analysis aur solutions har paper ki tarah milte hain. | today |
| | JEE Main ke chapter-wise sawaalon mein se chapters aur sawaal khud chuno. Result, analysis aur solutions har paper ki tarah milte hain. | question picking open |
| Card | Chapters chuno: Physics, Chemistry aur Maths ke chapters tick karo. Har chune chapter ka poora test milega: ek-ek karke do. | today |
| Card | Aapke chapter tests: Chune hue 3 chapters ke test: shuru karo, jaari rakho ya result dekho. | chapters are ticked |
| Card | Sawaal khud chuno: Subject, phir chapters, phir sawaal. Sirf sawaal dikhte hain, options paper mein milte hain. | question picking open |
| Card | Random mock: Bas sawaalon ki ginti batao. Physics, Chemistry aur Maths mile-jule aayenge, JEE Main ki tarah. | random mock open |
| Coming soon | Jald aa raha hai. Sawaal khud chunna. Chune chapters ke sawaal dekho (bina options), jo chahiye tick karo, aur un sab ka ek hi paper banao: 75 sawaal tak. Random mock. Bas ginti batao; Physics, Chemistry aur Maths ke sawaal mile-jule aayenge, JEE Main ki tarah. Khulte hi yahin dikhega, app update kiye bina. | while a way is closed |
| Time | Banaye hue paper ka time (later: Time kaise milta hai). Har sawaal apne subject ka time laata hai, isliye chhota paper chhota time paata hai. 25 + 25 + 25 sawaal = 3 hr. | always |
| Time, last sentence | Yeh time aapke banaye paper par lagega (sawaal chunna aur random mock). Poore chapter test ka time uske page par likha hota hai (abhi 1 hr). | today |
| | Poore chapter test ko bhi isi hisaab se time milta hai: jitne sawaal, utna time (zyada se zyada 3 hr). | the day every chapter test has its time by the rule of Part 1.8 |
| No chapters | Chapters abhi nahi mile. Student Choice ke sawaal JEE Main ke chapter-wise sawaal hi hain. Abhi koi chapter khula nahi mila. Thodi der mein dobara dekho, ya chapter-wise tests kholo. (button: Chapter-wise tests) | the website lists no chapter-wise test |
| Step 1 | Chapters chuno · Student Choice · Step 1 of 2 · Chapter ka naam likho… | |
| Step 1 | Jitne chahiye utne chapter tick karo, kisi bhi subject se. Agle step mein har chune chapter ka poora test milega. | today |
| Search | 3 chapters mile · teeno subjects mein dhoonda | chapters found |
| Search | Is naam ka chapter nahi mila. Milte-julte naam: | only near spellings found |
| Search | Is naam ka chapter nahi mila. Spelling dekh lo, ya subject se chapter chuno. (button: Search hatao) | nothing found |
| Step 1, bar | Chapter chuno · Kam se kam ek chapter tick karo | nothing ticked |
| Step 1, bar | 3 chapters chune · 3 tests · 165 sawaal · Tests dekho | chapters ticked |
| Step 2, tests | Aapke chapter tests · Student Choice · Step 2 of 2 · STUDENT CHOICE · AAPKE CHAPTER TESTS · 3 chapter tests · 2 ho gaye · Ho gaye · Chal rahe · Baaki | |
| Step 2, tests | Har chapter ka poora test hai: jo chaho pehle do, ek-ek karke. Result, analysis aur solutions har paper ki tarah milte hain. | |
| Step 2, a row | 68 Q · 60 min · +4/-1 · 272 marks · Start (or In progress · Resume, or Completed · Result) · Chapters badlo | |
| Step 2, questions | Sawaal chuno · Maths · 12 sawaal · yahan sirf sawaal hain, options paper mein milenge | question picking open |
| Step 2, questions | 75 sawaal ho gaye: ek paper mein isse zyada nahi. Koi hatao, tab naya chuno. | the 76th tap |
| Step 2, questions | Physics ke 25 sawaal ho gaye. Koi hatao, tab naya chuno. | a subject's top is reached |
| Step 2, questions | Is chapter mein sawaal nahi mile. Doosra chapter chuno. | the chapter's list is empty |
| Step 2, bar | 7 / 75 sawaal · 17 min · 28 marks · Paper banao (nothing chosen: Sawaal par tap karke chuno) | |
| Sheet | Aapka paper. Poore 28 marks. Sahi jawab +4, galat -1, chhoda hua 0. Paper Physics, Chemistry, Maths ke order mein banega; result, analysis aur solutions har paper ki tarah milenge. (buttons: Haan, paper banao · Aur sawaal chuno) | "Paper banao" |
| Random mock | Bas ginti batao. Sawaal Physics, Chemistry, Maths se barabar aur mile-jule aayenge, JEE Main ke paper ki tarah. Kitne sawaal? (3 se 75) | |
| Random mock | Poore 120 marks · sahi +4, galat -1, chhoda 0 · time 1 hr 12 min (button: Random mock banao) | a good number |
| Random mock | 3 se 75 ke beech ginti likho. | a number outside the range |
| Trouble | Sawaal abhi load nahi ho paaye. Dobara try karo. | the list could not be read |
| Trouble | Is chapter ke sawaal abhi yahan nahi khul paaye. Doosra chapter chuno, ya thodi der mein dobara dekho. | a chapter's questions could not be opened |
| Trouble | Is sawaal ki picture load nahi hui. | a question's picture did not load |
| Trouble | Paper banana abhi jeelive.ai se jud raha hai. Thodi der mein yeh khul jayega; aapke chune sawaal yahin rahenge. | door C answers 404 or 405 |
| Trouble | Paper ban nahi paaya. Dobara try karo. / Mock ban nahi paaya. Dobara try karo. | the paper could not be made |
| Trouble | Connection interrupted. Please try again. / Please sign in again. | no network; the session could not be renewed |

**Matched**

| Where | Words | When |
| --- | --- | --- |
| Everywhere | MATCHED · JEE Mains questions matched with ours | |
| Home | Matched with JEE Main · view all · JEE MAIN · 3 SHIFTS · 11 questions matched · 24 Jan · Shift 1, latest shift · See matched questions | shifts are published |
| Home | JEE Main ke har shift ke baad yahan woh questions aayenge jo hamare questions se match hue. (button: Open Matched) | no shift yet |
| Home | Dekh rahe hain… / Abhi load nahi hua. Kholo aur dobara try karo. | loading; could not load |
| Home, the bar under the card | ALL INDIA SERIES · DAY 46 / 50 · Live today · Start today's test (also: In progress · Resume; Completed · View result; Completed · Results at 11:59 PM; Awaiting paper; Starts closed; Day ended; Live series. Before the series: 50 DAYS · Starts 9 Dec. On a narrow phone: ALL INDIA) | Matched is on and the All India series still has days |
| Sign-in screen | Dekho | the bar |
| Sign-in screen | Account banao ya sign in karo. Uske baad Matched paper attempt kar sakte ho. | reached from "Attempt all matched" |
| Matched page | Matched · JEE Main · 11 questions matched in 3 shifts · SHIFT 1 · 6 of 75 matched | |
| Matched page | Pehla shift hote hi yahan aayega. JEE Main ke har shift ke baad yahan woh questions dikhenge jo hamare questions se match hue: unka question, aur uske saamne hamara. | no shift yet |
| Shift, top card | JEE MAIN 2027 · 6 of 75 questions matched with ours · 7 questions · 28 marks · +4 / −1 marking · Attempt all matched | the shift has a paper |
| Shift, top card | Dekhna sabke liye khula hai. Paper attempt karne ke liye free account banao. | signed out |
| Shift, top card | Hamare woh sawaal jo JEE Main mein match hue, ek paper mein. Timer, result, analysis aur solutions: har paper ki tarah. | signed in |
| Shift, top card | Is shift ke matched sawaalon ka paper jald yahan khulega. | no paper yet |
| Shift | KAUN SA SAWAAL KISSE MATCH HUA · All · Physics · Chemistry · Maths | |
| Shift | Is shift mein koi match nahi mila. Doosre shifts dekhne ke liye wapas jao. | a shift with no question |
| A card | Question · Solution · JEE MAIN 2027 · HAMARA QUESTION · SAHI JAWAB · SOLUTION | |
| A card | Iska likha hua solution abhi nahi hai; sahi jawab upar diya hai. | only the answer was given |
| A card | Is question ka solution abhi nahi aaya. | neither answer nor solution |
| A card | Picture load nahi hui. Dobara try karo | a picture did not load |
| Sheet | Sign up karke attempt karo. Matched sawaal dekhna sabke liye khula hai. Inhe paper ki tarah attempt karne ke liye (timer, result, analysis aur solutions ke saath) free account banao: sirf mobile number aur PIN. (buttons: Free account banao · Mera account hai · Sign in) | signed out, "Attempt all matched" |
| Paper's page | JEE MAIN · MATCHED PAPER | the paper's kind is `matched` |
| Player, solutions | JEE MAIN 2027 MEIN AAYA · 22 Jan · Shift 1 · Q4 | a Matched paper |
| Trouble | Matched abhi load nahi ho paaya. Dobara try karo. / Yeh shift ab yahan nahi hai. / Connection interrupted. Please try again. | |

## 3.6 Files and tests (for the app side)

| Part | Files |
| --- | --- |
| Student Choice, server | `backend/choice.py`; door C passes through `backend/jl_proxy.py` |
| Student Choice, app | `frontend/app/choice/index.tsx`, `pick.tsx`, `tests.tsx`, `questions.tsx`; `frontend/src/choice/api.ts`, `search.ts`, `store.ts`, `parts.tsx`, `looks.tsx` (the dark-red top card and the subject tabs; their colours are in `frontend/src/theme.ts`); Home's tile in `frontend/app/(tabs)/index.tsx` |
| Dream College meter | `frontend/src/dream/store.ts` (`isFullMock`), `frontend/app/result/[id].tsx`, `backend/dream.py` |
| Matched, server | `backend/matched.py` (the pages, the copy of the website's shifts, the card's day), `backend/app_switches.py`, started in `backend/server.py` |
| Matched, app | `frontend/app/matched/index.tsx`, `[id].tsx`; `frontend/src/matched/api.ts`, `gate.tsx`, `MatchedCard.tsx`, `looks.tsx`, `Pair.tsx`, `QuestionBlock.tsx`, `MatchedWith.tsx`, `parts.tsx`, `html.ts`; Home `frontend/app/(tabs)/index.tsx`; the All India bar under the card `frontend/src/components/series/HomeSeriesBar.tsx`; sign-in `frontend/app/entry.tsx`; public routes `frontend/app/_layout.tsx`; player `frontend/app/attempt/[id].tsx`; result `frontend/app/result/[id].tsx`; paper's page `frontend/app/set/[id].tsx` |
| Tests | `backend/tests/test_choice.py` (12), `test_matched.py` (8), `test_matched_sync.py` (7), `test_samples_stay_home.py` (6): all 33 pass on 30 Nov 2026. Search: `node tests/choice_search_check.js`. Looks on the preview (read only): `python3 tests/home_series_bar_look.py`, `python3 tests/choice_cap_sentence_look.py`, `python3 tests/choice_colour_look.py` (390 and 320 points wide) |
| Misfire, app | `frontend/app/misfire/index.tsx`, `[id].tsx`, `solve.tsx`; `frontend/src/misfire/api.ts`, `AllTab.tsx`, `PapersTab.tsx`, `ChapterReport.tsx`, `SolveCard.tsx`, `NumPad.tsx`, `HomeMisfire.tsx`, `store.ts`, `usePaged.ts`, `parts.tsx`. It keeps no Misfire data of its own (Part 4), except Offline Misfire's mocks and its note of the "Samajh gaya" ids (Part 4.7) |
| Offline Misfire (Part 4.7) | `frontend/app/misfire/mock/new.tsx`, `[id].tsx`; `frontend/app/offline/misfire/index.tsx`, `new.tsx`, `[id].tsx`; `frontend/src/misfire/mock/` (`build.ts`, `store.ts`, `marking.ts`, `pictures.ts`, `offline.ts`, `MocksTab.tsx`, `Ready.tsx`, `Player.tsx`, `Result.tsx`, `Closed.tsx`); `frontend/src/misfire/known.ts`; the offline door `frontend/src/offline/door.tsx`. Checks: `python3 tests/offline_misfire_check.py` (30), `python3 tests/misfire_mock_check.py` |
| Misfire Mock (Part 4.8) | `frontend/src/misfire/web.ts`, `web/WebMocksTab.tsx`, `web/Understood.tsx`; the setup `frontend/app/misfire/mock/new.tsx` (`?web=1`); the tab `frontend/app/misfire/index.tsx`; the switch on the server `backend/choice.py` (`misfire_on`). Check: `python3 tests/misfire_web_check.py` (30) |
| All India Rapid's "Misfires" | server `backend/daily.py` (`GET /api/rf/daily/misses`); app `frontend/src/rapid/DailyMisses.tsx` |
| Rapid Fire in a browser | the built copy `backend/arena_web/`, served by `backend/arena_web.py` at `/api/arena`; built by `scripts/build_arena_web.sh` (then the owner's Publish); `backend/tests/test_arena_web_complete.py` (every file the copy names is answered; no file is left out of a Publish; no workspace address in it). In a browser: `python3 tests/slow_phone_check.py arena`, `python3 tests/slow_phone_wins.py arena` (also with `calm`, `reduce`, `narrow`, `laptop`) |
| One account | `frontend/src/auth.tsx`, `frontend/src/api/client.ts`, `backend/jl_proxy.py` (the website's doors), `backend/rf_access.py` (Rapid Fire's id from `auth/me`), `backend/account_deletion.py`, `backend/pin_reset.py` |
| Working together (Part 7) | the app's calls: `frontend/src/api/client.ts` and the screens; the app's server: `backend/jl_proxy.py`, `jl_transport.py`, `website_shield.py`, `session_coordination.py`, `login_guard.py`, `client_ip.py`. The read-only walk: `python3 tests/website_doors_walk.py`. The list of Part 7.2 is checked against the app's code by `build_book.py` |
| Samples stay in the workspace | `backend/workspace.py`; used by `backend/matched.py` and `backend/choice.py`; `backend/tests/test_samples_stay_home.py` (6) |
| Samples (preview only) | `backend/tests/matched_sample.py show` or `hide`; `backend/tests/choice_sample.py show` or `hide` |
| Earlier notes | `memory/WEBSITE_CHOICE_NOTE.md`, `memory/WEBSITE_MATCHED_NOTE.md`, `memory/MATCHED_CONTRACT.md`, `memory/WEBSITE_MISFIRE_MOCK_NOTE.md`. This book was written from the code on 30 Nov 2026 and takes their place for readers outside the app side |
| This book | `handoff/feature_book/`: `parts/` (the text), `examples/` (the JSON), `shots/` (the pictures), `build_book.py`, `take_shots.py`, `take_shots_more.py`, `take_shots_misfire.py` |

### Names of the screens' parts, for automated checks

Every part of the two features carries a fixed name (`testID`; in the web preview it is the `data-testid`). The ones a check needs most:

| Screen | Names |
| --- | --- |
| Home | `home-tile-choice` (the tile), `home-tile-choice-badge`; `home-matched` (the card), `home-matched-total`, `home-matched-latest`, `home-matched-cta`, `home-matched-soon`, `home-matched-view-all`; `home-series-bar` (the All India bar under the Matched card), `home-series-bar-day`, `home-series-bar-line`; `home-series-view-all` (the All India card is on instead) |
| Sign-in screen | `entry-matched` (the bar), `entry-matched-note` (the note after "Attempt all matched") |
| Student Choice, first screen | `choice-screen`, `choice-hero` (the dark-red card), `choice-title`, `choice-facts`, `choice-way-chapters`, `choice-way-tests`, `choice-way-pick`, `choice-way-random`, `choice-soon`, `choice-soon-pick`, `choice-soon-random`, `choice-time`, `choice-time-physics` / `-chemistry` / `-mathematics`, `choice-time-note`, `choice-not-ready`, `choice-error`, `choice-refresh` |
| Random mock sheet | `choice-random-sheet`, `choice-random-input`, `choice-random-quick-15` … `-75`, `choice-random-makeup`, `choice-random-rule`, `choice-random-range`, `choice-random-error`, `choice-random-make` |
| Step 1, chapters | `choice-pick-screen`, `choice-search-input`, `choice-search-clear`, `choice-search-count`, `choice-search-none`, `choice-search-reset`, `choice-subject-physics` / `-chemistry` / `-mathematics` (the glossy tabs; `-count` is the ticked count on a tab), `choice-chapter-list`, `choice-chapter-<id>` (a row; it is a checkbox), `choice-chapter-<id>-title`, `-subject`, `-picked`, `choice-pick-hint`, `choice-pick-bar` |
| Step 2, chapter tests | `choice-tests-screen`, `choice-tests-hero` (the dark-red card), `choice-tests-count`, `choice-tests-done` / `-running` / `-left` (its three counts), `choice-tests-subject-physics` / `-chemistry` / `-mathematics`, `choice-test-<id>` (a row), `-title`, `-facts`, `-status`, `-action` (Start, Resume or Result), `choice-tests-error`, `choice-tests-change` |
| Step 2, questions (later) | `choice-questions-screen`, `choice-q-subject-…`, `choice-q-chapter-…`, `choice-questions-chapter`, `choice-questions-hint`, `choice-question-list`, `choice-full`, `choice-next-chapter`, `choice-questions-bar`, `choice-review-sheet`, `choice-review-makeup` (a subject's minutes: `choice-review-makeup-physics-time`, and so on; the same on `choice-random-makeup`), `choice-review-rule`, `choice-review-error`, `choice-make`, `choice-review-back` |
| Matched page | `matched-screen`, `matched-total`, `matched-month-…` (the pills) or `matched-month-only`, `matched-day-<day>`, `matched-shift-<shift id>` (a row), `-count`, `-number`, `matched-empty`, `matched-error`, `matched-refresh` |
| A shift | `matched-shift-screen`, `matched-shift-count`, `matched-attempt` (the button), `matched-attempt-facts`, `matched-attempt-questions`, `matched-attempt-note`, `matched-attempt-soon`, `matched-shift-list-title`, `matched-subject-…` (the pills), `matched-shift-list`, `matched-shift-empty`, `matched-shift-error`, `matched-signup-sheet`, `matched-signup-yes`, `matched-signup-login` |
| The paper's page, player, solutions, result | `set-detail-screen`; `matched-with` (the JEE question under ours), `matched-with-where`, `matched-with-jee`; `result-dream` (the Dream College meter: must be absent on a chapter test and on a Student Choice paper) |
| Misfire's two mocks (Parts 4.7, 4.8) | the tabs `misfire-tab-mock` ("Offline Misfire") and `misfire-tab-web` ("Mock", only with the switch on); `misfire-mock-hero`, `misfire-mock-new`; `misfire-web-hero`, `misfire-web-new`, `misfire-web-<attempt id>`; the setup `mock-new-screen`, `mock-new-header`, `mock-new-phone` (the phone's sentence), `mock-new-web-retry`, `mock-new-bar-go`, `mock-making-error`, `mock-making-retry`; offline `offline-misfire-open`, `mock-closed`; the results `mock-result-waiting`, `mock-result-moved`, `result-misfire-understood`, `result-misfire-understood-count` |

A row of the chapter list is best found as `[role=checkbox][data-testid^=choice-chapter-]`: the list's own name starts with the same letters.

**A hard rule for anyone testing on the app's preview:** the test learner there is the owner's own account on the real website. Never press Start, Begin, Resume or Submit with it, never open an attempt, never tap a chapter test whose button says Resume. Walks that need a started or finished paper use a test student on the website's test setup, or answers given by the browser in place of the website.

## 3.7 The state on 30 Nov 2026, and how to check it again

Read by the build of this book, at 00:33 India time on 30 Nov 2026:

| What was asked | The answer | What it means |
| --- | --- | --- |
| The app's server in production: `GET /api/app/switches` | 200, `"matched": false` | Home shows the All India series card; no Matched bar on the sign-in screen |
| The app's server in production: `GET /api/matched` | 200, 0 shifts, 0 questions | no shift is published in production |
| The app's server in production: `GET /api/choice/bank`, signed out | 401 | the door is there, for signed-in students only |
| The website: `GET /api/matched` | 404 | Matched: the list of shifts: not built yet |
| The website: `GET /api/matched/2027-01-25-s1` | 404 | Matched: one shift: not built yet |
| The website: `GET /api/choice/bank?exam=jee-main` | 401 | Student Choice: door A (asked signed out here; a signed-in student got 404 on 26 Nov 2026): the website answers; tell the app side |
| The website: `GET /api/shift-papers` | 404 | 2027 Jan Attempt: the list door (Part 8.3): not built yet |
| The website: `GET /api/series/all-india-jee` | 200, 2026-12-09 to 2027-01-27 | with no shift published, Home's card turns to Matched on 28 Jan 2027 (India time); a published shift turns it sooner, the switch at any time |
| The app's server in production: `GET /api/arena` (Rapid Fire in a browser, Part 5) | 200 | the newest copy is live |
| The app's server in production: the icon font of Rapid Fire in a browser | 200 | the icons are drawn |
| The website: `GET /api/auth/session`, signed out | 200, `"user": null` | the website's sign-in doors answer; the app signs up and signs in only through them (Part 6) |

Also true on 30 Nov 2026, seen through the app's preview: the website lists **81 chapter-wise tests** (Physics 30, Chemistry 24, Mathematics 27) with **3750 questions**, and every one of them has **60 minutes**.

To check again, from any machine:

```
# "matched": true only when a real shift is published, or from the day after the series ends
curl -s https://jeelive-mobile.emergent.host/api/app/switches
# the published shifts (none is real before JEE Main's first shift: Part 0.2)
curl -s https://jeelive-mobile.emergent.host/api/matched
# 401 = the door is there, for signed-in students only
curl -s -o /dev/null -w "%{http_code}\n" https://jeelive-mobile.emergent.host/api/choice/bank
# 404 = the website's Matched door is not built yet
curl -s -o /dev/null -w "%{http_code}\n" https://jeelive.ai/api/matched
# "last_date": with no shift published, the card turns the day after
curl -s https://jeelive.ai/api/series/all-india-jee
# 200 = Rapid Fire in a browser (Part 5)
curl -s -o /dev/null -w "%{http_code}\n" https://jeelive-mobile.emergent.host/api/arena
# the website's sign-in doors (Part 6): "user": null for a signed-out visitor
curl -s https://jeelive.ai/api/auth/session
```

## 3.8 Decided by the owner, and still open

**Decided on 26 Nov 2026** (the first two were open points in version 1 of this book)

| The question | The owner's answer | Where |
| --- | --- | --- |
| Whole chapter tests by the ratio as given, or with a longest time? | **A longest time of three hours.** 7 tests are held at 180 minutes; no chapter test is longer than a full mock | Part 1.8 |
| When should Matched appear if JEE Main shifts are held before the All India series ends? | **On the day of the first shift itself:** the card turns to Matched as soon as the first shift is published; the series is a bar under it for its remaining days | Part 2.6 |
| How should Student Choice look? | **Colour at the top only:** a dark-red top card like the result page's, glossy subject tabs; the cards below stay white | Part 1.2 |
| Misfire on the website and in the app? | **The same: one calculation, the website's** | Part 4 |
| Accounts? | **One user list:** sign up on either side, sign in on both | Part 6 |
| Rapid Fire now? | **No change to its code.** Its browser copy is built again from the app's code as it is | Part 5 |

**Still open**

| # | The question | What happens until it is answered |
| --- | --- | --- |
| 1 | **Should the three hours also be the longest time of a paper the student makes?** By the ratio alone 75 Mathematics questions get 240 minutes. (A top of 25 questions per subject, door A's `max_per_subject`, would also keep every made paper within 180.) | made papers are not cut |
| 2 | **A shortest time for whole chapter tests?** By the rule 11 tests become shorter than today's 60 minutes; the shortest gets 4 minutes for its 2 questions (Part 1.8) | the rule as given: no shortest time |
| 3 | **Should a Matched paper ever count for the Dream College meter?** Today it would, if it had 68 questions or more and 150 marks or more. Chapter tests and Student Choice papers never count | it would count; a shift's paper is far smaller than that |
| 4 | **The app side's suggestions for made papers** (Part 1.6): fresh questions first in a random mock; a daily limit; removing papers never started; no leaderboard | the website agent should not build them unasked |
| 5 | **The wording of `source` and `tag` on Matched** (Part 2.8) | the super admin writes what seems right |
| 6 | **The made-up sample shifts on the preview:** keep them for looking, or hide them now? | they stay published on the preview only |
| 7 | **The `kind` of Student Choice papers and Matched papers in the paper history** (a question for the website agent, Part 4.4 point 5) | their Misfire questions are in "Sab" |
| 8 | **Opening Rapid Fire from the website without typing the PIN again** (Part 5.4: written, not built) | the student types the phone and PIN once in the browser Rapid Fire |


# Part 4 — Misfire: the website's own, shown in the app

## 4.1 What it is, and who owns it

**Misfire** is every question a student got wrong or left in a finished paper, kept so they can solve it again. jeelive.ai has it, and the app has had it since 24 Nov 2026.

**It is the website's Misfire.** The app does not keep, count or mark Misfire questions of its own. (Its one practice of its own, new on 28 Nov 2026, is **Offline Misfire**, Part 4.7: a mock kept on the phone, which never changes the website's Misfire by itself and sends a right answer only through the website's own doors. The website's own **Misfire Mock**, built in the app and waiting for its switch, is Part 4.8.) It reads the website's answers and sends the student's tries back to the website. So the website and the app always show the same open questions, the same "Samajh gaya" (understood) questions and the same counts. **Nothing has to be handed over in either direction for it to work: it is already connected.** This part is here so the website agent can check that the two stay the same (Part 4.4).

| Decision | Date | Where it shows |
| --- | --- | --- |
| Misfire must be the same on the website and in the app: one calculation, the website's | 26 Nov 2026 (the owner) | the whole of this part |
| The app also shows it paper-wise for AITS, JEE Chapter-wise, JEE PYQ, BITSAT Mocks, BITSAT Chapter-wise and COMEDK Mocks | 24 Nov 2026 | Part 4.2 |
| All India Rapid's "Misfires" tab is Rapid Fire's own and is not given to the website | 26 Nov 2026 | Part 4.5 |
| The app's "Mock" tab becomes "Offline Misfire": on the phone, also with no internet | 28 Nov 2026 (the owner) | Part 4.7 |
| A Misfire mock for the website and the app alike is the website's paper, behind the switch `misfire` | 28 Nov 2026 (the owner) | Part 4.8 |

## 4.2 What a student sees in the app

- Picture `shots/x01_home_misfire.jpg`: 14. Home: the Misfire card under the exam tiles
- Picture `shots/x02_misfire_all.jpg`: 15. Misfire, tab "Sab": the website's own list
- Picture `shots/x03_misfire_papers.jpg`: 16. A paper-wise tab: the finished papers of one test family

- **Home card "MISFIRE"** (blood red, the word in glossy yellow, a row of lights round its edge): "607 sawaal dobara solve karne hain", plus one chip per subject with its open count. It is hidden until the student has a graded paper. It is read from `GET /api/my/misfire/summary`.
- **`/misfire`**, small line "Galat + chhode sawaal · dobara solve karo", with the count "607 OPEN" at the top right. Its tabs are **Sab** (all), then **AITS · JEE Chapter-wise · JEE PYQ · BITSAT Mocks · BITSAT Chapter-wise · COMEDK Mocks**. A family whose exam the website hides is not offered.
- **Sab** is the website's Misfire as it is:
    - **Galtiyan** = `status=open`, and **Samajh gaya** = `status=fixed`, 20 a page with "Aur dikhao" (show more);
    - subject pills, and a chapter sheet ("Saare chapter");
    - **Chapter report** = `GET /api/my/chapters`;
    - the questions sit under their paper's name.
- **A family tab** lists that family's finished, scored papers, newest first, each with its wrong and left counts. A tap opens **the paper's page** `/misfire/<attempt id>`. That page lists the paper's wrong and left questions, with subject, "Galat" and "Chhode" filters, plus "Dobara solve karo" (solve again) and "Poora analysis" (the normal result).
- **Solve again** shows the question as it was printed and the answer given in the paper, then takes a fresh try:
    - option tiles or option cards, or the app's own number keys for a numerical;
    - after a wrong try, the right answer;
    - after any try, the solution;
    - after a right try, "Samajh gaya"; and "Wapas list mein" (back to the list);
    - "Pichhla / Agla" (previous / next) at the bottom.
- **AITS:** the AITS Analysis list has one button, "AITS ki galtiyan dobara solve karo", which opens the AITS tab.
- While the website says some papers are still being prepared (`waiting` > 0), the app shows "Aapke kuch papers abhi jud rahe hain…" and asks again every 3 seconds, 8 times at most.

**Every request, and what the app expects back** (through the app's server, which passes them unchanged to `https://jeelive.ai/api/…`):

| Request | What the app reads |
| --- | --- |
| `GET /my/misfire/summary` | `open`, `fixed`, `waiting`, `subjects[] {name, open, fixed}` |
| `GET /my/misfire?status=open\|fixed&subject=&chapter=&page=` | `items[]`, `total`, `page`, `pages`, `waiting`, `chapters[] {name, count}`; each item: `id`, `attempt_id`, `question_id`, `title`, `exam`, `subject`, `chapter`, `number`, `outcome` (`incorrect` \| `skipped`), `lost`, `your_answer`, `type`, `question`, `solution_count`, `status`, `tries`, `last_correct`, `at` |
| `GET /my/chapters` | `papers`, `waiting`, `chapters[]` and `subjects[]` {subject, chapter, papers, total, correct, wrong, skipped, lost, sahi, accuracy, trend}, `untagged` |
| `POST /my/misfire/<id>/try {value}` | `{correct, item}`; the item carries `answer` and `solution_text` only after a try |
| `POST /my/misfire/<id>/done` | refused (409) until a right try; then the question moves to "Samajh gaya" |
| `POST /my/misfire/<id>/reopen` | back to the open list, tries back to 0 |
| `GET /exam-navigation/<slug>/history?kind=<kind>&page=` | the family tabs: JEE Main `chapter` and `pyq`; BITSAT `mock` and `chapter`; COMEDK `mock` |
| `GET /series/all-india-jee/history?page=` | the AITS tab (20 a page) |
| `GET /attempts/<id>/results?score_version=original` | a paper's page: its wrong and left questions |

## 4.3 The only three things the app works out by itself

| What | How the app does it | What the website should confirm |
| --- | --- | --- |
| **Which papers a family tab lists** | The website's paper history of that family. Attempts whose `mode` is `retry`, `preview` or begins with `series_` are left out of the family tabs: a retry repeats its own paper's questions, and an All India day has its own tab. Only papers that have a score (`summary`) are listed; the wrong and left counts are the summary's `incorrect` and `skipped` | that these kinds and modes mean what the app takes them to mean |
| **A paper's wrong and left questions** | From that paper's own result: every question whose `outcome` is `incorrect` or `skipped`. The question's Misfire id is built as **`<attempt id>:<question id>`**, and the tries on that page are sent to that id. "Samajh gaya" on that page comes from the website's `status=fixed` list (the newest 100). A result that is not out yet reads "Is paper ka result abhi nahi khula." | that every wrong or left question of every scored paper has a Misfire item, and that its id is written exactly so |
| **"Kitne marks gaye"** (marks lost) on a paper's page | The question's own `scoring.correct` (or the paper's `rules.correct`) minus the marks the question got. Under +4 / −1: wrong = 5, left = 4 | that the website's own `lost` in `/my/misfire` means the same |

Everything else on these screens (what is open, what is understood, every count, the chapter report, whether a try is right) is the website's answer, shown as it comes.

## 4.4 Checks for the website agent

1. The answers of Part 4.2 keep their fields. **A field may be added; none may be renamed or dropped without telling the app side** (rule 3 of the "who builds what" table the two sides keep).
2. Every wrong or left question of **every** scored paper has a Misfire item with the id `<attempt id>:<question id>`. That includes All India days, chapter tests, PYQ papers, BITSAT and COMEDK papers, a **Student Choice paper** (`test_kind` `choice`, when door C exists) and a **Matched paper** (Part 2.4b).
3. `lost` means "the marks a right answer would have given, minus the marks given" (Part 4.3).
4. `try` accepts the answer as the paper took it: the option's key for an MCQ (the same key `your_answer` holds), and the number as typed for a numerical. A numerical try may have a decimal point unless the question's `type` is `integer`.
5. **A question for the website:** what `kind` will Student Choice papers and Matched papers have in `GET /exam-navigation/jee-main/history?kind=…` (for example `choice` and `matched`)? Tell the app side. The app can then give each its own Misfire tab. Until then their questions are in "Sab" like every other paper's, and chapter tests taken from Student Choice are already in "JEE Chapter-wise".
6. A paper that has just been submitted, whose Misfire is still being prepared, is counted in `waiting`, and the app waits for it. Please keep doing that, rather than answering an empty list.

## 4.5 All India Rapid's "Misfires" tab: a different thing, Rapid Fire's own

The result screen of **All India Rapid** has a **"Misfires"** tab. All India Rapid is the app's daily Rapid Fire round, 45 cards, the same for all of India. The tab lists the cards of that round the student did not answer right: wrong, timed out or skipped, each with "You chose", the right answer and the explanation, and subject pills to filter them.

- It is **Rapid Fire's**, on the app's server (`GET /api/rf/daily/misses`). It is **never mixed** with the papers' Misfire above and needs nothing from the website. The website has no Rapid Fire of its own (Part 5).
- Cards the student never reached (they left the round early) stay sealed: all of India plays the same cards that day, so their answers must not come out through a student who quits at card 1. The tab's number counts every card not answered right; the list shows only the cards the student saw, and a note under it says how many were never reached.
- It is in the app since 25 Nov 2026. It is also in the browser Rapid Fire, rebuilt on 26 Nov 2026 (Part 5).

## 4.6 Not checked

- BITSAT and COMEDK papers in Misfire (the test learner has none), and questions the website sends in cut pieces inside Misfire.
- A real All India day (the series begins on 9 Dec 2026).
- Anything on a real phone.

## 4.7 Offline Misfire: a practice mock on the phone, also without internet

**New on 28 Nov 2026 (the owner's decision of that day).** Misfire's tab that was called "Mock" is now **"Offline Misfire"**. It makes a JEE Main-like mock out of the student's own Misfire questions, **on the phone**. With a line it takes them from the website's fresh Misfire list, as before; with no line, from the finished papers the phone already keeps. **It is never a paper on the website.** It never changes the website's Misfire by itself: the one thing it sends is a right answer, through the website's own Misfire doors, once the line is back.

| Decision | Date | Where it shows |
| --- | --- | --- |
| The "Mock" tab is called "Offline Misfire"; its setup, player and result stay as they were | 28 Nov 2026 (the owner) | the tab, My Tests, the mock's own screens |
| With no line, the questions come from the finished papers kept on the phone, leaving out those last seen as "Samajh gaya" | 28 Nov 2026 | below |
| A right answer becomes "Samajh gaya" on the website when the line is back | 28 Nov 2026 | below |
| Offline Misfire mocks are not on the website; they are in the app's My Tests | 28 Nov 2026 | below |
| The rules of the app's offline part stay: a sign-in with a line in the last 7 days, only the pictures already on the phone (512 MB at most) | 28 Nov 2026 | below |

- Picture `shots/x04_offline_home.jpg`: 17. No internet: the offline home offers Offline Misfire
- Picture `shots/x05_offline_setup.jpg`: 18. Its setup, from the papers kept on the phone
- Picture `shots/x06_offline_result.jpg`: 19. Its result: the right answers wait for the line

**What a student sees**

- **Misfire → "Offline Misfire"** (`/misfire?tab=mock`): the dark-red card "OFFLINE MISFIRE · Galtiyon se JEE Main mock", the button "Naya mock banao", and every mock made on this phone, newest first.
- **With no line**, the offline home ("Phone par rakha hua · Rapid Fire, results aur Misfire") has the card **"Offline Misfire"** ("Apni galtiyon se JEE Main jaisa mock, bina internet. Jo sahi karoge, internet aate hi “Samajh gaya” ho jayenge."). It opens the same list at `/offline/misfire`.
- **The setup** is the one it always was: Physics, Chemistry and Mathematics, up to 25 each (5, 10, 25 or "Max"), and the chapters. Time by the owner's ratio: 25 Physics = 60 min, 25 Chemistry = 40, 25 Maths = 80. When the questions come from the phone, it says so:
    - no line: "Sirf phone par rakhe N papers se · M sawaal mile. Jo pehle “Samajh gaya” ho chuke, woh nahi liye.";
    - a line, but the website's Misfire list does not come: "Website se list abhi nahi aa paayi." before the same sentence, and a button "Website se dobara laao".
- **The ready screen** adds "Phone par rakhe papers se bana: internet ke bina bhi poora chalega.", and "Saare sawaal phone par taiyaar" once every picture is there.
- **The result** is the one it always was: the score, subject by subject, the chapters to look at again, and every question with its key and solution. While right answers wait for the line: "N sahi sawaal “Samajh gaya” mein ja rahe hain. Internet aate hi pahunch jayenge." Once they are through: "N sawaal “Samajh gaya” mein chale gaye".
- **My Tests** lists it as "Offline Misfire #n", and its own screens are titled "OFFLINE MISFIRE #n".

**How it works (all of it on the phone)**

| What | How |
| --- | --- |
| The questions, with a line | the website's open Misfire list, `GET /my/misfire?status=open&subject=…` (Part 4.2), as before |
| The questions, with no line | every `incorrect` or `skipped` question of the finished papers the phone keeps (the same papers "Mere results" opens offline), of Physics, Chemistry and Mathematics, with its key; not a bonus or dropped question; once only (the newest paper's copy when a question was in two); and **only when its pictures are already on the phone**. A result kept but never opened once is left out, as it is everywhere offline. The question's id is its Misfire id `<attempt id>:<question id>` |
| "Samajh gaya", with no line | the phone remembers the ids it last saw in the website's `status=fixed` list, and leaves them out. It learns them from Misfire's own screens and, after the phone keeps papers, at most once in 15 minutes and never during a paper: `GET /my/misfire/summary`, and the `status=fixed` pages (20 a page, 50 pages at most) only when the website's count differs from the phone's, or a day after the last full read. A question marked on the website since then can still come in once |
| Who may open it with no line | the same rule as for the rest of the app's offline part: the account signed in on this phone **with a line in the last 7 days**. Otherwise: "Pehle ek baar internet ke saath app kholo" |
| A right answer | kept on the phone. When the line and the session are back, the app sends it **through the website's own doors**: `POST /my/misfire/<id>/try` with the answer, then `POST /my/misfire/<id>/done` when the website says it is right. It tries again every 45 seconds while the student is signed in, until it is through. **Nothing is sent while nobody is signed in** |
| Pictures | only those already on the phone (the same 512 MB as before); nothing new is fetched without a line |
| Where the mock is kept | on the phone only, under that account. It is **never** a set, an attempt or a result on the website, and the website's Mock tab never lists it |

**For the website: nothing to build.** Please keep three things as they are (Part 4.4 and Part 7.2 already ask for them):

1. `POST /my/misfire/<id>/try` judges the answer itself and gives `correct`. The app never decides on the website's behalf that an answer is right. A try that comes **hours later**, from a phone that was offline, is judged the same way.
2. `POST /my/misfire/<id>/done` after a right try moves the item to "Samajh gaya". A second `done` on an item already there does no harm (the app may send it again after an answer that got lost).
3. A try on an item the student has meanwhile marked "Samajh gaya" on the website is answered like any other try (the app then sends `done`, which changes nothing).

**Checked on 28 Nov 2026** (`tests/offline_misfire_check.py`, 30 checks; the website's writes were answered by the browser, nothing was written): the tab's name; the website's list with a line; the phone's papers when the list does not come, with the sentence and the button; a question listed as "Samajh gaya" left out; the offline door, the list, the setup, the mock and its result with no line at all, every picture from the phone; nothing sent while signed out; each right answer sent once (try, then done) about 6 seconds after the line came back; My Tests' name; shut on a phone with no confirmed session. The app side's independent review found no fault.

**Not checked:** a real phone with no network (the preview's browser was cut off from the network instead); many days offline; one student's two phones offline at once.

## 4.8 Misfire Mock made by the website: built in the app, shut until its switch

**Built in the app on 28 Nov 2026, and shut until the website opens it.** The owner decided (28 Nov 2026) that a Misfire mock taken **on the website and in the app alike** must be the website's own paper. So the app asks the website to make it, and from then on it is an ordinary paper on both sides: its page, its timer, autosave, its result, its Analysis, My Tests. **Until door A says `"misfire": true`, no student sees any of it.** The app was checked with the switch off and with it on.

| Decision | Date |
| --- | --- |
| A Misfire mock for both sides is the website's paper, made by door C with `mode: "misfire"` | 28 Nov 2026 (the owner) |
| Its switch is `misfire` in door A, shut unless it is exactly `true` | 28 Nov 2026 |
| Its result says how many of its questions went to "Samajh gaya" | 28 Nov 2026 |
| Offline Misfire (Part 4.7) stays as it is, next to it | 28 Nov 2026 |
| The website and the app agreed every door, answer and sentence below (the website's contract: its `memory/MISFIRE_MOCK_CONTRACT.md`) | 28 Nov 2026 (the website and the app side) |
| A Misfire Mock's result is not counted in Misfire's chapter report; a question already "Samajh gaya" that is wrong in the mock stays "Samajh gaya" | 28 Nov 2026 (the website) |

- Picture `shots/x07_mock_tab.jpg`: 20. Switch on: Misfire's "Mock" tab
- Picture `shots/x08_mock_setup.jpg`: 21. Its setup asks jeelive.ai for the paper
- Picture `shots/x09_mock_paper.jpg`: 22. The made paper's page
- Picture `shots/x10_mock_result.jpg`: 23. Its result: how many went to "Samajh gaya"

The pictures are from the app's preview, with the browser answering in place of the website: the website's doors for the Misfire Mock do not exist yet. The scores in them belong to a paper played as a Misfire Mock.

**What a student sees, once the switch is on**

- Misfire gets a tab **"Mock"**, right after "Sab" (then "Offline Misfire" and the paper-wise tabs). Its dark-red card: "MISFIRE MOCK · Galtiyon se JEE Main mock · Paper jeelive.ai par banega: timer, autosave, result aur Analysis har paper ki tarah. App aur website, dono par chalega. Jo sahi karoge, woh “Samajh gaya” ho jayenge.", the button **"Naya mock banao"**, then every Misfire Mock of the student's, newest first, with its size ("15 sawaal · 32 min"): one not started yet, "SHURU NAHI HUA" ("Shuru karo", its paper's page); one being taken, "CHAL RAHA HAI" ("Resume"); a finished one with its score and its right, wrong and left counts ("Result dekho").
- **"Naya mock banao"** opens the setup of Part 4.7, titled "Misfire Mock banao", with the website's open Misfire list only (never the phone's papers). The time it shows comes from door A's minutes (the owner's ratio).
- **"Mock banao"** asks door C. While it waits: "jeelive.ai aapki galtiyon se paper bana raha hai…". Then the made paper's page opens ("JEE MAIN · MISFIRE MOCK"), and the student starts it like any paper. When fewer questions came than were asked, it says so first: "Aapne 15 sawaal maange the, 12 mile: chune hue chapters mein itne hi khule sawaal the.", with "Paper kholo".
- **The result** of a paper whose `test_kind` is `misfire` has a card on its Analysis tab: "3 / 15 sawaal “Samajh gaya” mein chale gaye" and "Jo sahi kiye, woh Misfire ki list se hat gaye. Baaki galtiyan wahin hain, agle mock ke liye.", with "Misfire kholo". A retry of the wrong questions changes nothing in Misfire, so its result has no card. The top line reads "JEE Main · Misfire Mock".
- **My Tests** shows "JEE Main · Misfire Mock" under the paper's name.
- **The Dream College meter never counts it**, like a chapter test and a Student Choice paper.

### What the website builds

The doors are Student Choice's (Part 1.6); the Misfire Mock only adds to them. The JSON is also in the `examples` folder (`misfire_mock_ask.json`, `misfire_mock_answers.json`).

**1. The switch, in door A** (`GET /api/choice/bank?exam=jee-main`). With only the Misfire Mock open it answers `200 { "pick": false, "random": false, "misfire": true, … }`; Student Choice then stays exactly as today (`pick` and `random` false = shut), and only Misfire's "Mock" tab opens. Anything else (no `misfire`, `false`, `"true"`, `1`, or the 404 of all switches off) keeps the tab shut. Door A answers 401 without a student's cookie. The app's server reads door A every 2 minutes, so the tab appears (or goes) within about 2 minutes, on every phone.

**2. Make the paper: door C** (`POST /api/choice/papers`, sent with the student's own session):

```json
{
  "exam": "jee-main",
  "request_key": "0f6c2a8e-3b1d-4c55-9a47-7e2d1b9c4f10",
  "mode": "misfire",
  "counts": { "Physics": 10, "Chemistry": 5, "Mathematics": 0 },
  "chapters": { "Physics": ["01 Units and Measurement", "02 Kinematics"] }
}
```

- `counts`: 0 to 25 for each subject, at least 1 in all; a subject left out counts as 0.
- `chapters`: only for a subject where the student ticked some chapters, by their names exactly as `chapters[].name` in `GET /my/misfire?status=open&subject=…`. A subject not named means every chapter; a name not in the student's open list brings no question.
- The questions are the student's own **open** Misfire items (never "Samajh gaya") of Physics, Chemistry and Mathematics, from JEE Main and BITSAT papers alike; the paper's exam is JEE Main. A question listed twice comes once; answered right, both entries go to "Samajh gaya".
- **The same `request_key` gives the same paper.** A retry never makes a second one (rule 6). The app keeps one key while the student stays on the screen with the same counts and chapters, and takes a new one when they change.
- The answer (200 or 201): `{ "set_id", "title", "number", "asked", "given", "minutes" }` (the whole example below). When `given` is less than `asked`, the app says so before the paper opens.
- The trouble answers, each `error.message` shown word for word:

| Status | `error.message` | When |
| --- | --- | --- |
| 422 | "Chune hue chapters mein abhi koi khula sawaal nahi hai. Doosre chapter chuno." | no open question in the chosen chapters |
| 422 | "Har subject mein 25 tak sawaal chuno, kul kam se kam 1." | counts out of bounds |
| 409 | "Misfire Mock abhi band hai." | the switch is off |
| 409 | "Yeh mock pehle hi ban chuka hai. Misfire ke Mock tab mein dekho." | the same `request_key` with another request |
| 429 | "Aaj ke Misfire Mock poore ho gaye. Kal naya mock banao." | 5 a day (apart from Student Choice's 5) |

404 or 405 mean "not built yet" ("Paper banana abhi jeelive.ai se jud raha hai…"); 5xx: "jeelive.ai abhi jawab nahi de raha. Thodi der mein dobara try karo; aapki ginti aur chapters yahin rahenge."

**3. The paper.** A set of the student's own, `test_kind: "misfire"`, exam JEE Main, marked +4 / −1 / 0 and timed by the ratio (rule 5; a made paper is not cut). Every question has its own subject, pieces, key and solution, so that the paper's page, start, player, autosave, deadline, result and Analysis work unchanged, in the app and on the website. `test_kind: "misfire"` also on its rows in `GET /api/my/tests`.

**4. Its list.** `GET /api/my/misfire/mocks?page=`: every Misfire Mock of the student's, **those not started too** (5 can be made a day, so each must be findable), newest first, 20 a page; `attempt` is its newest attempt, or `null`. The app opens one not started at its paper's page, one being taken (`resumable`) in the paper, and any other at its result. (`history?kind=misfire` is not built: the history lists only attempts.)

**5. Its result.** `GET /api/attempts/<id>/results` carries `test_kind: "misfire"` and, once the result is ready (with the score), `"misfire": { "understood": 3, "total": 15 }`: how many of its **questions** (not entries) the website moved to "Samajh gaya" because they were answered right, out of how many. A retry of the wrong questions changes nothing in Misfire, and its result has no `misfire`. A fresh attempt of the same mock moves right answers again.

```json
{
  "door_A_with_only_the_misfire_mock_open": { "pick": false, "random": false, "misfire": true },
  "door_C_answer_200_or_201": { "set_id": "misfire-set-0004", "title": "Misfire Mock #4", "number": 4, "asked": 15, "given": 12, "minutes": 26 },
  "my_misfire_mocks_page_1": {
    "items": [
      { "set_id": "misfire-set-0004", "title": "Misfire Mock #4", "number": 4, "created_at": 1764400000, "asked": 15, "given": 12, "minutes": 26,
        "attempt": null },
      { "set_id": "misfire-set-0003", "title": "Misfire Mock #3", "number": 3, "created_at": 1764299000, "asked": 10, "given": 10, "minutes": 21,
        "attempt": { "id": "<attempt id>", "status": "active", "resumable": true, "started_at": 1764300000, "submitted_at": null, "summary": null } },
      { "set_id": "misfire-set-0002", "title": "Misfire Mock #2", "number": 2, "created_at": 1764199000, "asked": 15, "given": 15, "minutes": 32,
        "attempt": { "id": "<attempt id>", "status": "submitted", "resumable": false, "started_at": 1764200000, "submitted_at": 1764203000,
                     "summary": { "score": 20, "maximum": 60, "correct": 6, "incorrect": 5, "skipped": 4 } } }
    ],
    "page": 1,
    "pages": 1,
    "total": 3
  },
  "result_adds": { "test_kind": "misfire", "misfire": { "understood": 3, "total": 15 } }
}
```

**6. What the website decided** (28 Nov 2026): a Misfire Mock's result is **not counted** in Misfire's chapter report, so one question is never counted twice; a question already "Samajh gaya" before the mock and wrong in it **stays** "Samajh gaya"; a question wrong or left in the mock does not become a second Misfire item, and stays open under its first id `<attempt id>:<question id>`.

**Until all of this is built, keep `misfire` off.** Then tell the app side, with the switch still off: the first real end-to-end run is on a test account (rule 20), and only then the switch goes on. On the app side, door A's `misfire` reaches production with the owner's next Publish; nothing else waits for the app.

**Checked on 28 Nov 2026** (`tests/misfire_web_check.py`, 37 checks, to the agreed contract; the browser answered in place of the website, and nothing was written). With the switch as the website answers today (not said): no tab, and nothing changed anywhere (Misfire's tabs, a link to `?tab=web`, the setup, Student Choice); door C never asked. With the switch on: the tab right after "Sab"; the list (one not started, newest first, opening its paper's page; one being taken with "Resume"; a finished one with its score and size); the result's count, and no card on a retry's result; the setup asking door C (404, then 503, then a paper) with **one** `request_key` for all three; the five sentences of the table word for word; "maange 5, mile 3" before the paper; the chosen chapters sent by name, under a new key; the made paper's page; My Tests' label; Offline Misfire unchanged. On the app's server, `misfire` is `true` only for an exact `true` (`backend/tests/test_choice.py`).

**Not checked:** anything against a real website door (none exists yet); a Misfire Mock started on the website and finished in the app, or the other way round; a real phone.

# Part 5 — Rapid Fire in a browser: the app's, linked from the website

## 5.1 What it is, and who owns it

**Rapid Fire** is the app's game: 20-second formula cards, duels with friends, Gang War, Cup Night and All India Rapid. It is the app's own part. It runs on the app's server and its data (cards, coins, diamonds, friends, ranks) lives there.

**Rapid Fire also runs in a normal browser** (phone, iPhone, laptop) at:

```
https://jeelive-mobile.emergent.host/api/arena
```

This is the app's own live server. If the app's live address ever changes, the arena is `<new address>/api/arena`.

- It was built by **the app side** on 15 Nov 2026, from the owner's plan "students of the website can play Rapid Fire in a browser too". **The website agent did not build it and does not need to.** It is the app's own screens, made for the web, with only Rapid Fire in them.
- A student signs in there with **the same phone number and PIN as on the website** (Part 6). It is the same id, the same coins and diamonds, and the same friends as in the app.
- On a laptop it stays a phone-wide column on the blood-red stage. Home in its bar goes to jeelive.ai. The student's own profile has "Account & sign out".
- It is also what a person without the app gets from a match link ("Play in your browser").

- Picture `shots/r01_arena_laptop.jpg`: 24. Rapid Fire in a laptop's browser, from the app's server

## 5.2 What changed for it (26 and 27 Nov 2026)

The browser copy has to be built again whenever the app's screens change. Building it is one command on the app side, followed by the owner's Publish. It is not a code change.

- **26 Nov 2026:** built again with **All India Rapid's "Misfires" tab** (Part 4.5). This copy is in production since the owner's Publish of that day.
- **Found on 27 Nov 2026: in production its icons are empty boxes.** The copy's icon font sat in a folder that does not travel with a Publish, so production answers 404 for it. On the sign-in screen the phone, the lock and the eye are drawn as empty boxes, and so is every other icon that comes from that font; words, pictures and the game itself are right. The preview read the font from its own disk, so it was not seen there. **Mended on 27 Nov 2026, on the preview:** the font now ships under a name that travels; the build refuses to put a copy in place when one of its files would be left out of a Publish; and a test asks the app's server for every file the copy's pages name (`backend/tests/test_arena_web_complete.py`).
- **27 Nov 2026, the same new copy:** on a slow device the browser Rapid Fire now notices it and rests its decoration and its celebrations, as the app does; scores, coins and the game do not change. The copy talks only to the server it was opened from: no address of a workspace is in it (the build refuses one).
- Students got the new copy **with the owner's Publish of 28 Nov 2026**. The state in production is read when this book is built (Part 0.2 and Part 3.7).

Nothing in the address, the sign-in or the website's part changes with a rebuild.

## 5.3 What the website does: a link, nothing else

1. Put a **"Rapid Fire"** card or button on the website's Home, near the top (next to the All India series or the practice area):
    - title "Rapid Fire";
    - line "20-second formula duels with friends. Same account." (an earlier note said 15 seconds; every card of Rapid Fire has 20 seconds);
    - button **"Play now"**, which opens `https://jeelive-mobile.emergent.host/api/arena` in the same tab.
2. Put a "Rapid Fire" item with the same link in the main menu. Optionally, add "Revise in Rapid Fire" on the result page.
3. **The link is a plain link:** no session, no cookie and no PIN in it.
4. "Rapid Fire" is always written as two words, both capitalised. The name and logo are JEELIVE.AI's own, the same on both sides.

**The website must not** copy Rapid Fire's code, cards or rules into its own project, keep a second copy of Rapid Fire's data, or change anything under `/api/arena` or `/api/rf/…`. Those are the app's. When the website wants something in Rapid Fire changed, it asks the app side in writing.

## 5.4 Later, not built: open Rapid Fire from the website without typing the PIN again

Today a student who is signed in on the website types the phone and PIN once more in the browser Rapid Fire. The plan to remove that is written down and **not built**. The website stays the only place that checks the phone and PIN, and the arena never sees the PIN or the website's cookies.

- **New website door (signed-in student only):** `POST /api/arena/ticket`. It makes a random one-time ticket (32 or more random bytes), stores only its SHA-256 hash with the student's id, and keeps it valid for 60 seconds and one use. It answers `{ "url": "https://<arena address>/api/arena/sso?ticket=<ticket>" }`. The website's Rapid Fire button would call it and open that url.
- **New website door for the app's server only** (server to server, behind a shared secret header): `POST /api/internal/arena/ticket/redeem { "ticket": "…" }`. It marks the ticket used in one step (failing if it is expired, used or unknown) and answers `{ "user_id": "<the same student id>", "name": "…", "pin_version": <n> }`.
- The app's server then gives the browser its normal Rapid Fire session and removes the ticket from the address bar.
- **Rules:** a ticket is never logged and never sent to analytics; that page sends no referrer; one use; 60 seconds at most; the student id never changes.

**Build this only when the owner asks for it.** The app side builds its half at the same time.

## 5.5 Not checked

- The website's Rapid Fire button: whether it is on jeelive.ai today was not checked by the app side.
- The copy of 27 Nov 2026 in production went with the owner's Publish of 28 Nov 2026; whether production serves it, and its icon font, is read when this book is built (Part 0.2). Only on the preview was it walked in a browser at a phone's width, at 320 points and at a laptop's width, at full motion and at rest: it opens, signs in and plays a practice round answered by the browser (picture 24 is the copy of 26 Nov).
- A real slow phone: the rest on a slow device was checked in a browser slowed down on purpose, not on a phone.

# Part 6 — One account for the website and the app

## 6.1 The rule, and how it already works

The owner (26 Nov 2026): a student who signs up on the website can sign in to the app, and one who signs up in the app can sign in on the website, whenever they like. The two together make **one user list**, and one sign-up gives the student everything on both sides.

**This is already how it works.** It was checked from the app's code and its live answers on 30 Nov 2026:

- **The app has no account system of its own.** Signing up, signing in, the session, renewing it, changing the PIN and signing out are all **the website's own doors**. The app's server passes them on unchanged to `https://jeelive.ai/api/…`.
- So **an account made in the app is a website account**, and the same phone number and PIN sign in on jeelive.ai. **An account made on the website signs in to the app** at once. Nothing is copied from one side to the other: there is only one account, the website's.
- **One user list:** the website's. The app's server keeps only the app's own extras (Rapid Fire profile, coins, diamonds, friends, Dream College, Mission) under the **website's own student id**. It reads that id from the website's `GET /api/auth/me` and never makes up an id of its own.
- **The browser Rapid Fire** (Part 5) signs in the same way, with the same id.

- Picture `shots/a01_signin.jpg`: 25. The app's sign-in screen: the same phone number and PIN as on jeelive.ai

## 6.2 Every door the app uses for accounts

All of them go through the app's server, at `…/api/jl/<path>` of the app, to `https://jeelive.ai/api/<path>`, with the website's own cookies. The cookies are kept on the app's server for each device, never on the phone.

| What the student does in the app | The website's door | Sent | What the app needs back |
| --- | --- | --- | --- |
| Sign up | `POST auth/phone/signup` | `phone`, `pin`, `confirm_pin` | the student (with `id`) and the session cookies |
| Sign in | `POST auth/phone` | `phone`, `pin` | the same |
| Open the app | `GET auth/session` | — | `{ "user": … }`, or `user: null` when signed out |
| Session renewal | `POST auth/refresh` | — | new cookies |
| Who am I | `GET auth/me` | — | the student, with the same `id` |
| Change PIN (signed in) | `POST auth/pin` | `phone`, `new_pin`, `confirm_pin` | success. Other sessions end; this one stays, and its `id` must not change |
| Sign out | `POST auth/logout` | — | success |
| Forgot PIN | on the app's server: `POST /api/account/forgot-pin`. The website has no public reset, so the app's server uses the website owner's own reset for that number | — | — |

The exam a student chose, papers, attempts, results, Misfire and the All India series are all read from the website under the same session (Parts 1 to 4).

## 6.3 What the website must keep, so it stays one account

1. **The doors of Part 6.2 and their fields**, as they are. Above all, `user.id` in the answers of `auth/phone`, `auth/phone/signup`, `auth/session` and `auth/me`.
2. **A student's `id` never changes.** Not on a PIN change, not on a phone change, not ever. The app's extras (coins, friends, Rapid Fire ranks, Dream College) hang on it. A new id would leave the student without them.
3. **One phone number = one account.** Signing up again with a number that already has an account must be refused with a plain sentence ("this number already has an account: sign in"), never answered by making a second account.
4. **The same PIN rules on both sides.** The app checks a PIN's shape before sending it and shows the website's own message when the website refuses one.
5. **Never a second user list.** The CEO dashboard joins the two sides on this one `id` (the `uid` of its export); the app's server keeps no copy of phone numbers to edit. It keeps only what it needs for friend search: a one-way hash and the last four digits.
6. A new sign-in door (an OTP, a login with Google…) must give the **same** student id for the same person. Tell the app side before such a door goes live.

## 6.4 What is not automatic

- **Being signed in on one device or browser does not sign another in.** On a new phone, or in the browser Rapid Fire, the student types the same phone and PIN once. Opening the browser Rapid Fire straight from a signed-in website, without typing again, is the plan of Part 5.4: written, not built.
- **Signing out in the app** sends the website's own `auth/logout` for that device's session, and forgets the account on that phone.

## 6.5 Deleting an account

- The app has an in-app "delete my account" request (and a public web page for Google Play). It **erases the app's own extras at once** and signs every device of that account out of the app.
- **The website has no door to delete an account.** The website account is deleted **by the owner on the website by hand**, within 30 days, from the list in the app's owner panel. While a request waits, the app does not sign that account in again.
- If the website ever adds a delete door, tell the app side: the request can then be finished in one step.

## 6.6 How it was checked (30 Nov 2026)

- The app's code: sign-up, sign-in, session, renewal, PIN and sign-out are only ever sent to the website's doors above (`frontend/src/auth.tsx`, `frontend/src/api/client.ts`, `backend/jl_proxy.py`). Rapid Fire takes its id from the website's `auth/me` (`backend/rf_access.py`).
- The live answers: the website's `GET /api/auth/session` answers for a signed-out visitor (Part 3.7). The test learner's account is a website account: its papers, results and Misfire are the website's, and it signs in to the app and to the browser Rapid Fire with the same phone and PIN.
- **Not done by the app side:** a brand-new account made in the app and then used on jeelive.ai (it would add a real account to the website's list). The website agent can do it on its test setup: sign up in the app's preview with a throw-away number, sign in on the website with the same number and PIN, and check that `auth/me` gives the same `id` on both.

# Part 7 — Working together: the website's doors the app uses

## 7.1 Why this part is here

The website can be changed any day. **An app in a student's phone cannot:** it changes only when the student installs a new build, and phones keep an old build for months. So every answer of the website that the app reads is, in effect, a promise. This part lists those answers, so that the website's own work never breaks the app unseen:

- **7.2** every door of the website the app uses today (66 of them);
- **7.3** how the app's server reaches the website, and what it does with what comes back;
- **7.4** what may change freely, what may not, and how a change is agreed;
- **7.5** the doors the app already asks for that the website has not built;
- **7.6** what was checked, and what was not.

The list of 7.2 is not written from memory: when this book is built, every door named in the app's own code is looked up in it, and the build stops if one is missing.

## 7.2 Every door of the website the app uses

**How to read the tables.** A door is written without its beginning: `GET /my/tests` is `GET https://jeelive.ai/api/my/tests`. `<id>` stands for an id (of a paper, an attempt, a question, a job, a Misfire item) or, in the exam doors, for the exam's slug (`jee-main`, `bitsat`, `comedk`). The phone never calls the website itself: it calls the app's server (`…/api/jl/<the same path>`), which passes the call on **unchanged**, with the student's own website cookies (Part 7.3). Doors marked **(server)** are called by the app's server on its own.

**The account** (the whole story: Part 6.2)

| Door | Used for | Sent | The app relies on |
| --- | --- | --- | --- |
| `POST /auth/phone/signup` | sign up | `phone`, `pin`, `confirm_pin` | the student with `id`; the session cookies |
| `POST /auth/phone` | sign in | `phone`, `pin` | the same. **A wrong PIN is answered 401 or 403** (the app's server counts them, Part 7.3) |
| `GET /auth/session` | every time the app opens; after a 401 | — | 200 with `user` (an object with a text `id`) or `user: null`. Anything else is read as "could not be checked" and tried again |
| `POST /auth/refresh` | renewing the session | `{}` | 200 with a JSON object and new cookies; **401 with a plain message** when the session is really over |
| `GET /auth/me` | who am I; **(server)** the id Rapid Fire plays under | — | the student with the same `id` |
| `POST /auth/pin` | change the PIN | `phone`, `new_pin`, `confirm_pin` | success; this session stays, the `id` stays |
| `POST /auth/logout` | sign out | `{}` | success |
| `POST /auth/login` | **(server)** the owner's own account, for the two doors below | the owner's email and password | the owner's session |
| `GET /admin/students` | **(server)** Forgot PIN: find the account of a number | `?q=<number>` | `items[]` with `phone` and a whole-number `pin_version` |
| `POST /auth/owner/student-pin-reset` | **(server)** Forgot PIN: set the new PIN | `phone`, `new_pin`, `confirm_pin`, `expected_pin_version` | 200 |

**Exams and the lists of papers**

| Door | Used for | Sent | The app relies on |
| --- | --- | --- | --- |
| `GET /catalog/exams` | Home's exams | — | `items[]`: `slug`, `name`, `shown`, `order`, `sections` |
| `GET /catalog/exams/<id>` | an exam's page and its sections | — | `sections[]`: `slug`, `name`, `layout` (`list` or `chapters`), `hidden`, `order`, `live_count`. **404 = the owner has hidden the exam** |
| `GET /exam-navigation/<id>/catalogue` | every list of tests; **(server)** the chapters of Student Choice | `?kind=` (`mocks` or `chapters`) `&section=&subject=&q=&page=` | the fields of Part 1.5; `pages` |
| `GET /exam-navigation/<id>/history` | previous years' papers; Misfire's paper tabs | `?page=` (Misfire also `kind=`) | the list and its paging |
| `GET /pyq/jee-main` | the PYQ page | — | the years, their papers, each paper's own `attempt` |

**A paper, before it starts**

| Door | Used for | Sent | The app relies on |
| --- | --- | --- | --- |
| `GET /my/sets/<id>` | the paper's page; the paper's `test_kind` for the Dream College meter | — | `test_kind`, `saved`, the student's own `attempt` |
| `GET /sets/<id>` | the same page for a visitor without a session | — | the paper |
| `POST /sets/<id>/preflight` | the device check before the start | `preview: false`, `test_response: "25"` | 2xx = may start; a refusal's `error.message` is shown |
| `POST /sets/<id>/start` | start | `start_key`, `device_checked: true`, `preview: false`, `get_ready: true` | the attempt's `id` and `status`. A retry sends the same `start_key` |
| `POST /my/tests/saved/<id>` | save a paper for later | `{}` | success |
| `DELETE /my/tests/saved/<id>` | take it off the saved list | — | success |

**The paper being taken**

| Door | Used for | Sent | The app relies on |
| --- | --- | --- | --- |
| `GET /attempts/<id>` | the player | — | `set_id`, `questions[]` with `id` and `type` (`integer` for a typed answer), the clock |
| `POST /attempts/<id>/begin` | the get-ready minute is over | `{}` | `server_now`, `ready_until`, `deadline` |
| `PUT /attempts/<id>/answers/<id>` | saving one answer (the second `<id>` is the question's) | the answer; `timeline` when time events ride along | `timeline_cursor` |
| `POST /attempts/<id>/visit` | a question was opened | `question_id` | success |
| `POST /attempts/<id>/timeline` | time events on their own | a batch | `cursor` |
| `POST /attempts/<id>/bonus` | entering the bonus part | `{}` | `bonus_unlocked_at` |
| `POST /attempts/<id>/submit` | hand in | `timeline` when there is one, else `{}` | the receipt |
| `GET /attempts/<id>/assets/links` | the pictures of a paper, in parts | `?kind=solution`, `format=webp`, `look=cut`, `score_version=` (each only when needed) | `limit`, `total`, `parts[]`. **403 or 409 = these pictures are not given in parts**: the app then asks for them one by one |
| `GET /attempts/<id>/questions/<id>/asset/question/<n>` | one picture (also `…/asset/solution/<n>` and `…/asset/piece/<n>`) | `?score_version=`, `format=webp`; `If-None-Match` | the picture; `ETag`; 304 when unchanged; 429 = busy (with `Retry-After`) |

**The result and the analysis**

| Door | Used for | Sent | The app relies on |
| --- | --- | --- | --- |
| `GET /attempts/<id>/results` | the result; a paper's Misfire page | `?score_version=` | `set_id`, the questions' ids, `test_kind` |
| `GET /attempts/<id>/analysis` | the analysis | `?mode=` (`personal`, `comparative`) `&compare=&score_version=` | the analysis; `score_version` |
| `GET /attempts/<id>/analysis/report.pdf` | the A4 report | `?score_version=` | a PDF file |
| `GET /attempts/<id>/analysis/share.png` | the scorecard picture | — | a PNG file |
| `GET /attempts/<id>/leaderboard` | a paper's leaderboard; the All India day leaderboard; the Rank journey | `?q=` | `state`, `n`, `rows`, `around`, `found`, `you`; a row: `rank`, `name`, `handle`, `score`, `attempted`, `accuracy`, `time`, `is_you` |
| `GET /attempts/<id>/journey` | the result's Progress tab | — | `state` (`available` or not) |
| `GET /attempts/<id>/historical-rank` | the result's Rank tab | `?score_version=` | `kind` |
| `GET /attempts/<id>/ai-solutions` | the AI's step-by-step solutions | — | the solutions |
| `POST /attempts/<id>/questions/<id>/solution-open` | a solution was opened | `{}` | success |
| `POST /attempts/<id>/questions/<id>/report-wrong` | "this question is wrong" | `category`, `context: "solutions"`, `note` (600 letters at most) | the receipt |
| `PUT /attempts/<id>/reviews/<id>` | the student's review of one question | `request_id`, `revision`, `score_version`, `category`, `note`, and the review's ticks | the saved review |
| `PUT /attempts/<id>/learnings` | "what I learnt" | `items[]` | `items[]` |
| `POST /attempts/<id>/retry` | take the paper again | `start_key`, `score_version` | the new attempt |
| `GET /jobs/<id>` | a result still being made | — | the job's state |
| `POST /jobs/<id>/retry` | make it again | `{}` | success |

**My Tests, Misfire, the All India series**

| Door | Used for | Sent | The app relies on |
| --- | --- | --- | --- |
| `GET /my/tests` | My Tests; the Dream College meter's first read on a new phone | `?tab=&page=&q=&status=&exam=` | `items[]` |
| `POST /my/tests/compare` | compare two papers | `left`, `right` | the comparison |
| `GET /my/misfire/summary` | Misfire's counts | — | Part 4 |
| `GET /my/misfire` | Misfire's list | `?status=&subject=&chapter=&page=` | Part 4; an item's id is `<attempt id>:<question id>` |
| `GET /my/chapters` | Misfire's chapter report | — | Part 4 |
| `POST /my/misfire/<id>/try` | "Check karo" | `value` | `correct`, `item` |
| `POST /my/misfire/<id>/done` | "Samajh gaya" | `{}` | success |
| `POST /my/misfire/<id>/reopen` | "Wapas list mein" | `{}` | success |
| `GET /series/all-india-jee` | the All India series; **(server)** its `last_date`, every 15 minutes, for Home's card | — | `first_date`, `last_date`, `today`, `total`, `slots[]` |
| `GET /series/all-india-jee/history` | the student's days | `?page=` | the days and their attempts |
| `GET /series/all-india-jee/streak` | the streak | — | the streak |
| `PUT /profile/display-name` | the name on leaderboards | `name` | `display_name` |

**Asked today, not built yet on the website** (they answer 404; the app waits: Part 7.5)

| Door | Used for | Sent | The app relies on |
| --- | --- | --- | --- |
| `GET /choice/bank` | **(server)** Student Choice, door A; the Misfire Mock's switch `misfire` | `?exam=jee-main` | Part 1.6; Part 4.8 |
| `GET /choice/chapters/<id>/questions` | **(server)** Student Choice, door B | `?page=` | Part 1.6 |
| `POST /choice/papers` | Student Choice, door C; the Misfire Mock (`mode: "misfire"`) | Part 1.6; Part 4.8 | Part 1.6; Part 4.8 |
| `GET /my/misfire/mocks` | the Misfire Mock's list, asked only while door A says `"misfire": true` | `?page=` | Part 4.8 |
| `POST /high-chance/papers` | High chance: make a mock from the JEE Main page | `exam`, `request_key`, the student's choice | Part 10 |
| `GET /matched` | **(server)** Matched: the list (and its `mocks`), every 2 minutes | — | Part 2.4c; Part 13.2 |
| `GET /matched/<id>` | **(server)** Matched: one shift | — | Part 2.4c |
| `GET /series/all-india-jee/leaderboard` | the whole-series leaderboard | `?q=` | Part 7.5 |
| `GET /shift-papers` | **(server)** 2027 Jan Attempt: the list, every 2 minutes signed out; with the student's session when the screen is opened | — | Part 8.3 |

## 7.3 How the app's server reaches the website

**One address.** Every call above arrives at the website **from the app's server**, never from a student's phone or browser. So the website sees a small number of addresses (the app's servers) for all app students.

- **The student's own address** is sent in `X-Forwarded-For`: exactly one address, checked by the app's server; what a caller wrote into that header himself is never passed on. **A limit the website keeps per address must count this header when the call comes from the app's server**, and must never treat the app's server as one student. (June 2026: the website's limiter stopped sign-ins that came through the app's server, because they all arrived from one address; the header was added then. Whether the website counts it today was not checked by the app side: Part 7.6.)
- **Cookies.** The website's cookies of each device are kept on the app's server, never on the phone. They are sent back as one `Cookie` header. What the app's server understands of a `Set-Cookie`: the name, the value, and **`Max-Age=0` or an empty value = this cookie is gone**. It does not read `Path`, `Domain` or `Expires`. So: **to take a cookie away, send `Max-Age=0` (or an empty value)**; a cookie taken away only by an `Expires` in the past stays in use.
- **The access cookie is named `access_token`.** Student Choice's chapter list is read with that one cookie alone (so that this read can never renew or end the student's session). Under another name the list would stop.
- **Headers passed on to the website:** `Accept`, `Content-Type`, `If-None-Match`, `If-Modified-Since`, `If-Range`, `Range`. **Passed back to the phone:** `Content-Type`, `Retry-After`, `Location`, `Cache-Control`, `ETag`, `Last-Modified`, `Content-Range`, `Accept-Ranges`. No other header of the website reaches the app.
- **Redirects are not followed.** A 301, 302, 307 or 308 on an API door reaches the app as a failure. Answer the door itself, at the address written here, over https.
- **Never two session calls at once.** For one device, `auth/session`, `auth/refresh`, `auth/phone`, `auth/phone/signup`, `auth/pin` and `auth/logout` are sent one after another, never together, also across the app's server processes. A refresh token is therefore never used twice by the app.
- **Nothing private is logged:** not a PIN, not a cookie, not a request's body. A PIN is passed on and never kept. A device's cookies unused for 90 days are removed.

**How long the app waits, and what it tries again**

| What | The rule |
| --- | --- |
| The app's server waits for the website | 28 seconds (a picture: 22); 4 seconds to connect |
| The phone waits for the app's server | 32 seconds (a file: 60; a picture: 25) |
| A read (`GET`) that fails with 408, 500, 502, 503, 504, 520, 522, 524, or does not connect | tried **once** more after a quarter second (or after `Retry-After`, when it is under two seconds). The session doors are not tried again, except `auth/me` |
| A write (`POST`, `PUT`, `DELETE`) | **never sent twice** by the app's server. When the student tries again, a paper's start carries the same `start_key` and a made paper the same `request_key`: the website must answer the same thing for the same key |
| 401 on any door but the session doors | one `auth/refresh`, then the call once more. If the refresh is refused with a plain message, `auth/session` is asked; `user: null` signs the student out. **An empty 401, or one without a plain message, is not taken as "signed out"** |
| Ten wrong PINs for one number in 15 minutes (401 or 403 on `auth/phone`) | the app's server stops sign-in for that number itself (429) until the 15 minutes pass. This is the website's own limit, kept in step so that the website's "tries left" stays true |

**When the website is in trouble**

- **The shield.** When 8 or more calls in 10 seconds fail, and they are at least half of the calls, the app's server stops calling the website for 5 seconds (then 10, 20, 30 at most), and lets one call through to see. "Fail" = no connection, a time-out, an answer slower than 10 seconds, or 502, 503, 504, 520 to 527, 530. Meanwhile the student reads "The website is not answering right now. Your saved work is safe." So **an outage of the website is not made worse by the app**, and Rapid Fire, which runs on the app's server, keeps playing.
- **An HTML page is never shown to a student.** A 5xx whose body is not JSON with a plain `error.message` (a Cloudflare page, a stack trace) is replaced by the sentence above.
- **For planned work, answer 503** with JSON, a plain `error.message` and `Retry-After` in seconds: the student reads the website's own sentence. (While most calls are answered so, the shield is shut and the student reads the app's sentence instead.)

**What an answer looks like to the app**

| What | The rule |
| --- | --- |
| A good answer | plain JSON, or the envelope `{ "data": …, "error": null, "meta": { "api_version": … } }`. The envelope is opened only when `meta.api_version` is there. Its value is not compared: **a new `api_version` alone tells the app nothing** |
| A refusal | `error.message` (or `detail`) in plain words is shown to the student **as it is**; `error.code` is read where Part 1 and Part 2 say so; `Retry-After` in seconds or as a date |
| 204 | accepted as success without a body |
| A good status with a body that is not JSON | "The server response was incomplete": the student is asked to try again |
| Words | `Physics`, `Chemistry`, `Mathematics`; `test_kind` and `kind` exactly as Parts 1, 2 and 4 write them |

**How much the app's server may ask at once** (its settings, **not a measured capacity**): 400 connections to the website for each server process, kept open 45 seconds; when more than 3000 calls of one process are waiting for the website, new ones are answered "busy" at once. The two sides have never been load-tested together (Part 7.6).

## 7.4 Changing a door: what is free, what is not, and how it is agreed

**Free, at any time, without telling anybody**

- A **new field** in an answer. The app reads fields by name and leaves the rest.
- A **new door**.
- Different numbers, words and lists inside the fields that exist (more papers, another exam, a section hidden): that is the website's daily work, and the app follows.
- Making a door faster.

**Not free: tell the app side first** (through the owner, in writing: the door, the answer before and after, the day)

- Renaming, removing or re-typing a field named in this book (a number that becomes text, a list that becomes an object, `null` where an object was).
- A door's address or method; a parameter's name.
- What a status means on a door (above all 401, 403, 404 and 409 where 7.2 gives them a meaning).
- The envelope, the shape of `error`, the cookies' names, the session doors.
- A new limit per address or per account that could meet the app's server (7.3).
- A student's `id`, an attempt's id, a paper's id: they never change (Part 6.3).

**How such a change is made safely**

1. **The new thing comes beside the old:** a new field next to the old field, a new door next to the old door. The old one keeps working.
2. The app side says which app builds read the old one, and builds the new reading. The owner publishes; new builds go to the stores.
3. **The old one is removed only when the owner says so**: phones keep old builds for months, and an old build that meets a missing field shows an error, an empty page, or nothing at all.
4. **First on the test setup** (rule 20 of Part 0.4), then for students.

What the app side promises in return: it asks for nothing that is not in 7.2; when it starts using a new door or a new field, the next version of this book lists it; `/api/arena` and `/api/rf/…` stay the app's own (Part 5).

## 7.5 Doors the app already asks for

The app asks these today and gets 404. **Nothing breaks; a part of the app simply waits.** The day the door answers in the agreed shape, that part appears by itself, without a new app build.

| Door | What appears | The shape |
| --- | --- | --- |
| `GET /api/choice/bank?exam=jee-main`, `GET /api/choice/chapters/<set id>/questions`, `POST /api/choice/papers` | question picking and the random mock | Part 1.6 |
| `GET /api/matched`, `GET /api/matched/<shift id>` | the real shifts of Matched | Part 2.4c |
| `GET /api/series/all-india-jee/leaderboard` (and `?q=<name or Rank>`) | a "Poori series" tab on the AITS Leaderboard, with its Rank card and share card | below |
| `GET /api/shift-papers` (signed out, and with the student's session) | the papers of the 2027 Jan Attempt screen, each student's Start / Resume / Result, the first score and its rank | Part 8.3 |
| `GET /api/question-tags/<set id>` (signed out; 404 = no tags for this paper yet) | the tags of a paper's questions in its Analysis and Solutions: chips, tables, highlight cards, notes, the JEE Main question a question matched. Asked by the app's server only (never by a phone), at most once in 5 minutes for each paper, and only once the app's switch is on | Part 9.4 |
| `"misfire": true` in `GET /api/choice/bank?exam=jee-main`; then `POST /api/choice/papers` with `mode: "misfire"`, `GET /api/my/misfire/mocks`, and `misfire` in a result | Misfire's "Mock" tab and the Misfire Mock. The last three are asked only once door A says `true`; all agreed with the website on 28 Nov 2026 | Part 4.8 |

**The whole-series leaderboard** (the app side's earlier note, repeated here so that it is in one book). The same envelope and the same row as `GET /api/attempts/<id>/leaderboard`, plus three fields:

```json
{
  "state": "ready",
  "n": 5120,
  "title": "All India JEE Mains · poori series",
  "days_counted": 12,
  "maximum": 3600,
  "min_finishers": 10,
  "query": "",
  "rows": [ { "rank": 9, "name": "Arjun Sharma", "named": true, "handle": "<the same for a student on every day>",
              "score": 3075, "days": 11, "attempted": 770, "accuracy": 92.3, "time": 104500, "is_you": false } ],
  "around": [],
  "found": [],
  "you": null
}
```

- New: `days_counted` (how many released live days are added up), `maximum` (optional), and `days` in a row (how many of them this student handed in).
- Only live attempts of released days count; a student's first attempt of a day; the same tie-break and the same names as on the day leaderboard. The app never adds up Scores itself.
- **The app shows it only when the shape is whole:** `state` and `n` there, `days_counted` a number, `rows` and `around` lists, and every row (and `you`, when not `null`) with number `rank`, `score`, `days` and text `name`, `handle`. **Until it is ready, keep answering 404.** A half-built answer stays hidden.

## 7.6 What was checked, and what was not

**Checked on 30 Nov 2026**

- **The list against the code:** every door the app's screens name in their code is in 7.2 (the build of this book stops otherwise). The doors of the app's server were read from its code (`backend/jl_proxy.py`, `choice.py`, `matched.py`, `rf_access.py`, `pin_reset.py`, `account_deletion.py`, `owner_panel.py`).
- **A read-only walk** (`tests/website_doors_walk.py`): 30 screens of the app's preview were opened as the test learner, and every call to the website was written down. Signing in was the one write; nothing was started, answered, saved or submitted. 21 doors were seen: 19 answered 200; `auth/refresh` answered 401 once, before sign-in, as it should; `series/all-india-jee/leaderboard` answered 404 (7.5).
- **The rules of 7.3** were read from the app server's code (`jl_proxy.py`, `jl_transport.py`, `website_shield.py`, `session_coordination.py`, `login_guard.py`) and from the app's (`frontend/src/api/client.ts`).
- **Misfire's two mocks (28 Nov 2026):** Offline Misfire and the Misfire Mock were walked on the preview with the website's answers played by the browser (Parts 4.7 and 4.8). Nothing was written to the website.

**Not checked**

- **The doors that write** (start, begin, answers, visit, bonus, submit, timeline, retry, reviews, learnings, report-wrong, solution-open, save, compare, the name, the PIN, sign-up, Misfire's three buttons) were not called on this walk: the test learner is the owner's own account on the real website. They are in 7.2 from the code.
- **Whether the website counts `X-Forwarded-For`** from the app's server for its own limits today.
- **The two sides under load.** No test has put many students through the app's server and the website together. No number of students at once is claimed for the pair.
- **A change made the way 7.4 says** has not been walked yet: the first one is the test of the method.

# Part 8 — JEE Main · 2027 Jan Attempt: every shift as its own mock (new in version 6)

## 8.1 What a student sees

- **Home.** In COMEDK's place, a tile "JEE MAIN · 2027 JAN ATTEMPT" with the line "20 Jan se" and a red diagonal ribbon "COMING SOON". Once papers are out, the line says "1 paper ready" / "N papers ready" and the ribbon goes. The tile, its words and the ribbon come from the app's server (8.2), not from the website. If the tile is switched off, Home shows COMEDK's tile exactly as before.
- **The screen** (a tap on the tile). The session's days, 20–24 and 28 Jan 2027, with **two shifts a day: 12 cards from day one**, and a countdown to the first shift. Each card is in one of these states:

| Card state | What it shows |
| --- | --- |
| before the shift ends, no paper | "Paper shift ke baad aayega" |
| the shift is over, no paper yet | "Paper jald aa raha hai" |
| a memory-based paper, part of the real one | "MEMORY BASED · 62 / 75 sawaal", and Start |
| a memory-based paper, whole | "MEMORY BASED · 75 sawaal", and Start |
| NTA's official paper | "NTA OFFICIAL", and Start |
| started, not handed in | Resume |
| handed in | the score of the student's **first** attempt, its All India rank ("#123 / 4,560"; "Rank thodi der mein" until the rank is ready), Result and Re-attempt |
| Matched has questions of this shift | "18 matched": opens that shift in Matched (one way only) |

- **The paper** is an ordinary website paper: the same start screen, timer, answers, submit and result as every paper. Nothing of the start screen changes.
- **The result.** Under the analysis, the **Rank Card** of this paper: the All India rank of this mock, top %, how many students, the score, the day and the shift, "Memory based" or "NTA official", and a WhatsApp photo. For a **whole paper only (75 questions, 300 marks)** the card adds the **expected JEE Main percentile and rank** (the app's own estimate from 2026 data, never the website's) and a College predictor. Until the rank is ready: the score and one line ("Rank sabka time khatam hone par aayega").
- **My Tests** shows these results with "JEE Main · Shift paper"; **no rank in My Tests**.
- **The Dream College meter** counts a shift paper only when it is the whole paper (75 questions, 300 marks). A part paper (62 of 75) never counts.
- **From 1 March 2027** the same tile and screen carry "2027 APR ATTEMPT" (2–7 Apr 2027); January stays under its own pill.

- Picture `shots/y01_home_tile.jpg`: Home before the first paper: the tile and its ribbon, in COMEDK's place
- Picture `shots/y02_shift_screen.jpg`: The screen: countdown, days and shift cards (made-up preview samples)
- Picture `shots/y03_shift_cards.jpg`: 21 and 22 Jan: an NTA official paper handed in (its rank not ready yet), a memory-based paper being taken, a paper to start, a shift still to come
- Picture `shots/y04_rank_card.jpg`: The Rank Card of a whole paper, with the expected JEE Main rank (a stand-in result)

The pictures show **made-up sample shifts that exist on the app's preview only**. Each points at a real 2026 PYQ paper, so that the states can be seen; they are never shown outside the app's own workspace (Part 2.12 says how).

## 8.2 What the app's server decides by itself (nothing for the website)

The app's store build is made **before** the website builds its side, and phones get no app update until July 2027. So the app's server is the adapter: whatever the website sends is shaped there into the one form the screens draw.

- **Lives on the app's server, changed with a Publish, no app update:** the dates and the shift slots (9 AM – 12 noon, 3 – 6 PM), the tile's name, chip and line, the ribbon, a notice on top of the screen and one short line under a shift (the website may send its own, 8.3; the app's server's wins), the words of each card state, the switches (the tile, the rank chip on a card, the expected rank on the Rank Card), and any difference in the names or shapes of what the website sends.
- **A slot that turns out to have no B.E./B.Tech paper** is removed on the app's server. **A paper for a shift not in the dates** adds that shift by itself (up to a week around the session's days).
- **Not needed from the website:** the exam dates, the Home tile's words, the expected JEE Main rank.
- **Bad or unknown data** is left out and never shown wrongly; it cannot break a screen.

## 8.3 What the website builds: one list door

Suggested `GET /api/shift-papers` (another path is fine: tell the app side). It answers **without sign-in**, and with the student's sign-in it adds **their own state**. One row per shift that has a paper: **only the paper students should take now**.

| Field | Meaning |
| --- | --- |
| `shift` | `2027-01-21-s1`: the exam day in India, `-s`, the shift number. **The same ids as Matched** |
| `set_id` | the paper's id (letters, digits, `-`, `_`; 6 to 80 of them) |
| `source` | `"memory"` or `"official"` |
| `count`, `of` | questions in this paper, and in the real paper (62 and 75). `of` may be left out for a whole paper |
| `minutes`, `maximum` | the paper's time and marks |
| `title` | optional: the paper's name |
| `note` | optional (new in version 7): one short line under this shift's card, up to 80 characters |
| `updated_at` | unix seconds, **changed on every change** |
| `attempt` (signed in) | the student's newest attempt: `id`, `status` (`active`, `expired`, `completed`, `grading`, `submitted`), `resumable`, `result_available`; or `null`. As in the PYQ list |
| `latest_result_id`, `attempt_count` (signed in) | as in the PYQ list |
| `first` (signed in) | the student's **first** finished attempt, the ranked one: `score`, `maximum`, `rank`, `n`. `rank` and `n` are `null` until the leaderboard is ready |
| `tile` (top level, optional) | `"on"` or `"off"`: the super admin's switch for Home's tile |
| `notice` (top level, optional) | new in version 7: one notice on top of the screen, up to 300 characters. Leave it out to take it back |

**Signed out** (what the app's server copies every 2 minutes):

```json
{
  "tile": "on",
  "papers": [
    { "shift": "2027-01-20-s1", "set_id": "jee-main-2027-01-20-s1-memory-a", "source": "memory", "count": 62, "of": 75,
      "minutes": 149, "maximum": 248, "updated_at": 1800432000, "title": "JEE Main 20 Jan 2027 · Shift 1 · Memory based" },
    { "shift": "2027-01-20-s2", "set_id": "jee-main-2027-01-20-s2-official", "source": "official", "count": 75, "of": 75,
      "minutes": 180, "maximum": 300, "updated_at": 1800950400, "title": "JEE Main 20 Jan 2027 · Shift 2 · NTA official" }
  ]
}
```

**Signed in** (read with the student's own session when the screen is opened):

```json
{
  "tile": "on",
  "papers": [
    { "shift": "2027-01-20-s1", "set_id": "jee-main-2027-01-20-s1-memory-a", "source": "memory", "count": 62, "of": 75,
      "minutes": 149, "maximum": 248, "updated_at": 1800432000, "title": "JEE Main 20 Jan 2027 · Shift 1 · Memory based",
      "attempt": { "id": "6f1c2a9e-4b7d-4e21-9c3a-1d2e3f4a5b6c", "status": "completed", "resumable": false, "result_available": true },
      "latest_result_id": "6f1c2a9e-4b7d-4e21-9c3a-1d2e3f4a5b6c",
      "attempt_count": 2,
      "first": { "score": 172, "maximum": 248, "rank": 123, "n": 4560 } },
    { "shift": "2027-01-20-s2", "set_id": "jee-main-2027-01-20-s2-official", "source": "official", "count": 75, "of": 75,
      "minutes": 180, "maximum": 300, "updated_at": 1800950400, "title": "JEE Main 20 Jan 2027 · Shift 2 · NTA official",
      "attempt": null, "latest_result_id": null, "attempt_count": 0, "first": null }
  ]
}
```

Both examples were run through the app server's own code when this book was built (`backend/shift_papers.py`): the first row is drawn "MEMORY BASED · 62 / 75 sawaal", the second "NTA OFFICIAL"; the signed-in student sees Result and Re-attempt with "Score 172 / 248" and "#123 / 4,560" on the first card, and Start on the second.

**What the app's server accepts** (so that a small difference never hides a paper): plain JSON or the website's envelope; the list under `papers` (or `items`, or `shifts`, or a bare list); `shift_id` for `shift`; `"Memory"` for `"memory"`; a whole number written `62.0`. An answer with **no list at all** is taken as no answer (nothing changes). A row without a usable `shift`, `set_id`, `source` or `count` is left out. Two rows for one shift: the one with the newer `updated_at` is shown. At most 200 rows are read. A 401 or 403 to the signed-in read makes the app renew the student's session and ask once more.

## 8.4 The paper itself

An **ordinary paper** of the website:

- `test_kind` exactly **`"shift"`**, wherever a paper's kind is sent (the paper's page, the attempt, the result, My Tests rows).
- `exam` "JEE Main". A title like "JEE Main 21 Jan 2027 · Shift 1 · Memory based".
- Marking **+4 / −1 / 0**. A whole paper gets **180 minutes**; a part paper gets Maths 3.2, Physics 2.4, Chemistry 1.6 minutes a question, rounded **up** (the same rule as Part 0.4, point 5: 20 Physics + 21 Chemistry + 21 Maths = 149 minutes).
- Open to every signed-in student by its id. It need not be in any catalogue.

## 8.5 Rules

- **A published paper's questions never change.** More questions, or NTA's official paper, is **a new paper with a new `set_id`**; the list names only the newest. (The app's server remembers every paper a shift ever had, so the result of an older paper keeps its Rank Card.)
- **A paper that left the list** keeps its results, lets a running attempt finish, and refuses a new start with one sentence in `error.message` (the app shows it as written).
- **A key correction re-scores the same paper** (no new paper).
- **Nothing is deleted.** A shift the website stops listing is kept on the app's server as "not listed"; its card goes back to "Paper jald aa raha hai".

## 8.6 Rank

- The existing leaderboard door `GET /api/attempts/<id>/leaderboard` answers for these papers **in its existing shape** (Part 7.2). The Rank Card shows a rank only with `state` `"ready"`, a number `n`, and `you.rank` between 1 and `n`. Any other `state` shows its line, as on every paper.
- **Only a student's first attempt is ranked.** For a re-attempt the door answers what it answers for a re-attempt of any paper today (for example `state` `"none"`), and the card shows that line ("Is test par Rank nahi banta"). A mistake retry (only the wrong and left questions) gets no Rank Card at all. `first` in the list (8.3) is the first attempt.
- **A newer version of a paper has its own rank list** (it is another paper).

## 8.7 Until the door exists, and how fast a change arrives

- **Until the door exists** (today it answers 404), the screen shows the dates and every card says "Paper shift ke baad aayega", then "Paper jald aa raha hai". Nothing breaks. The day the door answers in this shape, the papers appear by themselves, **without an app update**.
- **A change on the website reaches students within about 5 minutes** (the app's server copies the list every 2 minutes; its answers are kept up to a minute). A student's own state (Start / Resume / Result) is read fresh when the screen is opened (kept 20 seconds).

## 8.8 Matched: what changes (29 Nov 2026)

The message sent to the website for Matched, repeated here so that it is in one book:

1. Keep as written (Part 2): shift id `2027-01-21-s1`; `updated_at` the same number in the list and in the shift, changed on every edit; `question_id` = the question's id inside the paper; the paper open to every signed-in student, +4 / −1; never delete a shift.
2. Pictures in a shift: https links that open without sign-in and never expire.
3. **New:** send `test_kind` **`"matched"`** on the paper's page, the attempt, the result and My Tests rows. The owner's decision: **a Matched paper never counts in the Dream College meter.** (With it, the JEE Main question under ours shows on every phone, also on one that never opened Matched.)
4. **New:** the 2027 Jan Attempt shift papers use **these same shift ids**.
5. Leave Home's card switch at `auto`.
6. Before the first real shift: publish **one rehearsal shift with the card switched off**, tell the app side, and take it back after the check.

## 8.9 The super admin, after every JEE Main shift

1. When the memory-based paper is ready: publish it as a paper (8.4) and list it in the door (8.3) with `source` `"memory"`, its `count` and `of`.
2. When more questions come in: a **new** paper with all of them, listed in place of the old one. Never add questions to a published paper.
3. When NTA's official paper is out: a **new** paper with `source` `"official"`, listed in place of the memory-based one. The earlier results stay in the students' My Tests.
4. A shift with no B.E./B.Tech paper: tell the app side; its card is removed on the app's server.
5. Home's tile can be switched off with `tile: "off"` (and on again with `"on"`).

## 8.10 What was checked, and what was not

**Checked on 30 Nov 2026**, on the app's preview with made-up sample shifts and real 2026 papers standing in, TEST accounts only (nothing was written to a student's account or the Dream College meter): the tile and its ribbon (on, off, long words, at 390 and 340 px); the screen in every card state, the countdown reaching zero, the January / April pills; the Dream College rule and the My Tests label; the Rank Card (whole paper, part paper, rank not ready, a mistake retry, NTA official, at 390 and 340 px); Matched's JEE question under ours while a paper is being solved and in its solutions, on a phone that never opened Matched, a shift with pictures, sign-up from the sheet to the end, and the Home card turning on with the first shift. The app server's tests of this part (`backend/tests/test_shift_papers.py`): all 16 pass on 30 Nov 2026.

**Not checked**

- Anything on a real phone. The WhatsApp photo of the Rank Card is made by the phone; in a browser the card is shared as words.
- The website's door, its papers and its leaderboard for them: they do not exist yet. **The first paper the website lists on a test setup is the first true end-to-end run: tell the app side before students see it** (Part 0.4, rule 20).

# Part 9 — Question tags: tag a question once, every paper shows it (new in version 7)

## 9.1 The idea

- The super admin's AI tags a question **once**. The tags are kept **on the question**. Every paper that carries that question (an All India day, a chapter-wise test, a Student Choice paper, a Misfire Mock, a PYQ paper, a shift paper) then gives the same tags.
- **All reading, matching and tagging is the website's.** The app and its server read nothing and match nothing: they carry and draw.
- **Not all tags need to be decided now.** The phone knows **five shapes** (9.2) and nothing else. Which tags exist, their names, words, colours and order live on the website and on the app's server, and can change at any time. A tag the website starts sending in March shows by itself, with no app update (phones get none before July 2027).
- **Built in the app and on the app's server, and switched off for students** (9.8). Until the website's door answers and the switch is on, every screen looks exactly as it does today.

## 9.2 What a student sees: the five shapes

| Shape | Where it shows | Limit |
| --- | --- | --- |
| **Tag chip** | on a question: in Solutions, and in Analysis → Qs by Qs | 6 a question (3 in Qs by Qs) |
| **Tag table** | Analysis → Performance, after the chapters: one table per tag. Each row: questions, sahi / galat / chhode, accuracy, marks lost; a tap opens those questions | 6 tables, 40 rows each |
| **Highlight card** | Analysis → Overview, under the Score: a heading, one line, a button that opens its questions | 2 a paper |
| **Note** | Solutions, under the solution: a short heading and a few lines (maths in `$…$`) | 3 a question |
| **JEE Main question** | Solutions, under our question: where it was asked, how close, the JEE question with its answer and solution | 2 a question |

- **A tag table is counted on the phone from the student's own right and wrong answers**, so it can never disagree with the result. "Marks lost" is counted as the chapter table counts it: a wrong answer loses its marks and its negative, a left one its marks.
- A tag that is the same on every question of the paper, that has more than 40 different values, or whose every value sits on one question only, gives **chips only** (no table).
- With a subject open in Performance, the tables count that subject's questions.
- Nothing new is shown while a paper is being solved. The test player is not touched.

- Picture `shots/z01_tag_cards.jpg`: Analysis → Overview: two highlight cards under the Score (made-up preview sample)
- Picture `shots/z02_tag_table.jpg`: Analysis → Performance: the table of one tag, counted from this student's answers
- Picture `shots/z03_tag_chips.jpg`: Analysis → Qs by Qs: chips on every question
- Picture `shots/z04_tag_jee.jpg`: Solutions: the JEE Main question our question matched, with its answer and solution

The pictures show **made-up sample tags that exist on the app's preview only**, on a real chapter test ("08 Redox Reactions") finished by a TEST account. They are never shown outside the app's own workspace (Part 2.12 says how).

## 9.3 Level and chapter, for every paper (no new door, no app change)

Today the Analysis of a chapter-wise test says "Not rated" and "Is paper ke sawaalon par chapter ka tag nahi hai": the analysis the website builds for that paper (`GET /attempts/<id>/analysis`) does not carry them. **The app already draws them whenever they are there**, as it does for an All India paper. Please send, for chapter-wise tests, Student Choice papers, Misfire Mocks, PYQ and shift papers exactly as for All India:

| Field of the analysis | What it must carry |
| --- | --- |
| `questions[].topic` | the **chapter's** name. Never a sub-topic: sub-topics go in the tags of 9.4 |
| `questions[].difficulty`, `difficulty_source` | `"easy"`, `"moderate"` or `"tough"`, with `"paper"` as the source; `"unrated"` only when truly unknown |
| `performance.has_chapters` | `true` |
| `performance.subjects[].chapters[]` | `name`, `count`, `correct`, `incorrect`, `skipped`, `accuracy`, `lost`, `label` |
| `performance.weak[]` | `subject`, `name`, `wrong`, `skipped`, `lost`, `questions` |
| `difficulty` | `all`, `by_subject`, `sources`, `leak`, `tough_solved`: as for an All India paper |

When tags are added after students have finished a paper, their saved analyses are built again.

## 9.4 What the website builds: one new door

Suggested `GET /api/question-tags/<set_id>` (another path is fine: tell the app side). It answers **without sign-in**. **404 = this paper has no tags to show yet**; the app then shows nothing new.

```json
{
  "updated_at": 1800950400,
  "questions": [
    { "question_id": "q-kin-0007",
      "tags": { "topic": "Projectile motion", "type": "Formula based", "skill": ["Calculation", "Graph"] },
      "notes": [ { "title": "Common mistake", "text": "Range ke formula mein $\\sin 2\\theta$ aata hai, $\\sin\\theta$ nahi." } ],
      "matched": [ { "shift": "2027-01-25-s1", "n": 12, "tag": "Same concept" } ] },
    { "question_id": "q-kin-0008", "tags": { "topic": "Projectile motion", "type": "Graph based", "ncert_line": "NCERT ki line" } },
    { "question_id": "q-kin-0009", "tags": { "topic": "Relative velocity", "type": "Formula based", "ncert_line": "NCERT ki line" } },
    { "question_id": "q-kin-0010", "tags": { "topic": "Relative velocity", "type": "Graph based" } }
  ],
  "cards": [ { "title": "NCERT se seedhe", "text": "2 sawaal NCERT ki line se", "question_ids": ["q-kin-0008", "q-kin-0009"] } ]
}
```

| Field | Meaning |
| --- | --- |
| `question_id` | the id the paper's result gives the question (letters, digits, `-`, `_`; 6 to 80 of them) |
| `tags` | **any names, now or later.** A name is lower-case letters, digits and `_` (up to 30), like `ncert_line`. A value is a short text (up to 40 characters) or a list of up to 4 such texts. Numbers, true / false and nested data are ignored. **Send only what students may read** |
| `notes` | optional, up to 3. `title` up to 40 characters, `text` up to 600, maths in `$…$` |
| `matched` | optional, up to 2. The JEE Main question this one matched: the Matched shift's id (`shift`) and the question's number in that shift (`n`). The app's server takes the JEE question from Matched itself. **Or** send the JEE question along as `jee` (the shape of `jee` inside a Matched shift, Part 2.4c); then Matched need not have that shift. `tag` (optional, up to 40) says how close: "Same concept" |
| `cards` | optional, up to 2. `title` (up to 40), `text` (up to 120), `question_ids` (the questions it is about) |
| `updated_at` | unix seconds, moved on every edit |

The example was run through the app server's own code when this book was built (`backend/question_tags.py`), with the Matched example of Part 2.4c as the shift it points to. The phone receives: on the first question the chips "Projectile motion", "Formula based", "Calculation", "Graph", the note "Common mistake" and the JEE question under "JEE MAIN 2027 MEIN AAYA · 25 Jan · Shift 1 · Q12 · SAME CONCEPT"; the tables "Topic-wise" (2 rows), "Sawaal ka type" (2 rows) and "Ncert line-wise" (1 row; "skill" gives chips only, each value sits on one question); and the card "NCERT se seedhe" with its 2 questions.

- The names `subject`, `chapter`, `difficulty` and `level` are **not** drawn from this door: the Analysis shows them from 9.3.
- Up to 300 questions a paper. Plain JSON or the website's envelope `{ "data": …, "error": null, "meta": … }` are both fine.
- **A paper's tags are readable by anyone once listed**, also by a student who has not taken that paper. For a paper that still gives a rank (an All India day), list them only after its result is released.
- A paper made of questions that carry tags (a Student Choice paper, a Misfire Mock) answers under its own `set_id`, with its own `question_id`s.

## 9.5 What the app's server decides (nothing for the website)

- **The words and the order.** These names have ready words on the app's server, in this order: `topic` (table "Topic-wise"), `subtopic`, `concept`, `type` ("Sawaal ka type"), `skill`, `source`. **Any other name is shown under its own name** (`ncert_line` → chip and table "Ncert line") after these, until the app side gives it words. The app's server can also hide a name, give it a colour, or give it no table.
- **The limits** of 9.2, the small heading and line of every table, the words over a JEE question, and **the switch** (9.8).
- **Adapting.** A difference in the names or shapes of what the website sends is taken up on the app's server. Bad or unknown data is left out; it cannot break a screen, and a fault in the new part hides only the new part.
- **How often.** The app's server reads the door for a paper when a student opens a result of it, **at most once in 5 minutes for each paper**, and keeps the answer in its memory only. A 404 is kept the same way. While the door is busy or down, students see what the server last had, or nothing; never an error.

## 9.6 Rules that keep every later change easy

1. **Add, never change.** An existing door or field keeps its name and shape. New information is a new field or a new door.
2. **One question, one set of tags**: kept on the question, given by every paper that carries it.
3. **Words students read come ready from the website.** The phone invents none.
4. `updated_at` moves on every edit.
5. A value that is missing is left out or `null`, never another type. A list stays a list.
6. Nothing is deleted. Taking back means no longer listing.
7. A question's id inside a paper never changes after the paper is published.
8. Read doors never redirect and never answer with a web page (Part 0.4, rule 25).
9. First on a TEST paper, tell the app side, then students.

## 9.7 Two small things in other doors

- **Matched** (Part 2.4c): its two doors stay as written. New: every matched item carries `n`, the question's number in the JEE paper; 9.4's `matched` points to it.
- **2027 Jan Attempt** (Part 8.3): two optional lines. `note` on a paper's row is one short line under that shift's card (up to 80 characters); `notice` at the top level is one notice on top of the screen (up to 300; leave it out to take it back). A line written on the app's server wins over the website's.

## 9.8 The switch, the first run, and how fast a change arrives

- **The switch is on the app's server and is off for students.** Off: no phone asks for tags. On the app's preview it is on, with made-up samples that never leave the preview.
- **First run:** tags on **one TEST paper on live**, checked with TEST accounts; tell the app side when it is listed. Then the switch is turned on: a change on the app's server only, no app update.
- **A change on the website reaches students within about 6 minutes** (5 on the app's server, 1 on the way).
- **Without tags nothing is wrong, only missing:** the Analysis says "Not rated" and "chapter ka tag nahi hai" as today. What a tag says (a wrong topic, for example) is the website's content: corrected there, it reaches phones by itself.

## 9.9 What was checked, and what was not

**Checked on 30 Nov 2026**, on the app's preview, TEST account only, nothing written to the website: the server's shaping (`backend/tests/test_question_tags.py`: all 8 pass on 30 Nov 2026), the example of 9.4 through the same code, and the five shapes in a finished chapter test at 390 and 340 px (`tests/tags_check.py`, 28 checks each): cards under the Score and the questions they open; four tables in the server's order with numbers equal to the student's own answers; chips in Qs by Qs and Solutions; a note; the JEE question with its answer and solution. And that **nothing shows and nothing breaks** with the switch off (the door is then never asked), with a paper without tags, when the door fails, answers a web page, or answers with fields of the wrong kind.

**Not checked**

- The website's door: it does not exist yet (today it answers 404 for every paper). The first tagged TEST paper on live is the first true end-to-end run.
- 9.3 (level and chapter in a chapter-wise test's analysis): the app's Analysis draws them today for papers that carry them; a chapter-wise test that carries them has not been seen yet.
- That "marks lost" in a tag table equals the website's own `lost` of a chapter row: the rule is the one the app's words already describe (a wrong answer's marks and negative, a left one's marks); no finished paper with chapter rows was at hand to compare the two numbers.
- A real phone. On a phone the maths in a note and in a JEE question is typeset; the web preview shows it in plain signs.

# Part 10 — High chance questions on the JEE Main page (new in version 8)

*The same text as the website note `JEELIVE_High_Chance_Handoff.md`.* Original title: JEELIVE.AI: "High chance questions" on the JEE Main page — what the website must build (29 Nov 2026)

(Copy and paste this whole file into the website project's chat. It is complete on its own.)

## Owner ke liye, chhote mein (Hinglish)

- App mein JEE Main ka naya page ban gaya hai (sirf preview mein): upar bada button **"High chance questions"**, neeche
  6 box: PYQ, Chapter wise, **PHY 100, CHEM 100, MATHS 100**, AITS.
- Website ko **3 cheezein** banani hain: (1) aapke chune hue ~100-100 sawaal har subject mein lagana, (2) do chhote
  darwaze jo batate hain *kaun sa subject taiyaar hai* aur *us subject ke sawaal kaun se hain*, (3) ek darwaza jo
  **mock banata hai**.
- Jab tak website "haan" nahi kehti, app mein button aur teeno box par **"Jald aa raha hai"** likha rehta hai. Jis din
  website "haan" kehti hai, 2 se 4 minute mein yeh **apne aap khul jate hain**, app update ke bina.
- **Aaj (29 Nov 2026) live par teeno darwaze nahi hain (404).** Kuch bana nahi, kuch bigda nahi.
- Aapke 6 faisle neeche Part 11 mein hain; har ek ke saath woh jawab likha hai jo is file ne maan liya hai.

---

## 0. Status, plainly

| | |
| --- | --- |
| App's part | **Built, on the web preview only. Not published, not in any store build.** Students cannot see it. |
| Website's part | **Not built.** Checked on live on 29 Nov 2026, 16:07 UTC (TEST account A, through the app's server): `GET /api/high-chance/bank?exam=jee-main` → **404**, `GET /api/high-chance/subjects/Physics/questions?page=1` → **404**, `POST /api/high-chance/papers` → **404**. The TEST account's paper list was the same before and after. |
| What opens it for students | (1) the website builds Parts 2 to 6, (2) one live run with a TEST account passes (Part 10), (3) the owner publishes the app version that holds the page, (4) door 1 says `"open": true` for a subject. |
| What stays exactly as it is | PYQ, chapter-wise tests, Student Choice (doors A, B, C and all their modes), Misfire Mock, All India series, the player, timing, scoring, result, analysis, solutions, My Tests. |
| Not checked | Anything on a real phone. A real High chance paper (the website cannot make one yet): the app's screens were walked with the browser answering in place of the three doors. |

## 1. The owner's rules (decided by the owner on 29 Nov 2026; do not change them without him)

1. **About 100 questions a subject**, chosen by the owner: JEE Main questions on the most repeated concepts
   (*"questions based on highly repetitive concepts"*). Physics, Chemistry, Mathematics. Each keeps its chapter's name.
2. **Three ways to a mock:**
   - **All three subjects** (the big button): the student says one number, **3 to 75**. It is shared **equally** over
     Physics, Chemistry and Mathematics; one or two left over go to Physics, then Chemistry (10 = 4 + 3 + 3). The app
     does the sharing and shows it before the mock is made; **the website only receives the three numbers.**
   - **One subject, "Random"**: the student says one number, **1 to 75**. The website picks them at random from that
     subject's high chance questions.
   - **One subject, "Sawaal khud chuno"**: the student reads the subject's questions **without options** and ticks
     **1 to 75** of them.
3. **A mock has 75 questions at most, and 3 hours at most.**
4. **Time by subject:** Physics 2.4, Chemistry 1.6, Mathematics 3.2 minutes a question, the sum rounded **up** to a
   whole minute. **When the rule gives more than 180 minutes the mock gets 180. The number of questions is never
   lowered for it** (75 Maths questions get 3 hours, not 4).
   **This is different from a Student Choice paper**, which is not cut at 180 today. Only High chance is cut.
5. **Marks: +4 for a right answer, −1 for a wrong one, 0 for one left.**
6. **New questions first** (*"pehle naye sawaal"*) in both random ways: a question this student already had in a High
   chance mock comes only when the new ones are not enough.
7. **A High chance mock never counts in the Dream College meter** and has no leaderboard. The app decides by the
   paper's `test_kind` (Part 5), so that word must be exact.
8. **One ask, one paper:** a retry never makes a second paper (Part 4).

## 2. Door 1 — which subjects are ready

```
GET /api/high-chance/bank?exam=jee-main
```

Answer, 200 (plain, or in your usual envelope with `meta`):

```json
{ "subjects": { "Physics":     { "open": true,  "count": 100 },
                "Chemistry":   { "open": true,  "count": 98 },
                "Mathematics": { "open": false, "count": 0 } },
  "max_questions": 75,
  "minutes_per_question": { "Physics": 2.4, "Chemistry": 1.6, "Mathematics": 3.2 } }
```

| Field | Meaning | Missing or anything else |
| --- | --- | --- |
| `subjects` | an object with the keys `Physics`, `Chemistry`, `Mathematics`, spelled exactly so | every subject closed |
| `subjects.<Subject>.open` | this subject's questions are up **and** door 3 makes its mocks | closed. `"true"`, `1`, `"yes"` are **not** true: only the JSON value `true` opens it |
| `subjects.<Subject>.count` | how many high chance questions this subject has now: a whole number, 1 to 2000 | closed (a subject with `open: true` and no count, or count 0, stays closed) |
| `max_questions` | optional. A lower top for one mock (a whole number, 1 to 75) | 75. A number above 75 is read as 75: the owner's top cannot be raised from here |
| `minutes_per_question` | optional. The minutes a question brings (each 0.5 to 10) | 2.4 / 1.6 / 3.2 |

- **404 or 405 = nothing is ready**: the app shows "Jald aa raha hai" on the big button and on the three subject boxes.
- **One subject can open before the others**: its box opens at once. **The big button opens only when all three
  subjects are open.**
- The answer must be **the same for every student** (no "done" marks, nothing about the student who asks): the app's
  server reads it with one student's session and hands it to all of them.
- It is read by the app's server only, never by phones: at most once every two minutes for each server process. A
  change shows on phones within about **2 to 4 minutes, without a new app build, in app versions that hold this page**
  (the version on the preview; no published version holds it yet).
- **Please do not say `"open": true` for a subject before door 2 lists its questions and door 3 makes its mocks on
  that same server.**
- To take a subject back: `"open": false`. The box says "Jald aa raha hai" again within the same 2 to 4 minutes.

## 3. Door 2 — a subject's questions, without options

```
GET /api/high-chance/subjects/<Subject>/questions?page=1
```

`<Subject>` is `Physics`, `Chemistry` or `Mathematics`, spelled exactly so. Answer, 200:

```json
{ "pages": 2,
  "items": [ { "id": "hc-phy-0001", "number": 1, "type": "mcq", "chapter": "Kinematics",
               "text": "A ball is thrown vertically up with speed $u$ ...",
               "stem": [ { "url": "https://.../q.png", "w": 320, "h": 96 } ] } ] }
```

| Field | What it is |
| --- | --- |
| `pages` | how many pages there are: a whole number, 1 to 8. About 50 questions a page, as door B of Student Choice. The app's server reads all of them and lists **400 questions at most** for a subject |
| `items[].id` | the question's id: 6 to 80 letters, digits, `-` or `_`. **The same id door 3 is asked with** (mode `pick`) |
| `items[].number` | its number in the list (1, 2, 3 …): shown as "Q 1" |
| `items[].type` | `"mcq"` or `"integer"` (shown as MCQ / NUMERICAL) |
| `items[].chapter` | the chapter's name, 120 letters at most. Shown in capitals over the question, exactly as you send it |
| `items[].text` | the question's words (LaTeX between `$ … $`, as door B), 3000 letters at most |
| `items[].stem` | the question's own pictures, when it has any: `{ url, w, h }`, `https` only, open without cookies, valid for **24 hours or more**; `w` and `h` in print points, as door B |

- **Never options, the answer or the solution.** (The app's server drops anything else you send, but please do not send it.)
- A question needs words or a picture; one with neither is not listed.
- The same for every student, like door 1. Kept by the app's server for five minutes: a question added or removed
  shows within about 5 to 10 minutes.
- The order of the list is yours (the owner's order). The app shows it as it comes.
- 404 = this subject has no list yet.

## 4. Door 3 — make the mock

```
POST /api/high-chance/papers
```

The student's own request, with the student's session, through the same proxy as Student Choice's door C. **Three asks:**

**(a) All three subjects, by count** (the big button):

```json
{ "exam": "jee-main", "request_key": "7f0c6a52-2f0e-4c57-9a55-1f4f6f1f0a11",
  "mode": "random", "counts": { "Physics": 10, "Chemistry": 10, "Mathematics": 10 } }
```

**(b) One subject, by count** ("Random" on a subject's page): the same shape, the other two are 0:

```json
{ "exam": "jee-main", "request_key": "0d3c1f6e-9a7b-4e0c-8d2a-5b6f7a8c9d10",
  "mode": "random", "counts": { "Physics": 0, "Chemistry": 20, "Mathematics": 0 } }
```

**(c) One subject, the questions the student ticked** ("Sawaal khud chuno"):

```json
{ "exam": "jee-main", "request_key": "3b1d7c9e-5a44-4d0e-9f3a-2c6e8b7a1f55",
  "mode": "pick", "subject": "Physics", "question_ids": ["hc-phy-0001", "hc-phy-0007", "hc-phy-0031"] }
```

Answer, 200 or 201 (plain, or in your usual envelope with `meta`):

```json
{ "set_id": "<the new paper's id>" }
```

### 4.1 The fields

| Field | What it is |
| --- | --- |
| `counts` | mode `random`: **how many questions of each subject.** Always all three keys, each a whole number, 0 or more. The website never shares a total out itself |
| `subject`, `question_ids` | mode `pick`: one subject, and 1 to 75 ids out of door 2's list of that subject, in the list's order, none twice |
| `request_key` | a UUID. **The same key = the same paper**: a retry (slow network, double tap) returns the **same** `set_id` and never makes a second paper. A new ask (also the same numbers asked again later) has a new key and gets a **new** paper |

Today the app sends only these shapes: for (a) the equal share of a total from 3 to 75 (so each subject has at least
one), for (b) one subject from 1 to 75. **Please accept any three whole numbers from 0 whose sum is 1 to 75**: the rule
is the sum, not the shape.

### 4.2 What the app has already made sure of before it asks

- The sum is from 1 to 75 (or your `max_questions`); no subject is asked for more than door 1's `count` of it, as the
  app's server read it up to about four minutes earlier; every asked subject was `open`.
- For (c): only ids the list of door 2 showed, 75 at most, none twice.
- Every retry of the same ask carries the same `request_key`.

**The website must check all of it again: the app is not to be trusted.**

### 4.3 The checks → 422 with one plain sentence

In `error.message`. The app shows the sentence to the student as it is, and keeps the count (or the ticks) on the screen.

| Check | A sentence that fits |
| --- | --- |
| `counts` is not three whole numbers from 0, or their sum is 0 | "Kam se kam ek sawaal maango." |
| the sum (or the number of ids) is more than 75, or more than your `max_questions` | "Ek mock mein 75 se zyada sawaal nahi ho sakte." |
| a subject is asked that is not open | "Physics ke high chance sawaal abhi nahi khule hain." |
| a subject is asked for more questions than it has | "Physics ke high chance sawaal itne nahi hain. Ginti kam karo." |
| mode `pick`: no id, an id twice, or an id that is not in that subject's list now | "Chune hue sawaalon mein se kuch ab is list mein nahi hain. List dobara kholo." |

A daily limit on made papers, if you have one, counts these like the others: 429 with a plain sentence.

### 4.4 Picking the questions (mode `random`), subject by subject

For a subject with count *n*:

1. **The pool** = that subject's high chance questions (exactly what door 2 lists). No question twice.
2. **New first.** *New* = a question this student has **not** had in an earlier High chance mock **that the student
   started** (made by any of the three asks). Take the *n* questions **at random from the new ones**.
3. **Only if the new ones are fewer than *n*:** all the new ones, and the rest **at random from the old ones** (best:
   the ones seen longest ago first). **Never refuse a mock because questions repeat.**
4. Fully random inside the pool: every question has the same chance. No fixed share for a chapter, no fixed share of
   single-correct and numerical.

Mode `pick` takes exactly the questions asked for; "new first" has nothing to decide there.

### 4.5 What the student sees for each answer

| The website answers | The student sees |
| --- | --- |
| 200 or 201 with a good `set_id` (6 to 80 letters, digits, `-` or `_`) | the new paper's page ("JEE Main · High chance mock"), with "Start" |
| 404 or 405 | "High chance mock abhi jeelive.ai se jud raha hai. Thodi der mein yeh khul jayega; aapki ginti yahin rahegi." |
| 422, 409, 429 or another 4xx with `error.message` | that sentence, as the website wrote it |
| 401 | the app renews the session and sends the same request again, with the same key |
| 5xx, or a technical text | "The website is not answering right now. Your saved work is safe. Please try again in a moment." |
| 200 without a usable `set_id` | "Mock ban nahi paaya. Dobara try karo." |

## 5. The paper

An ordinary paper of the student, like the one door C of Student Choice makes. Only these are its own:

| Attribute | Value |
| --- | --- |
| `test_kind` | **`"high_chance"`**, exactly, on the set (`GET /api/my/sets/<set_id>`), **on its result** (`GET /api/attempts/<id>/results`) and on its row in `GET /api/my/tests` when rows carry `test_kind`. The app decides by it: the paper's page says "High chance mock", My Tests says "High chance", **the Dream College meter never counts it** |
| `title` | short, with the name on it: "High chance · 30 Q · 29 Nov"; one subject: "High chance · Physics · 20 Q · 29 Nov" |
| `exam` | "JEE Main" |
| `rules` | `{ "correct": 4, "wrong": -1, "skipped": 0, "minutes": <Part 6> }` |
| order | Physics, then Chemistry, then Mathematics; inside a subject single-correct first, then numerical |
| every question | keeps its own subject, chapter, pieces, answer key and solution (and its AI solution, where you make them) |
| owner | this student only; in no catalogue; never shown to another student; **no leaderboard** |

**From here it is an ordinary paper:** its page, start, autosave, deadline, result, analysis, solutions, My Tests,
"Galtiyan dobara", Misfire. The app opens `GET /api/my/sets/<set_id>` and the student starts it with
`POST /api/sets/<set_id>/start`, as for every paper.

## 6. The minutes

`min(180, ceil(Physics × 2.4 + Chemistry × 1.6 + Mathematics × 3.2))` over the paper's questions (or with the
`minutes_per_question` door 1 sends). For mode `pick` the count is the number of ids of that subject.

**The app shows this time to the student before the mock exists, so the paper must have exactly it.**

| questions (P / C / M) | the rule gives | minutes on the paper |
| --- | --- | --- |
| 1 / 1 / 1 | 7.2 | 8 |
| 4 / 3 / 3 | 24 | 24 |
| 10 / 10 / 10 | 72 | 72 |
| 25 / 25 / 25 | 180 | 180 |
| 1 / 0 / 0 | 2.4 | 3 |
| 75 / 0 / 0 | 180 | 180 |
| 0 / 75 / 0 | 120 | 120 |
| 0 / 0 / 56 | 179.2 | 180 |
| 0 / 0 / 57 | 182.4 | **180** (cut) |
| 0 / 0 / 75 | 240 | **180** (cut) |

## 7. Putting the questions up (the website's own work)

- A place in Super Admin, **for each of the three subjects**: the owner's list of high chance questions (add, remove,
  put in order), each with its chapter's name, its answer key and its solution; and one **"open" switch for each
  subject** (what door 1 says).
- How the owner hands over the ~100 questions of a subject is his to say (Part 11, question A).
- A question taken off the list stays in the papers already made from it.
- The box in the app is always named "PHY 100", "CHEM 100", "MATHS 100". The real number is shown inside the page,
  from door 1's `count`, so 96 or 104 questions are fine.

## 8. What the student sees in the app (already built; nothing to do for the website)

- **JEE Main's page**: the big button "High chance questions" ("questions based on highly repetitive concepts"), then
  six boxes, two by three: PYQ, CHAPTER WISE, PHY 100, CHEM 100, MATHS 100, AITS ("50 mocks"); a thin line "Results &
  history" under them.
- Until door 1 opens a subject, its box (and the big button, until all three are open) carries **"JALD AA RAHA HAI"**;
  a tap shows a short line and makes nothing.
- **The big button** opens a sheet: quick numbers 10, 15, 30, 45, 60, 75, and − 5 / − 1 / + 1 / + 5 from 3 to 75; the
  share of each subject, the time and the marks; **"Mock banao"**.
- **A subject's box** opens its page with two tabs. "Random": quick numbers and − / +, from 1 to 75 (or the subject's
  `count` when it is less). "Sawaal khud chuno": door 2's list, each question under its chapter's name, a tap ticks
  it; the bar says "12 / 75 sawaal". Then a sheet with the count, the time, the marks and **"Haan, mock banao"**.
- Only these two buttons ask door 3.

## 9. What our side does (for your information)

- App server (`backend/high_chance.py`): reads doors 1 and 2 with the asking student's session and hands phones
  `GET /api/high-chance/bank` and `GET /api/high-chance/questions/<physics|chemistry|mathematics>` (signed-in students
  only). Nothing is stored. Door 3 goes to you as the student's own request, through the usual proxy.
- Phones: the counting (`frontend/src/highchance/api.ts`), the page (`JeeMainPage.tsx`) and one subject screen
  (`app/high-chance/[subject].tsx`). The ticks live on the phone while the app is open; nothing about a student's
  choice is stored on our server.
- For the owner's eyes only, the preview workspace shows the page open with made-up questions and the word "PREVIEW".
  Students' servers never read that switch, and "Mock banao" there still asks your real door 3.

## 10. Before students: one live run with a TEST account

Please tell us when Parts 2 to 6 answer on live (or on a test setup we can reach). We then run, with a TEST account
only: door 1 opens one subject, then all three; the big button with 3, 10, 30 and 75; one subject "Random" (Maths 75 =
180 minutes); one subject "Sawaal khud chuno"; the same `request_key` twice = the same `set_id`; a 422 sentence shown
as written; the paper's `test_kind`, title, order and minutes; start, one answer, hand in, marks, analysis, solutions,
My Tests; the Dream College meter unchanged; a second random mock brings new questions first. Only after that run does
the owner publish the app and you open the subjects for students.

## 11. Questions for the owner (each has the default this file is written with)

| | Question | Default used above |
| --- | --- | --- |
| A | How do the ~100 questions of a subject reach the website? | The owner picks them in Super Admin from questions the website already has (PYQ and chapter-wise). New questions, if any, are added there first. |
| B | Which earlier questions count as "already had"? | Those of a High chance mock the student **started**. A mock made and never started does not count. |
| C | Should questions done in **other** papers (PYQ, chapter test, Student Choice) also count as "already had"? | **No**: only High chance mocks. Saying yes is only a wider "old" list on your side; the app does not change. |
| D | When the new ones are not enough, which old ones first? | The ones seen longest ago. |
| E | A daily limit on High chance mocks? | The same limit as the other made papers, if the website has one. |
| F | High chance on the website's own pages too (for students who take tests on the website)? | **Not asked here**: doors for the app only, like Student Choice. |

## 12. Checked on our side (29 Nov 2026)

- The app's server: 7 of 7 (`backend/tests/test_high_chance.py`): only an exact `true` with a count opens a subject;
  the top can be lowered, never raised; the minutes stop at 180; a question's options, answer and solution never leave
  the server; the made-up sample is read on the preview workspace only.
- The counting on the phone: 34 of 34 (`tests/high_chance_check.js`), among them every count from 3 to the top on seven
  different banks (each subject gets at least one and never more than it has), every time in Part 6, and the Dream
  College meter (a 75-question, 300-mark paper with `test_kind: "high_chance"` is never counted).
- The screens in the web preview, with the browser answering in place of the three doors (TEST account A; nothing
  written anywhere): 117 of 117 checks at 390 wide and 117 of 117 at 320 wide (`tests/high_chance_look.py`): nothing
  ready = "Jald aa raha hai" and no ask; one subject open = only its box; all open = the sheet, the shares, the times
  of Part 6, one key for every retry, the 422 sentence shown as written, 404, a made paper's page opening; the list
  without options and its ticks; a subject opened by the website shows without the app being loaded again.
- **Not checked:** a real High chance mock (door 3 does not exist yet); new-first (it is the website's part); a real phone.

---

## What to send back to the app project

- For Parts 2, 3, 4, 5, 6 and 7: one word each (done / in work / not started), and for every "done": live or preview,
  and since when (UTC).
- Any sentence of 4.3 you worded differently (the app shows yours as it is).
- Part 11: nothing; the owner answers.

# Part 11 — Student Choice: Random sawaal, Zyada ×2 and a chapter's own count (new in version 8)

*The same text as the website note `JEELIVE_Random_Sawaal_Handoff.md`.* Original title: JEELIVE.AI: Student Choice "Random sawaal" — what the website must build (29 Nov 2026)

(Copy and paste this whole file into the website project's chat. It is complete on its own.)

**Added later on 29 Nov 2026: Part 10**, two more things on the same screen: **"Zyada ×2"** on a chapter and **a
chapter's own count**. Parts 1 to 9 are as they were and can be built first; Part 10 stands on them and has two
switches of its own.

**In one line:** in Student Choice the student already ticks chapters and then ticks questions one by one. The owner
wants a second, quicker way after ticking chapters: *"bas ginti batao"* — the student only says **how many questions**
(a total, or so many of Physics, Chemistry and Maths), and the website picks them **at random from the ticked
chapters** and makes the paper. The app's part is built and waits behind a switch. The website's part is two small
things: **one new word on door A, one new mode on door C.** Nothing else changes.

---

## 0. Status, plainly

| | |
| --- | --- |
| App's part | **Built, on the web preview only. Not published, not in any store build.** Students cannot see it. |
| Website's part | **Not built.** Checked on live on 29 Nov 2026 (TEST account A, nothing was made): door A answers `pick: true, random: true, misfire: true` and no `shuffle`; door C with `"mode": "shuffle"` answers **409 "Paper banana abhi band hai."** and the student's paper list is the same before and after. |
| What opens it for students | (1) the website builds parts 2 and 3 below, (2) one live run with a TEST account passes (part 7), (3) the owner publishes the app version that holds the screen, (4) door A says `"shuffle": true`. |
| What stays exactly as it is | "Sawaal khud chuno" (mode `pick`), "Random mock" (mode `random`), Misfire Mock (mode `misfire`), doors A and B, the chapter-wise tests, the player, timing, scoring, result, analysis, My Tests. |
| Part 10 ("Zyada ×2", a chapter's own count) | App's part: **built, on the web preview only.** Website's part: **not built.** Each opens with its own word on door A (10.2), only after Part 3 works. Until then the app asks door C exactly as Part 3 says. |
| Not checked | Anything on a real phone. A real paper of this kind (the website cannot make one yet): the app's screen was walked with the browser answering in place of door C. |

## 1. The owner's rules (decided by the owner on 29 Nov 2026; do not change them without him)

1. **The student says a number, nothing more.** Either one total, or a number for each subject. Both are on one
   screen; the student may use either, or start with the total and then change one subject.
2. **Only a total is given → it is shared out equally** over the subjects in which the student ticked a chapter
   (*"barabar baanto"*). The app does this sharing and shows it to the student **before** the paper is made (part 4).
3. **Inside a subject: fully random** over all the chapters the student ticked in that subject (*"poora random"*).
   No fixed share for each chapter. A chapter with more questions simply has more chances.
4. **New questions first** (*"pehle naye sawaal"*): a question this student has already had in a Student Choice paper
   comes only when the new ones are not enough.
5. The existing rules of a made paper stay: **75 questions at most; +4 / −1 / 0; time by subject**
   (Physics 2.4, Chemistry 1.6, Mathematics 3.2 minutes a question, the sum rounded **up** to a whole minute).

## 2. Door A — one new word

```
GET /api/choice/bank?exam=jee-main
```

Add `"shuffle"` beside what is there today:

```json
{ "pick": true, "random": true, "misfire": true, "shuffle": true,
  "max_questions": 75, "max_per_subject": null,
  "minutes_per_question": { "Physics": 2.4, "Chemistry": 1.6, "Mathematics": 3.2 } }
```

| Field | Meaning | Missing or anything but `true` |
| --- | --- | --- |
| `shuffle` | door C makes a paper for `"mode": "shuffle"` (part 3): the app opens "Random sawaal" | closed. `"true"`, `1`, `"yes"` are **not** true: only the JSON value `true` opens it |

- It does not depend on `pick` or `random`, and they do not depend on it. Send `false` (or leave it out) to close it.
- `max_questions`, `max_per_subject` and `minutes_per_question` are obeyed by "Random sawaal" exactly as by the other
  ways (a lower top for a paper, a top for one subject, the minutes a question brings).
- Nothing else about door A changes: it is read by the app's server only (at most once every two minutes for each
  server process), never by phones; a change shows on phones within about 2 to 4 minutes, **without a new app build
  for app versions that hold this screen** (the version on the preview; no published version holds it yet).
- **Please do not send `"shuffle": true` before part 3 works on that same server.**

## 3. Door C — one new mode

```
POST /api/choice/papers
```

The same door, the same session rules, the same `request_key` rule, the same answer as for `pick`, `random` and
`misfire`. Only the body is new:

```json
{ "exam": "jee-main",
  "request_key": "7f0c6a52-2f0e-4c57-9a55-1f4f6f1f0a11",
  "mode": "shuffle",
  "counts":   { "Physics": 10, "Chemistry": 10, "Mathematics": 10 },
  "chapters": { "Physics":     ["4b4ff9a5-85ba-5325-83cd-60f2994acc57", "<chapter test id>"],
                "Chemistry":   ["<chapter test id>"],
                "Mathematics": ["<chapter test id>", "<chapter test id>", "<chapter test id>"] } }
```

Answer, 200 or 201 (plain, or in your usual envelope with `meta`):

```json
{ "set_id": "<the new paper's id>" }
```

### 3.1 The fields

| Field | What it is |
| --- | --- |
| `counts` | **How many questions of each subject.** Always all three keys; each a whole number, 0 or more. The website **never shares a total out itself**: it is always told the number of each subject. |
| `chapters` | For **every subject whose count is more than 0**: the chapters the student ticked in that subject, as the **set ids of your JEE Main chapter-wise tests** (the `id` of the catalogue row, the same id door B is asked with). A subject whose count is 0 is not listed. |
| `request_key` | A UUID. **The same key = the same paper**: a retry (slow network, double tap) returns the **same** `set_id` and never makes a second paper. A new ask (also the same numbers asked again later) has a new key and gets a **new** random paper. |

### 3.2 What the app has already made sure of before it asks

- `counts`: three whole numbers from 0; their sum is from 1 to `max_questions` (75); no subject more than
  `max_per_subject` when you send one.
- No subject is asked for more questions than its ticked chapters hold, **by the `count` of your chapter-wise
  catalogue** as the app's server read it up to about four minutes earlier.
- `chapters`: only subjects with a count; each list has at least one id, no id twice, in the catalogue's order; at
  most all chapters of the subject (today Physics 30, Chemistry 24, Mathematics 27).
- Every retry of the same ask carries the same `request_key`.

**The website must check all of it again: the app is not to be trusted.**

### 3.3 What the website does

**Checks → 422 with one plain sentence** in `error.message` (the app shows it to the student as it is, and keeps the
ticked chapters and the numbers on the screen):

| Check | A sentence that fits |
| --- | --- |
| `counts` is not three whole numbers from 0, or their sum is 0 | "Kam se kam ek sawaal maango." |
| the sum is more than 75 (or your `max_questions`); a subject is over `max_per_subject` | "Ek paper mein 75 se zyada sawaal nahi ho sakte." |
| a subject has a count but no usable chapter (no list, an empty list, no id of a **published JEE Main chapter-wise test of that subject**) | "Physics ka koi chapter nahi chuna hai." |
| a subject is asked for more questions than its listed chapters hold | "Chune hue chapters mein Physics ke itne sawaal nahi hain. Ginti kam karo." |

An id in `chapters` that is not a published chapter-wise test of that subject: leave it out and go on with the rest
(then the checks above decide). A listed chapter under the wrong subject gives nothing.

**Picking the questions, subject by subject.** For a subject with count *n*:

1. **The pool** = every question of the chapter-wise tests listed for that subject (exactly the questions door B
   lists for those chapters). No question twice.
2. **New first.** *New* = a question this student has **not** had in an earlier Student Choice paper
   (`test_kind: "choice"`, made by any mode) **that the student started**. Take the *n* questions **at random from
   the new ones**.
3. **Only if the new ones are fewer than *n*:** take all the new ones, and the rest **at random from the old ones**
   (best: the ones seen longest ago first). **Never refuse a paper because questions repeat.**
4. **Fully random inside the pool:** every question of the pool has the same chance. No fixed share for a chapter,
   no fixed share of single-correct and numerical. (Part 10 adds the two things a student may ask for himself: twice
   the chance for a chapter, and a count of its own for a chapter. Without them, this rule stands as written.)

**The paper.** Exactly what door C makes today for `pick` (nothing new to invent):

| Attribute | Value |
| --- | --- |
| `test_kind` | **`"choice"`**, exactly, on the set **and** on its result (the app decides by it: the page says "Student Choice", the Dream College meter never counts it) |
| `title` | short, as today, for example "Student Choice · 30 Q · 29 Nov" |
| `exam` | "JEE Main" |
| `rules` | `{ "correct": 4, "wrong": -1, "skipped": 0, "minutes": <see below> }` |
| order | Physics, then Chemistry, then Mathematics; inside a subject single-correct first, then numerical (as for `pick`) |
| every question | keeps its own subject, pieces, answer key and solution, as in the chapter-wise test it came from |
| owner | this student only; in no catalogue; never shown to another student |

**The minutes.** `counts.Physics × 2.4 + counts.Chemistry × 1.6 + counts.Mathematics × 3.2` (or the
`minutes_per_question` door A sends), **rounded up to a whole minute**. No 180-minute cap on a made paper (unchanged
rule). **The app shows this time to the student before the paper exists, so the paper must have exactly it.**

| counts (P / C / M) | minutes |
| --- | --- |
| 10 / 10 / 10 | 72 |
| 25 / 25 / 25 | 180 |
| 5 / 10 / 0 | 28 |
| 6 / 0 / 5 | 31 (30.4 rounded up) |
| 0 / 0 / 75 | 240 |
| 1 / 0 / 0 | 3 (2.4 rounded up) |

**From here it is an ordinary paper:** its page, start, autosave, deadline, result, analysis, solutions, AI
solutions, My Tests, retry. The app opens `GET /api/my/sets/<set_id>` and the student starts it with
`POST /api/sets/<set_id>/start`, as for every paper.

### 3.4 What the student sees for each answer

| The website answers | The student sees |
| --- | --- |
| 200 or 201 with a good `set_id` (6 to 80 letters, digits, `-` or `_`) | the new paper's page. The ticked chapters stay ticked, so the next random paper from them is one tap away |
| 404 or 405 | "Random sawaal abhi jeelive.ai se jud raha hai. Thodi der mein yeh khul jayega; aapke chapters aur ginti yahin rahenge." |
| 422, 409, 429 or another 4xx with `error.message` | that sentence, as the website wrote it |
| 401 | the app renews the session and sends the same request again, with the same key |
| 5xx, or a technical text | "The website is not answering right now. Your saved work is safe. Please try again in a moment." |
| 200 without a usable `set_id` | "Paper ban nahi paaya. Dobara try karo." |

A daily limit on made papers, if you have one, counts these papers like the others (429 with a plain sentence).

## 4. How the app shares out a total (for your information: the website only receives `counts`)

The total is shared **equally over the subjects that have a ticked chapter**; one or two left over go to Physics,
then Chemistry (the same rule as the Random mock). A subject that cannot give its share gives what its ticked
chapters hold, and the others make up the rest.

| The student ticked chapters in | Total | `counts` sent (P / C / M) |
| --- | --- | --- |
| all three subjects | 30 | 10 / 10 / 10 |
| all three subjects | 10 | 4 / 3 / 3 |
| all three subjects | 11 | 4 / 4 / 3 |
| all three subjects | 75 | 25 / 25 / 25 |
| Physics and Maths only | 11 | 6 / 0 / 5 |
| Chemistry only | 10 | 0 / 10 / 0 |
| all three, but the ticked Physics chapter has only 7 questions | 30 | 7 / 12 / 11 |

The student may then change any subject with − 5, − 1, + 1, + 5 (for example 5 / 10 / 0); one subject may take the
whole paper (0 / 0 / 75). The app never lets a number pass what the ticked chapters hold, the top for a subject, or
the top for a paper.

## 5. What the student sees in the app (already built; nothing to do for the website)

- First screen of Student Choice: the card "Sawaal khud chuno" says "Subject, phir chapters. Phir sawaal khud chuno,
  ya bas ginti batao: unhi chapters se random sawaal aa jayenge."
- Step 1 "Chapters chuno" (unchanged): once a chapter is ticked, a second button appears above the bar:
  **"Random sawaal: bas ginti batao"**. The bar's own button "Sawaal chuno" (ticking questions one by one) is as before.
- Step 2 "Random sawaal":
  - a head: "Bas ginti batao.", how many chapters are ticked, and how many questions each subject's ticked chapters hold;
  - **"Poora paper · kitne sawaal"**: quick totals (5, 10, 15, 20, 25 a subject) and − 5 / − 1 / + 1 / + 5, with the
    paper's time and marks;
  - **one row for each subject that has a ticked chapter**, with its own − 5 / − 1 / + 1 / + 5 and its minutes;
  - a line for subjects without a ticked chapter ("… ka koi chapter nahi chuna hai, isliye wahan se sawaal nahi aayenge.");
  - the line: "Sawaal aapke chune chapters se random aate hain. Jo sawaal aap pehle kisi Student Choice paper mein kar
    chuke ho, woh tabhi aate hain jab naye kam padein." (written on the app's server; it can change without an app update);
  - the bar: "30 sawaal · 1 hr 12 min", "Phy 10 · Chem 10 · Maths 10", **"Paper banao"**.
- "Paper banao" opens the sheet "Aapka paper": the make-up subject by subject with its minutes, the marks, and
  **"Haan, paper banao"**. Only this button asks door C.
- No question is shown on this way: the paper is made straight away.

## 6. What our side does (for your information)

- App server (`backend/choice.py`): reads `shuffle` from door A and passes it to phones in `GET /api/choice/bank` as
  `"shuffle": true | false`, with the line of part 5. Nothing is stored. Door C goes to you as the student's own
  request, exactly like the other modes.
- Phones: the counting only (`frontend/src/choice/shuffle.ts`) and one screen (`frontend/app/choice/shuffle.tsx`).
  The ticked chapters are kept on the phone, as before. Nothing about a student's choice is stored on our server.
- For the owner's eyes only, the preview workspace can open the screen before your part exists; it then says
  "PREVIEW" on the screen. Students' servers never read that switch.

## 7. Before students: one live run with a TEST account

Please tell us when parts 2 and 3 answer on live (or on a test setup we can reach). We then run, with a TEST account
only: door A says `shuffle`; a total over three subjects; two subjects only; one subject only; a per-subject ask;
the same `request_key` twice = the same `set_id`; a 422 sentence shown as written; the paper's `test_kind`, order,
minutes; start, one answer, hand in, result, analysis, My Tests; a second paper from the same chapters brings new
questions first. Only after that run does the owner publish the app and you open `shuffle` for students.

## 8. Questions for the owner (each has the default this note is written with)

| | Question | Default used above |
| --- | --- | --- |
| A | Which earlier questions count as "already had"? | Those of a Student Choice paper the student **started**. A paper made and never started does not count. |
| B | Should questions the student did in a **whole chapter-wise test** also count as "already had"? | **No**: only Student Choice papers (the owner's words were about Student Choice). Saying yes is only a wider "old" list on your side; the app does not change. |
| C | When the new ones are not enough, which old ones first? | The ones seen longest ago. |

## 9. Checked on our side (29 Nov 2026)

- The counting: 34 of 34 checks (`tests/choice_shuffle_check.js`), among them every total from 0 to 80 on 36
  different sets of ticked chapters: the sum is right, no subject gives more than it has, the shares are as equal as
  the chapters allow.
- The app's server: 12 of 12 (`backend/tests/test_choice.py`): only an exact `true` opens it; `pick`, `random` and
  `misfire` do not move with it.
- The screen in the web preview, with the browser answering in place of door C (TEST account A; nothing written
  anywhere): 58 of 58 checks at 390 wide and 58 of 58 at 320 wide (`tests/choice_shuffle_look.py`): switch off =
  nothing new anywhere; switch on = the button, the screen, the totals, the tops, the sheet, one key for every retry,
  the 422 sentence shown as written, 404, and a made paper's page opening.
- The whole app walked once after the change, 22 screens at 390 and at 320 wide: all came up, none threw.
- The app's weight: + about 11 KB of code (+0.2 %), no new picture, font, sound or library.
- **Not checked:** a real paper of this kind (door C does not make one yet); new-first (it is the website's part); a real phone.

---

## 10. Two more things on the same screen: "Zyada ×2" and a chapter's own count (added 29 Nov 2026)

**In one line:** on the "Random sawaal" screen every ticked chapter is now in one of three states. The student
changes the state himself; the website only has to obey two optional fields of the same door C mode. **With neither
field sent, door C is asked exactly as in Part 3**, word for word.

### 10.1 The owner's rules (decided by the owner on 29 Nov 2026; do not change them without him)

| A ticked chapter is | What it means for the paper |
| --- | --- |
| **Random** (every chapter starts so) | its questions come by chance, in the part of the subject's count that is left after the fixed chapters |
| **"Zyada ×2"** | random, and **every question of this chapter has twice the chance** of a question of the subject's other random chapters. **The count is not promised**, and the app's screen says so |
| **A count of its own** ("pakki ginti") | **exactly so many questions from this chapter.** It gives none of the random ones, and "Zyada" cannot be put on it |

1. **A subject's count = its fixed chapters' counts + its random questions.** The app never lets a subject's count go
   below the sum of its fixed chapters. When every ticked chapter of a subject has its own count, the subject's count
   is exactly their sum.
2. **The random questions of a subject come only from its chapters that have no count of their own.**
3. **"Zyada" is weighed inside one subject only**, among its random chapters. When all random chapters of a subject
   are "Zyada", they are equal again (the same as none).
4. **"Pehle naye sawaal" (rule 4 of Part 1) holds in both:** in a fixed chapter's questions, and in the random ones.
5. Everything else is Part 1: 75 at most, +4 / −1 / 0, the time by subject from `counts`, the order of the paper.

### 10.2 Door A — two more words

```json
{ "pick": true, "random": true, "misfire": true,
  "shuffle": true, "shuffle_more": true, "shuffle_exact": true,
  "max_questions": 75, "max_per_subject": null,
  "minutes_per_question": { "Physics": 2.4, "Chemistry": 1.6, "Mathematics": 3.2 } }
```

| Field | Meaning | Missing or anything but `true` |
| --- | --- | --- |
| `shuffle_more` | door C obeys `more` (10.3): the app shows the "Zyada ×2" chip | no chip anywhere; `more` is never sent |
| `shuffle_exact` | door C obeys `exact` (10.3): the app shows − / + on every ticked chapter | no − / + on a chapter; `exact` is never sent |

- Both are read **only while `shuffle` is `true`**. Each can be opened without the other. Only the JSON value `true`
  opens one.
- **Please do not send either before 10.3 works on that same server.**
- The same clock as Part 2: a change shows on phones within about 2 to 4 minutes, without a new app build **for app
  versions that hold these screens** (the version on the preview; no published version holds them yet).

### 10.3 Door C — two optional fields of mode `"shuffle"`

```json
{ "exam": "jee-main",
  "request_key": "0d3c1f6e-9a7b-4e0c-8d2a-5b6f7a8c9d10",
  "mode": "shuffle",
  "counts":   { "Physics": 12, "Chemistry": 12, "Mathematics": 6 },
  "chapters": { "Physics":     ["<p1>", "<p2>", "<p3>"],
                "Chemistry":   ["<c1>", "<c2>", "<c3>"],
                "Mathematics": ["<m1>", "<m2>"] },
  "more":     { "Physics": ["<p2>", "<p3>"], "Mathematics": ["<m1>"] },
  "exact":    { "Physics": { "<p1>": 5 }, "Chemistry": { "<c2>": 2, "<c3>": 10 } } }
```

Read it so: Physics 12 = **5 from p1** + 7 random from p2 and p3 (both "Zyada", so equal). Chemistry 12 = **2 from
c2** + **10 from c3** + 0 random (c1 gives nothing). Mathematics 6 = 6 random from m1 and m2, with every question of
m1 at twice the chance of a question of m2.

| Field | What it is |
| --- | --- |
| `more` | optional. For a subject: the **"Zyada ×2" chapters**, a list of ids out of that subject's `chapters`. Left out when no chapter is marked |
| `exact` | optional. For a subject: **chapter id → its own count** (a whole number, 1 or more), ids out of that subject's `chapters`. Left out when no chapter has a count |
| `counts`, `chapters`, `request_key` | exactly as Part 3. `chapters` still lists **every** ticked chapter of a subject that gives a question, the fixed ones too. `counts` is still the whole count of the subject, fixed and random together |

**What the app has already made sure of before it asks** (the website must check it all again):

- every id in `more` and in `exact` is in that subject's `chapters`; **no chapter is in both**;
- an `exact` count is from 1 to the chapter's `count` in your catalogue (as the app's server read it up to about four
  minutes earlier);
- a subject's `exact` counts add up to **no more than its `counts`**; when all its chapters are in `exact`, exactly to it;
- a subject's random part (`counts` − its `exact` counts) is **no more than its random chapters hold**;
- `more` is sent for a subject only when it has a random part and at least two random chapters;
- the same marks and counts give the same body, and every retry carries the same `request_key`.

**Checks → 422 with one plain sentence** in `error.message` (shown to the student as written; the ticks, marks and
counts stay on the screen):

| Check | A sentence that fits |
| --- | --- |
| an `exact` count is not a whole number from 1, or is more than the chapter's questions | "Is chapter mein itne sawaal nahi hain. Ginti kam karo." (best with the chapter's name) |
| an `exact` chapter is not one of that subject's usable `chapters` | "Jis chapter ki ginti di hai woh chuna hua nahi hai." |
| a subject's `exact` counts add up to more than its `counts` | "Chapters ki ginti subject ki ginti se zyada hai." |
| a subject's random part is more than its random chapters hold (or it has a random part and no random chapter) | "Chune hue chapters mein Physics ke itne sawaal nahi hain. Ginti kam karo." |

**Not a refusal:**

- an id in `more` that is not one of the subject's `chapters`, or that also has a count in `exact`: **leave it out**
  and go on (the student loses nothing that was promised);
- all random chapters of a subject in `more`: equal chance, as if none were;
- `more` or `exact` for a subject whose count is 0: nothing to do.

**Picking, for a subject with count *n*:**

1. **Each fixed chapter** (`exact`: chapter → *k*): the pool is that chapter's questions. Take *k*: **at random from
   the new ones**; only if the new ones are fewer than *k*, all of them and the rest from the old ones (seen longest
   ago first), exactly as steps 2 and 3 of Part 3.3. Never refuse because questions repeat.
2. **The random part** *r* = *n* − the sum of the fixed counts: the pool is every question of the subject's listed
   chapters that have **no** count of their own. Take *r* by the weighted draw of 10.4, **new ones first**; only if
   the new ones are fewer than *r*, all of them and the rest from the old ones (seen longest ago first).
3. No question twice in a paper.

The paper itself (kind, title, rules, order, owner, minutes) is Part 3.3, unchanged: `test_kind` `"choice"`, minutes
from `counts`, Physics then Chemistry then Mathematics, single-correct first.

### 10.4 "Twice the chance", exactly

Give every question of the random pool a weight: **2** if its chapter is in `more`, **1** otherwise. Draw the
questions **one at a time, without putting one back**; at each draw a question's chance is its weight divided by the
sum of the weights still in the pool. (Any method with the same result is fine.)

| Physics, random part 10; new questions: chapter A 40, chapter B 60 | Share of A at the first draw | About how many of the 10 come from A |
| --- | --- | --- |
| nothing marked | 40 / 100 = 40 % | 4 |
| **A is "Zyada"** | 80 / 140 = 57 % | 5 to 6 |
| **B is "Zyada"** | 40 / 160 = 25 % | 2 to 3 |
| both marked | 40 % (equal again) | 4 |

It is a chance, so one paper can differ from these numbers. That is why the app says "Ginti pakki nahi hoti", and why
a student who wants a number uses a chapter's own count instead.

**"Zyada" and "new first":** new first wins. The weights choose **among the new questions**; an old question comes
only when the subject's new random questions are fewer than the random part (owner: 10.8, D).

### 10.5 How the app shares out a total when chapters have their own counts (for your information)

The website still only receives `counts`. The total is shared out equally as in Part 4, but **no subject gets less
than the sum of its fixed chapters**; a question or two left over go to Physics, then Chemistry, among the subjects
with the fewest.

| Fixed counts (sum by subject P / C / M) | Total | `counts` sent (P / C / M) |
| --- | --- | --- |
| 4 / 0 / 0 | 30 | 10 / 10 / 10 (the 4 are inside Physics' 10) |
| 20 / 0 / 0 | 30 | 20 / 5 / 5 |
| 10 / 0 / 0 | 15 | 10 / 3 / 2 |
| 4 / 2 / 1 | 3 (below the fixed 7) | 4 / 2 / 1 |

The student may then change a subject (never below its fixed sum) and any chapter's count. Fixing a chapter can lower
what its subject can give: a subject with a fixed chapter gives at most its fixed counts + what its **random**
chapters hold.

### 10.6 What the student sees in the app (already built; nothing to do for the website)

- Step 1 "Chapters chuno": when a subject has two or more random ticked chapters, each of them carries a chip
  **"Zyada ×2"** (a tap puts it on or off). A chapter that has its own count shows "Pakki ginti · 4" instead. One
  line says that "Zyada" works on Random sawaal only, not on questions chosen by hand.
- Step 2 "Random sawaal": under each subject's count a bar **"Chapters · 3 · 1 pakke · 1 Zyada ×2"**; a tap opens the
  subject's ticked chapters. Each row: the chapter, its questions, its state ("Random", the chip, or "Pakki ginti"),
  and − / + for its own count.
- The sheet "Aapka paper" names the chapters with their own counts ("Pakki ginti: Kinematics (5)") and the "Zyada ×2"
  chapters, before "Haan, paper banao".
- Ticks, marks and counts are kept on the phone only. Unticking a chapter takes its mark and its count away.
- "Sawaal khud chuno" (mode `pick`), "Random mock" and everything else are untouched.

### 10.7 Before students

One more live run with a TEST account, after the run of Part 7: door A says the two words; a paper with one fixed
chapter (its count is exact in the made paper); every chapter of a subject fixed; one "Zyada" chapter; a fixed and a
"Zyada" chapter together; a wrong id in `more` is left out; a too large `exact` count is refused with its sentence;
the same `request_key` twice = the same paper; new questions first in a fixed chapter.

**Twice the chance cannot be shown by one or two papers.** Please send your own count with it: for example 2,000
papers drawn in a test for one set of chapters, with the share of questions that came from the "Zyada" chapter beside
the share 10.4 expects.

### 10.8 Questions for the owner (each has the default this part is written with)

| | Question | Default used above |
| --- | --- | --- |
| D | "Zyada" against "pehle naye sawaal": which wins? | **New first wins.** "Zyada" chooses among the new questions; a chapter whose questions the student has all had gets no extra pull until the new ones run out. |
| E | A fixed chapter with fewer **new** questions than its count | The count is still exact: the old ones fill it (seen longest ago first). Never a refusal. |
| F | A wrong chapter id | In `more`: left out, the paper is made. In `exact`: refused with a sentence, because an exact count was promised. |

### 10.9 Checked on our side (29 Nov 2026)

- The reading of the marks, the limits and the words for door C: 92 of 92 checks (`tests/choice_plan_check.js`), among
  them 216 plans (tops, ticks, counts) whose floors fit their rooms, 4,320 random taps on 36 pools (every allowed +
  is kept whole, no other subject moves, the paper never passes its top), every total from 0 to 80 on those 216
  plans, and the old sharing-out compared with the new one on 14,200 totals without fixed counts: identical.
- The counting of Part 9 again: 34 of 34 (`tests/choice_shuffle_check.js`), unchanged.
- The app's server: 12 of 12 (`backend/tests/test_choice.py`): each word opens only with an exact `true` and only on
  an open `shuffle`; the two do not move each other.
- The screens in the web preview, with the browser answering in place of door C (TEST account A; nothing written
  anywhere): 91 of 91 checks at 390 wide and 91 of 91 at 320 wide (`tests/choice_marks_look.py`): both words off =
  nothing new anywhere and door C asked as before; "Zyada" only; counts only; both together; the sheet; `more` and
  `exact` as sent; one key for every retry; unticking; the marks kept after the page is opened again.
- The screens of Part 9 again: 58 of 58 at 390 and at 320 wide; the owner's preview look: 7 of 7.
- The app's weight, measured on the Android bundle after all of 29 Nov's work (this part, the four levels, the
  strip on a shift card, the new Misfire button): the code a phone loads is + 34.9 KB (+0.65 %) against the numbers
  kept on 28 Nov; no new picture, font, sound or library.
- **Not checked:** a real paper with `more` or `exact` (door C does not know them yet); the double chance itself (it
  is the website's draw); a real phone.

# Part 12 — The four levels and the tags pipeline (new in version 8)

*The same text as the website note `JEELIVE_Tags_Pipeline_Handoff.md`.* Original title: JEELIVE.AI: the tags pipeline, what the website gives the app (29 Nov 2026)

(Owner: paste this whole file into the website project's chat, or attach it there.)

Written by the app side on 29 Nov 2026, in answer to the website's plan of the same day (the levels, the final tag
list, Phases 1 to 3). It covers the chapter-wise pipeline, Student Choice, the AITS to Matched pipeline, and the
Analysis of each. It adds to the tags note of 29 Nov (book version 7, Part 9); nothing in that note is taken back.

**Revised later on 29 Nov 2026: four levels in place of the seven bands.** The owner decided on four levels (Easy,
Medium, Hard, Extremely hard), and the website has put its own limits on them. **Part 1 is written anew** and says the
one thing the app needs: the three old level names stay for the phones students hold today, and the fourth level comes
in a new field. The other parts changed only where they spoke of bands. Whatever an earlier copy of this file said
about seven bands (`band`, `difficulty.bands`, `copy.bands`, `compare.by_band`, a `band` tag) is withdrawn: please do
not build it for the app.

## Owner ke liye, chhote mein (Hinglish)

- **Level ab 4 hain: Easy, Medium, Hard, Extremely hard.** Purane 7 band hat gaye. Level website tay karti hai (seema
  usne khud laga li hai); app sirf dikhata hai, app ko seema pata hone ki zaroorat nahi.
- **Purane phone (jo build abhi students ke paas hai) teen hi naam jaante hain.** Isliye website se maanga hai: purane
  teen level waise hi aate rahein (Extremely hard wale sawaal Hard mein gin kar), aur chautha level **ek naye field**
  (`level`) mein aaye. Naya phone naya field padhta hai aur chaaron level dikhata hai: Difficulty, Comparative, Qs by Qs
  aur Solutions mein.
- **Jis sawaal ka card nahi juda,** use website "Medium" bhejti hai (website ka faisla). "Not rated" tabhi dikhta hai
  jab website us sawaal ka level bilkul na bheje.
- **Aaj live par mila (TEST account, sirf padh kar):** chapter test ke Analysis mein na chapter aata hai na level;
  Student Choice paper mein chapter aata hai ("Biomolecules"); Misfire Mock mein number ke saath ("08 Redox Reactions").
  Ek hi naam hona chahiye (Part 4.4).
- **Aapke faisle Part 11 mein hain,** har ek ke saath default likha hai. (A) ab tay hai: phone chaar level dikhata hai.
  Website ke do sawaal (F: PYQ / BITSAT ka level, G: tag list final) ka jawab abhi aapne nahi diya hai; woh aap hi
  website ko denge.
- **App mein:** chaar level wali screens preview mein ban gayi hain aur agle store build mein jayengi; students ko abhi
  kuch naya nahi dikhta. Tags students ke liye band hain, jab tak ek TEST paper live par check na ho.

---

## Part 0. How to read this

- **Who owns what.** The website owns the questions, the cards (tags), the matching, the papers, the attempts and the
  analysis. The app and its server read nothing and match nothing: they carry what the website says and draw it.
- **Phones cannot change.** No app update is sent before **July 2027** (your message says June). By the app side's
  records the store build that carries the work of 29 Nov (the five tag shapes, the 2027 Jan Attempt, and now the four
  levels) has not been made yet. After it, a screen cannot change; the app's own server can, with the owner's Publish.
  **The build students hold today is older than all of that:** it reads the three old level keys only.
- **Your Phases 1 and 2 touch the app in one place only:** the level of a question in the analysis. Part 1 says what
  to send.
  **Parts 3 to 10 are your Phase 3** (the app's pipeline), written now so that nothing in Phases 1 and 2 has to be
  built twice.
- **"Run today"** = run on 29 Nov 2026 against the live website through the app's preview, TEST accounts only, reads
  only (a sign-in, then GETs). **"Read from the code"** = not run.

**Live today (29 Nov 2026), read only**

| Door | Answer |
| --- | --- |
| `GET /api/question-tags/<set_id>` | 404 (not built) |
| `GET /api/matched`, `GET /api/shift-papers` | 404 (not built) |
| `GET /api/choice/bank?exam=jee-main` (signed in) | 200: `pick` true, `random` true, `misfire` true, `max_questions` 75 |
| `GET /api/series/all-india-jee` | 200: 9 Dec 2026 to 27 Jan 2027, 50 days |
| chapter-wise catalogue, first page of each subject | every test still has `rules.minutes` 60 |

---

## Part 1. The four levels: what the website sends

**Short answer: keep the three old level keys exactly as they are, and add one new field, `level`, on every question.**
The phone knows no limits and decides no level: it writes the level the website sends, gives it a colour, and counts
the student's own right, wrong and left answers under it.

### 1.1 Two kinds of phone

| Phone | What it reads | What it draws |
| --- | --- | --- |
| **The build students hold today.** It cannot change | only the old keys `easy`, `moderate`, `tough`, `unrated` | three levels. A question that is Extremely hard is counted inside the third |
| **The next store build** (built, on the app's preview only; not published) | `questions[].level` first. A paper in which no question carries `level` is drawn from the old keys, exactly as today | four levels: Easy, Medium, Hard, Extremely hard |

### 1.2 What to send

| The website's level | Old key, as today | New field `questions[].level` |
| --- | --- | --- |
| Easy | `easy` | `"easy"` |
| Medium | `moderate` | `"medium"` |
| Hard | `tough` | `"hard"` |
| Extremely hard | `tough` | `"extreme"` |
| a question without a card | `moderate` (your decision of 29 Nov: it is Medium) | `"medium"` |
| no level at all | `unrated` | left out, or null |

1. **The old keys stay, in every answer of `GET /api/attempts/<id>/analysis`** (personal and comparative):
   - `questions[].difficulty` is `easy`, `moderate`, `tough` or `unrated`;
   - `difficulty.all` and every `difficulty.by_subject[].levels` carry those four keys, each with `count`, `correct`,
     `incorrect`, `skipped` (`all` also `attempted` and `accuracy`);
   - `compare.by_difficulty[].level` is one of them;
   - `copy.levels` has a name for each of the four.
   **Nothing may be sent under a fourth key there.** A key the old phone does not know is in no row and no bar, and no
   error is shown (run on 29 Nov with other keys: only the `easy` row was left).
2. **The names of the old keys become "Easy", "Medium", "Hard"** (`copy.levels.easy`, `.moderate`, `.tough`), and
   "Not rated" for `unrated`. The words Moderate and Tough go (the owner's decision). An old phone then shows three
   rows, Easy, Medium and Hard, and its Hard row holds the Hard and the Extremely hard questions together. Nothing
   wrong is shown; the fourth level is only not shown apart.
3. **The new field: `questions[].level`**, on every question of the same answers: `"easy"`, `"medium"`, `"hard"` or
   `"extreme"`, in small letters. (The phone also reads `"moderate"` as medium, `"tough"` as hard and
   `"extremely hard"` / `"extremely_hard"` as extreme; anything else is no level. Please send the four.)
   - **One question with a `level` makes the whole paper a four-level paper.** The new phone then makes the
     Difficulty rows itself: for each level, the questions that carry it and the student's own `outcome` (`correct`,
     `incorrect`, `skipped`), for the whole paper and for each subject. `difficulty.all` and
     `difficulty.by_subject[].levels` are not used for those rows (they stay for the old phones).
   - A question without `level` in such a paper takes the level of its old key (`easy` Easy, `moderate` Medium,
     `tough` Hard); with `unrated`, or with nothing, it is written "Not rated".
   - **So: `level` on every question of a paper, or on none.**
4. **Words** (optional): `copy.levels.medium`, `.hard`, `.extreme` (and `.easy`, `.unrated`, which both phones share),
   up to 24 characters each. Without them the new phone writes "Easy", "Medium", "Hard", "Extremely hard",
   "Not rated". Under a chart's bar a word for `extreme` longer than 9 characters is drawn "Ext. hard".
5. **Comparative: `compare.by_level`**, four rows in the shape of the old ones:
   `[ { "level": "easy" | "medium" | "hard" | "extreme", "you": <accuracy or null>, "them": <accuracy or null> } ]`.
   `compare.by_difficulty` stays, with the three old keys. Without `by_level` the new phone draws the three old rows
   in "Difficulty par Accuracy".
6. **Where the level came from.** For a question rated from its card: `questions[].difficulty_source` = `"paper"`, and
   `difficulty.sources` counts it under `paper` (both phones print "N sawaal paper ke tag se"). A new source needs its
   words in `copy.level_sources`; without them the phone prints the key itself.
7. **`difficulty.unlock` = `null` for a paper whose level comes from the card only.** Otherwise the old phone promises
   that students' results will rate the question later. (The new phone never prints that sentence on a four-level
   paper.) Run on 29 Nov: live sends `unlock` = `{ "have": …, "need": 10, "unrated": … }` on every chapter test,
   Student Choice paper and Misfire Mock that was opened.
8. **`difficulty.leak` and `difficulty.tough_solved` follow the old keys, for both phones:** the leak is about the
   questions sent as `easy` (it is shown when `difficulty.all.easy.count` is above 0); `tough_solved` lists the
   questions sent as `tough` that the student got right, which are the Hard and the Extremely hard ones. The new
   phone's heading over that list is "Hard aur Extremely hard sawaal jo aapne nikale".
9. **Ready-made sentences are yours.** `overview.verdict.text` and `overview.next3[].title` / `.detail` are printed as
   they come, so they may name any of the four levels. Their `section` must stay one of `overview`, `performance`,
   `potential`, `quality`, `time`, `difficulty`, `journey`, `qs` (or `questions`); any other word makes the button do
   nothing.
10. **The report PDF and the scorecard picture are drawn by the website.** The app only downloads them, so they can
    show the four levels from the first day, also for a student on an old phone.
11. `analysis_version` and `rules_version` are not read by the app. A new number alone changes nothing on a phone.

### 1.3 Place by place

| Place in the app | The phone students hold today | The next store build, on a paper with `level` |
| --- | --- | --- |
| Analysis → Difficulty: the table and the bar chart | `difficulty.all` (a subject open: `by_subject[].levels`); only the four old keys are drawn; a row's name is `copy.levels[key]` | one row for each of the four levels the paper has, counted on the phone; Easy green, Medium amber, Hard red, Extremely hard deep maroon |
| The small heading of that section | "EASY · MODERATE · TOUGH" (fixed in that phone) | the four words in capitals |
| "Leak: Easy sawaal" | `difficulty.leak`, when `difficulty.all.easy.count` is above 0 | the same |
| The solved hard questions | `difficulty.tough_solved`, under "Tough sawaal jo aapne nikale" (fixed in that phone) | the same list, under "Hard aur Extremely hard sawaal jo aapne nikale" |
| "N sawaal abhi Not rated hain. Jaise-jaise…" | whenever `difficulty.unlock` is there | never |
| Qs by Qs: the level beside the subject; Solutions: the line over a solution | `copy.levels[questions[].difficulty]` | the level's word from `questions[].level` |
| Comparative → "Difficulty par Accuracy" and the gap line | one row for every entry of `compare.by_difficulty[]` | `compare.by_level[]` (four rows); the three old rows when it is not sent |

**Words fixed in the phone students hold today** (they cannot change): the heading "EASY · MODERATE · TOUGH" and
"Easy, Moderate aur Tough sawaalon par aapka haal, aur Easy marks ka leak."; "Leak: Easy sawaal"; "Tough sawaal jo
aapne nikale. Yeh woh sawaal hain jo zyadatar students se nahi bane."; in Score Potential "Jo Tough sawaal class mein
bhi 25% se kam bane aur aapse galat hue" and "…chhode hue Easy sawaalon ko dete". With point 2 the rows under that
heading read Easy, Medium, Hard.

### 1.4 What was run

`tests/four_levels_check.py` in the app project: TEST account A opened its finished chapter test "08 Redox Reactions"
(16 questions); the website's real analysis answer was changed in the browser on its way to the app (nothing was
written anywhere). 54 of 54 checks at 390 wide and 54 of 54 at 320 wide.

| The answer played | What the next store build drew |
| --- | --- |
| The real answer, as it is today | exactly what the phone draws today (compared with a copy kept before the change): one row "Not rated (16 sawaal)" |
| Three levels in the old keys, no `level` | exactly what the phone draws today: three rows under the website's own words |
| `level` on the questions (one question without it), the old keys beside it, `compare.by_level` | four rows in order with the four colours; every cell is the student's own count; the chart with "Ext. hard"; Qs by Qs, Solutions and Comparative with the four names; the question without `level` took its old key's level (Medium); the words Moderate and Tough nowhere |
| The same, with the website's own word for a level in `copy.levels` | that word everywhere |

**Not run:** a real answer of the website with `level` (it does not send one yet). The first TEST paper is the first
true run (Part 10).

---

## Part 2. Four names of the analysis that already mean something

Your pipeline uses the words tag, topic, type and level. In the analysis the app reads, they are taken:

| Field | What it is today | Rule |
| --- | --- | --- |
| `questions[].tag`, `copy.tags` | the **Attempt Quality** tag of a question (`perfect`, `slow_correct`, `wasted`, `concept_gap`, `costly_overtime`, `confused`, `smart_skip`, `not_seen`, `no_score`) and its words | never used for the AI's tags. A known key missing from `copy.tags` breaks every section that shows it (a short note takes the section's place) |
| `questions[].topic` | the **chapter's** name. Chapter rows open the questions whose `topic` equals the row's `name`; Misfire reads it as the chapter | never a topic or a sub-topic (Part 4.3) |
| `questions[].type` | `mcq` or `integer` | never the question's style (that is a tag, Part 3) |
| `questions[].difficulty` | `easy`, `moderate`, `tough`, `unrated` | stays as it is, for the phones students hold today (Part 1.2) |

`questions[].level` is the one **new** name the app reads (Part 1.2). The AI's topic, sub-topic and style are new
fields of your own choosing for your pages, and tags of the door for the app.

---

## Part 3. The final tag list, and where each tag can appear in the app

The list is saved as you wrote it (`memory/WEBSITE_REPLY_7BANDS_TAGS_29NOV.md` in the app project). The app never
reads the Excel or a card: it shows only what the analysis and the tags door send.

**What the phone can show:** a short text (a chip, and a table when questions share it), a note (a heading and a few
lines), a highlight card, and the JEE Main question a question matched. **Numbers are not drawn:** the door ignores a
number, so a score reaches a student only as a word you make from it.

| Your group | Tag | For students? | How it reaches the phone |
| --- | --- | --- | --- |
| Pehchaan | AITS ID, Mock, Question | as words only | door: `source`, for example "AITS Day 12 · Q 7" (the wording of Matched). A chip. **Never for a paper that is not released yet** (Part 11, E) |
| | Subject | already there | analysis and result: `subject`, exactly `Physics`, `Chemistry`, `Mathematics` |
| | MCQ / numerical | already there | `type`: `mcq` / `integer` |
| | Printed answer | already there | the paper's own key; not through tags |
| Raaste | Primary chapter | yes | analysis **and result**: `questions[].topic` (Part 4) |
| | Primary topic | yes | door: `topic` → chip, table "Topic-wise" |
| | Primary subtopic | yes | door: `subtopic` → chip, table "Sub-topic-wise" |
| | Secondary and Third (chapter, topic, subtopic) | optional | door: one more name of your choice, a list of up to 4 short texts → chips. Putting them into `topic` as a list counts the question in every one of those rows; do that only if you mean it |
| Level ke 6 score | Concept depth, Reasoning load, Execution load, Recall demand, Interpretation, Trap risk | not as numbers | optional word, for example `skill` = the heaviest load ("Concept", "Reasoning", "Calculation", "Recall", "Interpretation") → chip, table "Skill-wise" |
| Level | Difficulty /100 | no | not drawn |
| | Level (4) | yes | analysis: `questions[].level`, with the old keys beside it (Part 1.2). **Not through the door** |
| 15 aur score | Numerical emphasis, Graph presence, Visual presence, Graph reasoning, Directness, Time demand, Shortcut value, Chapter integration, Historical chapter significance, Internal repeat strength, Precision and constraints, Numerical entry | optional | each only as a word under a name of your choice ("Graph based", "Lengthy", "Multi-chapter"…). Every new name is a chip, and a table when shared |
| | Taxonomy evidence, Printed key alignment, Search evidence completeness | no | checks of the card itself; keep them on the website |
| Sawaal ki jaankari | Question style | yes | door: `type` → chip, table "Sawaal ka type" |
| | visual type | optional | a second value of `type`, or its own name |
| | estimated seconds | no | not drawn. If it ever becomes the Par time, read the caution below |
| | page number | no | |
| Hal ke saboot | decisive concept | yes | door: `concept` (up to 40 characters) → chip, table "Concept-wise"; or a note |
| | traps, shortcut, decisive step, solution route, kya maanga, di hui cheezein | optional | door: `notes`, up to 3 a question (heading up to 40 characters, text up to 600, maths in `$…$`), shown under the solution |
| | stem, options, poora solution | no | they are the question and its solution: the paper's own content, not tags |

**The budget on a phone, per question and per paper**

- **6 chips** on a question in Solutions, **3** in Qs by Qs. Order: `topic`, `subtopic`, `concept`, `type`, `skill`,
  `source`, then any other name in the order it first appears in the paper's answer. A seventh tag on a question is
  not drawn. The order is a line on the app's server: say which chips matter most (Part 11, D).
- **6 tables** a paper, 40 rows each, in the same order. A tag gives a table only when at least two questions share a
  value, not every question has the same value, and there are at most 40 values. Otherwise chips only.
- **3 notes** and **2 JEE Main questions** a question; **2 highlight cards** a paper.
- A tag's value: a text of up to 40 characters, or a list of up to 4 such texts.
- **Send only what students may read.** The door is public (Part 7).

**Caution, Par time.** The phone knows two sources of a question's Par time: `par_source` `"solvers"`, and everything
else, which it calls "paper standard" (`quality.par_from.solvers` and `.standard`). If the card's estimated seconds are
ever used as Par, tell the app side first.

---

## Part 4. The chapter pipeline (chapter-wise tests)

### 4.1 Today, on live (run today, TEST accounts)

| Paper | `questions[].topic` in the analysis | `performance.has_chapters` | Level |
| --- | --- | --- | --- |
| chapter-wise test ("12 Parabola", "01 Sets and Relations", "08 Redox Reactions") | `""`; the result's questions have no `topic` at all | false | every question `unrated`, source `none` |
| Student Choice paper (`test_kind` "choice") | the chapter without its number: "Biomolecules", "Current Electricity" | true | `unrated` |
| Misfire Mock (`test_kind` "misfire") | the chapter with its number: "10 Surface Tension", "08 Redox Reactions" | true | `unrated` |
| JEE Main PYQ paper (seen 27 Nov) | "Previous-year paper" | true | `unrated` |

So a student who finishes a chapter test reads "Not rated" and "Is paper ke sawaalon par chapter ka tag nahi hai" in
the app today.

### 4.2 What to send for a chapter-wise test (no app change, no new door)

1. **The chapter, for every question, from the set itself.** A chapter-wise test knows its chapter without any card:
   - `questions[].topic` = the chapter's name, in the **analysis and in the result** (`GET /attempts/<id>/results`; the
     app's Misfire pages and Offline Misfire read the chapter from the result);
   - `performance.has_chapters` = true;
   - `performance.subjects[].chapters[]`: `name`, `count`, `correct`, `incorrect`, `skipped`, `accuracy`, `lost`,
     `label` (`strong`, `steady`, `weak`, or null under 3 questions). `name` is letter for letter the `topic`;
   - `performance.weak[]`: `subject`, `name`, `wrong`, `skipped`, `lost`, `questions`.
2. **The level of every question** (through your link, "Jod"): Part 1.2. A question without a card is Medium (your
   decision of 29 Nov): `moderate` in the old key, `"medium"` in `level`. `unrated` only for a question you give no
   level at all.
3. **Saved analyses are built again** when a chapter or a level is added after students have finished the paper.
   Otherwise they keep reading "Not rated". With a line, the phone asks for the analysis again every time a result is
   opened.
4. Speed: the analysis answered in 450 to 950 ms through the app's server when it was measured on 28 Nov (23 to 46 KB
   for 75 questions; not measured again today). Please keep it under 1 s with the new fields.

### 4.3 Topic and sub-topic: through the tags door only

The analysis has no field for a topic that the phone draws, and `questions[].topic` is the chapter (Part 2). So in a
chapter-wise test the AI's topic and sub-topic reach the phone as the tags `topic` and `subtopic` of the door (Part 7):
chips on the question, and the tables "Topic-wise" and "Sub-topic-wise" in Performance. **Your pocket 5 can write them
into new analysis fields for the website's own pages; the app needs the door.** In a chapter test the chapter is the
same on every question, so the topic tables are the ones that say something.

### 4.4 One chapter, one name

The table of 4.1 shows two spellings of one chapter today ("Redox Reactions" in a Student Choice paper would be "08
Redox Reactions" in a Misfire Mock). The app prints what it gets. What must hold:

- Inside one analysis, a chapter row's `name` equals the `topic` of its questions (the row's tap finds them by it).
- Across papers, one chapter has **one** name: in the analysis, in the result, in Misfire's lists
  (`GET /my/misfire`, `GET /my/chapters`) and in the `chapters` a Misfire Mock is asked with. Otherwise one chapter
  becomes two rows.
- The AI's "Primary chapter" is mapped to that one list. A name outside it shows as a chapter of its own.
- "Previous-year paper" and "Uncategorised" are never listed as chapters by the app.
- Which spelling: Part 11, B. The app side's default is the name **without the number** ("Redox Reactions"), because
  All India, shift and PYQ papers have no chapter-test number.

### 4.5 What the student then sees in a chapter test's result

- Difficulty: on the phone students hold today, the rows Easy, Medium and Hard (Part 1.2, point 2); on the next
  store build, Easy, Medium, Hard and Extremely hard.
- Performance: the chapter's row and "Marks kis chapter se gaye"; with the door (next store build): "Topic-wise",
  "Sub-topic-wise".
- Qs by Qs and Solutions: the level, the chapter, the chips; under a solution the notes; under the question the JEE
  Main question it matched.

### 4.6 Still open from the earlier notes (not part of the tags pipeline)

- **Time of a whole chapter test:** Physics 2.4, Chemistry 1.6, Mathematics 3.2 minutes a question, rounded up, 180 at
  most (book Part 1.8). Today every test seen has 60.
- `class_level` (11 / 12) on the catalogue's chapter rows (note of 27 Nov): optional; not there today.

---

## Part 5. Student Choice

### 5.1 Today, on live

- Door A: `pick` true, `random` true, `misfire` true, `max_questions` 75 (run today).
- Checked through the app on 29 Nov with TEST account B: a random mock was made (door C), started, answered and
  submitted, and its result, Analysis and My Tests row were opened; `test_kind` "choice" on the result and in My Tests;
  the same `request_key` gave the same paper. A paper of picked questions was made too; its attempt was not started.
- A made paper's analysis has chapter names already (4.1), and no level.

### 5.2 What the pipeline adds for a made paper (and for a Misfire Mock: the same)

1. **Analysis: the level** of every question (Part 1.2), and the chapter in the one spelling (4.4). Same fields as
   4.2.
2. **The tags door answers under the made paper's own `set_id`,** with the ids its own result gives the questions
   (`questions[].id` of the analysis and of the result; run today: the two lists are the same ids).
3. **Tags live on the question, not in the paper.** A paper made last week shows the tags its questions have today.
   Nothing is copied into a paper when it is made.
4. **A made paper belongs to one student, and the door is public.** Its `set_id` is the only key; that is fine for a
   long random id. If you want the door closed for such papers, say so: opening it with a key is a change on the
   app's server only.
5. **Load.** The app's server asks the door once for a paper when a student opens a result of it, at most once in 5
   minutes for each paper and at most 240 times a minute for each server process. Thousands of made papers mean
   thousands of different papers asked once each: please keep the door cheap (it is the same lookup for every paper).
6. `test_kind` stays `"choice"` (`"misfire"`) on the set, the result and My Tests. The Dream College meter never
   counts them.

### 5.3 What the pipeline must not change

- **Door B (a chapter's questions for picking) never carries tags, options, answers or solutions.** The picking screen
  cannot draw a tag before July 2027, and the app's server drops every field it does not know.
- **Door C:** the split of a random mock by subject, its time by the ratio, 75 at most, +4 / −1 / 0, and the same
  `request_key` = the same paper (book Part 1.6). The app shows the split and the time to the student before the paper
  exists.
- **Inside those rules the website is free:** a random mock may be picked with the cards (a mix of levels, fewer
  repeats). The app cannot see how a question was picked. Settle the mix with the owner.
- **A whole chapter test taken from Student Choice is the same set as in Chapter-wise:** Part 4 covers it.

### 5.4 Not possible before July 2027

Filtering or sorting the picking list by topic or level; a level on the paper's page before it starts; tags in the
test player.

---

## Part 6. The AITS to Matched pipeline, and the analysis of each paper in it

### 6.1 The chain, and what leaves the website for the app

Your side: the real JEE Main paper is read (3 routes, the identity fields; with your suggestion also the 6 scores);
each question is paired with ours (the named pair, match %, the bar); the review desk passes, removes or joins by
hand. **The app sees none of that.** It sees four things:

| # | What | Where the phone shows it | Contract |
| --- | --- | --- | --- |
| 1 | **The Matched shift**: the JEE questions that matched, each with ours | the public Matched pages; Home's card | `GET /api/matched`, `GET /api/matched/<shift id>` (book Part 2.4c) |
| 2 | **The Matched paper**: one real paper of all of ours in the shift | "Attempt all matched"; the JEE question under ours in the player and in Solutions | an ordinary paper, `test_kind` `"matched"` (book Parts 2.4b and 8.8) |
| 3 | **Pointers on the question**: "this question matched JEE Main 22 Jan · Shift 1 · Q4" | the JEE Main question under ours in Solutions of **every other paper that carries it**: the All India day, a chapter-wise test, a Student Choice paper, a Misfire Mock | the tags door: `matched` (Part 7) |
| 4 | **A highlight card**: "Is paper ke 4 sawaal JEE Main 2027 mein aaye" | Analysis → Overview, under the Score; its button opens those questions | the tags door: `cards` |

### 6.2 Rules that tie the four together

- **One shift id everywhere:** `2027-01-22-s1` (the exam day in India, `-s`, the shift number 1 to 9) in Matched, in
  the 2027 Jan Attempt list (`GET /api/shift-papers`) and in a pointer's `shift`.
- **Every matched item carries `n`,** the question's number in the JEE paper. A pointer names `shift` and `n`; the
  app's server then takes the JEE question from its copy of that Matched shift. No `n`, or a shift that is not
  published: the pointer is left out, in silence. (Or send the JEE question along in the pointer as `jee`, in the shape
  of `jee` inside a Matched shift; then Matched need not have that shift.)
- **`question_id` on each of ours** = that question's id inside the Matched paper. Without it: no button, and no JEE
  question under ours in that paper.
- **Wording, the same on every shift.** `source` (where ours was asked, up to 80 characters): "AITS Day 12 · Q 7",
  "Chapter test · Kinematics · Q 14". `tag` (how close, up to 40 characters): "Same question", "Same concept". The app
  prints both as written (the tag in capitals). Your match % can be part of the tag's words if students should read
  it; the app does not use the number.
- **The Matched paper's own tags carry no pointers:** it shows the JEE questions already, so the app's server leaves
  them out of that paper's tags (that shaping was run today). Its chips, tables, notes and cards work as for any paper.
- **A question matched while its mock is not on the website** (your pocket 3) can be listed in a shift as one of ours
  (question, answer, solution, `source`, `tag`) without a `question_id`. It is then not in the Matched paper. See 6.5.
- `updated_at` moves on every edit, and the list and the shift carry the same number (book rule 12). Nothing is
  deleted; a shift is taken back by unpublishing it.

### 6.3 The analysis of each paper in the chain

| Paper | Chapter (`topic`) | Level | Tags door |
| --- | --- | --- | --- |
| **All India day** (`series`) | from the card, in the one spelling | from the card (Part 1.2); source `paper`; `unlock` null. From the first student: nothing waits for other students' attempts | **listed only after the day's result is released** (a paper's tags are open to anyone once listed) |
| **Matched paper** | as its questions have it | as its questions have it | any time; no pointers needed |
| **Shift paper**, the real JEE paper as a mock (`shift`) | the AI's primary chapter, in the one spelling | as Part 1.2 once its questions have a level; and the shift's row carries how many questions are of each level (6.6) | optional; its topics as for any paper |
| **Chapter-wise test, Student Choice paper, Misfire Mock** that carry a matched question | Parts 4 and 5 | Parts 4 and 5 | pointers and the card show here |
| **PYQ, BITSAT** | as today | your decision 1 (Part 11, F) | none: no cards |

For the All India series the earlier asks still stand (note of 28 Nov): the analysis under 1 s at the peak. While
`class.state` is `preparing` the app asks again for about 12 seconds; after that it shows the analysis without class
numbers and a Retry button, so the class numbers should be ready inside that time, also at the peak.

### 6.4 After every JEE Main shift: what is added to the super admin's runbook (book Part 2.8)

1. Publish the Matched shift, every item with `n`, every one of ours with `source`, `tag` and, in the paper, its
   `question_id`.
2. Make the Matched paper; check it as a test student; publish.
3. On the cards of the questions of ours that matched: the pointer (`shift`, `n`, `tag`). From then every paper that
   carries the question answers with it in the tags door.
4. Optional: the highlight card on the papers that carry those questions.
5. Look in the app within about 6 minutes: the shift, the paper, and the JEE question under ours in the Solutions of
   one chapter test that carries a matched question.

### 6.5 Three cautions

- **A question of an All India day that has not been held yet.** JEE Main's January shifts (20 to 24 and 28 Jan 2027)
  fall inside the series (to 27 Jan). If such a question is published as one of ours in a Matched shift, or named in a
  `source` chip or a pointer, students read it, with its answer and solution, before the ranked day. Owner: Part 11, E.
- **Pictures in a Matched shift** are plain https links that open without sign-in and never expire (book rule 13).
- **The first real shift is not the test.** One rehearsal shift with Home's card switched off comes first (book Part
  8.8).

### 6.6 The 2027 Jan Attempt card: how many questions of each level

The next store build draws a thin strip on a shift's card (memory based and NTA official alike), also before the
student starts: "20 Easy · 30 Medium · 15 Hard · 10 Ext. hard". **The website counts; the app does not.** A paper's
row in `GET /api/shift-papers` carries one more optional field:

```json
"levels": { "easy": 20, "medium": 30, "hard": 15, "extreme": 10 }
```

Whole numbers from 0, at least one above 0, together no more than the row's `count`. Left out, or anything else: no
strip on that card. `updated_at` moves when the numbers change. The full note for that door is the separate file
"JEELIVE_2027_Jan_Attempt_Note.md".

---

## Part 7. The tags door, complete (so this file stands alone)

`GET /api/question-tags/<set_id>` (another path is fine: say so). **No sign-in:** the app's server sends no cookie.
**404 = this paper has no tags to show yet.** Plain JSON or your envelope `{ "data": …, "error": null, "meta": … }`.
Never a redirect, never a web page.

```json
{ "updated_at": 1801000000,
  "questions": [
    { "question_id": "<the question's id inside this paper>",
      "tags":    { "topic": "Projectile motion", "subtopic": "Range and time of flight",
                   "concept": "Time of flight symmetry", "type": "Formula based", "skill": "Calculation",
                   "source": "AITS Day 12 · Q 7" },
      "notes":   [ { "title": "Decisive concept", "text": "Time of flight sirf $u\\sin\\theta$ par nirbhar hai." },
                   { "title": "Trap", "text": "Angle vertical se diya hai, horizontal se nahi." },
                   { "title": "Shortcut", "text": "$R = u^2 \\sin 2\\theta / g$ seedha lagao." } ],
      "matched": [ { "shift": "2027-01-25-s1", "n": 12, "tag": "Same concept" } ] } ],
  "cards": [ { "title": "JEE Main 2027 mein aaya", "text": "Is test ka 1 sawaal 25 Jan · Shift 1 mein aaya",
               "question_ids": ["<question id>"] } ] }
```

| Field | Rule |
| --- | --- |
| `question_id` | the id the paper's result and analysis give the question; letters, digits, `-`, `_`; 6 to 80. Up to 300 questions a paper |
| `tags` | any names, now or later. A name: lower-case letters, digits, `_`, up to 30 ("NCERT line" is read as `ncert_line`). A value: a text of up to 40 characters, or a list of up to 4. Numbers, true / false and nested data are ignored. `subject`, `chapter`, `difficulty`, `level` are never drawn from this door: a question's level reaches the phone through the analysis only (Part 1.2) |
| `notes` | optional, up to 3. `title` up to 40, `text` up to 600, maths in `$…$` |
| `matched` | optional, up to 2. `shift`, `n`, optional `tag` (up to 40); or `jee` sent along. At most 60 JEE questions are carried for one paper, from at most 12 shifts |
| `cards` | optional, up to 2. `title` up to 40, `text` up to 120, `question_ids` |
| `updated_at` | unix seconds, moved on every edit of any card in the paper |

**Rules**

1. One question, one set of tags: kept on the question, given by every paper that carries it.
2. Add, never change: a door or a field keeps its name and shape. New information is a new field, a new tag or a new
   door.
3. Words students read come ready from the website. The phone invents none.
4. A missing value is left out or null, never another type. A list stays a list.
5. Nothing is deleted. Taking back means no longer listing.
6. A question's id inside a paper never changes after the paper is published.
7. Once listed, a paper's tags are open to anyone who knows its `set_id`. For a paper that still gives a rank, list
   them only after its result is released.
8. First on a TEST paper, tell the app side, then students (Part 10).
9. A name the app's server has no words for is shown under its own name (`ncert_line` → "Ncert line", table "Ncert
   line-wise") until the app side words it.
10. Anything that does not fit is left out. It cannot break a screen, and nobody is told: check with Part 10.

---

## Part 8. One example, run through the app server's own code today

A chapter-wise test of five questions. `q-kin-0003` is the question of Part 7's box (six tags, three notes, one
pointer to the Matched example of the book, shift `2027-01-25-s1`, question 12). The other four:

| `question_id` | `topic` | `subtopic` | `type` | `skill` |
| --- | --- | --- | --- | --- |
| `q-kin-0004` | Projectile motion | Maximum height | Direct | Recall |
| `q-kin-0005` | Relative motion | River and boat | Formula based | Calculation |
| `q-kin-0006` | Relative motion | Rain and man | Graph based | Interpretation |
| `q-kin-0007` | Motion in a straight line | Graphs | Graph based | Interpretation |

**What the phone receives** (`backend/question_tags.py`, run again on 29 Nov 2026 without a `band` tag):

- **Tables, in this order:** "Topic-wise" (Projectile motion 2, Relative motion 2, Motion in a straight line 1);
  "Sawaal ka type" (Formula based 2, Graph based 2, Direct 1); "Skill-wise" (Calculation 2, Interpretation 2, Recall
  1). No table for `subtopic`, `concept` or `source`: every value sits on one question.
- **Chips of `q-kin-0003`:** Projectile motion, Range and time of flight, Time of flight symmetry, Formula based,
  Calculation, AITS Day 12 · Q 7 (six, the most a question shows).
- **Chips of the others:** topic, sub-topic, type, skill (four each).
- **Notes of `q-kin-0003`:** three. **Its JEE question** (when the Matched shift of the pointer is published): "JEE
  MAIN 2027 MEIN AAYA · 25 Jan · Shift 1 · Q12 · Same concept", with the question, its answer and its solution from
  the Matched shift.
- **Card:** "JEE Main 2027 mein aaya", one question.
- **The level is not in this answer.** It is in the analysis (Part 1.2).

---

## Part 9. What the app's server does, and what can still change without an app update

**What it does today**

- Reads the door for a paper when a student opens a result of it: at most once in 5 minutes for each paper, at most
  240 reads a minute for each server process, the answers of up to 400 papers kept in memory only. A 404 is kept the
  same way. No answer, an error or a web page: the last copy, else nothing, and the door is asked again after 30
  seconds. A student never sees an error for tags.
- A change on the website reaches students within about 6 minutes.
- **The switch is off for students.** Off: no phone asks for tags. On the app's preview it is always on, and it reads
  your live door: that is how a TEST paper is checked before students.
- Nothing is shown while a paper is being solved. A result read without a line shows no tags.

**What the app side can change on its server, with the owner's Publish and no app update**

- the words, colour, place and table heading of any tag name; hiding a name; a name without a table;
- the limits of Part 3, the words over a JEE question, the switch;
- taking up a difference in the names or shapes of what you send.

**What cannot change before July 2027**

- a sixth shape: a score as a bar or a dial, a chart of the 6 scores, a video;
- a fifth level, or a level drawn in another place than those of Part 1.3 (the limits themselves are the website's
  and can change any day: the phone only writes the level it is sent);
- the fixed words of Part 1.2; anything in the test player; tags in Student Choice's picking list; tags in a result
  kept on the phone.

---

## Part 10. The first live run, and checks for the website agent

**Order** (TEST papers and TEST accounts only; tell the app side at each step; students see nothing):

1. **Analysis, one TEST chapter-wise test:** chapter and level as Parts 1.2 and 4.2. The app side opens that result on
   the app's preview (four levels) and on the build students hold today (three): Difficulty rows, the chapter row,
   Qs by Qs.
2. **The door, for the same paper:** the app side checks the five shapes.
3. **One Student Choice paper** made by a TEST account from tagged chapters: its analysis and its tags.
4. **One rehearsal Matched shift** with the card switched off, its paper, and one pointer on a question that is also
   in the TEST chapter test.
5. The owner turns the tags switch on (the app's server, one Publish).

**Checks**

- `curl -s https://<website>/api/question-tags/<set_id>` with no cookies → 200 and JSON; every `question_id` is a
  question of that paper; a paper without tags → 404.
- As a signed-in test student, `GET /api/attempts/<id>/analysis?mode=personal&compare=topper&score_version=original`:
  the keys of `difficulty.all` are exactly `easy`, `moderate`, `tough`, `unrated`, and their counts add up to the
  number of questions; every `questions[].difficulty` is one of the four; **every `questions[].level` is `easy`,
  `medium`, `hard` or `extreme`, and it agrees with the old key beside it** (`easy` with `easy`, `medium` with
  `moderate`, `hard` and `extreme` with `tough`); `copy.levels` names the old keys "Easy", "Medium", "Hard"; every
  chapter row's `name` is the `topic` of `count` questions; `unlock` is null for a paper rated from cards.
- The same call with `mode=comparative`: `compare.by_difficulty[].level` is one of the four old keys, and
  `compare.by_level[].level` one of the four levels.
- `GET /api/attempts/<id>/results`: `questions[].topic` is the same chapter name as in the analysis; `test_kind` is
  unchanged.
- Through the app's preview server, 6 minutes later: `curl -s https://<app preview>/api/tags/paper/<set_id>` →
  `"on": true`, with `questions`, `tables`, `cards`. Fewer chips or rows than you sent: something did not fit (Part 7,
  rule 10).

---

## Part 11. For the owner: decisions, each with the default that applies if nothing is said

**A is decided (29 Nov). B to E have not been answered by the owner yet:** their defaults are the app side's
proposals, not the owner's word. F and G are the website's own two questions (they hold only its pocket 6): the owner answers them to the
website; the app side has not answered for him.

| | Decision | Default |
| --- | --- | --- |
| **A** | The levels a student reads | **Decided by the owner, 29 Nov:** four levels, Easy, Medium, Hard, Extremely hard; the website sets their limits; a question without a card is Medium. Phones students hold today show three (Part 1.2) |
| **B** | One spelling for a chapter: "Redox Reactions" or "08 Redox Reactions" | without the number |
| **C** | Whether the solved hard questions are still sent when the level comes from the card (`tough_solved`; an empty list hides the block). On the phone students hold today its sentence speaks of students' results | the block stays |
| **D** | Which tags students may read, and which chips come first (6 on a question, 3 in Qs by Qs) | topic, sub-topic, concept, type, skill, source; notes: trap, shortcut, decisive step |
| **E** | May a question of an All India day that is not held yet appear in Matched, in a `source` chip or in a pointer? | **No**: only after that day's result is released |
| **F** | The website's decision 1, PYQ and BITSAT: (a) as today, or (b) "Not rated" until the AI reads them | **not answered yet.** The website suggests (a). For the app nothing changes either way |
| **G** | The website's decision 2, the tag list as final | **not answered yet.** Nothing in the app depends on the list; the app shows only what the door sends (Part 3) |

---

## Part 12. What was checked today, and what was not

**Checked on 29 Nov 2026** (reads only; TEST accounts A and B; nothing written to the website)

- The four answers of Part 1.4 in the app's preview at 390 and 320 wide (`tests/four_levels_check.py`, 54 of 54 at
  each), with the website's real analysis answer changed in the browser.
- The live answers of Parts 0, 1.2 (point 7), 4.1 and 5.1: the analysis and the result of four chapter tests, one
  Student Choice paper and eight Misfire Mocks; door A; the series' dates; the chapter-wise catalogue's minutes; the
  three doors that answer 404.
- The example of Part 8 through the app server's own code.

**Not checked**

- The website's tags door, the Matched doors and the shift-papers door: they do not exist yet. The first TEST paper is
  the first true end-to-end run.
- A chapter-wise test whose analysis carries a chapter and a level: none exists yet. The app draws both today for
  papers that carry them (checked on 28 Nov with built answers of 75 questions).
- The Comparative table with new level names: read from the code, not run.
- An All India day: the series begins on 9 Dec 2026.
- A real phone.
- The owner's Excel (Source A), the cards and the super admin page: the app side cannot see them.

# Part 13 — Rank (JEE Advanced + WBJEE), Matched mocks, My Tests sections, Rapid Fire's start (new in version 8)

*The same text as the website note `JEELIVE_Rank_Matched_MyTests_Handoff.md`.* Original title: JEELIVE.AI: Rank (JEE Advanced + WBJEE), Matched mocks, My Tests sections and Rapid Fire's start — what the website gets and what it must build (30 Nov 2026)

## Owner ke liye, chhote mein (Hinglish)

- **Rank mein do naye exam: JEE Advanced aur WBJEE.** Paanchon tools mein (Rank predictor, Cut off, Target marks, College predictor, College compare) ab JEE Main, BITSAT, COMEDK ke saath **JEE Adv** aur **WBJEE** bhi hain. Saara data **2026 ki official counselling** se hai: JoSAA 2026 ke IIT (aur IISc) seats Round 1–5, aur WBJEEB 2026 counselling Round 1–3, **har college aur har branch**, har seat type, quota aur category. Student apni category, PwD, gender (JEE Adv) ya West Bengal domicile + TFW (WBJEE) chunta hai, bilkul JEE Main jaisa.
- JEE Advanced mein marks se rank **official JEE (Advanced) 2026 report** se aata hai. WBJEE ka marks-rank board publish nahi karta, isliye wahan COMEDK jaisa **3 public analyses** ki range dikhti hai; rank card ka GMR daalo to wahi chalta hai.
- **Website ko yeh hisaab khud nahi banana.** Saara kaam app ke server par hai; website par dikhana ho to wahi routes call karne hain (13.1). Data files aur unhe dobara banane ke scripts app project mein hain.
- **Matched page par 2 tab: Shifts | Mocks.** Mock = kai shifts ke matched sawaal ek paper mein, **zyada se zyada 75 sawaal, har subject se 25**. Website ko apni Matched list mein `mocks` bhejna hai aur har mock ka ek asli paper banana hai (13.2). Jab tak website nahi bhejti, Mocks tab mein "jald aayenge" dikhta hai.
- **My Tests:** har test apne section ke hisaab se alag (Chapter-wise, PYQ, AITS, Student Choice, High chance, Matched, Shift paper, Misfire Mock…) chhaanta ja sakta hai, aur har section ke page par "Mere … papers" ki line hai jo seedha uske results aur analysis kholti hai. Website ko bas har row par sahi `test_kind` bhejna hai (13.3).
- **Rapid Fire:** match shuru hote hi (entry effects ke baad) ab "FIGHT!" ki jagah **"PEN DOWN · & fight with logic and memory"** aata hai. Website ko kuch nahi karna (13.4).
- **Chapter ke 150 naye sawaal:** aapka faisla yaad rakha hai (13.5); website kaise bhejegi, uske baad hi app mein kuch banega.
- Sab kuch **preview** par bana aur check hua hai. Students tak tab jaayega jab aap Publish karoge aur naya build install hoga.

## 0. Status, plainly

| What | App | Website |
|---|---|---|
| Rank: JEE Advanced + WBJEE in all five tools | Built, preview, checked | Nothing to compute. To show it on the website: call the routes in 13.1 |
| Matched: Shifts / Mocks tabs, mock cards, mock paper | Built, preview, checked with sample mocks (hidden) | Send `mocks` in the Matched list and make each mock's paper (13.2) |
| My Tests: a filter by kind of paper, "Mere papers" lines in the sections, more pages | Built, preview, checked | Send `test_kind` on every row (13.3); optional: honour `kind=` |
| Rapid Fire: the words at the start of a match | Built, preview | Nothing (13.4) |
| Chapter questions (150 a chapter) | Decision saved, nothing built | Tell the app which of the two ways (13.5) |

## 13.1 Rank: JEE Advanced and WBJEE

### What the student gets

- **Rank predictor:** marks → every rank list the student is on. JEE Advanced: CRL, the category list (GEN-EWS, OBC-NCL, SC, ST) and CRL-PwD, read off the official report's tables (every 100th rank and its marks). WBJEE: the GMR range of three public analyses, each one shown. "Is score se colleges dekho" carries the marks into the College predictor.
- **College predictor:** marks or the rank card's rank (+ category / PwD rank for JEE Advanced, + JEE Main CRL for WBJEE's JEE(Main) seats) → the 50 college-branches in reach, Safe / Likely / Borderline, "Bas thoda sa door" ones with the marks still needed, a Govt / Private filter (WBJEE), a branch filter; any card opens that college's every branch round by round.
- **Cut off:** a college's every branch, or a branch's 100 most wanted college-branches, every round; a score is optional and adds the chance and the rounds the student is inside.
- **Target marks:** a college's every branch with the marks its 2026 closing rank needed, round by round.
- **College compare:** a third side "Adv · WBJEE": 2–3 colleges side by side (toughest branch, Computer Science, easiest branch, branches).

### Who may take which seat (decided on the app's server)

- **JEE Advanced (IIT + IISc, JoSAA 2026):** an Open seat is for everyone; a category seat only for that category (closing rank = that category's rank list); PwD seats only for PwD students (GEN-PwD on CRL-PwD; a category-PwD list is not printed in the report, so those seats need the student's category-PwD rank from the rank card); Female-only seats only for girls.
- **WBJEE (WBJEEB 2026):** Home State seats only for West Bengal domicile; All India seats for everyone; category seats (OBC, SC, ST, EWS) only for that category; TFW seats only for domicile students who say they are TFW-eligible; PwD seats only for PwD students. WBJEE seats close on the **GMR** (category seats too); **JEE(Main) seats close on the JEE Main CRL** and appear only when the student gives that rank. B.Arch is left out.

### The data (all official, in the app project)

| File | Built by | Source |
|---|---|---|
| `backend/rank_data/jee_adv_2026.json.gz` (24 institutes, 320 programs, 3,202 seat paths) | `backend/tools/rank_data/build_advanced.py fetch | build` | JoSAA 2026 OR/CR (IITs), Round 1–5; JoSAA 2025 final round (trend); JEE (Advanced) 2026 Joint Implementation Committee Report, sections 6.8–6.13 |
| `backend/rank_data/wbjee_2026.json.gz` (87 institutes, 535 programs, 1,876 seat paths) | `backend/tools/rank_data/build_wbjee.py fetch | build` | WBJEEB 2026 counselling OR/CR, Round 1–3; WBJEEB 2025 counselling, final round (trend); marks → GMR: CollegeDost 2026, CollegeDost 2025 trend table, CollegeDekho 2026 |

### The routes (open, no sign-in; production after the owner's next Publish: `https://jeelive-mobile.emergent.host/api`)

`{exam}` is `adv` or `wb`. Every POST takes the same body; fields an exam does not use are ignored.

| Route | Body adds | Answer |
|---|---|---|
| `GET /rank/x/{exam}/meta` | — | rounds, branch groups, Govt/Private kinds (WBJEE), categories, which fields the form shows, every college with its id, notes, sources |
| `POST /rank/x/{exam}/estimate` | `marks` | the rank card (`main`, `lines`), the 3 analyses (WBJEE) or each list's qualifying marks (JEE Advanced) |
| `POST /rank/x/{exam}/predict` | `branches`, `kind`, `page` (1–2) | `result`, 25 `items` a page (50 in all), `near` (5) |
| `POST /rank/x/{exam}/college` | `id` (score optional) | every branch on the student's best (or own) seat path, `cells` per round with `need` marks, `you` |
| `POST /rank/x/{exam}/branch` | `group` (score optional) | the 100 most wanted college-branches of that branch |
| `POST /rank/x/{exam}/compare` | `ids` (1–3) | per college: `toughest`, `cs`, `easiest`, `branches` |

The body: `marks` (JEE Adv −100…360, WBJEE −50…200), `rank` (CRL / GMR from the rank card; wins over marks), `cat_rank`, `pwd_rank` (JEE Advanced), `jee_rank` (WBJEE's JEE(Main) seats), `category` (JEE Adv: GEN, EWS, OBC-NCL, SC, ST; WBJEE: GEN, OBC, SC, ST, EWS), `female`, `pwd`, `home` (WBJEE domicile), `tfw`. A wrong value → 422 with one plain sentence; an unknown college or branch → 404.

Example (`POST /rank/x/adv/predict`, cut to one item):

```json
{"request": {"marks": 180, "category": "OBC-NCL", "female": true, "pwd": false, "branches": [], "page": 1},
 "answer": {"result": {"summary": "180 / 360 marks · OBC-NCL · Female", "main": {"label": "OBC-NCL rank", "range": [443, 459]},
   "lines": [{"label": "OBC-NCL rank", "range": [443, 459]}, {"label": "CRL", "range": [2351, 2451]}], "from_marks": true, "in_reach": 317, "total": 320},
  "page": 1, "pages": 2, "total": 50,
  "items": [{"id": 49, "inst": 3, "college": "IIT Delhi", "place": "New Delhi", "kind": "IIT", "branch": "Computer Science and Engineering", "degree": "5-yr dual",
    "group": "Computer Science", "close": 563, "round": "R5", "path": "OBC-NCL · Female-only", "rank_type": "OBC-NCL rank", "y25": 718, "tag": "safe"}],
  "near": [], "rounds": ["R1", "R2", "R3", "R4", "R5"], "trend_label": "JoSAA 2025 R6"}}
```

Example (`POST /rank/x/wb/college`, `{"id": 8, "rank": 900, "home": true}`, cut to one row):

```json
{"college": {"id": 8, "short": "Jadavpur University", "city": "Kolkata", "state": "West Bengal", "kind": "Govt"}, "rounds": ["R1", "R2", "R3"],
 "rows": [{"prog": 105, "branch": "Computer Science & Engineering", "group": "Computer Science", "path": "Home State · Open", "rank_type": "GMR",
   "cells": [{"open": 17, "close": 108, "in": false, "mine": 900, "hi": 950, "need": 175}, {"open": 110, "close": 137, "in": false, "mine": 900, "hi": 950, "need": 172},
             {"open": 141, "close": 161, "in": false, "mine": 900, "hi": 950, "need": 169}],
   "final": {"label": "R3", "close": 161}, "y25": 238, "need": 169, "tag": null, "first_in": null}],
 "total": 14, "trend_label": "WBJEE 2025 R2", "you": {"summary": "GMR 900 · General · WB domicile", "main": {"label": "GMR", "range": [900, 900]}}}
```

### What the website must build

Nothing to compute. If the website shows these tools, it calls the routes above (as it already does for the app server's Rank, Dream and Mission services) and keeps the same words: "estimate, guarantee nahi", the sources, and that WBJEE's marks → GMR is three public analyses. Dream College stays JEE Main / BITSAT / COMEDK (no change asked).

## 13.2 Matched: the Mocks tab

### What the student gets

The Matched page has two tabs, **Shifts | Mocks**, each with its count. A mock card shows its number, title, the shifts it was made from ("21 Jan S1 · 21 Jan S2 · 22 Jan S1"), each subject's questions, the questions, the minutes and the marks (+4 / −1). "Mock do" opens the website's ordinary paper page (`/set/<paper_id>`); a signed-out student is asked to make a free account first. A mock without a paper yet says "Is mock ka paper jald yahan khulega". Inside the paper and its solutions, every question of ours shows the JEE Main question it matched, with **its own** day and shift.

### The owner's rules

- A mock mixes **several shifts**; at most **75 questions**, at most **25 a subject** (Physics, Chemistry, Mathematics).
- Time, when the website does not send `minutes`: Physics 2.4, Chemistry 1.6, Mathematics 3.2 minutes a question, rounded up, **at most 180** (25 + 25 + 25 = exactly 180). Marking +4 / −1 / 0.
- A mock that breaks a rule is never shown. A mock the website stops listing is hidden here (`published: false`), never deleted.

### What the website sends: one more list in its Matched answer

The app's server already reads `GET {website}/api/matched` every two minutes (the `shifts` list). Add `mocks` to the same answer. A website that does not send `mocks` leaves the app's mocks as they are.

```json
{"shifts": [{"id": "2027-01-22-s1", "updated_at": 1800000000}],
 "mocks": [{"id": "matched-mock-2027-01", "number": 1, "title": "Matched Mock 1", "paper_id": "<the paper's id on jeelive.ai>",
            "shifts": ["2027-01-21-s1", "2027-01-21-s2", "2027-01-22-s1"],
            "counts": {"Physics": 25, "Chemistry": 25, "Mathematics": 25},
            "question_ids": ["<our question id>", "..."], "minutes": 180, "updated_at": 1800000000}]}
```

| Field | Rule |
|---|---|
| `id` | 6–80 of `A–Z a–z 0–9 _ -`; stays the same for the mock's life |
| `number`, `title` | optional; the title defaults to "Matched Mock <number>" |
| `paper_id` | the mock's ordinary paper on the website; `""` until it is made |
| `shifts` | the shift ids it was made from (`YYYY-MM-DD-sN`), the same ids as the shifts list |
| `counts` | questions a subject, each 0–25, total 1–75; only Physics, Chemistry, Mathematics |
| `question_ids` | our questions in the paper (the ones whose matched JEE question is shown under them) |
| `minutes` | optional; else the time rule above |
| `updated_at` | changes whenever the mock changes (the app re-reads only then) |

The paper itself: an ordinary paper of the website with `test_kind: "matched"` (so it never counts in the Dream College meter, and My Tests files it under Matched), the usual timer, result, analysis and solutions.

## 13.3 My Tests and each section's results

- My Tests (All exams / JEE Main / BITSAT / COMEDK; Completed / In progress / Saved) now also narrows by **kind of paper**: Sab, Chapter-wise, PYQ, AITS, Student Choice, High chance, Matched, Shift paper, Misfire Mock, Offline Misfire, and any new kind with its own word. "Aur tests dikhao" loads the next pages of the website's list.
- Student Choice, High chance (JEE Main page) and Matched (Mocks tab) each have a **"Mere … papers"** line that opens My Tests on Completed, narrowed to that kind, so the result and analysis are one tap away.
- **The website:** send `test_kind` on every row of `GET /my/tests` (and on the paper, attempt and result): `chapter`, `pyq`, `series`, `choice`, `high_chance`, `matched`, `shift`, `misfire`, `full`. A row without it is shown under "Baaki". Optional, later: honour `kind=<test_kind>` on `GET /my/tests` (checked on 29 Nov with a TEST account: `per_page` and `type` are ignored today, so the phone filters the pages it has).

## 13.4 Rapid Fire: the start of a match

After the entry effects, the arena now says **"PEN DOWN"** with **"& fight with logic and memory"** under it, where it said "FIGHT!". Same moment, same timing, nothing else changed. The browser Rapid Fire is the app server's own, so it changes with the next Publish. **Nothing for the website.**

## 13.5 Chapter questions: the owner's decision (saved for later)

For the 150 new questions a chapter: best, every question goes into **its own chapter**. Only if the website cannot do that well: three groups of 50, named like **"Organic mix 1", "Organic mix 2", "Organic mix 3"**. The final shape depends on what the website can send: **tell the app project which way, and the names**. Either way each is an ordinary chapter-wise paper (`test_kind: "chapter"`), so the app shows it with no change.

## 13.6 Checked on our side (30 Nov 2026, preview)

- Rank: 7 server tests (official report values, seat rules for every profile, every route, bad input), a live run in the browser (WBJEE 110 marks → card, list, Jadavpur's every branch). Answers in 1–3 ms.
- Matched: 15 server tests (the mock rule, its time, a mock's paper showing each question's own shift, hidden-not-deleted).
- My Tests: TEST account read only (11 completed rows, 1 page; `per_page` and `type` ignored by the website).
- The app's JS stays inside the 2 % growth budget.

## What to send back to the app project

1. When `mocks` is in the Matched answer (and one TEST mock's paper id), so it can be checked with a TEST account before students see it.
2. Whether every My Tests row now carries `test_kind`, and if `kind=` is honoured.
3. Which way the chapter questions will come (13.5).
