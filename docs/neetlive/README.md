# NeetLive.ai: the build guide

**Start here.** This folder is the whole handover for building **NeetLive.ai**: the JeeLive.ai machine, copied in full and changed only where NEET differs. The code is the JeeLive GitHub repository. This guide doesn't repeat the code. It gives you:
- a map of the machine,
- what each part is for,
- what must change for NEET (and what must not),
- the gates you pass one at a time,
- what the finished NeetLive must be.

Written 9 Dec 2026 by the agent that built JeeLive, for the agent that builds NeetLive and for the owner.

---

## The owner's words (the brief)

> "I want the same machine for NeetLive also, but obviously not replacing JeeLive. Same infrastructure, 100% same, everything same, all the mechanisms same. Just the content will be different. Super admin will upload it from the start. ... the colour will be different."
>
> "make sure the super admin is as powerful as yours not a bit less in any of the feature or look."
>
> "theme should be baby pink and royal blue as main 2 colours. With orange and royal red as needed."
>
> "just make a proper map, make a proper understanding, make the proper gates, and make what the resultant should be."

## The one decision behind everything

**NeetLive is a separate project, built from a full copy of the JeeLive code.**

It has its own:
- database,
- domain,
- keys,
- picture storage,
- publish button,
- Android app connection.

It never reads or writes anything of JeeLive's. JeeLive is live with students in the middle of its All India Test Series, so nothing done for NeetLive may touch it.

## Reading order

| # | File | What it gives you |
|---|---|---|
| 1 | [01_RESULT.md](01_RESULT.md) | What NeetLive must be when it is done (the definition of done) |
| 2 | [02_MACHINE_MAP.md](02_MACHINE_MAP.md) | How the JeeLive machine works, part by part, flow by flow |
| 3 | [03_SUPER_ADMIN.md](03_SUPER_ADMIN.md) | Every Super Admin screen, with its picture and its parity check |
| 4 | [04_STUDENT_SIDE.md](04_STUDENT_SIDE.md) | Every student screen, with its picture and what NEET changes |
| 5 | [05_JEE_TO_NEET.md](05_JEE_TO_NEET.md) | Every JEE fact the machine holds and its NEET answer |
| 6 | [06_BRAND.md](06_BRAND.md) | Logo, colours (baby pink, royal blue, orange, royal red), tokens, contrast proofs |
| 7 | [07_GATES.md](07_GATES.md) | The build, as 13 gates. Each has an entry rule, the work, the proof and the owner's check |
| 8 | [08_SAFETY.md](08_SAFETY.md) | Golden rules, separation from JeeLive, keys, tests, deploy rules |
| 9 | [09_APP_AND_SYNC.md](09_APP_AND_SYNC.md) | The Android app side: what the website gives it and what the app team must make |
| 10 | [10_KEEPING_IN_STEP.md](10_KEEPING_IN_STEP.md) | Two sites, one machine: how a fix in one reaches the other |
| 11 | [11_APP_AGENT_ASK.md](11_APP_AGENT_ASK.md) | The message for the JeeLive app agent: everything NeetLive needs from the app side, with a done check for each |
| A | [appendix/](appendix/) | Generated maps: every JEE word by file (A1), every module (A2), every route (A3), every collection (A4), every screen file (A5), every test (A6) |

`appendix/` is made by `tools/make_inventory.py`. Run it in the NeetLive copy after every gate:
```
python3 docs/neetlive/tools/make_inventory.py
```
A1 shrinks as the JEE words are replaced. A row still there after its gate is unfinished work.

`screens/` holds pictures of the JeeLive screens as they are today. They were taken from a disposable copy of the preview's content, so no real student is in any picture. `brand/` holds the NeetLive logo files and the colour board.

**The whole guide as one book:** `NeetLive_Build_Guide.pdf` (A4, in the NeetLive colours, for reading on a phone or sharing) and `NeetLive_Build_Guide.html`. Both are made from these Markdown files by `tools/make_book.py`; the Markdown files are the source, so edit them and re-run it.

## The gates at a glance (full detail in 07_GATES.md)

| Gate | Name | Done when |
|---|---|---|
| G0 | The copy boots | NeetLive project runs the unchanged JeeLive code on an empty database of its own; the test suites pass |
| G1 | Cut every cord | No key, address, bucket, cache prefix, cron or link of JeeLive is left; proven by a search and by a run |
| G2 | Brand | Logo + baby pink / royal blue (orange, royal red accents) everywhere, light and dark, 340 / 390 / laptop; owner approves |
| G3 | The exam | NEET UG is the exam: subjects, 180 MCQ, 180 min, +4 / -1, sections; JEE, BITSAT, COMEDK gone from every student path |
| G4 | Content in | Super Admin uploads the first NEET PDF; it is cut, checked, previewed and goes Live; pictures proven |
| G5 | Student core | Sign-up, Home, exam hub, a full 180-question paper, result, analysis, PDF report, My Tests, Profile |
| G6 | AITS for NEET | "All India NEET Test Series": daily paper, live window, leaderboard, streak, share, rank journey |
| G7 | Practice engines | Chapter-wise, Student Choice, Misfire + Misfire Mock, High Chance, Score 200 (NEET name), Solution button, Level aur Tags |
| G8 | Matched for NEET | Packs, Yaad cards, reading (owner pays), matching of the real NEET paper, publication, Off by default |
| G9 | Rank + app | NEET rank and college data on the app server; the website's app connection with NeetLive's own key |
| G10 | Search | NEET PYQ pages, Guides, sitemap, IndexNow, Search Console, robots; no JEE words left |
| G11 | Ready for 1 lakh | Capacity check, cache, storage, crons, integrity, Final check screen all green |
| G12 | Launch | Owner writes `deploy`; read-only production check; JeeLive untouched (checked) |

## The first message to give the new agent

> Read `docs/neetlive/README.md` and every file it lists, in order, before you plan or code. You are building NeetLive.ai from this exact copy of JeeLive.ai. Same machine, NEET content, new brand. Work gate by gate (07_GATES.md). Never start a gate before the last one is proven. Never touch JeeLive: no JeeLive key, database, bucket or address may be used. Keep every owner switch Off where JeeLive keeps it Off. Keep the Super Admin as powerful as JeeLive's. Not one screen, control or state less (03_SUPER_ADMIN.md). Show me the screens at each gate that says "owner checks".

## What this guide deliberately leaves out

- **Code:** the repository is the code. When a page here names a module, open it; its own first lines explain it, and A2 lists them all.
- **Facts only the owner can give:**
  - the NeetLive domain and its DNS,
  - the Play Store app,
  - the owner's NEET content (PDFs, answer keys, tags workbooks),
  - prices or plans,
  - the names the owner wants for NEET products (the NEET name for "Score 200").

  Each place that needs one is marked **OWNER DECIDES**.
- **NEET facts that change by year:** paper pattern, syllabus, cut-offs. Each is marked **CHECK THE YEAR'S BULLETIN**, with what the NEET UG 2026 bulletin says today.
