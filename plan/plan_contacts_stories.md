# Strategy: Contacts (Mission tab) + Instagram-style Stories (Home) — 6 Dec 2026, preview only

Owner's choices (ask_human, 6 Dec): contacts go to the dashboard too ("Apple reject kare to hata denge"); under-18 =
the student's own yes only (no parents' step); placement = Mission button in the bottom bar; Home gets a Stories row:
1 Friends 2 JEE PYQs 3 BITSAT 4 Bloodline 5 Wing Fire 6 Chapter-wise 7 COMEDK Mocks 8 WB Mocks 9 JEE Advanced Mock.
"Ekdum smooth, jaise Instagram". Strategy first.

## Facts checked today (not assumed)
- Website catalog (TEST A): jee-main, bitsat, comedk exist; `wbjee` and `jee-advanced` answer 404 (not on the website yet).
- Mission tab today = the mission share card + "Poori baat" (app/(tabs)/mission.tsx, 72 lines).
- Rapid Fire friends exist (backend social.py: friends list, add by friend code; rf_profiles by website uid).
- Students' own numbers: backend/student_numbers.py → `app_students` (AES-GCM, `phone_mac`). A contact can be matched
  to a JEELIVE student with the same MAC, without ever comparing plain numbers.
- Already installed: reanimated 4.7.1, gesture-handler 3.3.0, expo-image, expo-linear-gradient, react-native-svg. Stories
  need no new package. Contacts need only `expo-contacts`.
- Risks the owner accepted (recorded, not shown to students): Apple 5.1.2 (no contact database for own use), DPDP 2023
  (minors, friends who never agreed), Play "prominent disclosure" + Data Safety. Hence a per-platform app switch
  (`contacts`: off / test / everyone, Android and iPhone separate) so iPhone can be turned off without a new build.

## Part A — Contacts (4 pockets, each separate)
- A1 Server store: POST /api/contacts/batch (signed-in only; consent version required; ≤500 per call, ≤5,000 per student
  per day). Indian mobiles only (10 digits, 6-9 start; +91 / 0 stripped). One row per (student, number) in `app_contacts`:
  number + name sealed with AES-GCM (same key scheme as student_numbers), `number_mac`, first/last seen. Consent rows in
  `app_contact_consent` (version, time, platform, count). Withdraw = stop + wipe number and name from that student's rows
  (rows kept: "database se kuch delete nahi"); account deletion does the same. Answer = friends already on JEELIVE.
- A2 Dashboard: GET /api/ceo/contacts (CEO token only): totals, per day, numbers known by most students, already-student
  or not. Numbers are opened only here.
- A3 Phone (Mission tab): "Dost dhundo" card → full disclosure sheet (what is read, where it goes, who sees it, how to
  stop) → "Haan, contacts do" → system permission. Denied: ask once more if allowed, then "Settings kholo". Reads in the
  background, sends in small batches, shows progress; then "X dost JEELIVE par" (Add friend / Challenge) and Invite (the
  student sends a WhatsApp/SMS link). "Contacts band karo" in the card. Re-sync at most once a week, only changes.
  Native only (hidden on web and in the browser Rapid Fire). Testable in Expo Go; the store build needs READ_CONTACTS +
  the iPhone text.
- A4 Words: app privacy page (app/privacy.tsx) Contacts section, text for the website's policy, Play Data Safety and
  App Store privacy answers, store "prominent disclosure" text.

## Part B — Stories on Home (4 pockets)
Status 6 Dec 2026 (preview): B1 row, B2 viewer, B3 live slides done and checked (390 + 340, full runner green after
each); built in the order P1 server config + owner page → P2 viewer → P3 slides → P4 Home row. B4 independent test next.
- B1 Row: top of Home, fixed height (no jump), 9 round rings with labels; coloured ring = new, grey = seen; seen state on
  the phone per story version (new content lights it again).
- B2 Viewer (own code, UI-thread animations): full screen; bars at top; 5 s per slide; tap right/left = next/back; hold
  = pause; swipe down = close (follows the finger); swipe sideways = next/previous story with a 3D cube turn; a big
  button at the bottom opens the screen (PYQ list, BITSAT mocks, Score 200 track, chapters...). The next story's data and
  pictures are loaded before the swipe. Back button / gesture closes it.
- B3 Slides per story: from live data the app already reads (counts, newest paper, coverage, track progress) drawn as
  designed cards (no stock photos). Friends = friends online, contacts found, invite. WB / JEE Advanced: website has no
  papers yet (decision asked).
- B4 Smoothness gate: 60 fps target, no dropped frames on swipe in the web trace; checks at 390 and 340; Expo Go check;
  then the independent tester.

