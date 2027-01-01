# Requirements: Wit Cards

> **Fork / new session:** start with [HANDOVER.md](HANDOVER.md) (23 Dec 2026), which has the current state, what is live versus preview-only, and the next steps.

## Core Value
Wit Cards is a separate, ultra-light and very elegant phone app with only JEELIVE.AI's three best features: **Rank**, **Rapid Fire (Quiz)** and **Stories**. Each one works for **JEE and NEET**. Everything runs on Wit Cards' own server and database, so JEELIVE never gets heavier. The UX matches JEELIVE's, but the look is new: frosted and glossy glass, calm and sophisticated, never kid-style.

## Personas & Roles
- **Student (guest):** a JEE or NEET aspirant who opens the app without an account. Every feature works with no sign-in.
- **Student (signed in):** has a phone number and a 4-digit PIN. Progress, coins and friends are kept in the account.
- **Owner:** runs the app. Approves the Home look, controls Stories order and switches from the owner page, sees simple numbers.

## Diamond rules (owner's, binding on every phase)
1. **The CTO decides.** The owner is asked only for things only the owner can do (approvals they asked for, accounts or keys that only they hold, Publish). Work never stops for a question the CTO can answer.
2. **Small, perfect, isolated pockets.** Each phase is split into pockets (up to 26, a–z). A pocket never disturbs another: separate modules, separate collections, separate routes.
3. **Be very sensitive to what is built.** Never delete data or code. Tests never delete or drop anything in MongoDB: they use fixed TEST- records reset by update. JEELIVE's original code stays as a read-only reference.
4. **Priorities: 1) quality, 2) expense.** Build in the most efficient way. The app must be ultra light, fast, advanced, capable, perfect and, most of all, aesthetic.
5. **Don't rush.** Every phase is tested before the next one starts.
6. **Never crash. Always fast. Smooth on small and slow Android phones.**
7. **Answers to the owner are short and to the point.**

