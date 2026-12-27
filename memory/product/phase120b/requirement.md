# Phase 120b: Owner asks of 28 Dec: Battles history + Replay, Mission card + top bar, 10-minute guest trial

Version: phase-120b (28 Dec 2026, after the first production Deploy).

Owner's words:
- "battles me tumne dono game ka history dala with replay button? 1. Match 2. Rapid fire (quiz)?"
- "Mission me ek beautiful request card banao ki Abhishek Pushp ne boht mehnat se apne kharche se ye free app banaya hai to help student learn and crack exams for free. Boht aesthetic way me likhna. Upar me settings bi de dena profile bi."
- "ye saare features bina signin ke bi use ho rhe na? Just download and use? Maximum of 10 minutes per user."

Standing order: root decides; the interpretations are marked.

## Facts (28 Dec, from the code)
- **Tabs:** Home, Rank, Quiz (Phoenix / RF lobby), Battles, Mission (`app/(tabs)/_layout.tsx:57-61`).
- **Battles** (`app/(tabs)/battles.tsx`): a merged list of RF solo sprints (`GET /api/rf/history`) and RF duels/matches (`GET /api/rf/duels`).
  - Swipe actions: **Review** (`/rapid/session?review=id` or `/rapid/duel?id`) and **Repeat** (a new session with only the missed cards).
  - **Match rounds are not on Battles.** Match history is only in Match setup's "RECENT ROUNDS" (last 5, `src/match/ui/setup/History.tsx`), with no replay.
  - `GET /api/match/v1/history` returns session_id, chapters, level, score, stars, cleared, time_bonus and finished_at.
  - Match sessions store config, seed, the move log and a verified result in `match_sessions`.
- **Mission** (`app/(tabs)/mission.tsx`) is a "Soon" placeholder with no header.
- **Profile** is reachable only from Home's top-right button (`src/home/HomeHeader.tsx:25` → `/me`). There is no separate Settings screen; Me holds account, exam change, privacy/terms, version and support. Match sounds/haptics settings exist inside Match (P113), and the night reminder is on Me.
- **Guests** can use every feature without sign-in (overview F-9/F-10; Phase 36/37 rule: sign-in invitations only at value moments). There is **no time limit** today. Sign-up is number + PIN (no OTP). `merge_guest` keeps the guest's progress on sign-up/sign-in.

## Functional requirements

### Battles: both games, with Replay
- REQ-12001 [always] The system shall show finished **Match rounds** on the Battles tab together with Rapid Fire sprints, duels and matches, newest first, with filter chips **All · Rapid Fire · Match**.
- REQ-12002 [always] The system shall show each row's game, mode, chapters/subject, score (and stars/level for Match), result and time ago.
- REQ-12003 [event] When **Replay** is tapped on any row, the system shall start the **same round again**:
  - RF: the same cards in the same order, same mode;
  - Match: the same chapters, level and set (same seed).
  
  It is a fresh practice attempt that never changes the original record (interpreted: "replay" = play it again).
- REQ-12004 [event] When **Review** is tapped, the system shall open the round's review: RF's existing review, and for Match a results view (score, stars, time, the pairs/facts of that set).
- REQ-12005 [always] The system shall keep the existing RF "Repeat missed" action, renamed "Galat wale dobara" (interpreted).
- REQ-12006 [state] While there is no history, the system shall show the existing empty state with "Quiz kholo" and "Match kholo".
- REQ-12007 [unwanted] If a replayed round's content was quarantined since then, then the system shall replay the current live version of that chapter, with a small note, never broken content.
- REQ-12008 [always] The system shall pay replays as practice, by the existing practice/daily rules; no extra rewards are farmable.

