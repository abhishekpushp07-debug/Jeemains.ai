# Misfire Mock on jeelive.ai

A student turns his own open Misfire questions into a timed JEE Main mock, on the website or in the JLive app.
The mock is made and kept on the website, so it can be started on one, finished on the other and reviewed on both. Every right answer marks that Misfire question "Samajh gaya".

## Who it's for
- **JEE students** on jeelive.ai or the JLive app who have questions in their Misfire list.
- **The owner (Super Admin)**, who turns the feature On or Off and sets the daily limit.
- **The app team**, whose side is already built to the contract agreed on 28 Nov.

## Core features and experience

**1. Owner control** (inside the existing Student Choice page in Super Admin)
- Misfire Mock On/Off. It starts **Off**.
- Daily limit per student. It starts at **5** and is separate from Student Choice's own limit of 5.
- Minutes per question are the same as Student Choice: Physics 2.4, Chemistry 1.6, Maths 3.2.
- When it is Off, nothing changes anywhere for students or the app.

**2. Making a mock**
- The student picks **0–25 questions per subject**. The total must be at least 1, and 75 at most.
- He can choose chapters inside each subject. The chapter names come from his own open Misfire list. If he chooses none, every chapter is used.
- Questions are picked at random, **only from his open questions**. Questions he has already understood are never picked.
- If there are fewer questions than he asked for, the mock takes all there are. The screen shows, for example, "maange 15, mile 12".
- If the same question sits twice in his list, it appears once in the mock.
- Pressing the button again, or a weak network, never makes a second mock or uses a second daily slot.

**3. The mock paper**
- The title is "Misfire Mock #n" (his own running number).
- It is marked "JEE Main" with +4 / −1 / 0 marking.
- Time is the sum of each question's minutes, rounded up. For example, 25 questions in each subject gives 180 minutes.
- Order is Physics, then Chemistry, then Maths. Inside each subject, MCQs come before numericals.
- Each question is exactly the one he saw in his original paper, with its pictures, answer key and solution.

**4. Taking it**
- It works like any normal paper: Start, autosave, timer, submit, result, analysis, and a row in My Tests marked as a Misfire Mock.
- He can start on the website and continue in the app, or the other way round, just like normal papers today.
- Only the student himself can see his mocks.

**5. After the result**
- Each **right** answer moves that Misfire question to "Samajh gaya". If the question was listed twice, both entries move.
- A **wrong or left** answer leaves the question **exactly as it was**. It stays open, no try is counted, and its answer stays hidden in the Misfire list.
- A question that was already "Samajh gaya" stays that way, even if he gets it wrong in the mock.
- The result shows one small card, for example "Samajh gaya: 3 / 15". Both numbers count questions, not list entries, and only include questions this mock moved.
- A mock never:
  - adds new questions to the Misfire list
  - counts in the Misfire chapter report
  - counts towards the Dream meter, rank, class or compare
- A "Galat sawaal dobara" retry of a mock is practice only. It does not change Misfire and does not show the card.
- A completely fresh attempt of the same mock does move right answers again.

**6. Mock list (website Mock tab and app Mock tab)**
- Every mock he has made, newest first, 20 per page. It includes mocks he has not started yet.
- Each mock shows: title, date, questions asked and given, minutes, its state, and one action (Start, Resume or Result).

**7. Messages students see** (exact words, the same in app and website)
- "Chune hue chapters mein abhi koi khula sawaal nahi hai. Doosre chapter chuno."
- "Har subject mein 25 tak sawaal chuno, kul kam se kam 1."
- "Misfire Mock abhi band hai."
- "Yeh mock pehle hi ban chuka hai. Misfire ke Mock tab mein dekho."
- "Aaj ke Misfire Mock poore ho gaye. Kal naya mock banao."

## User flow

