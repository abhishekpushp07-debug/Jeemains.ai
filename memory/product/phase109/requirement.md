# Phase 109: L3 Launch scope freeze and finishing surfaces

Version: phase-109 (26 Dec 2026). Plan: launch_plan.md P109. Owner: "launch 2–3 din … be very, very sensitive to what we have already built."

## Goal
Every screen a student can reach is finished:
- proper empty, error and offline states;
- no placeholder text;
- the Play-required account deletion and public policy pages;
- consistent "Soon" items;
- the P108 design nits fixed.

Nothing that works today changes.

## Facts (26 Dec)
- **Dev routes** are locked in production by P107.
- **Soon items:** English, LR and NEET Match.
- **Account model:** guest → PIN → recovery code (see test_credentials.md and the accounts feature).
- **Legal:** `backend/data/legal.json` exists.
- **P108 nits:**
  - the Dream label truncates long names;
  - the colleges search placeholder has low contrast;
  - the Top cards have spare space;
  - Compare's remove "x" may be under 44 px.
- **Backup:** it is in /tmp, which does not survive a rebuild.

## Functional requirements
- REQ-10901 [always] The system shall show an empty state (icon + one line + an action when useful) on every list that can be empty.
- REQ-10902 [unwanted] If any screen's data fails to load, then the system shall show the glass error card with "Retry", never a blank screen or an endless spinner (≤ 8 s).
- REQ-10903 [state] While the device is offline, the system shall show a small offline banner and keep cached screens usable.
- REQ-10904 [always] The system shall contain no student-visible placeholder, lorem, TODO or debug text.
- REQ-10905 [always] The system shall show English, LR and NEET Match as "Soon" consistently, and a tap shall show a friendly note, never a broken screen.
- REQ-10906 [event] When a signed-in student chooses "Delete account" in Me (with PIN confirmation), the system shall delete that student's personal data and sign them out. Anonymous aggregates stay.
- REQ-10907 [always] The system shall serve public pages that open without login: privacy policy, terms, and account deletion steps. They are linked from Me, and the URLs are recorded for the Play listing.
- REQ-10908 [always] The system shall show the app version and a support contact in Me.
- REQ-10909 [always] The system shall handle the Android back button on every screen (close the sheet, then go back, then exit only from Home with no accidental exits).
- REQ-10910 [always] The system shall render the main screens at the largest system font scale without clipped text.
- REQ-10911 [always] The system shall fix the P108 nits:
  - the Dream label fits long names (2 lines or a short name);
  - the search placeholder contrast is ≥ 4.5:1;
  - the Top cards spacing is balanced;
  - every tap target is ≥ 44 px.
- REQ-10912 [always] The system shall store a copy of the latest backup in Emergent Object Storage (private), with a restore note in the rollback runbook (interpreted).
- REQ-10913 [always] The system shall leave the content, data, Match rules (goldens 86/86) and the Speed Score unchanged.

## Quality requirements
```
Q-10901  Tag: Finish.States
         Scale: reachable screens missing an empty/error state
         Meter: route crawl with API failures injected + empty fixtures
         Must: 0
         Plan: 0
Q-10902  Tag: Finish.Text
         Scale: placeholder/debug strings visible to students
         Meter: string scan + crawl
         Must: 0
         Plan: 0
Q-10903  Tag: A11y.Targets
         Scale: tap targets < 44 px on the main screens
         Meter: crawl measuring hit boxes
         Must: 0
         Plan: 0
```
