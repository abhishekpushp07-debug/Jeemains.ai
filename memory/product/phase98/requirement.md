# Phase 98 · Live-day operations (the owner's control room)

Phase version: phase-98
Context: `../plan/FINAL_12_PHASES.md` › Phase 98 (pockets A–Y). Phases 93–97 are closed (independent iterations 18–23): split pack and warm-up, batch save, grading sweeper and regrade progress, live board, auth / session hardening. Existing owner surfaces: Super Admin (Master, series dates editor, Witcircle feed card, Google pages card, key correction). Series rules: day opens 00:01, last start 20:59, closes 23:59 IST.

## Overall goal
One owner-only "Live day" control room in Super Admin (NeetLive only):
- **Live numbers:** students in a test now; starts / saves / submits per minute; errors and slow requests per path (last 5 min); queue depths (grading, regrade, PDF); cache hit rates (pack, board, public); last backup info where the platform exposes it.
- **Kill switches**, each audited and calm for students: pause new starts, pause PDFs, pause share pictures.
- **Degrade modes:** analysis later, board later.
- **Student status banner** set by the owner.
- **Checklists:** pre-open (packs warm, pictures OK, keys hidden, times right) and post-close (all submitted, grading drained, release time set).
- **An extend-window tool** for incidents (audited, per day).
- **An incident log** with a timeline.
- **A daily integrity check** (attempts vs answers vs results).
- **In-app alerts.** An email alert channel is built behind a switch that is Off by default (Emergent-managed email, no key asked).
- **A plain Hinglish runbook.**
- **A TEST live-day rehearsal** on a disposable DB with the dashboard open.

Rules:
- Students get 403 on every control-room door.
- The dashboard costs ≤ 1% of server CPU.
- Every switch defaults Off, so student behaviour is unchanged until the owner acts.

Standard rules (FINAL_12_PHASES.md header).

Carry-over (small): fix `p92_journey.py` defaults so it runs with no arguments (it builds its own before / after or fails loudly, like p95_calm).

## Functional requirements
- REQ-548 [always] Super Admin shall have a "Live day" page showing live counts per minute, errors / slow requests per path, queue depths and cache hit rates, refreshed at most every 10 s.
- REQ-549 [unwanted] If a student calls any control-room door, then the system shall answer 403.
- REQ-550 [event] When the owner turns on "Naye start roko" (pause new starts), new starts shall get a calm message, and in-progress attempts shall continue and save normally.
- REQ-551 [event] When the owner pauses PDFs or share pictures, those buttons shall show a calm "thodi der baad" state, and nothing else changes.
- REQ-552 [event] When the owner turns on "Analysis baad mein" or "Board baad mein", students shall see the score and a calm note instead of analysis / board until it is turned off.
- REQ-553 [event] When the owner sets a status banner, signed-in students shall see it within 30 s; clearing it removes it.
- REQ-554 [always] Every switch, banner, extension and checklist run shall be audited with actor and time.
- REQ-555 [event] When the owner runs the pre-open checklist for a series day, the system shall report packs warm, pictures reachable, keys hidden and times correct, each pass / fail with a reason.
- REQ-556 [event] When the owner runs the post-close checklist, the system shall report submitted vs started, grading queue empty and release time set.
- REQ-557 [event] When the owner extends a day's window by N minutes with a reason, the system shall apply it to that day only and record it.
- REQ-558 [always] A daily integrity check shall compare attempts, answers and results and list mismatches.
- REQ-559 [state] While the email alert switch is Off (the default), no email shall be sent.
- REQ-560 [always] The runbook shall be readable inside Super Admin in plain Hinglish.
- REQ-561 [always] With every switch Off, student behaviour shall be byte-identical to before.

## Quality requirements
```
Q-52 Tag: Performance.DashboardCost
     Scale: % server CPU used by the dashboard with it open during a 1,000-student rehearsal
     Meter: CPU accounting on disposable DB
     Must: ≤ 1%
     Plan: ≤ 0.3%
Q-53 Tag: Accuracy.LiveNumbers
     Scale: % difference between dashboard counts and the load tool's own counts
     Meter: rehearsal
     Must: ≤ 5%
     Plan: ≤ 2%
Q-54 Tag: Safety.PauseStarts
     Scale: in-progress answers lost or blocked while "pause new starts" is on
     Meter: rehearsal
     Must: 0
     Plan: 0
```
