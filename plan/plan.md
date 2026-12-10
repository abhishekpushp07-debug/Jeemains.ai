# A new app with Rank, Rapid Fire and Stories: the complete build guide, the live data feed and shared students (plan, 10 Dec 2026; Stories added the same day)

A complete, picture-by-picture guide lets another team build a new app, under its own name and logo, with exactly JEELIVE.AI's Rank and Rapid Fire: the same screens, rules, words, icons, sounds and data, NEET included.
JEELIVE keeps that app's data up to date through a live feed, and the two apps share students: a student of either app signs in to the other with the same phone and PIN, with no sign-up form.

(The CEO pipeline plan that was here before is done. It is kept in `/app/plan/plan_ceo_pipeline_10dec.md`.)

## Who it's for
- **The new app's team:** builds the app from the guide without guessing, loads the data and connects to the feed and to student sharing.
- **Owner:**
  - approves the plan and hands the package and the keys to the team
  - keeps updating data in JEELIVE only, as today
  - sees on JEELIVE's owner page that the new app has received each update
- **Students of either app:** one phone and PIN works in both apps.
- **JEELIVE students:** nothing changes on their screens.

## Core features and experience

### 1. The guide: one book, nothing left out
**Form:**
- a PDF with pictures
- the same text as one Markdown file, for pasting into the new project's chat
- a folder of all pictures
- a folder of example data

The style is that of the earlier JEELIVE books: plain, exact, with a picture beside every description. Every sentence a student reads is written exactly as in the app, in Hinglish.

**Part 0, read this first:**
- what the app is and who does what
- the things nobody may get wrong
- the words used in the book
- how the owner will check their app

**Part 1, Rapid Fire, every screen and every rule:**
- **The arena:**
  - the tabs: Lobby, Gang, Store and Trophies
  - the top strip with profile, level, diamonds and coins
  - the daily popup
  - settings and sounds
- **Ways to play:**
  - Solo sprint, including the offline sprint
  - Weak sprint
  - Practice vs bot
  - Quick match and friend duel, with friend codes and challenges
  - rooms and watching a match
  - Cups and Cup Night
  - Gangs and squads
  - All India Rapid, the daily run, with its Misfires
- **Progress and rewards:**
  - XP and levels
  - coins and diamonds, and the Diamond Vault
  - the streak gem
  - the Store, its items and prices
  - leagues, the Champions wall and the crown celebration
  - the cheer squad
  - share cards
  - the night reminder
- **Other:**
  - guest play
  - the browser version of Rapid Fire
  - player profiles, avatars and frames
- **For every screen:**
  - the layout, colours, fonts and sizes
  - motion, sounds and phone vibration
  - every message
  - the empty, loading, waiting, error, win, lose and result states
- **For every rule:**
  - scores and timers
  - fair matching
  - bots, which never count as people
  - what the server checks so nobody can cheat
- **Slow phones:** the "Smooth Mode" steps, which drop the gloss first, then the motion, then the cheer effects.

**Part 2, Rank, every tool for JEE Main, BITSAT and COMEDK:**
- **The tools:**
  - Rank World (marks to rank)
  - College World (college chances)
  - Cut off and Cut off lists
  - Target marks
  - Percentile chart
  - Compare colleges
  - Rounds
  - Seat list
  - Shortlist
  - college search, college sheet and branches
- **Around the tools:**
  - the "Meri details" bar
  - the PDF downloads and share cards
- **For every number:** how it is worked out, the tables it comes from, and how it is rounded.
- **For every screen:** the same detail as in Rapid Fire.

**Part 3, NEET Rank brief (JEELIVE has not built it; their team builds it to the same level):**
- **The tools mapped from JEE to NEET:**
  - NEET Rank World (marks or percentile to All India Rank)
  - NEET College World (MBBS and BDS chances in the All India Quota, the state quotas and the central institutes)
  - cut offs by round, category and quota
  - target marks, compare, PDFs and share cards
- **Same look:** the same metal and jewel cards.
- **The data they must collect themselves:** from official sources, which are NTA for results and MCC and the state counselling bodies for seats and allotments. Every table they need is spelled out field by field.
- **A finish list** to check it against.

**Part 4, every dataset:** each field, its meaning and an example.

**Part 5, the contracts:** the exact requests, answers, errors, retries and keys for:
- the live data feed (section 3)
- student sharing (section 4)

**Part 6, every asset:** each icon, avatar, frame, gem, crown, badge, picture, sound and font, with its name, size and where it is used. The files themselves are in the package.

**Part 7, the finish list:**
- a screen-by-screen check against the pictures, on a normal phone (390 wide) and a small phone (340 wide)
- how the owner reviews their builds

**The pictures:**
- every Rapid Fire and Rank screen and each of its states, at phone size
- a small-phone picture wherever the layout changes
- taken on JEELIVE's preview with TEST and guest accounts

**Name and logo:** the new app's name and logo appear as placeholders. Every JEELIVE word on screens and in share texts is listed for replacement.

