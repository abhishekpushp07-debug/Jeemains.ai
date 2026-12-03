# NEET Life guide (made from JEELIVE.AI, 2026-12-01; screens finished 2026-12-03)

**Owner ke liye (Hinglish):** Yeh folder NEET Life banane wale agent ke liye poora naqsha hai. Isme JEELIVE ki har screen ka
screenshot (phone + laptop), har zaroori click ka step, har pocket ka kaam, aur NEET ke liye kya rakhna / badalna / hatana hai, sab likha hai.
NEET Life alag job (Fork) mein banega; JEELIVE (jeelive.ai) ko chhuna nahi hai.

**For the agent building NEET Life:** read in this order. Do not skip; every file answers questions you will otherwise guess.

| # | File | What it gives you |
|---|---|---|
| 0 | `00_FIRST_DAY.md` | Fork, database, GitHub and deployment rules. **Deploy = "new deployment", never "Replace"** |
| 1 | `01_PLATFORM_MAP.md` | Every pocket of JEELIVE: what it does, its route(s), backend module(s), front-end file(s), and the NEET action (KEEP / CHANGE / REMOVE / NEW) |
| 2 | `02_NEET_RULES.md` | NEET UG facts the code must follow (pattern, subjects, marking, no shifts, no numericals) and where JEE facts are hard-coded |
| 3 | `03_SCREENS.md` | The screen atlas: every screenshot, by world and page, phone and laptop, with its URL. Pictures are in `screens/` |
| 4 | `04_CLICK_FLOWS.md` | Step-by-step flows with a picture after every click: a paper from Start to result, the upload machine, writing a mock by hand |
| 5 | `05_SUPER_ADMIN.md` | Every Super Admin page and how the owner uses it |
| 6 | `06_ANDROID_APP_NEET.md` | Guide for the app team (separate job, branch `App`): which website contracts the NEET app needs |
| 7 | `07_THEME.md` | NEET Life colours (baby pink + blood red) and how to repaint the website; three Home colour designs |

How the screenshots were made: `backend/tests/screens316.py` (TEST-ONLY) ran the real JEELIVE front end against isolated test
databases ("worlds") filled with fake students and sample papers. No real student data appears anywhere. Some sample papers use
placeholder questions ("TEST Physics 1 question 1: what is 0+1?"); the layout is real, the content is not.

What is in `screens/`: **593 pictures** (phone 390 px and laptop 1440 px; the same number = the same page on both) in 13 worlds.
Of the app's 66 routes, 56 have pictures; the other 10 are old addresses that only redirect, or pages with no sample data yet.
The list and the reason for each is at the end of `03_SCREENS.md`. `screens/manifest.jsonl` has one line per picture;
`make_index.py` rebuilds 03 and 04 from it. Owner's own Android/iPhone/real Play Store behaviour was not photographed (browser only).

Skills to load in the NEET Life job: `/app/memory/skills/HERE.md` (always on: lean-context).
