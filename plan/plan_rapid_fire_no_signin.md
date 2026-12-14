# Rapid Fire With No Sign-in Wall

(Saved copy of the approved Rapid Fire plan, moved here on 8 Dec 2026 so plan.md can hold the next plan. Unchanged.)

Rapid Fire never asks anyone to sign in. A student signed in on jeelive.ai plays as themselves, automatically, for as long as they stay signed in. Everyone else plays at once as a guest, on the website and in the app.

## Who it's for

- Students signed in on jeelive.ai who move between mock tests and Rapid Fire on a laptop, desktop, iPhone or iPad.
- Visitors and app users with no account, or who don't want to sign in, who just want to play.
- The owner, who wants one simple rule: signing in is welcome but never required, and one sign-in covers everything.

## Core features and experience

**The rule.**
- Signed in on jeelive.ai means signed in on Rapid Fire, for exactly as long as the website sign-in lasts.
- Not signed in means playing as a guest straight away.
- Rapid Fire never shows a sign-in screen, a PIN box or a "please sign in" stop.

**Why a second sign-in appears today.** Browser Rapid Fire lives on the app's own web address, and a browser keeps each address's sign-in separate. Rapid Fire could not see the jeelive.ai sign-in, so it asked for the mobile number and PIN again.

**How the second sign-in disappears: both of the owner's two ways together.**
- **Rapid Fire stops having a sign-in of its own.** It removes its mobile number + PIN screen and uses the JEELIVE.AI sign-in, so there is only one login: the website's.
- **The website passes its sign-in to Rapid Fire automatically.** The first time Rapid Fire opens in a browser, it checks with jeelive.ai in the background. If a student is signed in there, Rapid Fire is signed in as that student from that moment. Nothing is shown and nothing is typed.
- **No repeat sign-ins.** From then on Rapid Fire stays signed in as that student for as long as the website sign-in lasts. Mock test, Rapid Fire, mock test, Rapid Fire again, all day: nothing is asked or checked again, and there is no wait.
- **It does not matter how Rapid Fire is opened:** the website card, a bookmark, a shared link or the address typed in.

**Signing out is also once.**
- Signing out of jeelive.ai signs that browser out of Rapid Fire too. An open Rapid Fire tab notices within 30 seconds and carries on as a guest.
- If a different student signs in on the same browser (shared or school computer), Rapid Fire moves to the new student. It never carries on as the previous one.
- A PIN change, Forgot PIN, or a blocked or deleted account ends that student's Rapid Fire sign-in too, just as it ends their website sign-in today.

**Play with no sign-in and no sign-up: website and app, from day one.**
- Anyone who opens Rapid Fire without a website sign-in plays immediately as a guest.
- On the website: open Rapid Fire and play.
- In the app: download, open, play. No sign-up screen is put in front of the game.
- Guests can do everything a student can in Rapid Fire, including matches with signed-in students.
- Guests appear on leaderboards as "Guest 1", "Guest 2" and so on, numbered without end. A number is never reused. The same browser or app keeps its Guest number.
- Signing in or signing up is offered, never forced. The result card shows "Sign up to put your own name on the leaderboard".
- A guest who signs up starts fresh as a student; their guest games stay with the Guest number. After signing out, that browser or app goes back to its Guest number.
- Guests have no phone number or PIN, and no Dream college, Mission, rank tools or website mocks. Those stay with real accounts.

**Why guest play does not break anything.**
- Guests are a separate kind of player, so no real student's account, score or progress changes because a guest played.
- Every Rapid Fire score is worked out by the server, not taken from the device, so nobody can fake a top place, guest or student.
- One network can create only a limited number of new guests per hour, and guests have the same play limits as students. Bots cannot flood the leaderboard or the servers.
- If the website or the app server is slow or down, Rapid Fire still opens and plays as a guest. Nobody gets stuck on a screen or a loop.

**Nothing else changes.** Mock tests, scores, Dream college, Mission, the website sign-in screens and the Android Play Store link all stay as they are.

## User flow

1. A student signed in on jeelive.ai finishes a mock test and taps the Rapid Fire card. The game opens with their name.
2. They go back, take another mock, then tap Rapid Fire again. It opens with their name at once.
3. They sign out of jeelive.ai. The open Rapid Fire tab carries on as a guest within 30 seconds. The next person at that computer is never signed in as them.
4. A visitor with no account opens the jeelive.ai Rapid Fire card. The game opens as Guest 4,812, and their score shows as "Guest 4,812" on the leaderboard.
5. That visitor signs up on jeelive.ai later and opens Rapid Fire. It opens with their new account, fresh.
6. Someone downloads the Android app, opens it and plays straight away as a guest. Signing in stays available in the app whenever they want it.

## UI/UX feel

- Invisible: Rapid Fire has no sign-in step. The only visible difference is that the name on the screen is either the student's or "Guest N".
- A small, quiet "Sign in on JEELIVE.AI" link in Rapid Fire for guests who want their own name. It opens the website's normal sign-in and then returns to Rapid Fire.
- Rapid Fire card copy on the website, once the app team's half is live:
  - Signed-in students: "Rapid Fire khelo".
  - Everyone else: "Rapid Fire khelo, no sign-up needed".
- The website's own pages and sign-in screens look exactly as today.

## Implementation phases

**Phase 1 (MVP, built now): no sign-in wall anywhere.**
- Website side, built here:
  - Rapid Fire's background check with jeelive.ai: "is a student signed in here?"
  - Keeping Rapid Fire signed in for exactly as long as the website sign-in lasts.
  - Telling Rapid Fire when a website sign-in ends.
  - A new student signing in on a shared browser replaces the previous one.
  - The "Sign in on JEELIVE.AI" return trip.
  - Updated card copy.
