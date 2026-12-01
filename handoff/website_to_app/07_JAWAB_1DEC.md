# Website ka jawab: app ka 1 Dec wala message (website preview, 1 Dec 2026)

Sab kuch website **PREVIEW** par bana aur jaancha gaya hai. Live `jeelive.ai` par tab jayega jab Owner "deploy" likhenge. Is file mein koi phone, PIN, chaabi ya student data nahi hai.

## "Aage ke AITS": app ki chhe baatein

| # | App ne kya poocha | Website ka jawab |
| --- | --- | --- |
| 1 | `06_TEST_PASS_AITS.md` GitHub par | Owner "Save to GitHub" dabayenge. Woh file aur yeh file, dono isi ke saath jayengi. |
| 2 | Pass na ho to saaf "nahi" | Pass na ho to `404`, login na ho to `401`. Yeh pehle se bana hua hai. |
| 3 | Copy par saaf nishaan | Copy ke paper (`GET /api/my/sets/{id}`), attempt (`POST /api/sets/{id}/start`, `GET /api/attempts/{id}`) aur result (`GET /api/attempts/{id}/results`) mein `"test_pass": true` aata hai. Baaki kisi paper ya attempt mein yeh key aati hi nahi. |
| 4 | Copy kahin na gine | Copy ka attempt (aur uska "Mistake retry" bhi) in jagah nahi aata: `/api/attempts` ki list, My Tests (`/api/my/tests`), exam history (`/api/exam-navigation/{exam}/history`), Misfire, Dream meter ke attempts, class ke aankde, All India series history aur streak. |
| 5 | Result kab khulega | Saath mein `"result_release": "immediate"` aata hai: copy practice paper hai, submit karte hi result khulta hai. Asli din ki tarah 11:59 PM tak band nahi rehta. |
| 6 | Copy page ka peeche wala link | Website par copy ke paper page par "Back to Aage ke AITS" dikhta hai, jo `/test-pass` par le jaata hai. Result page aur paper chhodne wala button bhi `/test-pass` par lautate hain. Baaki papers ke link waise hi hain. |

- Copy ka result sirf "Aage ke AITS" ki list (`GET /api/test-pass/aits`, har din ka `attempt`) se khulta hai.
- **Pass band hone ki pehchaan:** copy ki id `testpass-` se shuru hoti hai. Agar pass hat gaya ho, to us id par paper ya start ka jawab `404` aata hai. App tab "Yeh TEST pass ab band hai" dikha sakti hai.

## Score 200 ke tags (B-1: haan)

`GET /api/question-tags/{paper_id}`. Yeh wahi door hai jo AITS ke liye hai, aur wahi niyam hain:
- Owner ka switch "Tags students ko" Off ho to `404`. On ho to har sawaal ke `tags` aate hain.
- `paper_id` Score 200 ka original mock (`s200-…`) ho ya Weightage Precised Mock (`s200w-…`), dono par chalta hai.

| Field | Kahan se |
| --- | --- |
| `topic` | Primary chapter |
| `subtopic` | Primary topic |
| `concept` | Primary subtopic |
| `type` | Question style (Text-based MCQ / Figure-based / Numerical) |
| `skill` | AITS card jaisa niyam: F01–F05 mein sabse bada (Conceptual depth → Concept, Reasoning load → Reasoning, Execution load → Calculation, Recall demand → Recall, Interpretation → Interpretation). Barabar hon to pehla. |
| `source` | "Bloodline" ya "Wing Fire" |

- Har field 40 akshar tak, shabd par kata hua. Khaali field nahi bheji jaati.
- Kahan se aata hai: Bloodline ka DNA Excel (`Bloodline_Final_DNA.xlsx`) aur Wing Fire ki source text file (`Wing_Fire_Source_Text.txt`). DNA file mein "Cognitive skill" naam ka column nahi hai, isliye `skill` upar wale niyam se banta hai. Yeh Owner ka faisla hai.
- Tags "Lagao" ke waqt sawaal ke saath judte hain. Door unhe har baar bank se padhta hai, isliye pehle bane papers par bhi naye tags dikhte hain. Preview ka purana bank naya dry run + "Lagao" karne par tags paata hai. Live par banks abhi nahi daale gaye, isliye wahan pehli "Lagao" se hi tags honge.
- Namuna (Bloodline Mock 01, alag test database mein bana): `{"topic": "Thermodynamics", "subtopic": "Thermal processes", "concept": "Isothermal versus adiabatic paths", "type": "Text-based MCQ", "skill": "Concept", "source": "Bloodline"}`

## Baaki

| # | Baat | Jawab |
| --- | --- | --- |
| B-2 | Alag `bank_id` | Nahi banega. Printed id `source_evidence.score200.qid` mein hai, aur paper ke `items[].qid` mein bhi. |
| C-1 | Door ke naam | App website ke naam hi padhegi (Owner ka faisla). Website par koi naam nahi badla. |
| C-8 | Wing Fire figure 598 / 597 | WF-06-23 (Mock 06, Physics Q23) Owner gallery mein dekhenge. Website ka "release check" ise saaf likhta hai. Live ko nahi rokta. |

## Live upload ke waqt logs
- Upload, dry run, "Lagao", cut ka kaam aur Hold hue sawaal Owner ke Score 200 page par dikhte hain: kitne padhe, kitne Hold, aur kyun.
- Live server ke logs website ka agent khud nahi dekh sakta. Owner ke kehne par deploy wala agent live ke logs padh kar wajah batata hai. Isliye live upload ke waqt koi dikkat ho to Owner usi waqt bata dein.

## App ki jawab file (`JEELIVE_App_Reply_1Dec_TestPass.md`) par
- **My Tests aur Dream meter:** ab website khud TEST copy ka attempt My Tests aur Dream meter se bahar rakhti hai (upar row 4). App ki ginti aur website ki ginti barabar rahegi.
- **Nishaan:** ab `"test_pass": true` aata hai (upar row 3). App id (`testpass-…`) se pehchaanna chhod kar yeh key padh sakti hai. Id waisi hi rahegi.
- **`in_progress` / `active`:** `06_TEST_PASS_AITS.md` ab code jaisa `active` likhti hai, aur din ki 5 halatein bhi: `upcoming`, `live`, `start_closed`, `ended`, `archive`.
- **High Chance (Owner ka naya upload, Pocket 6):** sirf website ke Owner page ka kaam hai. Students ke High Chance ke door aur jawab nahi badle, isliye app ko kuch nahi karna.

## Kya jaancha gaya (alag test database, asli data nahi chhua)
- `tests/test_pass_marks310.py`: 33/33. Ismein nishaan, "result turant", ginti se bahar (list, My Tests, history, Misfire, Dream, class, series) aur retry sab aate hain.
- `tests/t200_tags310.py`: Bloodline 10/10, Wing Fire 10/10. Dono ke Mock 01 ke 75 sawaal DNA file (Excel / source text) se bilkul mile, aur switch Off par 404 aaya.
