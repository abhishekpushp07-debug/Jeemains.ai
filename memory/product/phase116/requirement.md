# Phase 116: L10 Play Store and web launch readiness (+ test-suite triage)

Version: phase-116 (27 Dec 2026). Plan: launch_plan.md P116. The owner doesn't know his Play account type, so both paths are documented.

## Goal
Everything the store listing and the review need is ready and in the repo. The Android build meets the current Play rules. The web has its SEO basics. The full backend suite is triaged, so "green" means something again.

## Facts (27 Dec)
- **Package:** `com.witcards.app`; no OTA.
- **Public legal pages** (P109): `/api/legal/privacy.html`, `/terms.html`, `/delete-account.html`. Support: support@witcards.app.
- **Permissions:** the night reminder uses expo-notifications through an opt-in dynamic import.
- **The full backend folder is not green:** 185 files and 1,834 tests; 60 fail and 103 error when run in parallel. The sequential leftovers are Wit Cards content checks, a missing `.runlogs` NCERT file, stateful old-phase tests, and `test_phase19::test_midnight` hanging.
- **Open UI bugs** from iteration 100/101:
  - the Match results "credited" coins leave out the first-round bonus;
  - the Biology tab is partly off-screen in the chapter sheet at 390 px.

## Functional requirements
- REQ-11601 [always] The system shall triage every failing or erroring backend test: real bug → fixed; stale assertion → updated with a one-line reason; environment-only (missing runlog, hanging clock test) → a fixture or timeout plus a skip reason. The suite then runs green sequentially, and in parallel with isolated DB names.
- REQ-11602 [always] The system shall show the credited coins on Match results including the first-round bonus, matching the server ledger.
- REQ-11603 [always] The system shall fit every subject tab on screen in the chapter sheet at 320–412 px (scrollable tabs with the active one in view).
- REQ-11604 [always] The system shall meet the current Google Play target API level, 16 KB page-size support, and a minimal permission list (each permission justified in phase116/play.md).
- REQ-11605 [always] The system shall have, in phase116/play.md:
  - the Data safety answers (what's collected, why, encrypted in transit, deletion URL);
  - the content rating answers;
  - the ads declaration (none);
  - reviewer access notes (guest mode, no login needed);
  - the category (Education);
  - the contact details and privacy/terms/deletion URLs on the production host.
- REQ-11606 [always] The system shall have store texts in English and Hindi: the app name (≤ 30 chars), the short description (≤ 80) and the full description (≤ 4000). They make no "official" claims and carry the line "Not affiliated with NTA, MCC, JoSAA or any counselling body".
- REQ-11607 [always] The system shall produce the store graphics: phone screenshots (≥ 4, 1080×1920 or the Play sizes), 7" and 10" tablet screenshots, the feature graphic 1024×500 and the 512×512 icon. They are generated from the real app screens, in /app/store-screenshots/v1/ with a manifest.
- REQ-11608 [always] The system shall have the owner's Publish → Play steps in plain Hinglish:
  - internal testing first;
  - then closed testing (personal account: 12 testers × 14 days, with a tester-list template);
  - or production (organisation account).
- REQ-11609 [always] The web shall have a title, meta description, OG image, manifest, robots.txt and sitemap.xml on the production host.
- REQ-11610 [always] The system shall leave the look, behaviour, data, goldens (86/86) and Speed Score unchanged, except for REQ-11602/11603.

## Quality requirements
```
Q-11601  Tag: Tests.Green
         Scale: failing or erroring backend tests without a documented reason
         Meter: full suite, sequential + parallel with isolated DBs
         Must: 0
         Plan: 0
Q-11602  Tag: Store.Complete
         Scale: Play listing fields and policy answers ready
         Meter: checklist in play.md
         Must: 100 %
         Plan: 100 %
```
