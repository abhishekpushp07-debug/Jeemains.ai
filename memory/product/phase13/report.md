# Phase 13 report — Rapid Fire core (+ glass interaction kit pockets)

Date: 2026-12-10. No Universal Key / LLM. No old-app host contacted; no-old-app guard: 0 hits. Package id unchanged.

## Built
- **Backend** `features/rapid/router.py` (`/api/rf/*`): catalog (JEE: ALL PCM / English / Logical Reasoning; NEET: ALL PCB with
  Botany / Zoology; Class 11 then Class 12, card counts), deal 30/50/100 (even share per pick and chapter, no prompt twice,
  cards of the last 40 sprints last), complete (server answer key, unknown/duplicate ids dropped, ms capped 21000, atomic +
  idempotent), offline rounds (same request id = same sprint), history newest first, review, repeat missed, the phone's
  bank (one part per subject, hashed, ETag), guest → account merge plug-in `sprints`. Player = account (Bearer) or guest (X-Guest-Id).
  Uses our own Phase 2 bank (`content_cards`, served + linked to backbone chapters, shared NEET cards included).
- **Arena** (`app/(tabs)/quiz.tsx`): Home's glass with a restrained jewel accent (sapphire, emerald, ruby, a touch of gold;
  tokens in `theme.ts`). "RAPID FIRE / Pen down Fight", the Phoenix, Quick Play ribbon (picker), Solo Sprint tile "{n} cards · 20 s".
  Arena bar in the old app's placement: Home, Trophy, raised Arena (our Phoenix), Gang, Store (soon panels "Jald aa raha hai").
- **Picker** "Choose your battleground": tabs, whole subject or chapters, Select all, picked tag chips, 30/50/100 plan picker,
  glossy PLAY; empty scope "Is chapter mein abhi cards nahi hain" keeps the picker open.
- **Sprint** (`app/rapid/session.tsx`): 20 s CardClock ring (pauses under the exit sheet; breathes in the last 5 s), step
  track, 4 options, auto-advance 1000 ms right / 2400 ms wrong or timeout, Skip / swipe left, exit sheet, typed notation as
  real sub/superscripts. Offline or slower than 4000 ms: dealt from the phone's bank (6 h re-check, only changed parts);
  finished rounds kept (up to 200) and sent once.
- **Result** in the old app's words ("What a run!" / "Sprint complete" / "No cards answered", SESSION SCORE, Answered
  accuracy, Correct / Incorrect / Skipped / Timed out, "Worth revising (from this session)", review, "Repeat missed as a
  fresh session", "Start another session", Done). Space kept above the score for Phase 14's reward panel.
- **Battles**: history newest first ("Solo Sprint · {chapter or Mixed}", score, day), tap → review, swipe → Review / Repeat;
  the empty state is unchanged. **Chapter page**: "Rapid Fire this chapter". **Sign-in pop-up** after a guest's sprint.
- **Sounds**: the owner's correct / wrong / win sfx, softened (0.24–0.40 vs 0.6–0.8).
- **Glass interaction kit** (`src/kit/`, MOTION_GUIDE.md): glossy CTA + Continue→Done morph, skeleton shimmer, star bounce,
  badge pop, step track, breath arc, glossy toggle, glow slider, glass stepper, glass search, tag chips, plan picker, PIN digit
  boxes, swipe actions; toast = the glass note (spring slide-up); segmented lens = `Segmented`. Drum picker, cover flow and
  radar wait for their phases. Retrofit: PIN entry → 4 glass boxes (entry, forgot, change, delete), stars bounce, loading →
  skeleton, notes → glass toast. Home's layout untouched.

## Tests
- Backend: `tests/test_phase13.py` 9 passed; all suites 67 + e1_tests 25 (1 superseded skip).
- Testing agent: iteration 13 (1 high, 1 medium, 1 low, layout, colour) → fixed → iteration 14 all pass; kit iteration 15
  pass (one swipe-button height fix by the tester; its 4 minor notes fixed after).

## Quality numbers
| Q | Measured | Must / Plan | Verdict |
|---|---|---|---|
| Q-35 Start → first card | median 224 ms, max 238 ms (10 trials) | 1500 / 600 | Plan met |
| Q-36 long tasks in a 30-card sprint | 0 and 0 (2 trials); 0 again after the kit retrofit | 5 / 0 | Plan met |
| Q-37 scoring vs answer key, 20 scripted sprints incl. tampered | 0 mismatches | 0 / 0 | met |
| Q-38 duplicates after sending one offline round 3× | 0 | 0 / 0 | met |
| Q-39 look | tester: refined, not loud, both themes; dark card text moved to rose-pearl so nothing reads "wrong" before answering | — | met |
| Q-40 fit 390 and 340, both themes | 0 cut / overlapping | 0 / 0 | met |

## Screenshots (`shots/`)
arena, card, result (light + dark, 390); kit: PIN boxes, picker (chips + plan picker + glossy CTA), Done morph, Battles swipe actions.

## Deviations
- The picker's tabs are a 36 pt chip row, not the segmented lens: "Logical Reasoning" would wrap inside an equal-width segment at 390/340.
- Swipe actions read drags with the core responder (works on web and phones); the row's tap is handled by the kit so a drag never opens it.
- Revise topics / review show card text through the same notation helper; LaTeX is not used on Rapid Fire cards (our bank is typed text).
