# Mission: the new app

**For the new app's team, from JEELIVE.AI's owner, 10 Dec 2026.** Read this first, then the book's Part 0.

## The mission

Build the best app in India for JEE students to practise fast and to know where they stand. It has three features of JEELIVE.AI, made **exactly** as JEELIVE makes them, under your own name:

1. **Rapid Fire**, the Crimson Arena: 20-second cards alone, against practice rivals, friends and gangs, in knockout cups, and in one All India round a day. Anybody can play without signing in.
2. **Rank**: marks to rank, cut-offs, target marks, College World, College compare and Dream college, for JEE Main, JEE Advanced, WBJEE, BITSAT and COMEDK, from official 2026 data.
3. **Stories**: JEELIVE's Stories exactly (the rings, the full screen, tap, hold, swipe, the cube turn), with **your own fixed content**: the top 200 formulae and the top 200 concepts of Class 11 and of Class 12, every item checked by two teachers.

The same screens, words, numbers, look, sounds and motion as JEELIVE. Your own name, logo, servers, keys, accounts and Rapid Fire world.

## Done means

- Every screen of the book's Part 1 works on a normal phone (390 × 844) and a small one (340 × 720), with nothing cut and nothing overlapping.
- Every text matches the book's Appendix A word for word; only the texts naming JEELIVE carry your name.
- The finish list of Part 8.1 and Stories' list of Part 9.8 are all ticked.
- Your server keeps JEELIVE's data current through the live feed (Part 5).
- Your sign-in door passes the shared tests with JEELIVE (Part 6.7), and JEELIVE's owner has switched the feed and the sharing on.

## What you get, and where

| What | Where | For |
| --- | --- | --- |
| This mission | `JEELIVE_Partner_App_Mission.pdf`, and `MISSION.md` | The work, in short |
| The book | `JEELIVE_Rank_RapidFire_Stories_Build_Guide.pdf`, or `BOOK.md` (the same text) | How everything works, rule by rule and number by number |
| Pictures and examples | The book's ZIP: `shots/`, `examples/`, the Stories scripts | JEELIVE's screens at both sizes, every request and answer, the Stories content file |
| Data package | `JEELIVE_Partner_Package.zip` | Every card, Rank file, picture, sound and font, with checksums |
| Code pack | `JEELIVE_Partner_Code.zip` | JEELIVE's own code for the three features, and nothing else |
| Live data feed | JEELIVE's server, `/api/partner/v1/feed/…`, with the key the owner gives you | The same data, kept up to date (Part 5) |
| Answers | JEELIVE's owner | He passes every question to JEELIVE's app side |

The owner sends each file by a link that works for 7 days. Ask him for a new link at any time.

## Your work, in order

1. Read this, then the book's Part 0 and Part 1.
2. Start your Expo (React Native) app and your FastAPI + MongoDB server. The code pack is written for exactly these. Another stack works too, as long as the result matches the book.
3. Put in the code pack, then write its seams (`SEAMS.md`): your sign-in, your API client, your analytics (or none), your owner's sign-in.
4. Load the data package into your database, then build the feed client of Part 5 so that it stays current.
5. Rapid Fire (Part 2), then Rank (Part 3), then Stories (Part 9): the mechanism from the code pack, with your 800 checked items.
6. Your look (Part 7): JEELIVE's colours, fonts, sounds and motion, with your name and logo.
7. Your sign-in door (Part 6.3). Run the shared tests with JEELIVE (Part 6.7) on JEELIVE's preview and your staging, with TEST accounts only.
8. Check every screen against the pictures at both sizes, then tick Part 8.1 and Part 9.8.
9. Give the owner your message address, your door's address and your key. He switches the feed and the sharing on.

## JEELIVE's code: take, change, leave

**Take the code pack, not the repo.** It holds only the three features' code, at the same paths as in JEELIVE's app.

- **Take** every file marked TAKE in `FILES.md`, as it is. That is the Rapid Fire, Rank and Stories screens and parts (`frontend/app/rapid/`, `app/(tabs)/rapid.tsx`, `app/(tabs)/rank.tsx`, `src/rapid/`, `src/rank/`, and the Stories mechanism in `src/stories/`), the shared pieces they use (theme, motion, sounds, buttons), their pictures and sounds, and the server modules for Rapid Fire and Rank, with Rank's official data.
- **Change** every file marked CHANGE; `FILES.md` says what and why. Mostly: JEELIVE's own Stories content becomes your fixed content, the card bank fills from the feed, and the browser arena serves your own build.
- **Write your own** for every seam in `SEAMS.md`. They are not in the pack: JEELIVE's sign-in and its jeelive.ai website connection, its API client, its analytics and its owner's sign-in. `SEAMS.md` lists exactly which names the pack uses from each.
- **Leave everything else of JEELIVE.** That means the website connection, the CEO dashboard, contacts, account deletion, notifications and JEELIVE's Firebase file, JEELIVE's papers and mocks, Matched, Choice, Score 200, Mission, the NEET archive, and JEELIVE's side of the feed and of the sharing (you build the other side). It also means JEELIVE's tests and test reports, notes, plans and handoffs, marketing files, JEELIVE's name, logo and icons, and every `.env` file.

**If you also have JEELIVE's GitHub:** take from it only the files listed in the code pack's `FILES.md`. The repo and its history also hold JEELIVE's tests and notes, with the sign-in details of real jeelive.ai accounts. **Never use a phone number, PIN, key or address you find there, and never sign in to jeelive.ai with one.** For the shared tests, the owner gives you TEST accounts.

## Never

- A list or an export of students. A student comes over only at their own first sign-in (Part 6).
- A PIN stored in plain form, logged or shown.
- A key in the app, in a browser or in a log. Keys live only on your server.
- Deleting a card, a row or a file. Retire it instead (Part 5.4).
- JEELIVE's servers, databases, storage, Firebase, notification keys, name or logo inside your app.
- NEET Rank from anything but official data (Part 4).
- A sign-in before somebody can play Rapid Fire.
- A change to JEELIVE's code or repo. Both are read-only for you.

## A short guide to the book

| You need | Look in |
| --- | --- |
| A screen and its route | Part 1, Appendix C |
| A word on screen | Appendix A (word for word, Hinglish as it is) |
| A number: a timer, a reward, a limit, a level | Part 2, Appendix B |
| A Rank rule or its data | Part 3, Appendix D |
| Colours, fonts, pictures, sounds, motion | Part 7, Appendix E |
| Stories: the mechanism and your content | Part 9, and `examples/stories_examples.json` |
| Data updates | Part 5 |
| One phone and PIN in both apps | Part 6 |
| What "finished" means | Part 8.1, Part 9.8 |

If the book and JEELIVE's app ever disagree, the app is right: tell the owner. When something is not answered anywhere, ask; do not guess.
