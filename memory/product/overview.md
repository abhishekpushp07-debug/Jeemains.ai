# Requirements: NeetLive.ai

Source of truth for the machine: `/app/docs/neetlive/` (README, 01–10, appendix A1–A6, brand/, screens/). This file records what the owner confirmed and the 100-phase plan built from that guide. Where this file and the guide differ, this file wins (it holds the owner's later answers).

## Core Value
NeetLive.ai is JeeLive.ai for NEET UG: the same proven machine (Super Admin, PDF Engine, player, frozen scoring, analysis, All India series, practice engines, Matched), carrying NEET content the owner uploads himself, in the NeetLive brand (baby pink + royal blue main, orange + royal red accents). It is built to serve a live All India mock to **10,000,000 students at the same time**, and makes a capacity claim only on measured evidence. It never touches JeeLive.

## Personas & Roles
| Persona | Who | Can |
|---|---|---|
| Owner (Super Admin) | The owner, staff email + password at `/owner-login` | Everything in Super Admin: content, Live/Off states, switches, students, team, paid AI on press, Final check |
| Reviewer (Team) | Staff given review access | Review screens only: held mocks, question reports, solution checks |
| Student | NEET UG aspirant, phone + 4-digit PIN | Take papers, series, practice engines, results, analysis, share; never sees another student's phone |
| Test account | A student marked "Test account" by the owner | As a student, but left out of leaderboards, ranks and CEO counts; may get "Aage ke AITS" |
| Witcircle team (outside) | Rebrands the JeeLive app into Witcircle: one app for JEE (from JeeLive) and NEET (from NeetLive); hosts Rank and Rapid Fire | Receives every NEET content and test feed from NeetLive; supplies Rank and Rapid Fire back (G9) |

## Owner's diamond rules (they stand above every phase)
1. Plan in depth. 2. Never stop to ask; a question waits for the owner's visit, work moves on. 3. Phases of small, perfect, isolated pockets: work in one pocket never disturbs another pocket or phase. 4. A blocked pocket goes to the pending list; work continues with the next pocket/phase. 5. Best-in-industry quality: ultra fast, ultra efficient, ultra capable, most aesthetic. 6. The agent takes every decision the owner need not take. 7. Test every phase rigorously. 8. Never deviate.
Plus the guide's golden rules (08_SAFETY.md §1): never touch JeeLive; owner decides money and exposure (paid AI on press, student switches start Off); nothing a student did is ever changed; no phone number shown; deletion last resort; the owner writes `deploy`; preview is not production.

## Owner decisions (confirmed 9 Dec 2026)
| Decision | Answer |
|---|---|
| NEET name of "Score 200" | **Score 650** |
| Chapter-wise minutes per question | **Physics 1.4, Chemistry 1.0, Botany 0.8, Zoology 0.8** |
| Content | **Owner uploads it himself in Super Admin** when the upload phase is ready (PDFs, answer keys, tags Excel) |
| High Chance mock size | **Up to 180 questions, 45 per subject** |
| App name | **neetlive.ai** |
| Logo + strapline (owner, 9 Dec, later) | Owner sent 5 high-resolution logo pictures + 3 SVG sources and the strapline **"Crack NEET with Live Power"** → Phase 11.1 addendum (`phase11/addendum_11_1.md`), runs right after Phase 12. Pictures are the approved look; a vector ships only if it matches them. |
| Colour change (owner, 9 Dec, later) | **Baby pink is out.** "Lightest faded but glass look teal" replaces it everywhere (soft grounds, chips, dark active tab, featured-card glow) → Phase 16.1 addendum (`phase16/addendum_16_1.md`), after Phase 16. Glass (translucent + blur) only on header, bottom bar, featured cards, dialogs/sheets, toasts, with solid fallbacks; never on lists, the palette, tables or Super Admin tables (speed). Royal blue, orange, royal red, navy, green, violet and the logo unchanged. |
| Capacity target (owner, 9 Dec, later) | **10,000,000 students giving a test at the same time**, efficiently. Design target for every phase; only measured numbers are claimed |
| How to work (owner, 9 Dec, later) | **Do not ask the owner. Take every decision. Never stop.** A blocked pocket → next pocket; a blocked phase → next phase. Plan approved: "start." |
| App, Rank, Rapid Fire (owner, 9 Dec, later) | The NeetLive app is built later by the owner's app agent. The website builds **its whole side of the pipeline** (relays, contract, Rank / Dream / Mission / Rapid Fire doors, proven end to end against a fake app server in TEST mode); only the real app-server address, a new shared key (owner enters it in the secure secret screen) and the NEET rank / Rapid Fire data come later. App work should start after Phase 54 (G5 closed); both sides join at G9. |
| GitHub (owner, 9 Dec, later) | NeetLive is saved to branch **`neetlive`** in `Jeemains.ai` (first save 9 Dec, after Phase 7). Every later save goes to `neetlive`. Never to `main`, never "Force push", never merge `neetlive` ↔ `main` on GitHub. Save between phases, not mid-phase; the orchestrator gives the owner step-by-step instructions each time. |
| Pending (owner decides later; safe defaults until then) | domain + DNS, Play Store package/listing, series dates, tagline under the logo (default: none), SVG logo, Score 650 series names, own Supabase / Upstash / CDN / scaled MongoDB accounts, live-slot secret values, NEET rank/college data from the app team |

Pending items live in `/app/memory/neetlive/PENDING_OWNER.md`. None of them may stop work.

## Features
| id | Feature | Persona | Phase |
|---|---|---|---|
| F-1 | NeetLive is a separate project: own database, storage, cache, keys, domain; never reads or writes anything of JeeLive's | Owner | 1–10 |
| F-2 | The unchanged copy boots on its own empty database; every isolated suite and browser walk has a recorded baseline | Owner | 1–4 |
| F-37 | Keeping in step: NeetLive changelog with MACHINE / LOCAL marks; "Taken from JeeLive up to" line | Owner | 1–100 |
| F-38 | Pending-owner list kept current; no pocket waits on the owner | Owner | 1–100 |
| F-3 | Every JeeLive cord cut: configuration values, addresses in code, bucket, cache prefix, crons, IndexNow key, outside connections Off/empty | Owner | 5–10 |
| F-4 | NeetLive logo files, favicon, app icon, share picture, page titles and meta | Student, Owner | 11, 19–20 |
| F-5 | Colour tokens light + dark (baby pink + royal blue main, orange + royal red accents), featured navy cards, 4 subject chart colours | Student, Owner | 12–13, 18–20 |
| F-6 | Every hard-coded JeeLive colour moved to a token with one meaning (brand/action vs danger) | Student, Owner | 14–18 |
| F-7 | NEET UG is the exam: Physics, Chemistry, Botany, Zoology; 180 MCQ (45 each); 180 min; +4/−1/0; max 720 | Student | 21, 23–24, 26 |
| F-8 | Dropped question = `bonus_all` (+4 to all who appeared); more than one correct = `multiple_accepted`; all four correct = `multiple_accepted` with all four keys | Student | 25 |
| F-9 | Exam hub sections: PYQ (one paper a year), Mock Tests, Chapter-wise, All India NEET Test Series, NEET 2027 paper; JEE Main, BITSAT, COMEDK not seeded and not routed | Student | 21–22, 30 |
| F-10 | NEET syllabus: 82 NCERT chapters (P29, C21, B17, Z15), class 11/12 per chapter, NMC syllabus units for High Chance gaps, chapter minutes P1.4/C1.0/B0.8/Z0.8 | Student, Owner | 27–29 |
| F-11 | No JEE, JeeLive, IIT, JoSAA, BITSAT, COMEDK, Mathematics/Maths, "numerical", "shift" word on any student path; owner's Hinglish labels kept word for word | Student | 26, 31–32 |
| F-12 | PDF Engine 2.0 for NEET: 6 MB part upload, sealed read, no-AI cutting into 5 pictures, checks, Draft, preview as student, publish, picture proof, Live/Scheduled | Owner | 33–35, 39, 42 |
| F-13 | Chapter-wise split, PYQ + answer key, Write a mock, Picture badlo, Fix list, Library (restore, ZIP), delete for good (never-Live only) | Owner | 34, 36–38 |
| F-14 | The owner's own NEET content goes in through Super Admin (never by script) | Owner | 40–42 |
| F-15 | Way in: landing, phone + PIN sign-up/sign-in, sign-in pop-up, forgot/change PIN, delete account, privacy, contact, accessibility | Student | 43–45 |
| F-16 | Home, NEET UG hub (`/exams/neet-ug`; `/exams` goes straight to it), Mock Tests, Chapter-wise, PYQ, NEET 2027 paper, Competitions, Book series | Student | 45–47, 73 |
| F-17 | Instructions, get-ready, player for 180 questions in 4 subject parts: palette usable at 340 px, free navigation, mark for review, keyboard, atomic autosave with receipt surviving lost network, timer, confidence, review & submit | Student | 24, 48–49 |
| F-18 | Result out of 720 with frozen ledger + receipt; solutions (owner's first); analysis by subject/chapter, class average/topper/top 10 %, weak spots; A4 PDF report; share picture | Student | 50–52 |
| F-19 | Misfire, Misfire Mock, Compare, question reports, My Tests, Saved drafts, Profile (prefs, consent, Meri details) | Student | 53, 65 |
| F-20 | Super Admin Students and Team: search, Test account, Store review account, PIN reset, Naam hatao, Band karo, Wapas lao, review access, QA cleanup, Search se students | Owner | 53 |
| F-21 | All India NEET Test Series (`/series/all-india-neet`, id `all-india-neet-2026-27`): series admin, day map, day window (last start = close − 180 min), 15-minute live start rule, results, rank join at close, whole-series leaderboard, streak, /my-days, insights, rank journey, display name, rank/streak share with own link, test pass | Student, Owner | 30, 55–62 |
| F-22 | Chapter-wise switch with three states (Off / test account / all) | Owner | 63 |
| F-23 | Student Choice for NEET: own paper, Random mock, Random sawaal, weightage (Zyada ×2), chapter counts, limits up to 180, 4-subject sum line, Misfire Mock settings | Student, Owner | 64–65 |
| F-24 | High Chance for NEET: 4 "khula" switches, upload up to 100 MB, "Machine se kaato" (PHY/CHE/BOT/ZOO labels), "AI se padho" on press, tags sheet, Tag Bank, NMC chapter gaps, "Theek karo", chapter-wise switch, mock up to 180 (45/subject), no rank/Dream | Student, Owner | 66–68 |
| F-25 | **Score 650** (machine of Score 200): bank PDF + DNA Excel, dry run, crop pass, original mocks (180 Q, MCQ only), fresh weightage paper; series names pending owner | Student, Owner | 69–70 |
| F-26 | Solution button during a paper: per paper kind Off / test accounts / all; never in AITS, live exams, competitions; 10 min a question, cap 5 h − paper time; "Sirf mera hal dikhao" Off at first | Student, Owner | 71 |
| F-27 | Level aur Tags: level from the question's card, 4 bands from the NEET pack, sources A/B, per-section switches, class 11/12 per chapter | Owner | 72 |
| F-28 | Matched for NEET (12 tabs): NEET pack as main exam, Yaad cards, "Card banao (bina paisa)", paid reading only on press with 100-card sample, cost first, daily limit, stop after 3 bad; 50 Mocks aim 108 of 180; NEET paper day (one paper, no shifts); Jaanch, Cards, Real papers, Students tak (Matched mock ≤ 180, 45/subject), Poora database, Exams, Issues, Settings; publication Off by default | Owner, Student | 75–82 |
| F-29 | Rank, Dream college (720 meter), Mission counts through NeetLive's own app server only; until it exists they answer "try again" and never sign the student out | Student | 83, 86 |
| F-30 | App handoff: NeetLive `APP_INTEGRATION.md` (NEET facts, app name neetlive.ai), App-first Off, Rapid Fire Off and hidden | App team, Owner | 84–85 |
| F-31 | Search: public NEET PYQ pages (switch Off until owner checks), sitemap, robots (blocks Super Admin + API), titles, structured data, IndexNow with NeetLive's own key | Student (visitor) | 87, 89–90 |
| F-32 | Guides: owner uploads .md/.txt/.docx or paste; published ones are public "NEET Guides" pages + no-JS HTML | Owner, Student | 73, 88 |
| F-33 | Ops: Final check (NEET steps, read-only), storage badge, machine status, integrity (counts only), CEO dashboard API with own key | Owner | 98 |
| F-34 | Capacity for 10,000,000 concurrent students in a live mock, and the lightest, fastest pages: measured speed baseline guarded in every phase, immutable cacheable paper packs, CDN-ready signed pictures (WebP, ETag/304), small route-split bundles, stateless servers, coalesced idempotent answer saves, queued grading, public-only cache with MongoDB fallback; measured rehearsal, no unmeasured claim | Student | 4, 39, 91–97 |
| F-35 | Launch: owner reads Final check and writes `deploy`; read-only production check; JeeLive checked unchanged | Owner | 99–100 |
| F-36 | Parity proof: Super Admin 35-line table and student 25-line checklist ticked with NeetLive pictures beside JeeLive's; not one screen, control or state less | Owner | 4, 20, 54, 74, 82, 98 |
| F-37b | **Wit Card as a second partner app** on the same Witcircle feed v1 pipeline:<br>• its own key (plus a rotation key);<br>• its own owner switch, Off by default;<br>• its own log, health card and sandbox;<br>• the same student pseudonym as Witcircle;<br>• the same feeds (papers, results, rank data, Score 650, High Chance, …).<br>Rank / Dream / Mission / Rapid Fire come to Wit Card from Witcircle's server directly; NeetLive's inbound relays stay Witcircle-only (owner decision, 14 Dec 2026). | Owner, App team | 105 (after the first deploy) |
| F-38 | **Shared chapter language + the real Rank API** (Witcircle package v1):<br>• `app_chapter` / `app_chapters` added next to the official chapter names;<br>• Rank and the college tools relayed as served from the app server, no key needed. | Student, App team | 108, 109 |
| F-39 | **PARKED (owner, 19 Dec: "Quiz hi Rapid Fire hai").** The Quiz is the app's Rapid Fire. As on JeeLive, the existing Quiz / Rapid Fire button opens the app's NEET Rapid Fire once the app team gives its browser address and Play Store link (`REACT_APP_RAPID_FIRE_ARENA_URL`, `REACT_APP_PLAY_STORE_URL`). The on-site Quiz plan (phase110/) is kept only for reference. | Student, Owner | — |
| F-40 | **Quiz button opens NEET Rapid Fire** (built-in arena address, class in the link, Android browser fallback, no App Store button) and **launch switches On once, no automatic AI** | Student, Owner | 111, 112, 112b |
| F-41 | **NEET Rapid Fire under the student's own name**: NeetLive's 4 sign-in doors (state, connect, exchange, check) to the app team's NEET contract, a separate owner-made Rapid Fire key, a sign-out push to the app, first name only (never the phone) | Student, Owner, App team | 113 |

## Working method (applies to the orchestrator, the builder and the tester)
- **Lean context** (owner's skill, always on): `/app/memory/skills/lean-context/SKILL.md` as mapped in `/app/memory/skills/HERE.md`, plus `/app/memory/skills/skills/build-method/SKILL.md`. Every byte that enters a chat must be one the answer needs: read only the phase docs and the named files (`rg -n`, line ranges, never whole large files); loops and bulk checks in one script; cap output (`| head -c 3000`, never cut the end of an error); mask phone numbers and emails; save working scripts and re-run them; label every claim measured / inferred / guessed (guessed is not done); after 3 failed tries on one check, stop and explain.
- **The pocket plan:** `/app/memory/product/plan/README.md` (pocket contract, fixed pockets A / Y / Z) and one file per gate with every phase's 26 pockets. A builder reads only the gate file of its phase.
- **Handback:** status (DONE / DONE_WITH_CONCERNS / NEEDS_CONTEXT / BLOCKED), files changed, how verified (measured / inferred / guessed), concerns, 15 lines or fewer.

## Lean re-plan (decided 10 Dec 2026 by the orchestrator under the owner's delegation: quality first, cost second, both together)
Measured facts behind the decision:
- Since the NeetLive work began, about 6,400 app-code lines have been added and about 1,060 removed, out of roughly 79,000. That leaves about 92% of JeeLive's code untouched.
- 307 of 689 app files were touched, because the JEE rules (3 subjects, 75 questions, 300 marks, numericals, shifts) were spread across them.
- G3 already converted the student core for NEET: player, result, analysis, PDF, Misfire, High Chance, Score 650, Choice, series path, chapter time, and Level aur Tags. Many later phases in the 100-phase plan would therefore only re-prove unchanged JeeLive behaviour.

**Rule from now on:**
- **Full-depth phases** only where NEET truly differs, or where student scores, owner data, safety or the 10M scale are at risk.
- **One quick-check pass** wherever a JeeLive tool works for NEET unchanged. That means one combined suite plus one walk, with no 26-pocket ceremony.

**Unchanged in every phase:** guards, routes, speed, the Hinglish labels and TEST-only data. Builder tests run per phase. The orchestrator runs an independent gate check once per group (G).

**Active remaining phases.** Folders keep the first old number; the pocket lists in `plan/` stay as the reference checklist.
- **G4:**
  - Phase 38 (finishing).
  - Phase 39: big books, robust uploads, the five PDF-opening paths sealed, and the inner "jeelive" storage folder rename for new writes.
  - Phase 42: proof of content and G4 gate.
  - Phases 40–41 (owner's real papers) are parked as owner-pending and never block. When the owner uploads, a short verification pass runs.
- **G5, student core** (12 → 3 phases):
  - 43 (old 43–45, quick check): sign-up, sign-in, PIN, delete account, privacy, contact, accessibility, landing.
  - 46 (old 46–53, targeted): the whole student journey, plus every FIX_LIST item aimed at Phases 49 / 50. These are: A to D keys right after Next, the tags 404 → empty list, the iPad tap test timing, subject maximums after a dropped question, info-button target size, and the share-picture host line.
  - 54: proof and G5 gate. Mobile-app work may begin after this, as decided earlier.
- **G6, series** (8 → 2):
  - 55 (old 55–61): series admin, live window, hub, rank join, leaderboard, streak, /my-days, insights, rank journey, test pass, all on NEET.
  - 62: proof and gate. Series dates stay owner-pending.
- **G7, engines** (12 → 3):
  - 63 (old 63–65 and 71–73, quick check): Chapter-wise switch, Student Choice, Misfire settings, solution button, Level aur Tags, Competitions, Book series, and Guides pages.
  - 66 (old 66–70, targeted): High Chance admin and students, and Score 650 admin with NEET release import (still "coming soon" on the owner side).
  - 74: proof and gate.
- **G8, Matched** (8 → 3), genuine NEET work, since 21 numerical rows were deferred to it:
  - 75: the NEET pack, Yaad cards and the paid-reading guard.
  - 78: upload, 50 mocks, settings, real papers and the matching pipeline.
  - 81: Students tak, Poora database, proof and gate.
- **G9, Witcircle supply pipeline** (replaces "rank and the app"; owner direction of 11 Dec 2026, see "Witcircle model" below):
  - 83: the outbound supply pipeline (NeetLive → Witcircle).
  - 84: the inbound Rank and Rapid Fire pipeline (Witcircle → NeetLive), the stand-in Witcircle server proof and the handover pack.
  - 86: the real connection, parked until Witcircle's server address, the new shared key and their contract arrive.

### Witcircle model (owner, 11 Dec 2026). This replaces the "separate NeetLive app" assumption.
- **The app:** the owner is rebranding the JeeLive app into **Witcircle**, ONE app hosting both JEE (data from JeeLive) and NEET (data from NeetLive). A student picks NEET or JEE, and the app becomes fully focused on that exam. **NeetLive builds no mobile app of its own.**
- **NeetLive is the NEET data supplier for Witcircle.** Every type of mock, question, test and test data comes from NeetLive. That includes:
  - the catalogue and sections
  - mocks, PYQ, chapter-wise and Student Choice building blocks
  - Score 650, High Chance, Misfire and Matched
  - the All India NEET series days and papers
  - packs and question pictures
  - answer keys and solutions (released per the rules)
  - key corrections
  - results and analysis data
  - test and attempt data needed by Rank
- **Witcircle supplies to NeetLive** only **Rank** and **Rapid Fire** (hosted on their side).
- **Design rules for G9:**
  - **One contract per direction, versioned.**
  - **Exam-scoped (`neet-ug`).** Shaped to match what the JeeLive app already consumes from JeeLive wherever that contract exists, so Witcircle plugs NeetLive in as a second source with minimal work. The builder inventories JeeLive's existing app-facing endpoints and relays first.
  - **Server-to-server only,** signed with a NEW shared key that the owner enters in the secure secret screen, never JeeLive's.
  - **Content is delta-synced** by revision or epoch. Pictures go out by immutable hash-named URLs, so the app and a CDN cache them forever.
  - **Answer keys and solutions** are never supplied before their release rules allow.
  - **Personal data** is minimised and masked where not needed.
  - **Fail-closed and calm** when Witcircle is unreachable, with no effect on website students.
  - Every feed is proven end to end against a **stand-in Witcircle server** in TEST before the real one exists.
- **Until G9:** keep `APP_START.md` and `APP_CONTRACT_NOTES.md` current in every phase, since they are G9's input.
- **G10, search** (4 → 2):
  - 87 (old 87–88): PYQ public pages and guides.
  - 89 (old 89–90): sitemap, robots, titles, IndexNow, proof and gate.
- **G11, 10,000,000 scale:** 91 (old 91–92) is closed (iteration_17).
- **FINAL 12 PHASES (owner request, Dec 2026, 25 pockets each, A–Y):** these replace the remaining G11 / G12 rows. The full pocket lists are in `/app/memory/product/plan/FINAL_12_PHASES.md`.
  - **93:** paper delivery at scale (in progress).
  - **94:** answer saves at scale.
  - **95:** submit, grading and results storm.
  - **96:** leaderboard and rank at scale.
  - **97:** sign-in, session and public routes at scale.
  - **98:** live-day operations (the owner's control room).
  - **99:** Witcircle connection readiness (the real connection stays parked until Witcircle sends its address, key and contract).
  - **100:** scale-infrastructure switch-over paths (the owner's accounts come later; fallback = today's behaviour).
  - **101:** measured load rehearsal; G11 closed.
  - **102:** content readiness and the owner's handbook.
  - **103:** final sweep (quality, safety, trust).
  - **104:** launch and handover; G12 closed.
- **Owner decision (14 Dec 2026): "101 close + zaroori safety, phir deploy".** New order:
  1. Phase 101 close-out.
  2. **Phase 103 essentials** (launch safety + deploy readiness, which also takes 104 B/C/D). Docs: [phase103/requirement.md](phase103/requirement.md), [phase103/journeys.md](phase103/journeys.md).
  3. Owner deploys.
  4. Phase 104 remainder (domain, first real paper, handover).
  5. Phase 102 (handbook + content checker) and the deferred Phase 103 pockets (G, H, I, K, Q, R, S) come after the deploy.
  - Status, 14 Dec 2026:
    - CLOSED: 101 (iteration_10), 103e (iteration_27), 105 (iteration_28), 102 (iteration_29), 103b (iteration_30).
    - Deployed to https://neetlive.ai from the 103e code; the domain is verified.
    - 104 (launch + handover) is CLOSED (iteration_31: 12/12). G12 is closed and the project is closed.
    - The owner's next step is a redeploy, so that 105 / 102 / 103b reach production.
  6. **Phase 105 · Wit Card feed client (F-37b):** multi-app feed clients on the same pipeline. Each app gets its own key, switch, log and sandbox, and both apps share the same pseudonym. With Wit Card unset, today's behaviour stays exactly as it is. It is built right after the first deploy; its docs are written right before kickoff.
- **Owner change (Dec 2026):** the Student Choice tile is always visible on student Home. When Choice is closed it shows "jaldi khulega" and opens the closed card. This supersedes the G7 hidden-tile decision.

Result: 23 active phases instead of 62, with the same quality bar.

## Phases (original 100-phase reference plan)
Each phase has exactly **26 pockets (A–Z)**, listed in `/app/memory/product/plan/`. A pocket is one small, isolated change with its own proof; it never edits a file another open pocket is editing. A phase closes when all 26 pockets are proven (or a pocket is parked as owner-pending with its reason) and the phase's gate record is written in `memory/NEETLIVE_GATES.md`. Gate numbers are the guide's (07_GATES.md).

**G0 · The copy boots**
- Phase 1 → Boot and safety baseline: the unchanged copy runs on its own empty DB, outward JeeLive addresses blanked in preview config, health/contracts/openapi, landing + Super Admin open, gate memory, test lock, inventory baseline → F-1, F-2, F-37, F-38. Docs: [phase1/requirement.md](phase1/requirement.md), [phase1/journeys.md](phase1/journeys.md). **Closed 9 Dec 2026** (tester iteration_346 100 %; extra safety pre-cuts B2 cron secret, B3 JLive SDK line).
- Phase 2 → Docs: [phase2/requirement.md](phase2/requirement.md), [phase2/journeys.md](phase2/journeys.md)
- Phase 2 → Isolated suite baseline I (exam core: auth, phone, attempts, answers, scoring, ledger, corrections, contracts, packs, media, analysis) → F-2
- Phase 3 → Isolated suite baseline II (PDF engine, series, choice, High Chance, t200, solution, levels, Matched, Yaad, bank) with a "needs content" list → F-2
- Phase 4 → Browser-walk harness in this pod + "before" pictures of every guide screen at 340/390/laptop + measured speed baseline (the guard every later phase's pocket Y checks); G0 closed → F-2, F-34, F-36

**G1 · Cut every cord**
- Phase 5 → Configuration map: every name in 08 §2 gets a NeetLive value or a deliberate empty; new preview JWT / cron / staff values; a missing address stops the server → F-3
- Phase 6 → Addresses in code (jeelive.ai, jeelive-mobile.emergent.host, tribeapp.pro, bucket, share base) moved to configuration → F-3
- Phase 7 → Outside connections (app server, Rapid Fire, collector, CEO) answer "not available" when empty → F-3
- Phase 8 → Storage and cache separation (bucket name, `nl:` cache prefix, storage health); a test picture lands in NeetLive storage → F-3
- Phase 9 → Crons and IndexNow (own address, own secret, old key file gone, new key) → F-3
- Phase 10 → Proof: search clean + network-recorded walk with zero JeeLive requests; G1 closed → F-1, F-3

**G2 · Brand**
- Phase 11 → Logo files, favicon set, app icon, social card, `<title>`/meta → F-4
- Phase 12 → Light tokens (app-theme.css, index.css) → F-5
- Phase 13 → Dark tokens, dark primary button, featured navy cards → F-5
- Phase 14 → Red-meaning map (every JeeLive red classified, written to memory) → F-6
- Phase 15 → Hard-coded colours → tokens: student shell (header, nav, landing, home, hub, series) → F-6
- Phase 16 → Hard-coded colours → tokens: player, result, analysis, misfire, my tests, practice products → F-6
- Phase 17 → Hard-coded colours → tokens: every Super Admin sheet → F-6
- Phase 18 → Component colours: inline styles, charts (4 subjects), state chips, toggles → F-5, F-6
- Phase 19 → Contrast (≥ 4.5 : 1) and logo crispness proof; no layout change → F-4, F-5
- Phase 20 → Side-by-side pictures, 340/390/laptop, light + dark; owner look; G2 closed → F-4, F-5, F-36

**G3 · The exam**
- Phase 21 → NEET UG built-in exam; EXAM_RULES; JEE/BITSAT/COMEDK not seeded → F-7, F-9
- Phase 22 → Section defaults (PYQ one a year, NEET 2027 paper, no "shift") → F-9
- Phase 23 → Four-subject / 180-question machine pass, backend → F-7
- Phase 24 → Four-subject / 180-question machine pass, frontend (palette, result split, charts, max 720) → F-7, F-17
- Phase 25 → Scoring proof suite (+4/−1/0, 720, bonus_all, multiple_accepted incl. all four) → F-8
- Phase 26 → MCQ only (numerical path kept, never shown) → F-7, F-11
- Phase 27 → 82-chapter syllabus, class 11/12, chapter-name rules → F-10
- Phase 28 → Chapter time P1.4/C1.0/B0.8/Z0.8 and the 4-subject sum line → F-10
- Phase 29 → High Chance syllabus units → NMC NEET UG → F-10
- Phase 30 → Series constant, path, id, API, Home banner for NEET → F-9, F-21
- Phase 31 → Student-facing words pass (BITSAT/COMEDK hubs unrouted) → F-11
- Phase 32 → Proof: A1 re-run, 390 px word scan of every student screen; G3 closed → F-11

**G4 · Content in**
- Phase 33 → Reader on a TEST 180-question NEET PDF (isolated) → F-12
- Phase 34 → Cutter, checks, held reasons, Fix list → F-12, F-13
- Phase 35 → Draft → preview → publish → picture proof → Live/Scheduled → F-12
- Phase 36 → Chapter-wise split for 4 subjects → F-13
- Phase 37 → PYQ with key; Write a mock; pasted paper split → F-13
- Phase 38 → Picture badlo, Library, delete for good → F-13
- Phase 39 → Big-book robustness (100 MB, parts, resume, stuck-step recovery) → F-12, F-34
- Phase 40 → Owner's first real NEET PDF through Super Admin (owner-pending; road proven with TEST) → F-14
- Phase 41 → Owner's other content kinds (chapter book, PYQ + key, HC list, Score 650 bank) (owner-pending) → F-14
- Phase 42 → Proof: upload records, picture proof, paper at 390/laptop; G4 closed → F-12, F-14

**G5 · Student core**
- Phase 43 → Sign-up, sign-in, pop-up, forgot/change PIN → F-15
- Phase 44 → Delete account, privacy, contact, accessibility → F-15
- Phase 45 → Landing (signed out) NEET hero and copy → F-15, F-16
- Phase 46 → Home (NEET series card, practice cards, Rapid Fire hidden) → F-16
- Phase 47 → NEET UG hub and its sections → F-16
- Phase 48 → Instructions + get-ready for a 180-question paper → F-17
- Phase 49 → Player 180 (palette at 340 px, autosave, lost network, timer, confidence) → F-17
- Phase 50 → Submit, frozen ledger, grading, result /720, receipt → F-18
- Phase 51 → Solutions and analysis (4 subjects, class stats) → F-18
- Phase 52 → A4 PDF report and share picture → F-18
- Phase 53 → Misfire, Misfire Mock, Compare, reports, My Tests, drafts, Profile, Students/Team admin → F-19, F-20
- Phase 54 → Proof: full walk 340/390/laptop light+dark; G5 closed → F-15–F-20, F-36

**G6 · All India NEET Test Series**
- Phase 55 → Series admin (dates owner-pending; TEST series in tests) and last-start rule → F-21
- Phase 56 → Live window rule, isolated 3-day TEST series → F-21
- Phase 57 → Series hub, day cards, start pop-up, Home Start → hub → F-21
- Phase 58 → Results, rank join at close, whole-series leaderboard → F-21
- Phase 59 → Streak, /my-days, insights → F-21
- Phase 60 → Rank journey, display name, rank/streak share → F-21
- Phase 61 → Test pass "Aage ke AITS" → F-21
- Phase 62 → Proof; owner checks hub with a TEST day; G6 closed → F-21

**G7 · Practice engines**
- Phase 63 → Chapter-wise switch → F-22
- Phase 64 → Student Choice → F-23
- Phase 65 → Misfire Mock settings → F-23, F-19
- Phase 66 → High Chance admin I (switches, upload, machine cut, AI on press) → F-24
- Phase 67 → High Chance admin II (tags, Tag Bank, NMC gaps, Theek karo, chapter-wise, 180/45) → F-24
- Phase 68 → High Chance student side → F-24
- Phase 69 → Score 650 admin → F-25
- Phase 70 → Score 650 student → F-25
- Phase 71 → Solution button + "Sirf mera hal dikhao" → F-26
- Phase 72 → Level aur Tags + class 11/12 → F-27
- Phase 73 → Competitions, Book series, Guides student pages → F-16, F-32
- Phase 74 → Proof: engine suites, parity rows 1–15 and 28–34; G7 closed → F-36

**G8 · Matched for NEET**
- Phase 75 → NEET pack main exam, Exams tab, own card database → F-28
- Phase 76 → Yaad cards, Card banao (bina paisa), Excel round-trip, joins → F-28
- Phase 77 → Paid-reading guard (press, cost first, sample, limit, stop) → F-28
- Phase 78 → Upload, 50 Mocks (aim 108/180), Cards, Settings → F-28
- Phase 79 → Real papers, NEET paper day → F-28
- Phase 80 → Matching pipeline, Jaanch, Issues (AI stubbed in tests) → F-28
- Phase 81 → Students tak, Poora database, Matched mock ≤ 180 → F-28
- Phase 82 → Proof: Matched suites, 10-Q TEST end-to-end, parity rows 16–27 and 35; G8 closed → F-28, F-36

**G9 · Rank and the app**
- Phase 83 → Rank/Dream/Mission relays: JEE allow-list emptied, kind "try again", Dream 720 → F-29
- Phase 84 → NeetLive APP_INTEGRATION.md for the app team (app name neetlive.ai) → F-30
- Phase 85 → App-first and Rapid Fire Off, doors ready with NeetLive names → F-30
- Phase 86 → NEET rank allow-list from the app team's hand-off (owner/app-pending); G9 closed → F-29

**G10 · Search**
- Phase 87 → NEET PYQ public pages (switch Off) → F-31
- Phase 88 → Guides admin and public NEET Guides → F-31, F-32
- Phase 89 → Sitemap, robots, titles, structured data, IndexNow key → F-31
- Phase 90 → Proof: 10 sample pages; owner checks; G10 closed → F-31

> Phases 93–100 below are the original reference rows. The active plan is `plan/FINAL_12_PHASES.md` (Phases 93–104).

**G11 · Ready for 10,000,000**
- Phase 91 → Capacity model for 10,000,000 concurrent (measured per-request costs, arithmetic, bottleneck ledger, decisions) → F-34
- Phase 92 → Page weight and first-load speed (code splitting, fonts, images, caching, budgets) → F-34
- Phase 93 → Paper delivery at scale (immutable packs, CDN-ready pictures, ≤ 2 DB reads per start) → F-34
- Phase 94 → Answer saves at scale (coalesced, idempotent, budgets, zero loss under chaos) → F-34
- Phase 95 → Submit, grading and leaderboard storm (queues, batches, throttled analysis) → F-34
- Phase 96 → Scale infrastructure on the owner's accounts (Supabase, Upstash, CDN, MongoDB tier, replicas) (owner-pending) → F-34
- Phase 97 → Measured load rehearsal (p95 start/save/submit, zero lost answers), honest extrapolation; G11 closed → F-34

**G12 · Launch**
- Phase 98 → Ops screens (Final check NEET steps, storage, machine, integrity, CEO API) + final sweep: parity tables, A1 clean, all suites green, pending list reviewed → F-33, F-36
- Phase 99 → Owner writes `deploy`; read-only production check → F-35
- Phase 100 → JeeLive unchanged check; handover record; G12 closed → F-35, F-37

## UI/UX Rules
- The look stays JeeLive's: same layouts, spacing, type (Figtree, Roboto Mono), shapes, motion. Only colours and logo change (06_BRAND.md).
- Royal blue = action; baby pink = warmth/grouping (never text except Pink Ink 700); orange = now (live, today, streak), dark text only on orange; royal red = wrong/danger; green = correct; violet = marked for review; navy = dark stage. Never put the logo on royal blue.
- Phones first: every walk at 340 px and 390 px, then laptop; nothing scrolls sideways; tap targets ≥ 44 px; sticky header never covers content.
- Every interactive element keeps its `data-testid`.
- The owner's Hinglish labels in Super Admin stay word for word.
- Students never see the word "AI".
- Hide, don't delete: JEE-only code stays, unseeded and unrouted.

## Integrations
| Need | Choice | Notes |
|---|---|---|
| Paid AI (Matched reading, High Chance "AI se padho", AI solutions) | Emergent Universal Key, models as JeeLive's code names them | Only on the owner's press; tests stub AI |
| Picture/PDF storage | Emergent object storage now; owner's own Supabase bucket later (Phase 96) | Never JeeLive's bucket |
| Public cache | MongoDB fallback now; owner's own Upstash Redis later (Phase 96) | Public data only, own key prefix |
| Picture CDN | Empty now (API serves pictures); owner's CDN later (Phase 96) | `MEDIA_CDN_URL` |
| App server (Rank, Dream, Mission) | NeetLive's own, from the app team (Phase 86) | Never JeeLive's; "try again" until then |
| Partner apps pulling NEET data | Witcircle (feed v1 + inbound relays) and Wit Card (feed v1 only, Phase 105) | Each app has its own key; Wit Card gets Rank / Dream / Mission / Rapid Fire from Witcircle's server |
| Event collector, CEO dashboard | Empty keys (off) until the owner gives NeetLive's | |

## Edge Cases
- Any JeeLive address, key, bucket, Redis prefix or app server reachable from NeetLive is a stop-the-line defect.
- A 180-question palette must stay usable at 340 px.
- Lost network mid-paper: no answer lost; receipt-based autosave.
- Dropped question uses `bonus_all`, never `dropped` (which shrinks the maximum).
- Last series start must leave the full 180 minutes before close (20:59 for a 23:59 close).
- Student switches start Off; the agent never turns one On.
- No paid AI without the owner's press; tests never spend money.
- No real phone numbers in tests; TEST_ records removed after.
- 10,000,000 concurrent is a design target; only measured numbers are reported.

## Seed Data
- Real content: none. The owner uploads all NEET content through Super Admin.
- Built-in records the server itself seeds (exam catalogue, default switches): from Phase 21 only NEET UG.
- Tests: isolated `tejas_isolated_*` databases with TEST owner, TEST students and synthetic TEST papers; dropped after. A TEST staff login and TEST student are documented in `/app/memory/test_credentials.md`.