### 2. The data package (files)
**What is in it:**
- **Rapid Fire:**
  - every question card JEELIVE holds, for JEE Main and NEET (and any other exam it has), with subject, chapter, answer, explanation, diagrams and pictures
  - the chapter lists
  - the All India Rapid daily sets
  - the reward tables, store catalogue, cup rules, bot players, avatars and frames
- **Rank:**
  - JEE Main marks-to-percentile-to-rank tables
  - colleges, branches and seats
  - cut offs by year, round, category, quota and gender
  - the BITSAT and COMEDK tables

**Format:**
- the complete data as JSON, with tables also as CSV
- one manifest listing every file with its version and checksum, so nothing can arrive broken unnoticed

**Never in it:** any student's data (names, phones, scores, contacts), keys or passwords.

**Delivery:** a download link on the owner page, valid 7 days. Each rebuild is made from the live data at that moment and needs a new link.

### 3. The live data feed: how updates reach the new app
**Who can read it:**
- The new app's server reads JEELIVE's feed with its own partner key, server to server only. The key is never inside an app.
- The feed is read-only.

**Versions:** every dataset carries a version number. Any change in JEELIVE raises it within about 5 minutes. That includes:
- an owner edit
- new questions
- new cut offs
- a new avatar or sound

**How they are told:**
- **A message straight away:** JEELIVE sends a signed "data changed" message to their server. It is repeated for 24 hours until their server confirms it.
- **A back-up check:** their server also asks every 15 minutes, in case a message is lost.

**How they update:**
1. Their server takes only what changed since its version: what was added, changed or retired. Nothing is ever deleted; a removed item is marked "retired".
2. It checks the checksums.
3. It applies the update all at once, never half.
4. It reports back "applied version N".
5. On any failure it keeps the old version and tries again.

**A change log people can read:** what changed, when, and how many items.

**Big format changes:** announced as a new contract version. The old one keeps working alongside for 30 days.

**On JEELIVE's owner page, a new "Partner app" panel:**
- for each dataset, JEELIVE's version and when it was sent
- the version the new app has applied, and when
- any failures
- a "Send now" button
- a warning when the new app is more than 1 hour behind

**Switches:** the feed can be switched off, and its key replaced, without a new build.

### 4. Shared students: automatic sign-up in both directions
**In the new app:**
1. A student signs in with a phone that app does not know.
2. The new app asks JEELIVE whether this phone and PIN are right.
3. If JEELIVE confirms, the new app makes the account at once with the same phone, PIN, name, exam and class. The student is in, with no sign-up form.

**In JEELIVE (the app and the browser Rapid Fire):**
1. A student signs in with a phone JEELIVE does not know.
2. JEELIVE asks the new app.
3. If the new app confirms, JEELIVE makes a normal website account automatically and signs the student in. Its sign-up channel is "partner app".

**After the first sign-in, each app keeps its own account:**
- A PIN change, a forgotten PIN or an account deletion in one app does not touch the other.
- Each app has its own Rapid Fire world: coins, levels, leaderboards, friends and gangs.

**Safety:**
- Wrong PINs count on both sides, with a wait after 5 tries, so nobody can guess PINs through the other app.
- Only "yes" or "no", plus the profile basics on a "yes", ever cross between the apps.
- The PIN itself is never sent on, never stored in plain form and never shown.

**Told to students:**
- One line at sign-in in the new app: "Aapka JEELIVE.AI account yahan bhi chalega".
- A paragraph in both apps' privacy policies.

**Switches:** one switch per direction. Both stay off until the two sides pass the shared test cases.

**The jeelive.ai website's own sign-in page:** it joins only if the website team adds the same check. A ready message for them is included.

### 5. Stories: the third feature (owner, 10 Dec 2026)

- Owner: "Guide me stories mechanism bi daal do lekin stories ka content tumse different hoga" — top 200 formulae of Class 11, of Class 12, top 200 concepts of Class 11, of Class 12 ("maybe subject-wise also"); "Mechanism lekin tumhara wala hi rahe"; "roz woh story badalti nahi, static ho"; first finish Rank and Rapid Fire, then add this, don't rush.
- Done in the book as Part 9: JEELIVE's mechanism number by number (checked against the code at every build), the four stories (and the owner's 12-story subject-wise row from the same items), one slide (formula / concept on the jewel card), the content file contract `newapp.stories.content.v1` (examples/stories_examples.json, 13 checked items), read + resume (2 s = read, phone only, ring moves while anything is unread), buttons "Is chapter ka Rapid Fire" and "Agla chapter", 7 s / 9 s slides, the owner's page, the done-when list. Pictures of JEELIVE's Stories at 390 and 340 (TEST account, taps not counted).
- CTO decisions: no editions, no daily spotlight, no owner cards; content authored and double-checked by the new team's teachers (selection: JEE Main 2019–2026 frequency, then NCERT weight); formulae as LaTeX drawn once to SVG on their server.