**Student (website or app)**
1. Open Misfire. The **Mock** tab is there only while the owner's switch is On.
2. Set how many questions for each subject, and choose chapters if he wants. Total questions and minutes update as he changes them.
3. Press **"Mock banao"**. The mock's page opens and shows asked and given.
4. Press Start, attempt the paper and submit (on either platform).
5. On the result, he sees the "Samajh gaya n / m" card above the usual analysis.
6. Back in Misfire, the questions he got right are under "Samajh gaya" and the rest stay open. The mock sits in the Mock list and in My Tests with its result.

**Owner**
1. Super Admin → Student Choice → Misfire Mock section.
2. Set On/Off and the daily limit, then Save. The app picks up the change within about 2 minutes.

## UI/UX feel
- It matches the current Misfire page and the Student Choice screens: the same dark-red site style, and no new visual language.
- **Mock tab:**
  - three subject rows, each with a number control from 0 to 25
  - chapter chips under each subject, from the student's open list
  - a live line showing total questions and minutes
  - one main button, "Mock banao"
- **List cards:** title, date, "maange / mile", minutes, a state label and one action button.
- **Result:** one small "Samajh gaya" card, with the existing result and analysis unchanged below it.
- Works on phone width. All student text is in Hinglish.

## Implementation phases

**Phase 1 — MVP, built now (preview only, switch stays Off, nothing deployed)**

Phase 1 is built in seven small pockets. Each pocket touches only its own part, and is finished and checked before the next one starts. While the switch is Off, students and the app see no change at all.
1. **Owner control.** The switch and daily limit in Super Admin. The app is told the feature is on only when the switch is On.
2. **Making the mock.** Picking questions, the limits, the messages, and "same request = same mock".
3. **Running the mock.** It works as a normal private paper and shows as a Misfire Mock in My Tests. It is kept out of Dream, rank, class and compare, and out of the Misfire list and the chapter report.
4. **After the result.** Right answers move the original questions to "Samajh gaya". The result shows understood and total. Retries change nothing.
5. **The mock list,** for the website and app Mock tabs.
6. **The website Mock tab** (making a mock and the list) and the result card.
7. **A full independent check of the whole feature.** This includes confirming that existing features behave exactly as before: Misfire list, chapter report, Student Choice, chapter tests, PYQ, AITS, Live Series, Rapid Fire, Dream, rank and My Tests.

At the end of Phase 1, the app team is told "website ready, switch Off".

**Phase 2 — Together with the app (preview)**
- The app team runs its full end-to-end test on a test account against the website preview. Anything that does not match gets fixed.
- The owner reviews it on both website and app.
- Only when the owner writes **"deploy"** is it published. Then the owner turns the switch On in production.

**Phase 3 — Later, only if the owner asks**
- Misfire Mock numbers in the JLive Command dashboard.
- A revision mock made from "Samajh gaya" questions.
- Misfire Mocks for other exams.

## Assumptions
- **Pool:** the student's whole open Misfire list in Physics, Chemistry and Maths, from both JEE Main and BITSAT papers.
  - Only single-answer MCQs and numericals are used. Other question types are left out.
  - A question whose original paper has since been deleted is left out.
- **Marking:** every mock is "JEE Main" with +4 / −1 / 0, even when a question came from a BITSAT paper.
- **Daily limit:** it counts mocks made, not mocks started, per India day (resets at midnight IST). A retried request does not use a slot.
- **Minutes:** the per-subject minutes are shared with Student Choice. Changing them there changes both.
- **Switch turned Off later:** mocks already made stay in My Tests and can still be finished and reviewed. Only making new mocks stops, and the Mock tab hides.
- **Manual fixing during a mock:** if a student marks a question "Samajh gaya" himself while a mock with that question is still running, the mock does not count it again.
- **Existing Misfire buttons:** Try, "Samajh gaya" and "Wapas kholo" work as today. A question moved by a mock can be reopened.
- **Owner dashboard:** JLive Command treats Misfire Mock attempts the same way it treats Student Choice papers today.
- **App contract:** the contract the app team sent on 28 Nov is followed exactly, including the agreed change to the "pehle hi ban chuka hai" message. The app does not need a separate Misfire history list.
- **Database:** the production database stays as it is now (owner's choice). No old data is brought back.
- **Deploy:** nothing is published until the owner writes "deploy".
