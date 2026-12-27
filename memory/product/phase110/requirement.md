# Phase 110: L4 Content quality gate (no AI cost)

Version: phase-110 (26 Dec 2026). Plan: launch_plan.md P110. Owner: "Sara data perfect kro sabhi features ka." AI cap is $100 in total; this phase spends $0.

## Goal
Know the exact health of every content type and serve only verified content at launch. To do it:
- validators for everything;
- broken items quarantined (hidden, never deleted);
- every chapter keeps a minimum;
- exact AI cost estimates and spend guards ready for P113–P115.

## Facts (26 Dec, approximate, from the inventory)
- **RF JEE Main:** 22,307 items, 13,830 reviewed, ~8,477 pending.
- **RF NEET:** cards are `pilot_review_pending`; ~3,700 unverified; the syllabus uses both "NEET" and "NEET UG" labels.
- **BITSAT:** 3,094 pending.
- **Match:** the W12 audit of 2,426 sets is pending (~$13).
- **NEET Wit Cards:** 32 chapters have cards, against 52 in the syllabus. This may be an id mismatch.
- **Stories:** some rings have grown to 36–40 slides.
- **Colleges:** 424 in the preview DB (518 earlier count).
- **Ledger:** `/app/memory/product/budget_ledger.md` does not exist yet.

## Functional requirements
- REQ-11001 [always] The system shall have a validator per content type:
  - Wit Cards: empty, duplicate, broken markdown/LaTeX, length;
  - RF: 4 options, exactly one key, no duplicate options, explanation present, LaTeX renders;
  - Match: the golden rules and tile length;
  - Stories: slide images exist, SVG renders;
  - Colleges: required fields, valid state/city, duplicates;
  - Rank data: monotonic ranks, valid categories.
- REQ-11002 [always] The system shall produce a per-chapter health report (counts by status: verified, pending, broken, quarantined) in phase110/content_health.md, plus a machine-readable JSON.
- REQ-11003 [event] When a validator finds a broken item, the system shall quarantine it (a hidden flag plus the reason), never delete it, and record it in a quarantine log.
- REQ-11004 [always] The system shall apply only safe mechanical auto-fixes (whitespace, stray characters, obvious LaTeX escapes), each with a before/after diff log.
- REQ-11005 [always] The system shall unify the "NEET" vs "NEET UG" syllabus labels through a mapping, with no data loss.
- REQ-11006 [always] The system shall list the truly missing NEET Wit Cards chapters after id mapping.
- REQ-11007 [state] While a chapter would drop below its minimum (Wit Cards ≥ 10 cards, RF ≥ 20 verified questions) under verified-only serving, the system shall keep serving its current items and mark the chapter for P114/P115 (interpreted: never empty a chapter at launch).
- REQ-11008 [always] The system shall measure what RF serves today (verified vs pending share) and switch to verified-first serving only where REQ-11007 allows, behind a flag.
- REQ-11009 [always] The system shall create the budget ledger with the $100 buckets from launch_plan.md, plus an exact cost estimator per bucket (items × tokens × price for the chosen model).
- REQ-11010 [always] The system shall have a spend guard that stops any AI job at its bucket cap.
- REQ-11011 [always] The system shall build a new content release with the quarantine, with release notes and a student-visible diff report, and be revertible in one command.

## Quality requirements
```
Q-11001  Tag: Content.Broken
         Scale: student-served items failing a validator
         Meter: validators over the served set
         Must: 0 after quarantine
         Plan: 0
Q-11002  Tag: Content.Empty
         Scale: chapters emptied by the gate
         Meter: per-chapter report
         Must: 0
         Plan: 0
Q-11003  Tag: Budget.Estimate
         Scale: buckets with an exact estimate and a guard
         Meter: ledger
         Must: 100 %
         Plan: 100 %
```