## User flow
- **Owner:**
  1. Approves this plan.
  2. JEELIVE builds the book, the pictures, the data package, the feed and its half of sharing.
  3. Downloads the package from the owner page and sends it to the team. Hands over the partner key through their secret store.
  4. Keeps editing data in JEELIVE as today. Within minutes the "Partner app" panel shows that the new app has applied the update.
  5. Switches student sharing on when both sides pass the shared tests.
- **The new team:**
  1. Reads Part 0.
  2. Builds every screen to match the pictures, loads the data package and connects to the feed.
  3. Builds their half of sharing.
  4. Builds NEET Rank from the brief.
  5. Runs the finish list and sends builds or screenshots for the owner's review.
- **A JEELIVE student in the new app:**
  1. Installs it and signs in with their JEELIVE phone and PIN.
  2. Is in at once, with their name.
  3. Plays Rapid Fire or opens Rank.
- **A new-app student in JEELIVE:** the same flow, the other way round.

## UI/UX feel
- **The new app:**
  - identical to JEELIVE's Rank and Rapid Fire: the dark arena with gold, teal and jewel colours, the metal and jewel cards of Rank, and the same motion, sounds and Hinglish words
  - only the name and logo differ
- **The book:** calm and exact, one topic per page, a picture next to every description, nothing to guess.
- **JEELIVE's own screens:** they do not change, apart from:
  - the owner page's "Partner app" panel
  - the privacy policy paragraph

## Implementation phases
- **Phase 1 (now, the MVP):**
  1. A full inventory of every Rapid Fire and Rank screen, state, rule, message, asset and dataset, including NEET's Rapid Fire content.
  2. Pictures of every screen and state.
  3. The book (PDF and Markdown), including the NEET Rank brief.
  4. The data package with its manifest and checksums, and the owner-page download.
  5. **The live data feed:**
     - versions, change messages, the change log and the "Partner app" panel
     - tested on the preview against a stand-in partner server
  6. **JEELIVE's half of student sharing, both directions:**
     - switched off
     - tested on the preview against the stand-in partner
  7. The privacy paragraph for both apps, and ready messages for the new team and for the website team.
  8. A full check that nothing existing in JEELIVE has changed.
- **Phase 2 (with the new team):**
  - **Connecting their staging server:** the first full copy, then live updates, then the shared test cases for sharing. After that the owner switches sharing on.
  - **Screen-by-screen review of their Android and iPhone builds** against the pictures. Every difference is listed for them to fix.
  - **Their NEET Rank** is reviewed against the brief.
  - **JEELIVE's server is published,** because the feed and sharing need the live server.
- **Phase 3 (later, the owner's decision then):**
  - one Rapid Fire world across both apps: shared leaderboards, friends and duels between the apps
  - the jeelive.ai website's own sign-in joins sharing
  - NEET Rank inside JEELIVE, using the new team's NEET data
  - the same feed for further partner apps

## Assumptions (decisions taken without asking)
- **"100% same":**
  - same screens, rules, words, motion, sounds, icons and data
  - only the name, logo and brand words change
  - the name and logo come from the owner later
- **Their technology is theirs:** the book describes behaviour, look, data and contracts, and says how JEELIVE does each thing, for reference.
- **Pictures:**
  - taken from JEELIVE's preview at phone size, 390 wide, plus 340 wide where the layout changes
  - effects only a real phone shows are described in words, with the files included: vibration, sounds, the share sheet, reminders
- **Accounts for the pictures:**
  - TEST and guest accounts only
  - the QA learner is used read-only
  - nothing in the database is deleted
  - games are played only on TEST accounts, and only where a screen needs a finished game
- **NEET:**
  - Rapid Fire's NEET content goes in exactly as JEELIVE holds it today, and nothing is invented
  - NEET Rank is a brief only; its data comes from official sources, collected by the new team
- **Never handed over:** student data, keys and passwords.
- **Keys:** the feed uses a new partner key, separate from the CEO and website keys. Sharing uses its own keys, one each way. All can be replaced without a build.
- **Timing:**
  - a change is seen within about 5 minutes, with the message sent at once
  - their 15-minute check is the back-up
  - "behind" warnings start after 1 hour
- **Sharing copies a student only when they first sign in to the other app.** Whole student lists are never copied across, so neither app shows sign-ups for people who never used it.
- **After the first sign-in, the two accounts are independent:** PIN, deletion and Rapid Fire progress are each app's own.
- **On JEELIVE's side,** an automatic sign-up is a normal website account made through the website's usual sign-up, marked "partner app".
- **The browser Rapid Fire** is part of the guide, as Rapid Fire's web version.
- **Download links:** valid 7 days, and re-issued after each rebuild.
- **Language:** the book is in English; screen words stay exactly as in the app.
- **Builds:** nothing in Phase 1 needs a new JEELIVE app build. The feed and sharing reach production when the owner publishes.