## Features
| id | Feature | Persona | Phase |
| --- | --- | --- | --- |
| F-1 | Lean Wit Cards app, its own server and database, no runtime calls to jeelive.ai or any JEELIVE server | all | 1 ✅ |
| F-2 | Two glass themes, **dark smoked glass** and **light pearl glass**. Follows the phone's setting, with a manual choice in Me | student | 1 ✅ |
| F-3 | Elegant design system: thin line icons, luminous background, lucid glass, Geist type, motion, Smooth Mode. Text in royal red (dark) or royal blue (light) | student | 1 ✅ |
| F-4 | Wit Cards logo and wordmark | all | 1 ✅ |
| F-5 | Exam preference JEE / NEET: one tap at first open, changeable in Me. All features follow it | student | 1 ✅ |
| F-6 | **Home (passed by the owner, 10 Dec 2026), in JEELIVE's placement:** header, greeting, Stories row, 2×2 grid (Physics, Chemistry, Mathematics / Biology, Colleges), three big Rank cards (Cut off, Rank World, Target marks) | student, owner | 1 ✅ |
| F-42 | Bottom bar: Home, Rank, the raised **Phoenix "Quiz"** (contrasting disc, flapping wings, turning circle), Battles (warrior-on-horse icon), Mission | student | 1 ✅ |
| F-43 | Me (account) screen from Home's profile button | student | 1 ✅ |
| F-7 | Copy all content into Wit Cards' own database: JEE and NEET Rapid Fire cards, BITSAT cards, Rapid Fire tables, JEELIVE's Rank files. All checksummed, nothing fetched from JEELIVE at runtime | all | 2 |
| F-47 | **Syllabus backbone:** for JEE and NEET, every subject → Class 11 / Class 12 → chapters (official syllabus, NCERT order) → subtopics. Every card, story and Rapid Fire question hangs on it | all | 2 |
| F-48 | Stories row config: JEE 6 rings (Physics, Chemistry, Maths × Class 11, 12), NEET 8 rings (Physics, Chemistry, Botany, Zoology × Class 11, 12), still "soon" | student | 2 |
| F-8 | Accounts: phone + 4-digit PIN sign up and sign in, change PIN, forgot PIN (no SMS), name, sign out, delete account | student | 3 |
| F-9 | Guest use of every feature. A guest's progress (and favourites) carries into their account | student | 3 |
| F-10 | When a guest finishes a game, a pop-up invites them to sign up or sign in (skippable) | student | 3 (wired into every game as it lands) |
| F-40 | **Subject feature (Physics, Chemistry, Mathematics / Biology), one shared design:** two tabs, **Class 11 / Class 12**. Choose a chapter, see its **subtopics** listed for easy navigation, and **mark favourites** (cards, chapters). Each chapter has its **Wit Cards**: beautiful cards with a **diagram**, an **exam shortcut / trick** and an **exam insight**, each one a hook that makes a student feel "okay, this was very helpful" | student | 4 (design, pipeline, pilot) |
| F-44 | **Wit Cards content:** at least **120 cards per chapter**, more for bigger chapters, and Biology up to about **300 per chapter**. Every card is checked before it ships, and no fact is invented | student | 5–12 |
| F-49 | **NEET Rapid Fire bank to match NEET's weight** (owner, 10 Dec 2026: "NEET should have 10k Bio questions logically"):<br>(1) **Now, free:** JEE Physics / Chemistry questions whose chapter is in the NEET syllabus are also served for NEET (shared tag, the question itself unchanged).<br>(2) **At the content stage:** new NEET Biology questions until Biology reaches about **10,000** (Botany about 5,000, Zoology about 5,000), each one checked | student | 2 (sharing), end (Biology writing) |
| F-11 | Rapid Fire arena shell (behind the Phoenix), chapter picker (Class 11 / 12), Solo Sprint incl. offline sprint, results. JEE and NEET | student | 13 |
| F-39 | **Battles tab:** every Rapid Fire game played, newest first, each opening its result | student | 13 (then each RF phase) |
| F-12 | Weak sprint and Practice vs bot | student | 14 |
| F-13 | XP, levels, coins, diamonds, streak gem | student | 14 |
| F-51 | **Supabase file storage, step 1 (owner, 20 Dec 2026: "use Supabase as primary"):** three buckets on the owner's Supabase Pro project: public `witcards-media`, private `research-cache`, private `backups`. The pipeline's saved web pages and the college research files move to `research-cache`, and a verified daily backup goes to `backups`. Local copies stay until a week of clean running plus the owner's OK. The database stays MongoDB (owner agreed a database move is risky) | owner | 74 |
| F-52 | **Supabase file storage, step 2:** student-facing pictures (card figures, diagrams, credited web images, college photos) move to `witcards-media`, only after step 1 is proven | student | 74b |
| F-54 | **Premium glass key-fact faces (20 Dec 2026, CTO decision under the owner's "very aesthetic" mandate):** the 3,395 concept-card faces are rendered live in the app as subject-tinted Liquid Glass panels instead of plain white images. Same text rules, never cut | student | 76 |
| F-55 | **Match, the formula ↔ fact tile game (owner, 20 Dec 2026), replacing the Stories rings.** A 2048-style 5×5 board of light water-droplet glass tiles. A formula/concept "anchor" tile absorbs up to 5 matching fact tiles slid into it (anchor + 5 = a "splash of 6"), then shows a short "learned" moment. Wrong pairs just bump. Pick a subject (multi-subject allowed), then one, several or all chapters, then a level from 1 to 100; the last level per chapter is remembered. Higher levels mean harder content (no basics at level 60), lookalike traps and more anchors at once. Light, no 3D blasts; **content and learning come first**. Exams: JEE Physics, Chemistry, Maths (English and Logical Reasoning later, after the core game is proven); NEET Physics, Chemistry, Botany, Zoology | student | 90–119 |
| F-56 | **Match portals replace the Stories rings on Home.** Each subject ring opens Match with that subject preselected. The Colleges Dream ring stays. **Chapter Stories (Wit Cards' tap-tap chapter viewer) is NOT part of this and stays exactly as built** | student | 95 (JEE), 105 (NEET) |
| F-57 | **Match is transferable as an API and standalone game (owner, 20 Dec 2026):** a pure, portable rules engine (no app dependencies, deterministic from seed + moves, the same rules on the server for score checks), a versioned content schema and API (`/api/match/v1`), content export, and later API keys, an embed player and an SDK | owner | 90–119 |
| F-58 | Match content: built only from our verified Wit Cards and Rapid Fire material, cut to tile size, each fact grounded in its source card, verified, with a level from 1 to 100. No new invented facts | student | 92–114 |
| F-59 | **Formula section:** the old Stories formula rings stay reachable: a Class 11 / Class 12 "Formula" row above Important on each subject screen, and a ⭐ Formula bubble FIRST on the Home row that opens a Formula screen with all the exam's rings | student | 104 |
| F-60 | **Dream College 3D arrow-in-target icon** on the empty Dream bubble (JEE and NEET) | student | 104 |
| F-61 | **∞ Match bubble (24 Dec):** on JEE Home one slowly rotating colourful infinity-in-glass "Match" bubble replaces the three subject Match rings; tap → Match setup with big glass subject tabs, each its own colour, with the tab's chapters to select (choices kept across tabs) | student | 104 |
| F-62 | **Butter smooth everywhere (S2):** every tap ≤ 200 ms p95, screens usable ≤ 2 s cold / ≤ 1 s warm, instant warm start from saved data, 0 list blanks, light animations with an automatic low-end tier, measured on the web link and the installed app | student | 105 |
| F-63 | **Speed 40 → 90 (owner, 25 Dec):** a real-phone speed meter (no personal data) with an 8-metric Speed Score; the preview link serves production-mode JS; on Android a frosted look replaces live blur; idle loops pause while scrolling or in transitions; images decode at display size; recycling lists; native transitions ≤ 220 ms; Home stays mounted. Target: Speed Score ≥ 90 in the lab and on his phone | student | 106 |
| F-64 | **Launch (owner, 26 Dec, "2–3 din"):** a launch track of P107–P120, then P121–P136 after launch, as 30 phases × 25 pockets in [launch_plan.md](launch_plan.md). AI budget hard cap $100 with a ledger | owner | 107–136 |
| F-65 | **Colleges show names only:** no logo, monogram or photo box anywhere. Owner: "we dont have logo and putting them will increase the app size" | student | 108 |
| F-66 | **NEET state quota (85%) cutoffs for 9 states before launch:** UP, Maharashtra, Karnataka, Tamil Nadu, Rajasthan, Bihar, Punjab, Delhi, MP. Official 2025 data only; anything unproven shows the official link | student | 111–112 |
| F-67 | **All feature data perfect (except NEET cut-off perfection beyond the 9 states):** verified-only serving, validators, quarantine (no deletes), RF/Match/Wit Cards/BITSAT/Stories/Colleges checks within the $100 cap | student | 110, 113–115, 124–127 |
| F-68 | **Battles shows both games (RF + Match) with Replay (same round again) and Review**, with filter chips | student | 120b |
| F-69 | **Mission tab: the founder's request card** ("Abhishek Pushp ne apni mehnat aur kharche se free banaya…"), share + rating, with Profile + Settings buttons top-right on every tab and a new Settings screen | student | 120b |
| F-70 | **Guest trial (owner, 28 Dec, "Maximum of 10 minutes per user"):** every feature works without sign-in for 10 minutes of active use, then a friendly free-account gate (progress kept). Server-config `GUEST_TRIAL_MINUTES`. Supersedes the Phase 36/37 "invitations only" rule for guests (interpreted) | student | 120b |
| F-71 | **Plan v2, Rank first (owner, 28 Dec: "Plan 12 phases with 25 pockets each… Build rank first then all dont stop"):** [plan_v2_rank_first.md](plan_v2_rank_first.md). NEET state quota 2025 for 12 states (BR, KL, MH, GJ, TN, KA, RJ, WB, MP, UP, PB, DL) from official files only (the owner's 2 research PDFs are leads/hints only). Ranks are shown exactly as printed (AIR / state merit / KEAM), never converted. Then content (P124), phone speed (P133), NEET Match (P134–P135) | student | 125–135 |
| F-53 | **Owner's ruby logo (20 Dec 2026):** the splash shows the logo on its gold glow, and the Home header and sign-in screens show just the ruby word on our glass. The name stays "Wit Cards" and the red-orb app icon stays | all | 75 |
| F-50 | **Celebrations, kept light (owner, Dec 2026: "all of the above" + "cheerleaders in skirt"):** Phoenix flies with sparks on streaks and high scores; an illustrated cheer squad (our own art: fully clothed, classic cheer uniform with skirt, never sexualised, no real people) cheers on great results; crowd-cheer sound; combo meter / "x5 streak!" glow. Off under Reduce Motion / Smooth Mode | student | 14 |
| F-14 | Quick match, friend duel, friend codes, challenges, fair bots that never count as people | student | 15 |
| F-15 | Rooms and watching a match | student | 16 |
| F-16 | Gangs and squads | student | 17 |
| F-17 | Cups and Cup Night | student | 18 |
| F-18 | All India Rapid, the daily run, with its Misfires | student | 19 |
| F-19 | Store, Diamond Vault, avatars, frames, player profiles | student | 20 |
| F-20 | Leagues, Champions wall, crown celebration, trophies, cheer squad, share cards | student | 21 |
| F-21 | Rank shell, "Meri details" bar, JEE Main Rank World, Percentile chart | student | 22 |
| F-22 | JEE College World, Cut off, Cut off lists, Rounds, Seat list | student | 23 |
| F-23 | Target marks, Compare colleges, Shortlist, college search, college sheet, branches | student | 24 |
| F-24 | BITSAT, COMEDK and every other Rank exam in JEELIVE's Rank files. Rank PDFs and share cards | student | 25 |
| F-37 | **Colleges for JEE** (from the Home grid): a beautiful page for every college, connected to Rank (cut offs, seats, branches, fees). One fixed set of screens; only the data changes | student | 26 |
| F-25 | NEET central data from official sources (NTA result, marks → rank as named analyses, MCC round-wise allotments for every MCC quota, seat matrix, fees), each with a named source | student | 27 |
| F-26 | NEET state data: every state and UT counselling, from each state's official body | student | 28–30 |
| F-27 | NEET Rank World, Percentile chart, Target marks | student | 31 |
| F-28 | NEET College World (MBBS and BDS, MCC and state quotas), Cut offs, Rounds, Seat list, Compare, Fees, Shortlist, PDFs, share cards | student | 32 |
| F-38 | **Colleges for NEET:** the same screens as F-37 for every medical and dental college | student | 33 |
| F-29 | Stories with JEELIVE's mechanism exactly (rings, viewer, cube turn, tap / hold / swipe, seen state), fixed content, opens at the first unread slide | student | 34 |
| F-30 | **Stories content, owner's model (10 Dec 2026):** each story is the **top 200 formulae of one subject and class**. JEE: Physics 11, Physics 12, Chemistry 11, Chemistry 12, Maths 11, Maths 12. NEET: Physics 11 and 12, Chemistry 11 and 12, **Botany 11 and 12, Zoology 11 and 12** (top 200 key facts, for Biology). **The CTO decides which 200 matter most**, by exam weight and how often they decide a question | student | 35–37 |
| F-32 | Owner page: owner sign-in, Stories order / names / live-soon-hidden, content fixes, simple numbers | owner | 38 |
| F-33 | Content quality pass: Rapid Fire cards (NEET marked "pilot, review pending") and a sampling audit of Wit Cards | student | 39 |
| F-34 | Speed and lightness pass: start time, bundle size, server speed, caching, Smooth Mode on slow phones, 340-wide phones | student | 40 |
| F-35 | Security and fairness (PIN limits, anti-cheat, guest abuse), privacy policy, terms, account deletion page, night reminder | student | 41 |
| F-41 | **Mission tab**, built last (owner: "last me banayenge") | student | 42 |
| F-36 | App icon, splash, store pictures, full regression, store readiness | owner | 43 |
| F-46 | **Android APK** for the owner (owner: "I directly want my APK"): Publish → Publish to Play store → Generate new build → download the APK. **Only the owner can press Publish**, and the package name is fixed at the first build | owner | 43 |

## Phases
43 phases, decided by the CTO. It grew from 33 when the owner added the Wit Cards subject feature (10 Dec 2026). Each phase has up to 26 pockets (a–z), each one small, isolated and tested. A phase that turns out bigger is split. The owner is away and sees the result at the end: **the CTO decides everything and never stops to ask**, except for things only the owner can do.

**Execution order (owner, 10 Dec 2026: "do not use the Universal Key for Wit Cards now, keep it at last"):**
1, 2, 3, 4, then 13–34, then 38–42, then **all AI-written content at the end: 5–12 (Wit Cards), 35–37 (Stories content) and the NEET Biology Rapid Fire expansion to about 10,000 (F-49)**, then 43.
- Phase 4 builds the subject feature with a **small hand-written sample** of cards (no Universal Key).
- Phase 34 builds the Stories viewer with a small hand-written sample.
- At the content stage the owner may supply cards from **his own ChatGPT** using our prompts and file format, or use the Universal Key, or a mix. Every file is checked automatically on upload.

- **Phase 1** ✅ (Home passed 10 Dec 2026) → Foundation, Home, Phoenix bar → F-1 to F-6, F-42, F-43 → [requirement](phase1/requirement.md), [journeys](phase1/journeys.md)
- Phase 2 → Content copy + syllabus backbone + Stories row config → F-7, F-47, F-48
- Phase 3 → Accounts, guest mode, sign-in pop-up → F-8, F-9, F-10
- Phase 4 → Subject feature: Class 11 / 12 tabs, chapters, subtopics, favourites, the Wit Card design and viewer, the content format and its automatic checker, and a small hand-written sample (no Universal Key) → F-40
- Phase 5 → Wit Cards: Physics Class 11 → F-44
- Phase 6 → Wit Cards: Physics Class 12 → F-44
- Phase 7 → Wit Cards: Chemistry Class 11 → F-44
- Phase 8 → Wit Cards: Chemistry Class 12 → F-44
- Phase 9 → Wit Cards: Mathematics Class 11 → F-44
- Phase 10 → Wit Cards: Mathematics Class 12 → F-44
- Phase 11 → Wit Cards: Botany (Class 11 and 12) → F-44
- Phase 12 → Wit Cards: Zoology (Class 11 and 12) → F-44
- Phase 13 → Rapid Fire: arena (sophisticated colour), chapter picker, Solo Sprint, offline, results, Battles list → F-11, F-39
- Phase 14 → Weak sprint, Practice vs bot, XP / levels / coins / diamonds / streak, celebrations → F-12, F-13, F-50 ([requirement](phase14/requirement.md), [journeys](phase14/journeys.md))
- Phase 15 → Quick match, friend duel, friend codes, challenges, bots → F-14 ([requirement](phase15/requirement.md), [journeys](phase15/journeys.md))
- Phase 16 → Rooms, watching a match + (merged) Gangs → F-15, F-16 ([requirement](phase16/requirement.md), [journeys](phase16/journeys.md))
- Phase 17 → merged into Phase 16 (gangs); squads = Cheer Squad levels, built with Cups / Leagues
- Phase 18 → Cups, Cup Night + crown celebration and Cheer Squad levels (brought forward from 21) → F-17, part of F-20 ([requirement](phase18/requirement.md), [journeys](phase18/journeys.md))
- Phase 19 → All India Rapid daily run + Misfires → F-18 ([requirement](phase19/requirement.md), [journeys](phase19/journeys.md))
- Phase 20 → Store, Diamond Vault, avatars, frames, profiles (+ Diamond Rush, daily quests) → F-19 ([requirement](phase20/requirement.md), [journeys](phase20/journeys.md))
- Phase 21 → Leagues, Champions wall, crown share, Trophy Room (crown + cheer squad levels done in 18) → F-20 ([requirement](phase21/requirement.md), [journeys](phase21/journeys.md))
- Phase 22 → Rank (inverted theme), Meri details, JEE Main Rank World, Percentile chart → F-21 ([requirement](phase22/requirement.md), [journeys](phase22/journeys.md))
- **Rapid Fire rebuild in JEELIVE's exact look (owner, Dec 2026), inserted before the Rank phases:**
  - Phase 23 → Rapid Fire look, pocket A: arena world tokens + art + top strip + illustrated arena bar + arena Home (lobby) in JEELIVE's exact order, every lobby section present → F-11..F-20 ([requirement](phase23/requirement.md), [journeys](phase23/journeys.md))
  - Phase 24 → Rapid Fire look, pocket B: every play screen (scope sheet, card, VS / entry show, waiting, duel, room, watch, daily play, results, victory, crown, review, Misfires, weak / revision, rival)
  - Phase 25 → Rapid Fire look, pocket C: Trophy Room, Gang & Friends, gang pages, Store, Vault, Cheer Squads, cups, Cup Night, player profiles, daily styles
  - Phase 26 → Look polish: dark mode in three depths (Midnight Navy default, Deep Maroon, Graphite) for all non-Rapid-Fire, non-Rank screens; light-theme text clarity (no text shadows on Physics / Chemistry / … labels and titles); light layout otherwise untouched
- Phase 27 → **Rank look re-port (owner):** Phase 22's Rank shell, tool grid, Meri details, Rank World, Percentile chart and share re-ported from JEELIVE's own Rank UI code, exact sizes and look; tested maths and sync unchanged ([requirement](phase27/requirement.md), [journeys](phase27/journeys.md))
- Phase 27b → **Dark = Deep Maroon only + speed check, then Wit Cards motion kit 2.** First: remove the Dark depth picker and the Navy / Graphite palettes (Maroon becomes the dark theme), and bring Home first-content back to within 1 % of the Phase 25 baseline (≈ 249 ms). Then the motion kit from the owner's second set of reference videos (`design_refs/videos/MOTION_GUIDE_2.md`): toggles, gliding segmented pill, Continue-arrow buttons, search field, PIN glow, filter chips, progress rings, deck-open fan, sheets, success morph; Wit Cards-theme screens only (never Rapid Fire / Rank). Every effect must stay within 1 % of the speed baseline. Mission-related effects wait for the Mission phase.
- Phase 29 → JEE Target marks, College Compare, Dream college (JEELIVE's exact code) ([requirement](phase29/requirement.md), [journeys](phase29/journeys.md))
- Phase 29b → **Dark = Royal Navy + white text (owner, 12 Dec 2026).** Swap the Deep Maroon palette for the owner's navy everywhere the Wit Cards dark theme applies (Home, subjects, decks, Battles, Me, sign-in, sheets, bottom bar, Phoenix key); all dark text and icons white. Done right after Phase 29 so every later screen (Colleges, Stories, Mission) is born navy, with no rework. Rapid Fire, Rank and light theme untouched. ([requirement](phase29b/requirement.md), [journeys](phase29b/journeys.md))
- Phases below keep their content; their numbers move by +5 (old 23 → 28 … old 43 → 48). Every remaining Rank / Colleges phase ports JEELIVE's Rank UI code exactly.
- Phase 28 (was 23) → JEE College World, Cut off, lists, Rounds, Seat list → F-22
- Phase 24 → Target marks, Compare, Shortlist, search, college sheet, branches → F-23
- Phase 25 → BITSAT, COMEDK and the other Rank exams, PDFs, share cards → F-24
- Phase 26 → Colleges for JEE → F-37 — **replaced by the owner's model (12 Dec 2026):**
  - **Resumed (owner, 12 Dec 2026):** "You build the complete pipeline, you build the screens, and you can even make one or two colleges… Data will be supplied by me… in the end phase." So we build the pipeline, the pictures and the screens now, with 3 sample colleges. The owner's ChatGPT files (format `college.v1`, prompt given in chat) are imported in the final content phase. The 100-batch kit page and the NIRF crawl are dropped: the owner picks the colleges. The base list is every institute in our Rank data; the owner's files add the rest.
  - Phase 31 → Colleges pipeline: base list from Rank data, `college.v1` format + checker + importer (creates or merges colleges), cut offs auto-filled from Rank data, read API ([requirement](phase31/requirement.md), [journeys](phase31/journeys.md))
  - Phase 31b → Pictures pipeline + 3 sample colleges (IIT Bombay, NIT Trichy, RVCE)
  - Phase 32 → College screens + Dream (Colleges top + Home Stories ring)
  - Final content phase → import the owner's ChatGPT files (500 engineering, then 300 medical)
- **Phase plan after Colleges (owner, 12 Dec 2026: "Give your best… take all the decisions"):**
  - **Phase 33: JEELIVE Sync.** JEELIVE keeps its Rapid Fire cards as files (`backend/rapidfire/cards/*.json`) and its Rank data as files (`backend/rank_data/`). The owner has added many more cards there. Our copy is the frozen 10 Dec snapshot. The sync reads the owner's GitHub repo **`Jeemains.ai`, branch `App`** (owner: "Card has to come from app branch") through the GitHub connector: **read-only, on demand, never JEELIVE's servers.**
    - 33a: a diff report (new / changed / removed per exam, subject and chapter); no writes.
    - 33b: import new and changed cards with the Phase 2 rules: keep id and fields, JEELIVE → Wit Cards text, our syllabus chapters, review status respected. Removed cards are hidden, never deleted. Content bundle refreshed.
    - 33c: the same pipeline for Rank data files, so NEET Rank data can flow in.
  - **Phase 36 (a/b/c): UI beautification and Phase 37 (a/b/c): use everything without signing in** (owner, 13 Dec 2026). The Quiz disc's phoenix becomes JEELIVE's rotating diamond with a tiny fire inside; the Home Rank cards get colours (Cut off light teal, Rank blood red, a third in gold); Home story rings get moving complementary colours, and that ring style is then used everywhere. Every feature works for guests, and sign-in invitations show only at value moments, at most 1–2 a day. ([requirement](phase36_37/requirement.md))
  - **College Program, Phases 40–59 (owner, 14 Dec 2026): 20 phases × 25 pockets.** We research and build the top 200 engineering and top 200 medical colleges ourselves (owner: the format is "too tough… with any other AI"). Phases 40–43 build the system: an Instagram-exact college story engine (one section = one story, 3–6 one-screen tabs, horizontal, 60 s timer, pause), tab designs, the data/storage system with a research toolkit and both lists, then a speed gate and the pilots. Liquid Glass 38a–c follows. Phases 44–59 build one college per pocket: 100 engineering → 100 medical → 100 engineering → 100 medical. The lists use NIRF 2025, since 2026 is delayed. Supersedes 39c/39d. ([plan](colleges_program/plan.md))
  - **College content = the free-facts engine (owner, 14 Dec 2026; supersedes "written by the owner with ChatGPT" in the Colleges UI rules):** no AI writing, no website crawl. Facts come only from NIRF, Wikidata, our Rank data, MCC, official fee documents and Commons, laid out by code templates. Cap $0.50 per college (target $0). Rules: [colleges_program/cost_plan.md](colleges_program/cost_plan.md).
  - **Owner direction, Wit Cards (16 Dec 2026):**
    - **Cards:** Inshorts-style (top half figure, bottom half text). Tinder swipe: right = next, left = previous. ⭐ Important balloon button → Important section. Power balloon button → Exam shortcut / Insight / Example (+ Trap). Every card gets a figure.
    - **Figures:** free sources first, AI (Nano Banana) only if free fails, **$100 total limit**. One harvest run per chapter, cached, so free sources are never revisited.
    - **CTO legal rule:** figures come only from sources whose licence allows use in our app: Wikimedia Commons, OpenStax (CC BY), NCERT's own open repository NROER (CC BY-SA), Servier Medical Art (CC BY), Bioicons, NASA / NIH / CDC public domain, PhET (CC BY), and Google used only as a *finder* with its Creative-Commons filter, with the licence re-checked on the source page. Pinterest, Reddit, Quora, Google Images in general, and figures scanned from NCERT books are **not used**, because they belong to others and risk a Play Store takedown. AI fills that step instead. AI figures are drawn **without text**, and labels are overlaid by code.
    - "Witcircle" = JEELIVE's new name; same GitHub repo for the sync.
    - Order: Phase 58 (engineering 51–100) → Phase 59 (Wit Cards v2 look + interactions) → Phase 60 (figure + content engine pilot on 1 chapter) → chapter batches.
    - **Phase 58 DONE (16 Dec 2026):** 47 colleges (51–100) on v2, engineering v2 = 96 colleges, release r-ed197ab6d4b54287. Independent test iteration_80: 22/22 Phase 58 checks pass; full e1_tests triage 46 stale + 10 flaky, 0 real regressions. Plan targets missed (must met): median 5 facility segments, 9 sections, 12/47 colleges above $0.03.
    - **Phase 59 DONE (16 Dec 2026):** Wit Cards v2 look + swipe + Important + Power. Independent test iteration_81: 12/0; frame-drop count only measurable on production build (builder: 1 dropped p95). Owner look score (Q-559) pending.
    - **Phase 60 started:** figure + content engine pilot on Laws of Motion ([requirement](phase60/requirement.md), [journeys](phase60/journeys.md)).
      - CTO decisions (16 Dec): pilot cap raised $3 → $4.30 for quality fixes; strict figure bar (no sketches, slide captures, baked sentence text, non-NCERT notation, wrong physics or wrong scene). Q-567 free share (≥ 50 %) downgraded to a tracked number on the pilot: quality wins over free share. Phase 61 cost lever = more figure sharing + Commons-first (projected $63 / 15,000 cards); cheaper image model is the backup.
      - **Phase 60 DONE (16 Dec):** independent retest iteration_83: 9/9 pass, 0 weak figures, 0 physics errors. Live: 120 cards, 38 figures (5 free, 33 AI), pilot spend $4.64. Open: owner score Q-574; 3 loose-fit cards (s05-09 apple–Earth arrow, gun-recoil border, air-hockey on Aristotle cards) → Phase 61. Q-565 projection to be proven in Phase 61.
  - **Owner verdict + direction, Wit Cards (17 Dec 2026, binding; supersedes the "more figure sharing" lever and the "keep cores short" pilot rule):**
    - Score **5 / 100** for the Laws of Motion pilot: "Images were repeated and unrelated. Content was too less. The content is very bad. Very very bad."
    - **Screens:** chapter Wit Cards stay in **Chapter Stories, the Instagram tap-tap viewer, exactly as originally built** (Home grid → subject → chapter → stories). "Beautiful, but it doesn't have content." **Inshorts + Tinder swipe only for the Important cards** (owner liked it). Revert anything else.
    - **Scope:** finish Wit Cards for **all chapters of Physics, Chemistry, Maths and Biology**.
    - **Budget:** **under $100 in total for all four subjects, counting all Emergent Universal Key usage (text AI + vision + image generation).** The pilot's $4.64 counts inside it. (Agent build credits are not metered by the app; kept lean.)
    - Owner delegated every decision ("do not ask me"), work in small isolated pockets.
  - **CTO plan (17 Dec 2026):**
    - **Phase 61:** UI lock (stories as built; Tinder/Inshorts only for Important) + content engine v2 (rich, NCERT-grounded, teacher-quality cards) + figure engine v2 (**one unique, card-specific figure per card, never repeated in a chapter**; code-drawn Figure Kit first for Physics / Maths / Chemistry, Commons first for Biology, AI only for gaps) + a model bake-off; re-do Laws of Motion as the gold chapter. Gate: independent quality review.
    - **Phases 62–65:** Physics → Chemistry → Maths → Biology, every chapter, in batches, with a hard global $100 ledger cap and per-subject caps. NEET Physics / Chemistry reuse the same NCERT-chapter cards.
    - **Phase 61 result (17 Dec):** gold Laws of Motion 118 v3 cards; independent re-review iteration_87: content 0 errors on a fresh 30 (rubric ≈ 8.3), stories / Important / stars / regression pass; remaining figure label-collision + figure↔card mismatch fixes turned into code gates. Model: Gemini 3 Flash drafts + Gemini verify + Haiku arbitration + Haiku 15 % spot-check. Buckets rebalanced: physics 22 / chemistry 16.5 / maths 19.6 / biology 25.1 / reserve ≈ 7.8; floor 80 cards per chapter. Spent $9.09.
    - **Phase 62 started:** Physics rollout, batch 1 = Units and Measurement, Motion in a Straight Line, Current Electricity ([requirement](phase62/requirement.md)).
    - **Phase 62 status (18 Dec):** 27 Physics chapters live (Atoms running; Experimental Skills deferred to end top-up, from NCERT Lab Manual). Reviews iteration_88–91: content numbers almost always right (1 wrong in 34 last batch), rubric ≈ 8.1–8.3; figure defects ≈ 25 % in samples; text-figure share 18–69 % in late chapters (caps: visual 15 %, concept-heavy 25 %). CTO rules added: code gates for every defect class found, template-first cards with capability pre-flight, continuous Commons photo lane, pipelined reviews (builder runs batch N+1 while batch N is reviewed), 2 chapters in parallel. Spend ≈ $34.5. $0.85 moved biology → physics for Atoms. Phase 62-UI (Important glossy blood red) built by the Expo specialist.
  - **Owner image rule, Wit Cards (18 Dec 2026, binding; supersedes the "CTO legal rule" on line 133):** internet images first, AI image generation only after every web source fails (hard cap $0.50 total). The owner chose to **use any image found, with credit**, and accepts the copyright risk. Source order, best first:
    1. Free-licensed: OpenStax, Openverse, Commons, US-gov public domain, Servier, Bioicons, PhET.
    2. NCERT/CBSE figures from the official PDFs.
    3. Owned images found via Google Images, Pinterest, Reddit, Quora and education sites, traced to the original uploader.
    - When match quality is equal, a free licence wins.
    - Every image stores its source page, owner and fetch date, and gets a credit line in the Power sheet.
    - A per-image and per-domain kill switch answers complaints within minutes.
    - Figure order per card: exact code drawing for numeric or worked-example cards → best web image → text box → AI.
    - Repass: replace the 858 text-box figures and the 90 AI images (vision cap $3, bucket `webimg`).
    - Ledger on 18 Dec: $45.68 spent. Text $37.75, vision $4.33, AI images $2.60, checks $0.97.
    - **Owner (18 Dec): quality far above money.** Pick the best image, not the first acceptable one.
      - Up to 12 candidates per card; 8 scored with a rubric: concept, NCERT match, phone clarity, clean, looks.
      - Concept and clarity must score ≥8; a stronger model breaks close calls.
      - Vision cap $6. The $100 total still holds.
      - No verification step is ever dropped to save money.
    - **Budget plan (CTO, 19 Dec):** $61.63 spent; $38.37 left; the full remaining scope needs about $56–64 even after the zero-quality-loss cost levers (preflight memo, carry verified figures, two-tier screening, code-first, stop rules, caching if billed lower). The money is split by exam weight:
      - all 8 held Chemistry chapters, about $6.5;
      - about 18 top-weight NEET Biology chapters, about $20;
      - about 12 top-weight JEE Maths chapters, about $10–11.
      Subjects are interleaved. The rest stay "pending budget" and are never drafted thin. Finishing every chapter needs about $20–26 above the $100 cap; that's the owner's call whenever they want it.
  - **Owner top-up (19 Dec 2026):** the Wit Cards hard cap rises from $100 to **$160** (+$60).
    - Bucket split:
      - Biology +$28 (20 chapters)
      - Maths +$19.5 (15 chapters, including full Integrals XII)
      - Chemistry +$5.5 (Organic basics, p-Block, Biomolecules, Practical)
      - Physics +$1.2 (Experimental Skills)
      - Quality repass +$3
      - The rest goes to the reserve, with the $3 final-fix stop.
    - Every syllabus chapter ships. Chapters still under their picture bar after kits and one retry ship as "shipped under bar", provided verification passes, images score ≥8 and text boxes are honest.
    - Independent check after each batch of about 10 chapters.
  - **Owner target (19 Dec 2026): Biology = 6,000 live cards.** NEET Biology is tested NCERT line by line.
    - Order: first all 32 Biology chapters go live under the $160 plan (breadth), then depth is added by NEET weight.
    - Per-chapter targets follow NCERT section length and NEET weight.
    - Depth cards must each be a distinct NCERT fact. A strict near-duplicate gate applies, and cards link to live NEET past-paper questions where those exist.
    - A $2 depth pilot runs on Human Reproduction to measure cost per card before scaling; the pilot's result sets the top-up estimate for the full 6,000.
  - **Owner top-up 2 (19 Dec 2026):** +$40, so the hard cap is now **$200**. All $40 goes into the bucket `biology-depth`, used only to deepen Biology toward 6,000 cards after breadth is done and the pilot passes an independent review. At the estimated ~$0.015–0.018 per card, this gives about 2,200–2,600 depth cards, for a Biology total of roughly 4,600–5,000; reaching the full 6,000 would need about $15–25 more.
  - **Biology depth outcome (19–20 Dec 2026):** measured NCERT Biology at about 5,050 distinct atomic facts. The target is now every distinct NCERT Biology fact covered at single-fact granularity, which gives an honest range of about 3,500–4,400 cards; 6,000 isn't reachable without padding.
    - Figures on depth cards, in order: kit highlight first; web search only for structures, organisms or apparatus; otherwise the key-fact card face.
    - Fact extraction includes tables, figure captions, boxes and summaries.
  - **NEET-plus Biology (owner question, 20 Dec 2026; CTO decision):** NEET Biology is about 94–99% NCERT-line based (2025: 5 out-of-NCERT questions; 2026: 1). Instead of 2,000 padded cards, we add only verifiable beyond-NCERT content that is inside the NMC NEET 2026 syllabus:
    1. NMC syllabus topics dropped from rationalised NCERT, grounded in the pre-2023 NCERT editions (What is living, morphology modifications, frog, abiotic factors/adaptations, plus whatever else the diff finds).
    2. NCERT Exemplar facts.
    3. Facts from real NEET past-paper questions that sit outside NCERT.

    These cards carry a "Beyond NCERT" tag and a source line. Bucket `neet-plus` $18, taken from biology-depth after depth's needs. Expected yield is about 700–1,100 genuine cards.

    A $0 audit flags live cards on topics the NMC syllabus excludes.
  - **Owner top-up 3 (20 Dec 2026): +$100, so the hard cap is now $300.** JEE coverage targets: Chemistry 90%, Physics 80%, Maths 80% of NCERT facts. The owner asked for "perfect, aesthetic appealing".
    - Buckets:

      | Bucket | Amount |
      |---|---|
      | chem-fill | $46 |
      | phy-fill | $13 |
      | math-fill2 | $34 |
      | visual-repass | $4 |
      | reserve | +$3 (final reserve $6) |

    - Fill cards use the full figure ladder: exact kit drawing, then web image scoring ≥8, then key-fact card face; target ≤35% card faces.
    - A 2-chapter Maths sample refits the estimate first; any spare goes to Chemistry, then Physics.
    - Independent check after every ~6 filled chapters.
  - **Owner top-up 4 (20 Dec 2026): +$200, so the hard cap is now $500.** Owner: "perfect, very aesthetic, very appealing". All of it goes on quality and visuals, none on padding:

    | Bucket | Amount | Purpose |
    |---|---|---|
    | chem-fill, phy-fill, math-fill2 | +$31 | JEE targets raised to Chemistry 95%, Physics 90%, Maths 90% |
    | visual-repass | +$40 | Upgrade card faces and text boxes to kit or web figures, in all subjects |
    | ai-illus | $60 | Label-free premium AI illustrations as the rung between web and card face. 30-card pilot first, capped at $2, then an independent review |
    | final-audit | $35 | Strong-model second-opinion accuracy audit of every live card, run last |
    | JEE links | +$5 | "Asked in JEE Main" links |
    | neet-plus | +$8 | NCERT Exemplar source |
    | reserve | +$10 | Final reserve becomes $16 |
    | contingency | $11 | Held for unplanned needs |

  - **Phase 63 Liquid Glass UI: DONE (20 Dec 2026, iteration_104 15/15, iteration_106 17/18 with 1 stale check).** Built by the Expo specialist in pockets 63a–e:
    - one Liquid Glass material: native iOS 26 GlassView, Android dimezis blur, web backdrop-filter, and a tinted fallback;
    - droplet selection lens and press glow;
    - aurora backdrop;
    - LiquidOrb: the red-liquid Quiz portal and coloured liquid Explore tiles (Physics cyan, Chemistry emerald, Maths violet, Colleges gold);
    - the Colleges, Me and auth glass;
    - segmented tabs matched to the owner's reference (a raised glass track, a convex droplet dome, the red gel Important pill).

    Rapid Fire and Rank were left JEELIVE-identical. Still to check on a real phone: the reference likeness, native iOS 26 glass and Android blur.
  - **Phase 66 Stories rings live: DONE (iteration_107, 11/12).** 14 rings of about 40 slides each, built only from verified Wit Cards at $0, with "Asked in" and Beyond NCERT tags and an Open card button; rebuilt automatically after content changes.
  - **Match roadmap (owner, 20 Dec 2026, revised): 30 phases × up to 25 small pockets. Programme spend cap is $100 (owner), inside the $500 global cap; use existing data first. JEE playable by phase 6 and perfect by phase 10; NEET (adds Botany + Zoology) perfect by phase 16; English 5 phases, Logical Reasoning 4, final polish 5. The CTO decides the details.
    - **Owner budget revision (21 Dec 2026):** per-subject caps replace the single $100 cap. Physics $25, Chemistry $40 (inorganic + organic), Maths $25, Biology $50 (Botany $25 + Zoology $25), English $25 and Logical Reasoning $25. Whatever a subject leaves unspent carries forward to the next one. Shared costs (pilots, the q0 recheck) count as already spent, $4.26 at that date.
    - **Owner look (21 Dec 2026):** a colourful board of glossy water-droplet glass, using circles and squares as in the owner's reference (phase94b/ref/owner_ref_colourful.webp). This supersedes the red/white tiles.
    - **Owner roadmap revision (21 Dec 2026): 32 phases.** JEE perfect moves to **phase 12** (more JEE polish); NEET perfect by phase 18; English phases 19–23; Logical Reasoning 24–27; final polish 28–32. Owner also asked for the **full Rapid Fire–style multiplayer for Match**. Friends are already one list across the app (rf_friends), so Rapid Fire friends show up in Match automatically and the reverse.
      - **W6 / 95 status (22 Dec 2026): code DONE.** Independent retest iteration_121: 6/6 pass, 0 bugs (resume verified 6/6 runs; per-round log cap `log_too_long`; portal flags untouched). The JEE flag stays OFF until the Maths all-Pro content is reviewed and the owner does a real-phone check.
      - W7 / 96 **Multiplayer 1** (started 22 Dec: 96a backend by the builder, then 96b duel UI by the Expo specialist; [requirement](phase96/requirement.md), [journeys](phase96/journeys.md)): live 1v1 (Quick Match + friend code, same deck/seed for both players, live opponent score, lives and tiles left, practice bot), rematch (Badla), spectate, server replay of each player's log
      - **W7 / 96 status: DONE** (iteration_122 16/16, iteration_123 6/6, 0 bugs).
      - **W8 / 97 status: DONE (22 Dec).** iteration_100 (forced summary) and iteration_124: 8/8 pass, 0 bugs; one timing-dependent browser check is a test-design issue whose rule is covered by backend tests.
        - Economy (CTO): calibrated to an RF student model of 60 XP/min and 14 coins/min. Daily caps are 3,600 XP and 850 coins (a 1-hour session).
        - [requirement](phase97/requirement.md), [journeys](phase97/journeys.md).
      - W8 / 97 **Rewards + Multiplayer 2**: XP and diamonds only for server-verified games, rooms (invite up to 4 friends), Gang War, Cups + Cup Night, Friends League + All India boards for Match
      - **W9 / 98 status: DONE (22 Dec).** iteration_125: 14 pass, 0 bugs. Built: Revise (Leitner 1/3/7/16/35), Open card and star on every results row, the Learned card, the L1–10 nudge, and Report a tile with a 3-reporter pause.
        - Question-sourced sets (138) show "Open chapter".
        - [requirement](phase98/requirement.md), [journeys](phase98/journeys.md).
      - **Release R1 (owner, 22 Dec): deploy with Match ON for JEE.**
        - Production has its own Mongo. Match content and the full Wit Cards set (13,403; the bundle had 40) must ship through repo bundles.
        - The flag comes from backend/data/match_release/portal.json, applied in production only, so no owner secrets are needed.
        - Plan: [deploy_readiness](phase98/deploy_readiness.md), [release_r1](phase98/release_r1.md).
      - **Owner art (22 Dec) for the L1/L2 visuals.** These are public owner URLs, used exactly and only cropped.
        - **Home Wit Cards grid: 6 tiles.**
          - JEE: Physics, Chemistry, Maths, English, LR, College. English and LR say "coming soon" until phases 19–27.
          - NEET: Botany, Zoology, Physics, Chemistry, College, Profile. The Profile tile was generated to match; the owner may replace it.
          - There is no Biology tile on NEET.
        - **Stories circles.**
          - JEE: Dream (College bubble), Physics, Chemistry and Maths (portal or story rings), then English and LR (Soon).
          - NEET: Dream, Physics, Chemistry, Botany, Zoology. No Biology anywhere.
          - The NEET Match portals will later be Physics, Chemistry, Botany and Zoology.
        - **Home background:** sky-blue water droplets in light mode for both exams, navy droplets in dark mode.
      - **Owner art v3 (23 Dec, "design bekar hai, feedback liya"), supersedes the 22 Dec tile and bubble art where new art exists** ([requirement](phase103/requirement.md), [journeys](phase103/journeys.md)):
        - New clear-glass tiles with red labels: Physics, Chemistry, Maths, English, LR, College (the red-label College replaces the pink one). NEET Physics, Chemistry and College use the same new tiles. Botany, Zoology and Profile keep their art until the owner sends new ones.
        - New Stories bubbles: Physics (Atom), Chemistry (Flask), Maths (π), English, LR (Puzzle) and College/Dream (Cap). The JEE set is complete. The NEET set (Botany, Zoology and Profile tiles; Botany and Zoology bubbles) arrived the same day, so all Home art is now owner art v3.
        - Lighter Home background. The droplets move to the sides, so the middle, behind the tiles, stays clean.
        - On a fold or tablet, the tiles must not look pasted onto a white screen: no white squares, no empty white side areas, tiles sized and spaced for the wide screen.
      - W9 / 98 Learning depth (end-of-round review linked to Wit Cards, spaced repetition of missed sets, report a tile)
      - **Owner order (22 Dec):**
        - Finish L2 visuals.
        - Complete JEE Match: W10/99 content QA, W11/100 polish, W12/101 JEE PERFECT.
        - Then S1 "whole app fast and stable", with a special focus on Colleges ([phase102](phase102/requirement.md)).
        - Then NEET Match.
        - English and LR come LAST.
      - **Owner order (23 Dec), supersedes the order above:**
        - Finish Phase 103/103b: v4 small-word tiles, and only 15% of the droplets.
        - Then, immediately, S1/102 whole-app speed: Home load and scroll, all of Colleges, every screen open.
        - Then W11, then W12, then NEET, then English and LR.
        - No pauses and no status stops: root decides as CEO.
      - **Phase 104 Formula section (owner, 23 Dec, before the fork)** ([requirement](phase104/requirement.md), [journeys](phase104/journeys.md)):
        - The JEE Home rings became Match portals, so the old Stories formula content moves to "Formula".
        - Each Wit Cards subject screen gets a Class 11 / Class 12 ring row above Important.
        - Home gets a coloured-star "Formula" bubble after "+ Dream College", which opens a Formula screen with all the exam's rings.
        - The Dream College empty bubble gets a 3D arrow-on-target icon (REQ-10411).
        - After that, the JEE Match portal turns ON in preview (REQ-10410).
        - **Revised 24 Dec (owner, forked session):** ⭐ Formula comes FIRST on the Home row (before Dream). On JEE Home, ONE rotating ∞ "Match" bubble (colourful infinity in a glass circle) replaces the three subject Match rings (their code is kept). Tapping it opens Match setup, where the subjects are big glass tabs, each in its own colour, with that tab's chapters to select (choices kept across tabs). NEET gets the ∞ only when NEET Match goes live. Formula and Match art are root-generated in the owner-bubble style (URLs in phase104/requirement.md). Supersedes JRN-9501, JRN-9502 and JRN-9402.
        - **Owner standing order (24 Dec):** "Dont ask me anything … use your brilliance to call the decisions." Root decides everything except Deploy, keys/accounts, his phone checks and new owner art. Botany/Zoology low-contrast labels: owner said keep as is.
        - **Speed must be measured for both the web link and the installed app** (owner uses both).
        - **Status 27 Dec (launch track):** P107–P119 DONE; Deploy candidate commit b9f5dbd7. P119 launch regression iteration_130: 12/12 passed, 0 bugs. Waiting on the owner's Deploy and Publish of a new Android build (P120). After Deploy, root runs the P107 smoke scripts and edge checks against production, then reads `/owner-speed`. lab Speed Score: production export 61 → **75** (best runs 78), public preview 30 → **56**. The ≥ 80 Must is NOT met in the lab. S7 janky navigation frames (15 %) is the main blocker. The real-phone meter is live: `/perf-lab`, beacons at `/api/perf/v1/beacon`. Next: the owner Deploys and installs a new Android build (no OTA), then root reads his phone sessions and targets the worst phone metric. Phase 104 DONE (iteration_126 8/8). Phase 105 parts 1+2 DONE (iteration_127/128/129, no bugs). Met: tap p95 152 ms, API p95 ≤ 88 ms, loop lag ≤ 109 ms, Colleges 0 blanks / ~57 fps, Story open ≤ 1.22 s, 0 crashes in a 30-min soak. Missed on web: cold start ~4.8–5.1 s, warm ~3.7 s, longest task ~424 ms, Colleges after a Home return ~2.75 s. The rest is limited by the shared web bundle (`metro.config.js` is protected); native uses Hermes. The 8 EXITED content lanes are intentionally not restarted (no budget). Waiting on the owner's Deploy and his phone checks. All of this is in preview only.
      - **Phase 105 S2, "butter smooth everywhere" (owner overnight order, 23 Dec)** ([requirement](phase105/requirement.md), [journeys](phase105/journeys.md)): every touch and every screen, warm-start cache, prefetch, render, animation, bundle, backend and image pockets, and a low-end tier. It absorbs Phase 102 part 3.
      - W10 / 99 JEE content QA (strong-model audit, level calibration from play data, Physics/Chemistry coverage repair, Maths)
      - W11 / 100 JEE polish (low-end Android performance, sound and haptics, accessibility, onboarding)
      - **W12 / 101 JEE PERFECT** (full JEE regression and a real-phone pass by the owner)
      - S1 / 102 Whole app fast and stable, Colleges first, ready for the Play Store
      - NEET: W13–W17 Biology factory, Botany 11/12, Zoology 11/12 · **W18 NEET PERFECT** (NEET rings become portals; Stories UI retired safely)
      - English W19–W23 · LR W24–W27 · Final W28 public API, W29 SDK, W30 performance/offline final, W31 abuse checks + full regression, W32 launch readiness
      - The phase lists below (W7–W30) are the original plan; the list above replaces their numbering.
    Each phase's pockets are written when it starts, from what earlier phases actually delivered. Phase numbers 90–119 = Match W1–W30:**
    - **JEE track**
      - W1 / 90 POC: portable rules engine + droplet board feel test at a preview-only dev route + content pilot on 2 JEE chapters (Laws of Motion; Chemical Bonding), with cost and yield measured ([requirement](phase90/requirement.md), [journeys](phase90/journeys.md))
      - W2 / 91 Engine v1 (full rules, spawn solver, combos, golden vectors, Python parity) + content schema + API v1 `/api/match/v1` + importer gates
      - W3 / 92 Content factory v1 (calibrated on the pilot, own budget bucket) + JEE Physics sets
      - W4 / 93 JEE Chemistry + Maths sets
      - W5 / 94 Game UI v1: subject portal → chapters (multi / all) → level 1–100 with per-chapter memory (server + offline) → board → results, in Liquid Glass droplets. **Part A (setup flow) BUILT 20 Dec by the Expo specialist, flag-gated, builder checks 7/7; independent test pending, together with W1** ([94a requirement](phase94/requirement.md))
      - **W6 / 95 JEE PLAYABLE:** JEE Home rings become Match portals (Dream ring stays). Basic learned moments, progress saved. NEET rings keep Stories until NEET's game is ready, so no feature is lost
      - W7 / 96 Learning depth: learned card, long-press peek, low-level hints, end-of-game review linking to Wit Cards, spaced repetition of missed sets
      - W8 / 97 Progress and rewards inside the existing economy, with server replay checks (Phase 71 abuse rules), plus offline content packs
      - W9 / 98 JEE content QA: strong-model audit of every set, level calibration from play data, "report a tile"
      - **W10 / 99 JEE PERFECT:** performance on low-end Android, sound and haptics, accessibility, Rank tie-in (weekly boards, same-seed friend challenge), full JEE regression
    - **NEET track** (Physics and Chemistry are shared with JEE)
      - W11 / 100 Biology factory adaptation (concept, process and structure anchors) + Botany pilot
      - W12 / 101 Botany 11 · W13 / 102 Botany 12 · W14 / 103 Zoology 11 · W15 / 104 Zoology 12
      - **W16 / 105 NEET PERFECT:** NEET rings become portals, the Stories UI is retired safely (shared Viewer exports kept, Stories backend dormant), NEET QA + regression
    - **English** (a JEE section, BITSAT-style): W17 / 106 syllabus + source plan (Rapid Fire English 2,667 Qs) · W18 / 107 factory + pilot · W19 / 108 vocabulary and idioms · W20 / 109 grammar · W21 / 110 QA + portal live
    - **Logical Reasoning** (a JEE section): W22 / 111 tile design for LR + pilot (Rapid Fire LR 2,755 Qs) · W23 / 112 LR sets · W24 / 113 series and pattern tiles · W25 / 114 QA + portal live
    - **Final polish:** W26 / 115 public API (keys, rate limits, metering, docs, web embed) · W27 / 116 SDK (standalone engine package, Python validator, headless player) · W28 / 117 performance, weight, offline final · W29 / 118 abuse checks + full regression · W30 / 119 launch readiness for Match
  - **Phase 76 premium glass key-fact faces: DONE (iteration_112, 10/10, 0 bugs).** v2 anti-duplication: the same sentence never shows twice on one screen, and when a chip repeats the typeset formula, the slim strip shows instead (Stories + Important). Chip sweep ($0) fixed 41 defective chips. Native phone rendering still needs a check on a real phone. → F-54 ([requirement](phase76/requirement.md), [journeys](phase76/journeys.md)).
  - **Phase 75 owner's ruby logo: DONE (iteration_111, 6/6, 0 bugs; matte polish done afterwards).** Native phone splash still needs a check on a real phone.
  - **Phase 74 Supabase storage step 1: DONE (iteration_110, 9/9, 0 bugs, 20 Dec 2026).** 116k saved pages plus 3,477 college files copied and verified, new pages stored remote-only, daily backup and restore drill proven, 0 key leaks, $0. The 7-day clean-running clock runs from 20 Dec, so on or after 27 Dec ask the owner to OK deleting the local copies and running compact (runbook: phase74/compact_runbook.md). Phase 74b (student pictures) follows after that.
  - **Phase 74 Supabase storage step 1 (owner-approved bucket plan, 20 Dec 2026):** buckets + research cache + daily backups → F-51 ([requirement](phase74/requirement.md), [journeys](phase74/journeys.md)). **Phase 74b** moves student pictures → F-52, after 74 is proven. Disk finding (20 Dec): the "hidden" ~6 GB is not a platform fault. MongoDB (/data/db, 2.5 GB, mostly the `wc_harvest` saved-page cache of 113k pages ≈ 4.6 GB raw), platform tools in /root (3.4 GB, not ours) and /var/log (277 MB, about 200 MB of old rotated Mongo logs) all share the /app disk.
  - **Phase 73a icon, splash and hand-off: DONE (iteration_108).** New icon: a red-liquid glass orb with a white W on the navy aurora.
  - **Phase 71 speed, security and launch hygiene:** in progress (docs in phase71/).
  - **Infrastructure note (20 Dec):** the /app volume was 97% full, with about 6 GB not visible from the container. 271 MB was freed, lane scratch moved to /tmp, and a disk guard now pauses paid lanes below 400 MB free. Support advises emailing support@emergent.sh.
  - **Remaining work after Wit Cards content (CTO plan, 18 Dec 2026; status from code audit):**
    - Phase 66 Stories content: rings still "soon" with 10 sample slides each; fill each JEE/NEET ring with its top formulas selected from the live Wit Cards' checked `formula` fields (no new AI writing; $0), then rings go live.
    - Phase 67 Liquid Glass 38a–c (docs ready in phase38/), UI-only pockets by the Expo specialist, after the content runs finish.
    - Phase 68 Owner page (owner sign-in, story order / live-soon-hidden, content fixes, simple numbers).
    - Phase 69 Colleges engineering 101–200 and medical 101–200 (zero-AI facts engine; v2 segmented design), plus retry of held colleges.
    - Phase 70 Content quality pass (Rapid Fire NEET pilot review; Wit Cards sampling audit). **NEET Biology Rapid Fire questions come from Witcircle (the JEELIVE GitHub repo, renamed; owner, 18 Dec 2026)** via the Phase 33 sync — no AI writing, no budget. ≈ 2,898 NEET Biology questions held from the 12 Dec copy; a GitHub dry-run + apply pulls what the owner adds.
    - Phase 71 Whole-app speed pass (slim shell, Lighthouse), security pass (PIN limits, anti-cheat, guest abuse), Terms page, night reminder, remove /design-lab.
    - Phase 72 Mission tab (owner: "last me banayenge"; CTO designs it from the app's goals unless the owner sends his idea).
    - Phase 73 App icon, splash, store pictures, full regression, store readiness; Android APK (only the owner can press Publish).
    - NEET Rank beyond MCC 2025 (NTA marks → rank, state counselling) waits on official data releases.
  - **Owner direction (16 Dec 2026):**
    - Phase 55: remove ALL college photos (own + representative) and their stored files.
    - Phase 56: engineering UNFROZEN for content. Content v2: a segmented, sectioned design and rich facilities from the official website (≤ 10 pages) + Wikipedia. AI may only **extract** facts with verified exact quotes into a fixed schema; it never writes text. Pilot of 5, then Phases 57–58 for the rest of engineering 1–100.
  - **Owner direction (15 Dec 2026, after testing on his Android phone):** "College section 2 / 100, target 92 / 100; content 30 / 100, not presentable". Decisions:
    - **Engineering 1–100 is FROZEN** ("what's done is done"): no more content changes there until the owner says so.
    - **Medical only, 100 colleges max for now.**
    - **Order:** Phase 49 Speed + stability (P0) → Phase 50 Medical presentation + in-place reading + NEET Cut off in Rank, connected to the college cut-offs → Phase 51 Medical photos (main building, academic block, hospital, hostel, mess, amenities) + official fees + updates + hostel life → Phases 52–54 Medical 26–100 at the new standard → stop and wait for the owner.
    - Phase 48q ("quality round for all colleges") is superseded: its medical parts move into Phase 51, and its engineering parts are dropped (frozen).
  - **Photo vision check (CTO, Phase 48):** the only AI use allowed in college content. A yes / no vision label keeps or rejects a photo; no AI text ever enters the app. Capped at $0.05 per college (owner cap $0.50), logged in the cost ledger.
  - **Phase 43 (a/b/c), decided by the CTO (15 Dec 2026):**
    - 43a → Free-facts engine: settle the 44 "needs match" entries, Wikidata extras (founder, motto, area, students, famous alumni, fests / clubs), NIRF multi-year + every category + % placed / research / patents, group-level official fees, photo variety, "Official website" on every section, types from Wikidata, MCC PwD rows, never-downgrade rule, background batch mode + numbers-only report + cost ledger. Dry runs only → F-37, F-38 ([requirement](phase43a/requirement.md), [journeys](phase43a/journeys.md))
    - 43b → 5-college pilot live in preview: IIT Bombay, NIT Trichy, VIT Vellore, AIIMS New Delhi, Madras Medical College → F-37, F-38 ([requirement](phase43b/requirement.md), [journeys](phase43b/journeys.md))
    - 43c → Speed gate (tap ≤ 100 ms p95 on the production export, cold open, memory) + production data path (colleges reach production on deploy, idempotent, test fixtures never ship) + deploy dry-run + pocket workflow doc for 44–59 → F-34, F-37, F-38 ([requirement](phase43c/requirement.md), [journeys](phase43c/journeys.md))
    - Then batches 44–59 (Phase 44 = engineering 1–25: [requirement](phase44/requirement.md), [journeys](phase44/journeys.md)); Liquid Glass 38a → 38c overlaps with later batches.
  - **Phase 39 (a/b/c/d): Colleges 2.0, story colleges for JEE + NEET (owner, 14 Dec 2026; runs before Phase 38).** Each college has 12 stories, the first 3 about campus life. They come in a `college.v2` format for engineering and medical colleges, with 3–4 licensed photos per picture-led story, at least 3 ranking types, and official Updates links. The screens are the College cover and the College Story viewer. IIT Bombay and AIIMS New Delhi are the gold samples the owner reviews, and the final ChatGPT prompts and batch lists (by national ranking: 100 JEE → 100 NEET → …) follow that review. ([plan](phase39/plan.md))
  - **Phase 38 (a/b/c): Liquid Glass everywhere (owner, 14 Dec 2026).** Owner, verbatim: "I am not asking you to just see the toggle… I am asking you to see the lucidity, the effect… This lucidity is needed across the website and app. This liquidity is needed across the app… every tab will be different, every colour will be different." The owner's reference is 4 frames of a liquid-glass light/dark toggle (`design_refs/liquid_glass/`). The effect (thick clear glass, specular edge glints, lens depth, liquid motion) comes to every Wit Cards surface, and each tab keeps its own colours. 38a: the Liquid Glass kit plus a Design Lab sample, which the owner approves. 38b: roll it out to the Wit Cards screens. 38c: Home's finish, the bottom bar, and a speed pass on low-end Android. ([plan](phase38/plan.md))
  - **Phase 34c: Colour life (owner, 12 Dec 2026).** Study screens become multi-colour instead of monotone. Inner screens get a light teal base; JEE uses a light red accent; NEET uses light teal + light pink; each subject has its own hue; each Wit Card section has its own colour, with **exam shortcuts in green**. Home, Rapid Fire, Rank and Colleges' photo surfaces are untouched. ([requirement](phase34c/requirement.md))
  - **Phase 34: Stories.** 34a: story format + checker + importer; LaTeX formulas pre-rendered to SVG on our server (no maths library in the app); ChatGPT prompt for the owner; a small checked sample. 34b: JEELIVE's exact Stories viewer port (rings, cube turn, tap / hold / swipe, seen state, opens at the first unread). Content = top 200 formulas & facts per subject and class, written by the **owner with ChatGPT** from our prompts (final content phase).
  - **Phase 35: NEET Rank (JEELIVE's NEET Rank is due "in a few days").** 35a data via the Sync + marks → rank maths, 500-input parity; 35b NEET Rank World (JEELIVE look); 35c MCC (15% AIQ, deemed, AIIMS / JIPMER, central); 35d every state / UT 85% quota in batches of about 6 states; 35e Target / Compare / Dream for NEET; 35f 300 medical colleges on the Colleges screens. Only JEELIVE's data; nothing invented.
  - ~~Old split (superseded):~~
  - Phase 31 → Colleges foundation: the 500-college engineering master list, the 10-section content format + automatic checker + importer, the ChatGPT content kit, and 3 hand-checked sample colleges ([requirement](phase31/requirement.md), [journeys](phase31/journeys.md))
  - Phase 31b → College pictures: Wikimedia Commons pipeline, credits, object storage, previews, representative fallbacks, drawings
  - Phase 32 → College screens: Colleges home, College page, section reader, Dream (Colleges + Home Stories ring), Cut offs from Rank data
  - Phase 32b → Import the owner's ChatGPT files for all 500 engineering colleges (as they arrive)
  - NEET: 300 medical colleges on the same screens, with the NEET Rank phases
- Phase 27 → NEET central data (NTA + MCC), with sources → F-25
- Phase 28 → NEET state data, batch 1 → F-26
- Phase 29 → NEET state data, batch 2 → F-26
- Phase 30 → NEET state data, batch 3 (all remaining states and UTs) → F-26
- Phase 31 → NEET Rank World, Percentile chart, Target marks → F-27
- Phase 32 → NEET College World, cut offs, rounds, seats, compare, fees, shortlist, PDFs, share → F-28
- Phase 33 → Colleges for NEET → F-38
- Phase 34 → Stories mechanism → F-29
- Phase 35 → Stories content: Physics 11 / 12 (JEE and NEET selections), Maths 11 / 12 → F-30
- Phase 36 → Stories content: Chemistry 11 / 12 (JEE and NEET selections) → F-30
- Phase 37 → Stories content: Botany 11 / 12, Zoology 11 / 12 → F-30
- Phase 38 → Owner page → F-32
- Phase 39 → Content quality pass → F-33
- Phase 40 → Speed and lightness pass → F-34
- Phase 41 → Security, fairness, policies, night reminder → F-35
- Phase 42 → Mission → F-41
- Phase 43 → Icon, splash, store pictures, final regression, APK readiness → F-36, F-46
- **Phase 135** (owner, 30 Dec 2026) → Whole-path performance audit: measure 8 key journeys in a local production build with representative data, audit 8 sources of waste (N+1, indexes, sequential work, repeated work, renders, bundle, response size, early loading), rank the findings, fix the biggest confirmed one first, before/after under the same conditions. Preview only → F-34 → [requirement](phase135/requirement.md), [journeys](phase135/journeys.md) ✅ closed 30 Dec (Rapid Fire start −26.6 %; cold open not sped up)
- **Phase 136** (owner, 30 Dec 2026: "Neet ka match banao 40 dollar me. World best") → NEET Match round 3 on the Emergent key, new $40 bucket `neet-match-emergent-r3`. Order: pilot Sonnet 5.5 vs Opus 5.5 writer first, then top up the chapters closest to playable, then Botany and Zoology. Full manual review plus an independent 40-set review. Portal ON only at ≥ 35 playable chapters with Botany ≥ 6 and Zoology ≥ 6 → [requirement](phase136/requirement.md), [journeys](phase136/journeys.md) (paused for 137/138)
- **Phase 137** (owner, 30 Dec 2026) → Android release app crashes on the Galaxy Z Fold7 (Match, Wit Cards, Rapid Fire). Steps: find the cause, ship a safe build with minify/shrink off, handle fold/unfold, add crash details + owner crash list → [requirement](phase137/requirement.md), [journeys](phase137/journeys.md)
- **Phase 138** (owner, 31 Dec 2026) → Wit Cards: choose the chapter before cards start. Inside the viewer: top tabs (Chapter / Cards), a chooser with subject sub-tabs and a vertical chapter list, and a horizontal chapter strip in the static glass ("Liquid Glass") style. Ships in the same Android build as 137 → [requirement](phase138/requirement.md), [journeys](phase138/journeys.md)
- **Phase 139** (owner, 31 Dec 2026) → NEET Match: automatic NCERT tile check (Emergent, $5 cap). p-Block Elements built from the old NCERT, a declared exception because it is in the NEET syllabus. Physics round 4 (Emergent, $25 cap). Portal ON after a fresh 40-set review passes → [requirement](phase139/requirement.md), [journeys](phase139/journeys.md)
- **Phase 140** (owner, 31 Dec 2026) → Match rules 3.0.0: 300 s rounds, the ice "wall" 60 % less, the time bonus capped at pair points, a fresh Boards/Cups season → [requirement](phase140/requirement.md), [journeys](phase140/journeys.md)
- **Phase 141** (owner, 31 Dec 2026) → Simple clean glass UI, CRED-like (bigger, plain background, clean transparent glass: one rim + one soft shadow, no sheen/tint/art). Covers the background and Wit Cards first; every screen inherits it through the shared tokens. Light + dark → [requirement](phase141/requirement.md), [journeys](phase141/journeys.md)
  - **Revision 2** (owner, 31 Dec 23:28): CRED reference dropped; "Apple UI". Original colourful 2-column Home tiles and colours restored, with clear transparent glass and a thin light border (REQ-14111..14115). Done; tester iterations 152 + 153 passed (10/10).
- **Phase 139 R5 + Chemistry reuse + NMC scope sweep** (preview, 31 Dec): JEE Physics/Chemistry sets reused for NEET. NEET Physics 29/29 and Chemistry 21/21 playable. 1,324 live NEET sets after the $0 NMC 2026 scope sweep (release mr-8e863f0d422f). Spend r5 $7.28/$20, chem-reuse $1.09/$13. Six chapters sit at exactly 9 live. Backup integrity fixed (114/114 restore drill).
- **Phase 142** (owner, 1 Jan 2027) → Formula goes chapter-wise: pick a chapter, see ALL its formulas (no 3-per-chapter cap) plus up to 20 important facts, organised by topic. Built from live Wit Cards, $0 → [requirement](phase142/requirement.md), [journeys](phase142/journeys.md)
- **Phase 143** (owner, 1 Jan 2027) → Fact-led chapters (all Biology, p-Block and other descriptive chapters) open on "Top facts" (up to 50, ranked, topic-grouped, beautiful cards, top 10 "Must know"). Weak formulas are hidden, "Play this chapter" opens Match, and the six NEET Match chapters at 9 sets go to ≥12. $0 → [requirement](phase143/requirement.md), [journeys](phase143/journeys.md)
  - Done (preview): 46 fact-led chapters with hand-reviewed Top facts (16–50, median 44.5); thumbnails from a hand allow-list; 440 weak formulas hidden; history removed from Zaroori facts; thin chapters at 12. Tester iterations 155–157: facts pass; the last 3 thumbnails were fixed in ef4bac6b, and the tester's test passes.
- **Phase 144** (Jan 2027) → Play Store readiness fixes: real share link, test/admin screens and speed samples off in release builds, player Report/Block. Done (preview), commit 3fdcd3b7; tester iteration 158 passed 9/9 → [requirement](phase144/requirement.md), [journeys](phase144/journeys.md)

## UI/UX Rules
- **Placement = JEELIVE's** (owner, 10 Dec 2026): every screen keeps JEELIVE's layout and order of things. **Only the look and feel change.**
- **UX = JEELIVE's.** Same flows, rules, numbers and screen words (JEELIVE's Hinglish kept as written). Words that name JEELIVE become "Wit Cards". JEELIVE's original code and screens are in the project as a read-only reference.
- **Look = new.** Frosted and glossy glass surfaces on calm, deep backgrounds. Hairline rims, soft inner highlights and soft shadows. References: `/app/memory/product/design_refs/` (owner's 5 pictures): soft skeuomorphic glass blocks, glossy glass rings and orbs, glass OTP/picker controls, a glass segmented tab bar.
- **Two themes:** dark smoked glass and light pearl glass. Default follows the phone, with a manual choice in Me (opened from Home's profile button).
- **Elegance over play:** near-monochrome with **at most one quiet accent per theme** (ice periwinkle). The owner's one exception, on the Home 2×2 grid tiles' glass only: **a very faint baby-pink blush in light pearl glass, and a very faint blood-red (deep crimson) glow in dark smoked glass**. Thin line icons from one family. Gaming icons (trophies, swords, flames, cartoon coins) only where a feature truly needs one, and then drawn in the same refined line or glass style.
- **Theme families** (owner, 10 Dec 2026):
  - **Rank is inverted against Home:** Home light → Rank dark, Home dark → Rank light. Colleges is connected to Rank, so it takes Rank's inverted theme too (CTO).
  - Subject pages, Battles, Stories and Me align with Home.
  - ~~Quiz aligns with Home; Rapid Fire sophisticated and not vibrant~~ **SUPERSEDED (owner, Dec 2026: "the quiz of both is the worst… 10 out of 100… you dumbed it down"; chose "JEELIVE's look exactly, same art and layout").**
- **Rapid Fire = JEELIVE's look exactly (owner, Dec 2026):** the whole Rapid Fire world (arena, all five arena tabs, every play / match / result / cup / gang / store / trophy / profile screen) is a faithful port of JEELIVE's Rapid Fire UI: its "Blood Red Arena" tokens, Figtree font, illustrated art (winged diamond, 3D icons, scenes, emblems, gems, avatars, squads), glitter borders, layout and motion. One fixed look in both app themes, as in JEELIVE. Mechanics stay as built (already JEELIVE's). Only allowed differences: the word "Wit Cards" instead of JEELIVE, NEET support, features we added that JEELIVE lacks (drawn in JEELIVE's style), and replacing any art that copies someone else's character (e.g. "Kung-Fu Panda") with an original in the same style. The glass interaction kit and Phoenix-key rules above do not apply inside Rapid Fire. Home's bottom-bar Phoenix "Quiz" key stays as approved.
- ~~**Dark mode = Deep Maroon only**~~ **SUPERSEDED (owner, 12 Dec 2026: "Use this shade of navy blue instead of maroon. You cannot use maroon because it's very similar to RapidFire… do not use black, use white only… premium, elegant, dark… feels very light").**
- **Dark mode = Royal Navy only (owner reference `design_refs/navy_dark_ref.png`):** one dark palette, still no depth picker. Background: a soft diagonal gradient from deep teal-navy `#0E1C37` (top-left) through indigo-navy `#171A4E` / `#18194B` (centre, right) to `#102540` (bottom-right); never flat black. Cards / tiles: `#171A3B`-ish fill with a hairline rim `#383C5D`–`#2A2E52`; round buttons `#222745` with a faint rim. Accents from the reference: progress rings in a teal `#5CB8D0` → soft gold-olive `#B4BE84` sweep, royal-blue count badges `#2363EB`, warm gold dot `#E3B94E`. The Home tiles' faint deep-crimson glow is retired in dark (it fought the navy); tiles get a faint cool periwinkle sheen instead. Light theme, the approved light Home, Rapid Fire and Rank are untouched.
- **Dark text = white (owner, 12 Dec 2026):** in the dark theme, all text and line icons are white: titles / labels / numbers pure white `#FFFFFF`–`#EEF0FD`, small or secondary lines a soft white-lavender `#DFE4FF` / `#C4C9E5` (never grey-black, never red). No black text anywhere in dark.
- **Light theme text clarity (owner, Dec 2026: "the words like Physics, Chemistry have a shadow, so there is no clarity… should become clearer without any shadows"):** in the light theme, labels and titles (Home grid names Physics / Chemistry / Mathematics / Biology / Colleges, Rank card titles, subject and chapter titles, every similar label) get **no text shadow / glow**; crisp, solid, high-clarity text. Layout, colours and glass of light Home otherwise unchanged. Done in Phase 26.
- **Rank = JEELIVE's look exactly (owner, Dec 2026: "Rank bhi exactly JEE app jaisa hi banana hai, no changes in size of rank, everything… woh kuch zyada hi achha bana hai"):** the whole Rank tab (shell, tool grid, Meri details, Rank World, Percentile chart, Cut off, Target marks, College World, Compare, Dream college, Rounds, seat lists, sheets, share cards, other exams, and NEET Rank built in the same style) is a faithful port of JEELIVE's Rank UI code (`frontend/app/(tabs)/rank.tsx`, `src/rank/**`, `src/dream/**`, `rankColors` in `src/theme.ts`): same sizes, spacing, fonts, colours, art, copy and motion. JEELIVE's Rank is one fixed look, so **the "Rank inverted against Home" rule is SUPERSEDED**; Rank keeps JEELIVE's own look in both app themes. Colleges follows Rank (JEELIVE's Rank look). Only allowed differences: "Wit Cards" wording, NEET, data calls to our own server. Phase 22's tested maths and account sync stay; only its look is re-ported.
- **Wit Card design:** each card is a small masterpiece:
  - a clear title
  - a theme-aware vector diagram (light, crisp, never a heavy picture)
  - the exam shortcut / trick
  - the exam insight (the hook)
  - formulas rendered beautifully
- **Glass interaction kit** (owner's 3 videos, 11 Dec 2026, "use all of these"): `design_refs/videos/MOTION_GUIDE.md` maps every pattern to where it's used. Built once as shared components and reused in every phase (PIN digit boxes, glossy segmented lens, toggles, stepper, chips, drum picker, skeleton shimmer, toasts, star bounce, radar matchmaking, cover flow, swipe actions …).
- **Phoenix key:** the raised middle key of the bottom bar, named "Quiz". It's a refined emblem in our glass look, never a fire-coloured game picture. The whole key contrasts with its bar: **a light pearl disc with a graphite phoenix on dark smoked glass, and a dark smoked disc with a pearl phoenix on light pearl glass**. The wings flap slowly and the circle turns slowly, and both stay still under Reduce Motion or Smooth Mode.
- **Text colour** (owner): Light theme: royal blue for titles and labels, softer blue-slate for small lines (unchanged). Dark theme: **white** (see "Dark text = white"; the old royal-red / rose-pearl dark text is superseded). Contrast at least 4.5:1.
- **Stories boundary:** an Instagram-style gradient ring, slowly turning (JEELIVE's moving ring), drawn in our palette. Dark: periwinkle → violet → deep crimson. Light: periwinkle → lavender → baby pink → peach.
- **Colleges:** one fixed set of screens. Only the data changes per college.
- **Colleges = owner's model (12 Dec 2026, supersedes the earlier "Colleges takes Rank's look" and the first Phase 31 brief):**
  - **Purpose:** students search for or pick a college, read it beautifully, and set it as their **Dream**.
  - **Screens:** 2–3, the same for every college: (1) Colleges home with search, filters, ranked lists and the Dream at the top; (2) the College page with a photo hero, the 3 famous rankings and 10 sections, each with a picture; (3) a full-screen section reader you swipe through like Stories.
  - **The 10 sections:** About, Rankings, Admission process, Fees (admission + yearly + hostel), Cut offs & seats, Courses & branches, Placements, Campus life (hostel, food, clubs, fests), Scholarships, Special mentions.
  - **Rankings (CTO):** NIRF (official), India Today Best Colleges and QS World. "Not ranked" where a college isn't in a list.
  - **Cut offs:** from our own Rank data wherever it exists (JoSAA, JEE Adv, WBJEE, COMEDK, BITSAT). Otherwise from the content file, with its source.
  - **Look (CTO):** Wit Cards premium glass, photo-led and editorial. It follows the app theme (light pearl / Royal Navy dark). It does not use Rank's black look, because it opens from Home.
  - **Dream shows in both places (owner):** at the top of Colleges, and as the **first ring of Home's Stories row** (the college photo in the ring; "+ Dream" when none is set). This is the only change to the passed Home. Rank's Dream (Phases 29–30) and Colleges' Dream are one system: a college-level "primary dream", plus the existing branch-level dreams with their meter.
  - **Pictures (owner):** real campus photos from Wikimedia Commons with license + author credit, compressed and stored in Emergent Object Storage (never hot-linked). Where a college has none, a **representative** photo from another campus is used. It is always captioned "Representative photo, not this campus" and never passed off as the real college (CTO: honesty to students). If even that fails, an elegant drawing.
  - **Content (owner):** written by the owner with ChatGPT from ready-made prompts we prepare (content kit). We import every file, check it automatically, and show it. No Universal Key spend. Fees, placements, rankings and cut offs must carry a source + year + "last checked"; a file missing them is flagged and not published.
  - **Scale (owner):** all **500 engineering colleges at once**, then **300 medical** (NEET).
  - **Lightness:** all data and pictures stay on the server. The app ships only the screens plus a tiny cached search index; pictures load lazily with tiny previews first.
- **Owner gate:** Home is passed by the owner first. Only then does any other screen's UI go ahead.
- **Speed:** heavy live blur only on a few large surfaces (tab bar, sheets). Cards use cheap translucent fills and highlights. Smooth Mode drops live blur first, then motion, then celebration effects on phones that can't keep up. Reduce Motion keeps everything still.
- **Phone sizes:** every screen fits at 390 × 844 and 340 × 720 in both themes, with nothing cut and nothing overlapping.

## Integrations
| Need | Choice | Note |
| --- | --- | --- |
| Accounts | Own phone + 4-digit PIN accounts on Wit Cards' server (PIN hashed, never logged or shown) | Owner's choice. Forgot PIN = number + new PIN, like JEELIVE. OTP after launch (owner) |
| JEELIVE | **None at runtime.** Content is copied once from the JEELIVE code in this project into Wit Cards' own database | Owner: "don't make JEELIVE heavier" |
| NEET official data | NTA (result), MCC (mcc.nic.in) and each state's counselling body, collected by us into data files with a `sources` table | Public documents. No keys |
| Wit Cards and Stories content | Made at **build time, at the very end** (owner's order): by the owner's own ChatGPT from our prompts and file format, and/or a pipeline on the **Emergent LLM key** (writer model + an independent checker model). Then fixed into content files and the database. Until then, only small hand-written samples exist | No AI service runs inside the app. Cost is watched per chapter. If the key's balance runs low, only the owner can top it up (Profile → Manage plan → Universal Key → Add Balance) |
| AI text model (owner, 30 Dec 2026, later the same day) | **Back to the Emergent gateway (`EMERGENT_LLM_KEY`). The OpenAI provider is removed: the owner deletes `OPENAI_API_KEY` (Test + Live) from Secrets. No spend on the owner's OpenAI credit.** Supersedes the earlier same-day "GPT-6.2 Sol for all work" order. Chain code stays as at commit 66c6d63d (Anthropic → OpenAI → Emergent). With no OpenAI key the OpenAI step is skipped (no key, no call). Anthropic has no credit, so it fails at no cost and Emergent answers. The NEET Match round-2 OpenAI writer is stopped. Final OpenAI total $6.06 (gpt-5.5 $4.99, gpt-5.4-mini $0.23, gpt-6.2-sol $0.83). The key cannot be deleted from Secrets (no delete in the tool or the panel), so the owner revokes it at platform.openai.com; until then the preview makes no LLM calls. Any restart on another provider needs owner approval | `ANTHROPIC_API_KEY` and `EMERGENT_LLM_KEY` are left exactly as they are. Keys are read only from env and never printed or logged. Image generation stays on Emergent |
| Pictures and files | Bundled with the app, or server-made (PDFs). Emergent Object Storage only if a later phase lets the owner upload pictures | — |
| Supabase (owner, 20 Dec 2026) | Owner's own Supabase project. Secrets `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY` (backend only), Test + Live filled by owner | **Primary file storage (owner, 20 Dec 2026), Pro plan.** Bucket plan approved: public `witcards-media` (student pictures, Phase 74b), private `research-cache`, private `backups` (Phase 74). Read the keys only from Secrets (env) on the backend. Never print or log them, never ask for their values, never put the service-role key in the app bundle. The database stays MongoDB. Emergent Object Storage keeps serving student pictures until 74b proves the move. Any change to the bucket plan goes back to the owner first |
| GitHub | This project is linked to JEELIVE's repo `Jeemains.ai`, branch `App` | **Never save Wit Cards onto JEELIVE's `App` branch.** Use a new repo or a new branch |

## Edge Cases
- **First open with no internet:** Home still draws from built-in copies (Stories row, grid). Never a blank screen.
- **A new app has no players:** duels and boards use fair bots that are clearly bots and never counted as people.
- **Guest → account:** a guest's progress merges into the new account exactly once. Signing in on a second phone never duplicates coins.
- **Forgot PIN** (owner, 10 Dec 2026): simple, like JEELIVE. Enter the number and a new PIN twice. Anyone can change any PIN for now, and that's accepted: it's a free study app with nothing to steal, and **OTP comes after launch**. PINs are still stored hashed.
- **The exam switch mid-session:** a game in progress stays on its exam. Switching changes only new screens.
- **NEET data not published:** a round, state or year that isn't out shows "not published yet". It's never guessed. Last year's data is labelled as last year's.
- **Unofficial marks → rank:** shown as named analyses side by side, never blended into one number, never called official.
- **NEET cards marked pilot:** served as they are, but checked in Phase 27. A wrong-answer report is possible from the card.
- **Slow / small phones:** Smooth Mode and 340-wide layouts, as in the UI rules.
- **Two copies of the server:** background jobs take a lease, so work is never done twice.

- **AI-made content could be wrong:** every Wit Card and Story slide passes an independent check (facts, formulas, units, diagram labels) before it ships. Anything unsure is held back, never shipped as a guess. Cards never claim PYQ counts or stats we can't source.
- **Content budget runs out mid-way:** the pipeline stops cleanly, resumes where it stopped, and other phases go on meanwhile.

## Seed Data
- **Content (Phase 2):** everything JEELIVE has in this project: JEE Rapid Fire cards (`backend/rapidfire/cards/`, 142 chapter files), NEET cards (`neetlive/content/`, 7,585 cards: Physics 2,610, Chemistry 2,095, Biology 2,880), chapter lists, Rapid Fire tables (store, avatars, rewards, bots), and the Rank files in `backend/rank_data/`. Counts are checked after the copy.
- **Bots:** JEELIVE's bot players (part of the design, clearly marked as bots).
- **Test accounts:** fixed `TEST-` accounts created by the build team and listed in `/app/memory/test_credentials.md`. **Never JEELIVE's real accounts.** The imported repo holds real JEELIVE logins in its tests and notes, and they must never be used.
- **No demo students, fake scores or fake NEET numbers.**