### Mission: founder's request card + top bar
- REQ-12011 [always] The system shall replace the Mission "Soon" placeholder with a Mission screen whose top bar has **Profile** (→ `/me`) and **Settings** (→ the new `/settings`) buttons on the right, with the title "Mission" on the left.
- REQ-12012 [always] The system shall show, as the first item on Mission, a beautiful glass **request card** from the founder (copy below, used as written; light/dark aware; no new font files; ≤ 1 small decorative asset).
- REQ-12013 [event] When "Doston ko bhejo" is tapped, the system shall open the native share sheet with a short message and the app link. When "Rating do" is tapped, it shall open the Play Store listing; this button is hidden until the store URL exists (config).
- REQ-12014 [always] The system shall show, below the card, the student's existing study streak/progress summary if available; otherwise nothing more (interpreted: no new mission system in this phase).
- REQ-12015 [always] The system shall add a **Settings** screen (`/settings`) that gathers in one place:
  - Theme (if the app supports it);
  - Match sounds and haptics;
  - the night reminder;
  - exam change;
  - Privacy, Terms, Delete account, Help & support;
  - the app version.
  
  Each item reuses the existing logic; nothing is duplicated.
- REQ-12016 [always] The system shall show the same Profile + Settings buttons at the top-right of the Rank, Quiz and Battles tabs, matching Home's profile button style (interpreted: "upar me settings bhi, profile bhi").

### Founder card copy (Hinglish; use exactly)
> **Ek chhoti si guzaarish**
>
> Wit Cards poori tarah **free** hai, aur hamesha free rahega.
>
> Ise **Abhishek Pushp** ne din-raat ki mehnat aur **apne kharche** se banaya hai, taaki har student, chahe woh kisi bhi shehar ya gaon se ho, bina ek rupaya diye padh sake aur JEE/NEET crack kar sake.
>
> Agar yeh app aapke kaam aa raha hai, toh bas do kaam kijiye: **roz thoda padhiye**, aur **ek dost ko bhi bataiye**.
>
> Aapki selection hi hamari fees hai.
>
> **— Abhishek Pushp**, Founder, Wit Cards
>
> [Doston ko bhejo] [Rating do]

Share message: "Main Wit Cards se JEE/NEET ki taiyaari kar raha hoon. Bilkul free hai! Tum bhi try karo: <app link>"

### Guest trial: 10 minutes, then a free account (interpreted)
- REQ-12021 [always] The system shall let a new user use **every feature without sign-in** right after install or open ("just download and use").
- REQ-12022 [state] While a user is a guest, the system shall count their **active foreground time** (not wall-clock), on the device and on the server by guest id, and allow up to **10 minutes** in total.
- REQ-12023 [event] When a guest reaches 10 minutes, the system shall show a friendly full-screen "Free account banao (30 sec)" gate (number + PIN, the existing sign-up). It says that all their progress is kept, and their progress merges on sign-up.
  - The gate does not appear mid-round: it waits until the current RF/Match round ends.
- REQ-12024 [state] While the gate is shown, the system shall still allow Privacy, Terms, Forgot PIN and Sign-in (an existing account).
- REQ-12025 [state] While the device is offline, the system shall let the guest keep practising offline, and show the gate as soon as it is online.
- REQ-12026 [always] The system shall make the limit a server config value (`GUEST_TRIAL_MINUTES`, default 10; 0 = no limit) so root can change or disable it without a new build.
- REQ-12027 [always] The system shall show signed-in students no gate and no limit.
- REQ-12028 [always] The system shall update the Play reviewer notes: reviewers can create a free account in 30 seconds with any number + PIN.

### Protection
- REQ-12031 [always] The system shall leave Match rules (goldens 86/86), rewards, the data, and the speed unchanged. The Speed Score must not drop.

## Quality requirements
```
Q-12001  Tag: Look.MissionCard
         Scale: owner verdict on shots (Mission light + dark, 412×915 and fold 673×841)
         Meter: human
         Must: premium, calm, readable; nothing clipped; signature elegant
         Plan: the owner says "beautiful"
Q-12002  Tag: Speed.Battles
         Scale: ms Battles tab open with 50 RF + 50 Match rows, 4× CPU
         Meter: browser harness
         Must: ≤ 600 ms
         Plan: ≤ 300 ms
Q-12003  Tag: Guest.Trial
         Scale: seconds of guest active time before the gate, across app restarts
         Meter: scripted guest session with restarts
         Must: 600 ± 15 s, never mid-round
         Plan: same
```
