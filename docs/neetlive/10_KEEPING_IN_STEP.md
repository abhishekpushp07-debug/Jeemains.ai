# 10. Two sites, one machine: keeping JeeLive and NeetLive in step

After the copy, there are two projects. Each will get fixes and new features. Left alone, they drift apart: a fix made in one is missing in the other, and in a year they are two different machines that both have to be understood. This page keeps them one machine.

## 1. Machine and content: the line between them

| Machine (the same in both) | Content and brand (different in each) |
|---|---|
| Scoring, ledger, corrections | The exam's facts (`BUILTIN`, `EXAM_RULES`, section records) |
| Answers, autosave, receipts, the player's behaviour | The exam pack (`exam_packs/<exam>.json`) |
| PDF Engine, cutting, picture proof, storage | The papers, chapters, solutions, banks (uploaded by the owner) |
| Jobs, crons, cache, budgets, contracts | The series' dates, titles, paths |
| Analysis rules and builder | Words on screens (exam names, subject names, product names) |
| Matched engine, Yaad cards, grades | Colour tokens and the logo |
| Super Admin screens and switches | Configuration values (addresses, keys) |
| Security: sessions, rate limits, sandbox | The app server's rank and college data |

**The rule:** machine changes are written so they work for any exam. Content lives in data, configuration or tokens. Then a machine fix can move between the projects unchanged.

## 2. How to write code that stays portable

- **No exam name in machine code.** Use the exam record (`exam`, `slug`, `subjects`) or the pack. When a JEE fact is found written into machine code, move it into the exam record or pack in the project where it was found, and record it so the other project does the same.
- **No colour in screen files.** Tokens only (06_BRAND.md §5).
- **No address in code.** Configuration only, with the same names in both projects (08_SAFETY.md §2).
- **Keep file names, route paths and test ids the same** where the meaning is the same. A route that only differs by exam (`/series/all-india-jee` and `/series/all-india-neet`) is a constant in one place.
- **Hide, don't delete.** A JEE-only feature in NeetLive (the numerical answer box, BITSAT's hub) is not seeded and not routed, but its code stays, so a machine fix to the same file still applies cleanly. Delete only when the owner agrees, after NeetLive is stable.

## 3. Moving a fix from one project to the other

1. **Every machine change is written down** in the project's change log (`memory/CHANGELOG.md`): the date, the files, what changed, why, and the test that proves it. Mark it **MACHINE** (should go to the other project) or **LOCAL** (content, brand, or this exam only).
2. **The other project's agent reads the MACHINE entries** it hasn't taken yet (keep a line "Taken from JeeLive up to <date>" in NeetLive's memory, and the reverse in JeeLive's).
3. It applies each one by reading the change, not by copying files blindly (the files may differ in content lines), and runs the same test.
4. If a fix can't apply cleanly, that's a sign machine code has drifted. Fix the drift first (move the difference into data or tokens), then apply.

The repository can help: both projects can be in GitHub, and a machine change can be compared file by file. **The platform's own GitHub and copying features are a platform question: ask Emergent support for the current way.**

## 4. What should never be shared

- The database, the storage bucket, the Redis database, the app server, the keys, the domain.
- Students and their data: a NEET student and a JEE student are different accounts, even with the same phone. If the owner later wants one login for both, that is a new project of its own (a shared sign-in service), not a shortcut through either database.
- Test records: each project's tests clean their own.

## 5. A yearly check

Once a year (after the NEET exam, when the bulletin of the next year is out):
- Re-run `tools/make_inventory.py` in both projects. In NeetLive, A1 should show no new JEE words on student paths. In JeeLive, it is the map of JEE facts.
- Compare the two projects' MACHINE logs: anything taken by one and not the other is listed and decided.
- Check the NEET facts in 05 against the new bulletin (pattern, marking, syllabus, dates) and update the exam record and pack.
