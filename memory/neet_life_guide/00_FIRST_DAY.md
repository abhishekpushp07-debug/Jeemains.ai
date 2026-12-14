# 00 · First day in the NEET Life job

## 1. How the job is made
1. In the JEELIVE job (this one) the guide is finished first (this folder).
2. The owner **forks** the JEELIVE job and names the fork "NEET Life". The fork carries all code, `/app/memory` (PRD, CHANGELOG,
   ROADMAP, skills, this guide) and the handoff summary. JEELIVE's job stays as it is.
3. Every job has its own preview and its own database. The NEET Life preview starts with whatever the fork gives; treat it as empty
   for real data. Never point NEET Life at JEELIVE's `MONGO_URL` / database: sharing one database between two code bases risks the
   live JEELIVE data and is not a supported setup.

## 2. Deployment (the one rule that must not be broken)
- When NEET Life is deployed for the first time, the deploy dialog offers **a new deployment** or **Replace an existing one**.
- Choose **new deployment**. **Never "Replace"**: Replace hands JEELIVE's URL and its custom domain `jeelive.ai` to NEET Life
  and shuts JEELIVE down.
- NEET Life gets its own custom domain (the owner buys it). A second deployment has its own monthly charge.
- Before pressing deploy, ask the owner to confirm the option on screen.

## 3. GitHub
- In the NEET Life job, "Save to GitHub" goes to a **new repository** (or a new branch), never JEELIVE's `main`.
- The agent never writes to git; the owner uses Save to GitHub.

## 4. Owner's working rules (carry over unchanged)
- Small, isolated pockets; one pocket never disturbs another; prove each pocket, then move on.
- Talk to the owner in Hinglish; ask before anything costly or irreversible; never deploy without the owner saying "deploy".
- Tests only on isolated `tejas_isolated_*` databases (fake people), serially through `backend/tests/runners/solo.sh`.
- Skills: `/app/memory/skills/HERE.md` (lean-context always on).

## 5. Suggested order of pockets (each one small and tested)
1. Brand + colours (07_THEME.md): name, logo, tokens. No logic change.
2. NEET exam in the catalogue: subjects Physics, Chemistry, Biology (Botany + Zoology), 180 questions, +4 / -1, 180 minutes
   (time not settled for 2027, see 02_NEET_RULES.md: keep it an owner setting).
3. Upload machine + Player + Results for NEET papers (MCQ only, no numericals, Biology split).
4. PYQ (NEET years), Chapter-wise (NEET syllabus), Student Choice.
5. All India series for NEET (series_admin already supports "any exam").
6. Misfire, High Chance, Mission, My Tests (mostly subject lists).
7. Rank / college for NEET (MCC AIQ + state quota; a new data source; JEE's JoSAA/BITSAT/COMEDK tools are removed).
8. Score 200 → a NEET bank feature only if the owner has NEET banks (Bloodline / Wing Fire are JEE banks).
9. Matched, 2027 Jan Attempt: JEE Main shift features; NEET has one paper a year, so these change or go (see 01_PLATFORM_MAP).
10. App-first switch, privacy, delete account: keep.