- These pieces stay unused, and change nothing for anyone, until Rapid Fire starts using them.
- A ready-to-forward message for the app team. The owner sends it to them; the full list is in the section below.
- It goes live the day the app team confirms their half. It is then checked on the live site on a real laptop and a real iPhone: signed in, repeat visits, sign-out, a different student, and guest play.

**Phase 2: one sign-in on the phone too (app and website on the same phone).**
- The app's optional sign-in becomes "Continue with JEELIVE.AI". It opens jeelive.ai inside the phone's own browser tab, which shares the phone's website sign-in, so no PIN is needed if the student is already signed in there.
- A student who signs in through the app is also signed in on jeelive.ai in the phone's browser.
- Signing out in either one on that phone signs out of both.
- Students already signed in on the app today stay signed in.

**Phase 3: the owner's Rapid Fire view.**
- A small Super Admin card showing:
  - Rapid Fire players today and this week.
  - How many were students and how many guests.
  - How many guests signed up afterwards.

## The message the owner sends to the app team

Phase 1 produces one complete, ready-to-forward message. The owner forwards it as it is, with nothing to add or explain. It holds exactly these points, each with a plain check for "done". The exact technical details for each point are written into the message itself.

**What the website already provides, live before the app starts:**
- A background answer to "is a student signed in in this browser?": either that student, or nobody.
- A server-to-server "is this student still signed in on the website?" confirmation.
- Immediate news whenever a website sign-in ends: sign-out, a different student on the same browser, PIN change, Forgot PIN, block, delete.
- The "Sign in on JEELIVE.AI" return trip back to Rapid Fire.

**What the app team builds: browser Rapid Fire.**
1. Remove the mobile number + PIN screen from browser Rapid Fire. Done when no browser ever shows it.
2. When Rapid Fire opens without a signed-in student, ask the website in the background and follow the answer: a student means signed in as them, nobody means a guest. Done when a signed-in jeelive.ai student opening Rapid Fire any way (card, bookmark, link) sees their own name with no screen.
3. Keep that student signed in for exactly as long as the website says they are signed in, with no timer of Rapid Fire's own. Done when mock, Rapid Fire, mock, Rapid Fire all day never asks anything.
4. Act on the website's sign-in-ended news at once. Done when an open Rapid Fire tab switches to guest within 30 seconds of a website sign-out.
5. When a different student comes from the same browser, switch to them. Done when Rapid Fire never plays as the previous student.
6. Give guests a small "Sign in on JEELIVE.AI" link that uses the website's return trip. Done when a guest who signs in on the website comes back to Rapid Fire as themselves.
7. Never put a PIN, phone number, name or session in any link or web address. Done when none appears anywhere in the address bar or in shared links.
8. If the website does not answer, open as a guest. Done when Rapid Fire never blocks, loops or waits on a screen.

**What the app team builds: guest play, in the browser and the Android app.**

9. Play starts at once with no sign-in and no sign-up, including on the app's first open. Done when a new visitor or new app install is playing within seconds.
10. Guests are numbered "Guest 1", "Guest 2" and onward, without end, and a number is never reused. One number per browser or app install, and the same number returns after a sign-out. Done when two devices never share a number.
11. Guests can do everything in Rapid Fire, including matches with students, and appear on leaderboards as "Guest N".
12. The server works out every score and never accepts one sent by the device. Done when a changed device cannot post a fake score.
13. Each network can create only a limited number of new guests per hour, and guests have the same play limits as students.
14. Guests never get a phone number, PIN, Dream college, Mission, rank tools, website mocks or prizes.
15. The result card offers "Sign up to put your own name on the leaderboard". Signing up starts fresh.

**What must not change.**

16. The Android Play Store and app link behaviour, the Dream college and Mission connection, the result card's Back link to jeelive.ai, and every app sign-in that exists today.

**How the app team confirms.**

17. When live, they tell the owner what is live and the time (IST), with their own checks. The website then checks the live site on a real laptop and a real iPhone with the TEST account and reports back pass or fail for each point above, never any student data.
18. Any problem is reported with the address, device, browser, IST time and a screenshot, never a PIN, cookie or student data, the same way as today.

Phase 2 gets its own message later, in the same style, for the "Continue with JEELIVE.AI" sign-in in the app.

## Assumptions

- The jeelive.ai mobile number + PIN sign-in stays the only login and is unchanged. No student has to sign up again.
- Every Rapid Fire player account is a JEELIVE.AI account (same mobile number and PIN), as the card already says today.
- How long Rapid Fire stays signed in is decided only by the website sign-in. Rapid Fire adds no timer of its own.
- The background check and hand-over carry nothing personal: no PIN, phone number, name or session ever goes in a link. This keeps the purpose of the earlier agreement with the app team, and the owner's request replaces that agreement's ban on a hand-over without a PIN.
- Signing out affects the browser or phone where it happens. The student's other devices stay signed in, except after a PIN change, Forgot PIN, block or delete, which end everything, as today.
- Staff and owner logins are not student accounts, so they play Rapid Fire as guests.
- Rapid Fire stays on the app's own web address, because routing every game move through the website would make a live game heavier and riskier.
- Phones keep apps and browsers apart. Until Phase 2, a student signed in only in the app plays in the app as themselves and is a guest in a phone browser, or the reverse.
- The website's Rapid Fire card keeps sending Android phones to the app or the Play Store, where they can now play without signing in.
- If Rapid Fire ever gives prizes or real rewards, only signed-in students receive them. Guests get leaderboard places only.
- The app team builds and ships every Rapid Fire and app screen change. The website builds its half here, writes the message, and confirms the result on the live site. The owner forwards the message to the app team.
