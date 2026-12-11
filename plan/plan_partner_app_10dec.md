# A new app with Rank, Rapid Fire and Stories: the complete build guide, the live data feed and shared students (plan, 10 Dec 2026; Stories added the same day)

(Done: Phase 1 built and tested, see memory/PRD.md and plan/partner_progress.md. Kept here when the Witcircle plan took /app/plan/plan.md. The owner, 10 Dec 2026: "Guide jo banaya bhul jao wo alag app hai": this book, package, feed and sharing belong to that separate app and stay as built, switched off.)

A complete, picture-by-picture guide lets another team build a new app, under its own name and logo, with exactly JEELIVE.AI's Rank and Rapid Fire: the same screens, rules, words, icons, sounds and data, NEET included.
JEELIVE keeps that app's data up to date through a live feed, and the two apps share students: a student of either app signs in to the other with the same phone and PIN, with no sign-up form.

## Who it's for
- **The new app's team:** builds the app from the guide without guessing, loads the data and connects to the feed and to student sharing.
- **Owner:** approves the plan and hands the package and the keys to the team; keeps updating data in JEELIVE only, as today; sees on JEELIVE's owner page that the new app has received each update.
- **Students of either app:** one phone and PIN works in both apps.
- **JEELIVE students:** nothing changes on their screens.

## Core features and experience
1. **The guide:** a PDF with pictures, the same text as one Markdown file, all pictures, example data. Part 0 (read first), Rapid Fire (every screen and rule), Rank (every tool for JEE Main, BITSAT and COMEDK), the NEET Rank brief (from official sources only: NTA, MCC, state bodies), every dataset, the contracts (feed, sharing), every asset, the finish list at 390 and 340 wide. Name and logo as placeholders; every JEELIVE word listed for replacement.
2. **The data package:** every Rapid Fire card (JEE Main and NEET), chapters, daily sets, reward tables, store, cups, bots, avatars; Rank tables (JEE Main, colleges, seats, cut-offs, BITSAT, COMEDK). JSON plus CSV, manifest with checksums. Never student data, keys or passwords. Owner-page download, valid 7 days.
3. **The live data feed:** read-only, server to server with a partner key. Versions per dataset; a change seen within about 5 minutes; a signed "data changed" message repeated for 24 hours until confirmed; their 15-minute back-up check; only additions, changes and retirements (nothing deleted); checksums; applied all at once; "applied version N" reported; a readable change log; 30 days' overlap for a new contract; the owner's "Partner app" panel (versions sent and applied, failures, "Send now", warning after 1 hour behind); switch and key replaceable without a build.
4. **Shared students, both directions:** at a student's first sign-in to the other app only; same phone, PIN, name, exam and class; JEELIVE's side makes a normal website account marked "partner app". Afterwards each app's account and Rapid Fire world are its own. Wrong PINs count on both sides, with a wait after 5 tries; only yes or no plus profile basics cross; the PIN itself is never sent on, never stored in plain form and never shown. Sign-in line "Aapka JEELIVE.AI account yahan bhi chalega"; a privacy paragraph in both apps. One switch per direction, both off until the shared tests pass. The jeelive.ai website joins only if its team adds the same check.
5. **Stories (owner, 10 Dec 2026):** JEELIVE's mechanism exactly, with the new app's own fixed content (top 200 formulae and concepts of Class 11 and Class 12, subject-wise possible), never changing by the day. Book Part 9, content file contract, 13 checked examples.

## Implementation phases
- **Phase 1 (done):** inventory, pictures, the book with the NEET Rank brief, the data package, the live feed with its panel, JEELIVE's half of sharing (off), the privacy paragraph and messages, the mission and the code pack, a full check that nothing in JEELIVE changed.
- **Phase 2 (with the new team):** their staging connected (first copy, live updates, shared tests, then sharing switched on), screen-by-screen review of their builds, their NEET Rank reviewed, JEELIVE's server published.
- **Phase 3 (owner's decision then):** one Rapid Fire world across both apps; the jeelive.ai website's own sign-in joins sharing; NEET Rank inside JEELIVE; the same feed for further partner apps.

## Assumptions kept from that plan
- "100% same": screens, rules, words, motion, sounds, icons and data; only name, logo and brand words change.
- NEET Rapid Fire content exactly as JEELIVE held it; NEET Rank a brief only, from official sources.
- Separate keys for the feed and for each sharing direction, replaceable without a build.
- Nothing deleted; TEST and guest accounts only for pictures; the QA learner read-only.
- Download links valid 7 days, re-issued after each rebuild.
