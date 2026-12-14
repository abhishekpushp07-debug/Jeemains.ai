# Phase 37b — Gentle sign-in invitations

Version: phase-37b. Parent plan: [phase36_37/requirement.md](../phase36_37/requirement.md) · product: [overview.md](../overview.md). Builds on 37a, where guests can use everything.

## Goal
Guests are invited, never pushed. A beautiful water-glass sheet appears only after a moment of real value, rarely, and never blocks anything. It replaces the old after-game prompt (SaveProgressPrompt / GuestNudge, "Not now skips 3 games").

## Functional requirements
- REQ-880 [always] The invitation shall be one Water Glass sheet (the shared 36c sheet) with the title "Apni progress safe karo", a primary button "Sign in / Sign up" and a secondary button "Abhi nahi".
- REQ-881 [event] When a guest completes one of these value moments, the system shall consider showing the invitation: a Rapid Fire game completed (result screen shown); the first Wit Card favourite marked; a Dream college set; a Story-streak milestone reached; a Rank result saved to Meri details; a Colleges Compare made.
- REQ-882 [unwanted] If showing it would break a cap rule (REQ-884..889), then the system shall show nothing and change nothing on screen.
- REQ-883 [state] While the user is signed in, the system shall never show the invitation.
- REQ-884 [always] By default the system shall show at most 1 invitation per IST calendar day.
- REQ-885 [always] The system shall never show more than 2 invitations in one IST day. A second one is allowed only when the first was closed without tapping "Abhi nahi" (swiped away or tapped outside) and at least 4 hours have passed. (interpreted)
- REQ-886 [always] Two invitations shall always be at least 4 hours apart.
- REQ-887 [state] While within the first 2 minutes of the very first app session, the system shall not show the invitation.
- REQ-888 [state] While a game, duel, room, cup match, story or Chapter Story is in progress, the system shall not show the invitation. It may appear on the result / closing screen.
- REQ-889 [event] When the guest taps "Abhi nahi", the system shall show no invitation for the rest of that IST day.
- REQ-890 [event] When the guest taps "Abhi nahi" for the 3rd time in a row, the system shall lower the cap to 1 invitation every 3 days.
- REQ-891 [event] When the guest taps "Sign in / Sign up", the system shall open the existing sign-in / sign-up screen. After success it returns the guest to the screen they were on, with the 37a exactly-once merge done.
- REQ-892 [unwanted] If sign-in / sign-up is cancelled or fails, then the system shall return the guest to where they were with nothing lost, and count it as a non-"Abhi nahi" close.
- REQ-893 [always] The counters (last shown time, shows today, dismissals in a row, current cap) shall be kept on the device and work offline.
- REQ-894 [event] When the device is online, the system shall mirror the counters to the guest's server record so the state carries over into the merge on sign-up.
- REQ-895 [always] The old after-game prompt (SaveProgressPrompt / GuestNudge) and its "skip 3 games" rule shall be removed. No other sign-in prompt shall remain anywhere.
- REQ-896 [always] The invitation shall add no analytics or tracking calls beyond the counter mirror.
- REQ-897 [state] While Reduce Motion or Smooth Mode is on, the system shall show the sheet without slide or glow animation.

## Quality requirements
```
Q-369  Tag: Trust.NeverPushy (breaks: trust)
       Scale: invitations shown per guest per IST day, and minimum gap between two
       Meter: backend + frontend tests with a fake clock over 10 simulated days
       Must: never > 2/day, never < 4 h apart, 0 in first 2 min, 0 mid-game/story
       Plan: same
Q-370  Tag: Trust.Respect
       Scale: invitations after "Abhi nahi" on the same day; cap after 3 dismissals
       Meter: fake-clock tests
       Must: 0 same day; at most 1 per 3 days after 3 in a row
       Plan: same
Q-371  Tag: Data.NoLoss
       Scale: progress lost or doubled after sign-up from the invitation (incl. cancel and retry)
       Meter: e2e + backend
       Must: 0
       Plan: 0
Q-372  Tag: Look.Sheet
       Scale: contrast failures / cut text on the sheet (light + navy, 340/390)
       Meter: builder scripts
       Must: 0
       Plan: 0
Q-373  Tag: Offline
       Scale: wrong cap decisions while offline
       Meter: tests with network off
       Must: 0
       Plan: 0
```
