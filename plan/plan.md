# JEELIVE.AI — Last phase: everything still left, in small and safe pockets (deep plan v2, 4 Dec 2026)

JEELIVE.AI is the JEE Main platform: tests, AITS, Student Choice, High Chance, Score 200, Misfire, Matched, and the new Solution button during a paper. This plan covers everything still left after the 4 Dec publish, as small separate pockets in three phases. Only Phase 1 is built now, one pocket at a time.

## Who it's for
- **The owner (Super Admin):** he turns every switch, uploads the PDFs, presses every AI-spending button, and checks Matched before students see it.
- **JEE Main students:** on the website and the Android app. From the next publish, the Solution button and High Chance chapter-wise / coverage / Mere mocks are on for them (owner's decision, 4 Dec). Everything else new waits for the owner's switch.
- **The app team:** they build the phone screens from the website guide (`docs/app_reply_v7`) and test with the TEST phones 9000004281 and 9000004282.

## Core features and experience

### Already built and live: these rules do not change in any pocket
- **Solution during a paper:**
  - JEE Main only; never in AITS, TEST copies or live/competition papers.
  - One sheet per question, up to 10 minutes. Opening it locks the answer, but "Mark for review" still works.
  - The paper clock stops while the sheet is open. The total is 5 hours minus the paper's own time.
  - Switches: Off / Test accounts / Everyone. **Owner's decision (4 Dec): "Everyone" for every type from the next publish.** A switch the owner himself saved stays as he saved it. Old app builds never show the button; phones get it with the new app build.
- **High Chance:**
  - "Machine se kaato", "AI se padho" (only when chosen), Tag Bank, "Theek karo" fill, the daily AI page limit.
  - Chapter-wise, coverage and Mere mocks stay behind their switch, which is **"Sab students" from the next publish** (owner's decision, 4 Dec) unless the owner saved it himself. The Random mock stays exactly as it is.
- **Matched from the whole database:**
  - Yaad: one card per question, with every place it appears.
  - 38–51 matches per shift; "Not a match" is never shown.
  - Only questions visible before the shift are used; hidden, deleted and TEST sources never are.
  - Up to 4 nearest matches per question. The owner's five checks come before publishing.
- **Nothing is deleted anywhere:** Hatao / Wapas lo.
- **Never touched by any pocket:** AITS, scoring, results, answer saving, Student Choice, Score 200, Misfire, the Random mock, and the existing app doors and their replies.

### How every pocket is done (the same for all 17)
- **One pocket, one small thing:** at most 1–3 files, only additions. No pocket changes how another feature works, and no pocket depends on unfinished work in another.
- **Five written parts per pocket:**
  - **Kya hoga:** what it does.
  - **Kya nahi badlega:** what stays the same.
  - **Jaanch:** how it is checked.
  - **Poora tab:** when it counts as done.
  - **Agar gadbad ho:** how it is turned off or undone without touching anything else.
- **Light:**
  - No new schedule; only the existing 15-minute upkeep is used.
  - No new background loop.
  - No extra work on any student page or on answer saving, so the new parts run only on owner pages and inside the upkeep.
- **Fenced off:** every new part of the upkeep runs on its own. If it fails, closing papers, grading and PDF jobs still finish, and the next run tries again.
- **Checks:**
  - Separate test copies only, never real student data, never paid AI.
  - After each pocket, the older checks next to it run again.
  - The next pocket starts only after the previous one is fully done.
- **Live:** these pockets never write to live. Live changes only through the owner's publish and switches. The only switch change in the code is pocket 1A.4, and it reaches live only with the owner's publish.

### What Phase 1 gives the owner
- Proof that live is healthy, and a clear list of what is On or Off there.
- The 15-minute automatic upkeep finally running, after the owner has seen what its first run will do.
  - It closes expired papers, finishes stuck grading and PDF jobs, and runs the 30-day account delete and the nightly data check.
  - It now also keeps Yaad and shift matching going after a restart.
- Yaad that is safe to start on live: cost and finish date shown first, its own daily limit, and a clean stop when the limit or the AI balance runs out.
- An "Abhyaas" (rehearsal) run on one past real shift, to see real Matched quality and timing before the January 2027 session. It can never reach students.
- Small cleanups: a fast "Poora database" list, one Indian "today", and the one old failing Get Ready check settled.

## User flow
- **Owner, after Phase 1 is published:**
  1. Read the live-health report and the first-run counts, then publish.
  2. On live, open Matched › Yaad. See the cards, the reused AITS readings, the expected AI calls and the finish date. Set the daily limit and press "Padhai chalao".
  3. Each day, see the progress. It continues by itself after restarts and stops cleanly if the limit or balance ends.
  4. Once enough is read, Matched › Poora database › "Abhyaas chalao": pick one past shift, see the cost, start. Then read its five checks and matches.
  5. In High Chance, upload Physics, Chemistry and Maths with "Machine se kaato". Questions the machine cannot read go to "Theek karo" or "AI se padho".
- **Students:** after the next publish, the Solution button (every JEE Main type it allows) and High Chance chapter-wise / coverage / Mere mocks. Nothing else changes for them in Phase 1.
- **App team:** nothing changes for them in Phase 1. The doors and guide stay as sent.

## UI/UX feel
- The same look as today, with no redesign.
- New things are small lines and buttons inside existing owner pages, each with a one-line Hinglish message.
- Every button that spends AI or changes something shows the count, cost and time first.
- Abhyaas is visibly different (an "Abhyaas" label, with no Publish button) so it can never be mistaken for a real shift.

## Implementation phases

### Phase 1 (built now): live safety, self-running upkeep, Yaad readiness, small cleanups

**Stage 1A: is live healthy? (read-only, no code change)**
- **1A.1 Live doors and pages**
  - Kya hoga: every new door is asked once on jeelive.ai while signed out, and every new owner and student page is opened. Older pages are opened too.
  - Kya nahi badlega: nothing is written on live, and nobody signs in.
  - Jaanch: a signed-out door must answer "please sign in", never "not found" or a server error. Pages must open without a blank screen.
  - Poora tab: a list of every door and page with its answer.
  - Agar gadbad ho: any missing door or page is fixed in its own new pocket.
- **1A.2 Live switches and TEST phones**
  - Kya hoga: read on live whether the Solution switches, chapter-wise and Yaad are Off. Check whether 9000004281/82 have both marks ("Test account", "Aage ke AITS").
  - Kya nahi badlega: nothing is switched or marked by this pocket.
  - Poora tab: the owner gets a short list of what is On or Off and what to mark.
- **1A.3 The upkeep key**
  - Kya hoga: check, by name only, whether the upkeep's secret key exists in preview and on live, and when the upkeep last ran in each.
  - Poora tab: a yes or no and a last-run time for each.
- **1A.4 Switches apne-aap On (owner's decision, 4 Dec; the only code pocket in 1A)**
  - Kya hoga: a Solution type or the chapter-wise switch that the owner never saved himself counts as "Everyone" / "Sab students". It reaches live with the next publish.
  - Kya nahi badlega: any switch the owner saved himself keeps his choice. Every rule of the Solution button and of chapter-wise stays the same. AITS, TEST copies and live papers still never get the button. The Yaad and matching buttons stay the owner's, Off until he presses them.
  - Jaanch: on a test copy:
    - with nothing saved: everything On
    - with the owner's own Off: that one Off, the rest On
    - a normal student sees the button and the chapter-wise screens
    - AITS still has no button
    - the older checks around them run again
  - Poora tab: all of these are proven, and the live reading from 1A.2 says what will turn On after the publish.
  - Agar gadbad ho: one tap on the owner page turns any type Off. The pocket's two small changes can also be taken back without touching anything else.

**Stage 1B: automatic upkeep**
- **1B.1 First-run counts (read-only, preview and live)**
  - Kya hoga: count what the first run would do in each place:
    - expired open papers it would close
    - completed papers still waiting for grading
    - stuck PDF and other jobs
    - accounts whose 30-day delete is due
    - pending nightly checks
  - Kya nahi badlega: nothing is closed, graded or deleted by this pocket.
  - Poora tab: the owner has both lists. The key goes nowhere before that.
- **1B.2 Key in preview**
  - Kya hoga: add the secret key in preview, so the existing 15-minute upkeep starts running there.
  - Kya nahi badlega: the schedule and everything the upkeep already does stay the same.
  - Jaanch: the upkeep's record shows a run, and its numbers match 1B.1 for preview. A request without the key is still refused.
  - Poora tab: three runs in a row are clean.
  - Agar gadbad ho: removing the key stops the upkeep again, and nothing else changes.
- **1B.3 Yaad and matching after a restart**
  - Kya hoga: each upkeep run checks whether Yaad reading or shift matching has stopped while its switch is On and work remains. If so, it starts it again.
  - Kya nahi badlega: when their switch is Off, upkeep does nothing for them. A run already in progress is never started twice.
  - Jaanch: on a test copy, stop the worker mid-way, run upkeep, and see it carry on from where it stopped, with no duplicate AI calls.
  - Poora tab: carry-on is proven, and Off really means nothing happens.
- **1B.4 Nightly Yaad refresh**
  - Kya hoga: once a night, at about 2:30 AM Indian time, Yaad takes in newly published questions. Questions hidden, deleted or turned TEST since then stop being used.
  - Kya nahi badlega: readings already done are kept, and the refresh itself uses no AI. It runs only once per night even though upkeep runs every 15 minutes.
  - Jaanch: on a test copy, publish one new set and hide one old set, then run the refresh: one card added, one left out, no reading lost. A second run the same night does nothing.
  - Poora tab: all of these are proven.
- **1B.5 Live**
  - Kya hoga: the key reaches live with the owner's next publish. The first live run is watched, and its numbers are compared with the live counts from 1B.1.
  - Poora tab: the first three live runs are clean, and a short report goes to the owner.

**Stage 1C: Yaad ready for live**
- **1C.1 Cost and finish date (no AI)**
  - Kya hoga: the Yaad tab shows, per section:
    - the cards
    - the readings reused from AITS
    - the cards still to read
    - the expected AI calls, including picture reading
    - the finish date at the current daily limit
  - Kya nahi badlega: opening the tab spends nothing and starts nothing.
  - Jaanch: on a test copy with known numbers, the counts and date shown are exactly right.
- **1C.2 Yaad's own daily limit**
  - Kya hoga: Yaad gets its own daily limit inside Matched's existing AI allowance, which the owner can change.
  - Kya nahi badlega: AITS Matched always goes first, and Yaad waits while AITS work is pending. Matched's overall allowance stays as it is.
  - Jaanch: with AITS work pending, Yaad makes no call. With the limit reached, Yaad stops for the day.
- **1C.3 Clean stop**
  - Kya hoga: if the daily limit or the AI balance runs out, Yaad stops with a clear message on the tab and carries on the next day by itself.
  - Kya nahi badlega: a card is marked "failed" only for a real reading problem after its retries, never because of the limit or the balance.
  - Jaanch: a stand-in "balance over" reply stops Yaad, the card stays unread, and the next day it is read.
- **1C.4 Abhyaas run**
  - Kya hoga: the owner picks one already-published JEE Main shift. It is matched against Yaad as if it were held today.
  - Every Yaad card that contains any of that paper's own questions is left out, so book copies of the same question do not count. The AI calls are shown before it starts.
  - Kya nahi badlega:
    - It is saved apart from real shifts, has no Publish button, and never appears in the students' Matched list or the app.
    - The 38–51 and five-check rules are the same as for a real shift.
  - Jaanch: on a test copy with stand-in AI, the paper's own cards are left out, nothing reaches the student list, and a second press while a run is going does nothing.
- **1C.5 Abhyaas result**
  - Kya hoga: the five checks, the nearest matches per question, the time taken and the AI calls used.
  - "Abhyaas hatao" hides a run, "Wapas lo" brings it back, and nothing is deleted.
  - Jaanch: the browser walk at laptop, 390 px and 340 px.

**Stage 1D: small cleanups**
- **1D.1 Fast "Poora database" list**
  - Kya hoga: each shift's short summary is saved when it is built, so the list opens instantly. Opening one shift still builds it fresh.
  - Kya nahi badlega: matching, the checks and publishing.
  - Jaanch: the list and each opened shift show the same numbers.
- **1D.2 One "today"**
  - Kya hoga: the High Chance AI page count changes over at Indian midnight, like the Solution owner page.
  - Kya nahi badlega: on the changeover day, today's count carries over, so there is no double allowance. The limit itself stays as the owner set it.
- **1D.3 The old Get Ready check** ("pskip set built :: held")
  - Likely cause: the test was written before pictures had to be proven, so its paper now waits as "held".
  - Jaanch: find the exact cause first.
  - If it is a real defect, it is fixed in its own pocket. If the test itself is out of date, the test is corrected and the reason written down.
  - Get Ready behaviour does not change without proof.

**Stage 1E: the live PDF and the end of the phase**
- **1E.1 The first live PDF**
  - Kya hoga: when the owner uploads the Physics PDF on live with "Machine se kaato", the result is read on live (expected: 300 questions / 300 keys / 300 solutions).
  - Agar gadbad ho: if live blocks the PDF reader (not yet proven on live), the cause is found and fixed in its own pocket. The upload is never retried by itself.
- **1E.2 End of phase**
  - Every new check runs, plus the older chain and the browser walk at laptop, 390 px and 340 px.
  - Then an independent review and a publish-readiness check.
  - The app guide changes only if a door the app uses changed (none is expected).

### Phase 2 (with the app team, after their build)
- **2A App integration:**
  - Answer the app team's questions.
  - Fix, one pocket each, any website issue found while testing with the TEST phones on live.
  - Update the guide only for real changes, and look at their High Chance result screen.
- **2B Solution watch:** Solution is "Everyone" from the next publish (owner's decision, 4 Dec). Each day, read the owner's Solution page (opens, most-opened questions). If one type misbehaves, the owner turns only that type Off with one tap. The app's new build adds the phone screens.
- **2C High Chance chapter-wise:** "Sab students" from the next publish (owner's decision). The app shows its screens once they are built.
- **2D January 2027 session:**
  - Yaad is read in full before the session (the finish date from 1C.1 is checked weekly).
  - One live Abhyaas run is done and its result accepted by the owner.
  - A short day-of-exam checklist goes on the owner page.
  - For each shift: the real paper comes in → matching → the five checks → the owner publishes.
- **2E After release:** a weekly read of Solution opens, Matched publishes, upkeep runs and AI use. One pocket per problem found.

### Phase 3 (later, only on the owner's yes)
Owner's yes (4 Dec): "I give you full authority over the project ... Take all the decisions." All five are built on the preview; record `memory/hc900/PHASE3_LAST.md`.
- Upload safety for PDFs much larger than any tried so far (memory and storage).
- Faster chapter-wise memory as student history grows.
- Main-button contrast in dark mode.
- Near-name warning for short forms (Matrices/Matrix, SHM).
- A "Solution dekha" mark in the analysis PDF.

## Assumptions (decided without asking, as the owner said: "Do not ask me any questions. Take all the decisions.")
- **Order:** pockets run in the order written: 1A → 1B → 1C → 1D → 1E. 1E.1 waits for the owner's live upload and does not hold up the others.
- **Yaad on live:** the real Yaad reading and the real Abhyaas happen on live, by the owner's button, because preview data does not go to live. Preview only proves the code, with stand-in AI.
- **Upkeep key:**
  - It is created by the system and its value is never shown.
  - In preview, the key is added only after the preview counts from 1B.1 are shown.
  - On live, it arrives with the owner's publish after he has seen the live counts.
- **Upkeep's normal work:** closing expired papers, grading, the 30-day account delete and the nightly data check already exist. Upkeep only starts running them; their rules do not change.
- **Nightly Yaad refresh:** about 2:30 AM Indian time, inside the same 15-minute upkeep (once per night).
- **Yaad daily limit:** 600 AI calls a day to start, inside Matched's existing daily allowance. AITS Matched always comes first. The owner can raise or lower it.
- **Abhyaas:**
  - It counts towards Yaad's daily limit and runs one shift at a time.
  - It leaves out every card that contains the paper's own questions.
  - It is kept apart from real shifts and can never be published.
- **Changeover day:** the move of the AI page count to Indian midnight keeps today's count, so no one gets a double allowance.
- **Live checks:** read-only.
- **Switches (owner's decision, 4 Dec):** Solution and chapter-wise are On for all students from the next publish, unless the owner saved a switch himself. Turning anything Off is the owner's step. Yaad reading and Abhyaas stay the owner's buttons.
- **Not included:** the NEET Live project, and anything not written in this plan.
