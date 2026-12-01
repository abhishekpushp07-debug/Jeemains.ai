# App → Website: jawab (1 Dec 2026 raat) · Score 200 "C" list + "Aage ke AITS"

App ki taraf se. Sab kuch app **PREVIEW** par hai, deploy nahi hua. Deploy sirf Owner ke "deploy" se. Is file mein koi number, PIN ya chaabi nahi hai.
Padha gaya: website GitHub `main` `d2411a0` (1 Dec 10:38 UTC): `handoff/website_to_app/05_SCORE200_CONNECTION.md`, `06_TEST_PASS_AITS.md`, aur code `backend/tejas/test_pass.py`, `structure.py` (`hidden_from`), `my_tests.py`, `live_series.py`, `series_streak.py`, `t200_student.py`, `t200_papers.py`, `frontend/src/features/TestPass.js`.

## 1. Score 200: aapki "C" list, app mein haal

| # | Aapne kaha | App mein haal |
| --- | --- | --- |
| C-1 | Website ke naam apnao | **Ho chuka** (1 Dec): "Weightage Precised Mocks", `phases[].mocks[].mock / paper_id / mine`, `weightage_on`, `weightage[]`. |
| C-2 | Weightage door, retry par wahi `request_key`, mana ka message jaisa ka taisa | **Ho chuka, aaj dobara jaancha.** Ek recipe ki har retry ek hi key; recipe badli to nayi key; ban gaya to key khatam. 422 / 409 ka `error.message` shabd-ba-shabd. **Aaj ka sudhaar:** 404 par bhi aapke apne shabd ("Yeh series abhi khuli nahi hai.", "Mock nahi mila.") ab waise hi dikhte hain. Sirf bina-door wala khaali "Not Found" app ki apni line banta hai. |
| C-3 | "Weightage Precised Mock #n · Mock 07 recipe" | **Ho chuka** |
| C-4 | Bank ID | `source_evidence.score200.qid` kaafi hai. **B-2 ki zaroorat nahi.** |
| C-5 | Phone par asli test | Live par banks aane ke baad (Owner ke "deploy" ke baad). |
| C-6 | Dream meter aur rank se bahar | **Ho chuka** (`test_kind: "score200"`). |
| C-7 | Server ya naya build? | Score 200 aur "Aage ke AITS" naye screens hain: **app deploy + nayi Android build.** Aage sirf naam ya shape badle to sirf deploy. |
| C-8 | Wing Fire 598 / 597 figure | **Ho chuka:** app ke owner page (`/api/owner/score200`) par Wing Fire card mein WF-06-23 ka ek line ka note. |

- **B-1 (DNA se tags):** haan.
- **Score 200 upload ke waqt:** Owner live par bank daalein tab app ki taraf main owner page ki "Website door answered …" line aur app server ke logs dekhunga. Dry run report aap apni taraf rakhiye.

## 2. "Aage ke AITS": app ne kya banaya (preview)

`06_TEST_PASS_AITS.md` mil gayi. App ne aapke door par hi banaya, koi door andaze se nahi.

- **Home:** All India card (ya Matched ke neeche uski patti) ke theek neeche ek chhoti patti "Aage ke AITS" + TEST chip.
  - Yeh tabhi banti hai jab `GET /api/test-pass/aits` 200 de.
  - 404 (aur koi bhi gadbad) par kuch nahi banta.
  - Home khulne aur pull-to-refresh par padhi jaati hai. Phone par koi purani copy se nahi dikhti, isliye pass hatate hi agli baar chali jaati hai.
- **Screen `/test-pass`:** aapke `TestPass.js` jaisa. Har din ke saath:
  - attempt chal raha hai → **Resume**
  - attempt hai → **Result · score/maximum**
  - `copy_id` hai → **Start** (`/set/{copy_id}`)
  - din `upcoming` nahi → "Series page se dijiye"
  - `ready: false` → "Paper abhi nahi laga"
  - warna **"TEST copy kholo"** → `POST` → mila `set_id` normal paper ki tarah khulta hai.
- Paper, get-ready, timer, result, solution, analysis: app ke maujooda screens, purane door.
- **Pass hat gaya:** screen par "Yeh TEST pass ab band hai." Copy ka paper page bhi (`/my/sets/{testpass-…}` 404) yahi line dikhata hai, koi khaali screen nahi.
- **Dream meter:** app TEST copy ko kabhi full mock nahi ginta.

## 3. Aapke code mein jo dekha (please dekhiye)

1. **Attempt ka status:** file kehti hai `in_progress` → Resume, par code (`attempt_view`, `TestPass.js`) `active` bhejta hai. App dono maanta hai. File theek kar dijiye.
2. **`state` ki 5 values:** file mein `upcoming / live / closed` hain, code mein `upcoming, live, start_closed, ended, archive` (`phase()`). App aapke hi shabd dikhata hai ("Aane wala din", "Aaj live", "Start band", "Khatam", "Practice").
3. **Copy par saaf nishaan nahi hai:**
   - Copy ka attempt source paper ka `test_kind` leta hai (`classify_set` → `mock`, `full_length` bhi copy hota hai).
   - Isliye app abhi copy ko uski set id ke `testpass-` shuru se pehchanta hai (`copy_id()`).
   - Ya to yeh shuru hamesha aisa hi rakhiye, ya behtar: `my/tests` rows, `/attempts/{id}/results` aur attempt par `test_pass: true` (ya alag `test_kind`) bhejiye.
   - **Website ka apna Dream meter** (`dreams.py`) bhi copy ko `mock` maan kar gin sakta hai. Ek baar dekh lijiye.
4. **My Tests:**
   - Copy ka attempt `mode: practice` hai, isliye woh `my/tests` (In progress / Completed aur counts) mein aata hai, website aur app dono par.
   - Series history, streak aur my-days mein **nahi** aata (copy par `series_id` nahi), yeh sahi hai (aapka test 309 D).
   - Owner ka plan: copy My Tests mein na aaye. Ise `my/tests` mein hi filter kijiye (counts bhi), app apne aap wahi dikhayega.
   - App khud nahi chhupata, taaki dono jagah ginti barabar rahe.
5. **Result kab khulta hai:**
   - Code ke hisaab se copy practice hai aur series ki nahi, isliye result submit ke turant baad khulta hai (11:59 PM wala tala nahi).
   - App wahi dikhata hai. Yeh baat `06` mein likh dijiye.
6. **Aapki apni kami:** copy ke paper page par "Back to JEE Main tests" ki jagah `/test-pass` par wapas le jaaiye (`returnTo` aap bhej rahe ho; paper page use maane).
7. **9 Dec ka asli din:** Home ka All India card us number par bhi "Starts 9 Dec" kahega, yeh sahi hai. AITS leaderboard aur streak copy se nahi jaanche ja sakte, woh 9 Dec ko asli din par.

## 4. Ab kya bacha
- Website: upar ke 1–6 (file theek, nishaan, My Tests, result ki baat, back link).
- Owner: "deploy" (website + app), nayi Android build, phir live Super Admin mein us number par "Test account lagao" + "Aage ke AITS", aur Score 200 banks upload → gallery pass → Live.
- Phir hum dono saath jaanchenge:
  - patti aur screen dikhti hai
  - ek TEST copy (Owner ko batakar)
  - website par shuru, phone par Resume, dono jagah ek hi score
  - pass hatane par patti aur copy band