## Rules for every pocket
One pocket at a time → its own checks → full tests/regress_all.sh at 390 + 340 → next. Nothing existing changes except
the files the pocket names; Home's current sections stay as they are (the row is added on top). Preview only, no build,
no publish, TEST accounts only, website switches untouched, nothing deleted.


## Queued — owner's request, 6 Dec 2026: SR1 Story ring that moves (next Stories pocket, before Contacts)
- Done 6 Dec (preview). SR1b, after the owner's feedback: the 5 separate arcs with gaps are gone. The ring is now
  Instagram's: one smooth gradient (#FEDA75 → #FA7E1E → #D62976 → #962FBF → #4F5BD5, blended, no gaps) that turns in
  one continuous circle (4 s per turn). The sheen is on the face only, and the ray still crosses corner to corner.
  tests/stories_ring_check.py 16/16 at 390 + 340.
- Only `src/stories/StoriesRail.tsx` (+ new ring file `src/stories/Ring.tsx`) and new theme keys in `src/theme.ts`.
- The coloured (not yet opened) ring turns slowly. It has 5 colours with hard edges (five 72° arcs drawn with
  react-native-svg, no blending), so the movement is easy to see.
- Glossy look: a soft white highlight on the upper-left of the ring. A light ray crosses the ring diagonally from the
  upper corner to the lower corner every few seconds (one gradient band, clipped to the circle).
- Light and efficient: one shared Reanimated clock for all rings, running on the UI thread (no React re-renders). It
  stops while Home is not in front or the app is in the background, and stays still when the phone's Reduce Motion
  setting is on. Grey (opened) and dashed (Jaldi) rings stay still, exactly as now.
- Nothing else changes: the row's size stays 114 px, and taps, order, names and the viewer stay the same.
- Checks: screenshots at 390 + 340, a frame-time check on Home (no long tasks from the rings), the stories rail/viewer
  checks, then the full `tests/regress_all.sh` at 390 + 340.


## Queued — owner's request, 6 Dec 2026: SC2 the three "Jaldi aa raha" stories made proper (after SR1, before Contacts)
- COMEDK Mocks, WB Mocks and JEE Advanced Mock: no grey/dashed ring any more. They get the same moving 5-colour
  glossy ring (SR1), with the ray crossing from the upper corner to the lower one, and a small coloured JALDI badge.
- Inside each story there are two slides, each with a "Rank Predictor kholo" button. The button opens the Rank tab's
  College predictor on that exam (2026 cutoffs, which already exist): `/(tabs)/rank?tool=college&exam=adv|wb|comedk`.
  rank.tsx learns only the `exam` param, for tool=college.
  1. Picture slide: a picture made for that exam (no text and no logos in it; a small webp bundled in
     frontend/assets/stories, made once with the image-generation playbook from integration_expert). The slide reads
     "It's coming soon", with a line about JEELIVE's mocks arriving soon.
  2. Date slide:
     - JEE Advanced 2027: 23 May 2027 (Sunday), official. Checked on jeeadv.ac.in, posted 13 Nov 2026, organised by
       IIT Delhi. The slide shows how many days are left.
     - WBJEE 2027: not announced yet (WBJEEB, as of 6 Dec 2026). Last time 24 May 2026; expected April–May 2027,
       marked "ummeed" (expected), not official.
     - COMEDK UGET 2027: not announced yet. Last time 9 May 2026; expected May 2027, marked "ummeed" (expected).
- The dates come from our server (`/api/app/stories`, in each story's `when` field), not from the app. When a board
  announces a date, only the server needs changing, never a new build.
- Checks: the stories rail/viewer/slides checks, plus new checks for these three (picture, text, date, button →
  the Rank tab on the right exam), at 390 + 340; then the full `tests/regress_all.sh`.


## Queued — owner's request, 6 Dec 2026 (do after the Stories pockets, its own pocket)
- SC1 Solution card colours (Get Ready screen, `src/solution/SolutionChoice.tsx` only, testID `get-ready-solution-choice`):
  the whole card baby pink (now teal `custom_tileTeal` → `custom_tileTealDeep`), the toggle royal blue (now teal
  `custom_tileTealLine` / `custom_tileTealChip`). New theme keys in `src/theme.ts` for the pink and the royal blue;
  text and icons on the card re-picked so they still read clearly on pink (contrast checked, AA). Nothing else on Get
  Ready, the player or the Solution sheet changes; no behaviour change. Checks: screenshot at 390 + 340, on and off
- Seen in the Stories check (iteration 192), outside Stories, not changed: Rapid Fire's Gang tab cuts the Friend Code at
  340 px ("THKU X5…"). Web preview only: browser Back after a story's "Gang kholo" leaves the app (Home → Rapid → Back
  is fine); check Android's Back button on the device build.

  states, then the full `tests/regress_all.sh` at 390 + 340.
