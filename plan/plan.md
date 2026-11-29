# JEELIVE.AI: one complete list of the website's remaining work

One English document that lists everything the jeelive.ai website still has to build or answer for the app, grouped by feature. Each item shows its latest status and the exact file where its full details are.
The owner can forward it to the website team unchanged. The team can build from it without missing anything, and the owner can check at a glance what is pending.

## Who it's for

- **The website team** builds from the list and replies with one word for each line.
- **The owner** forwards the list and sees what is pending, what is urgent and what is waiting for his own decision. He also learns where to read the details.

## Core features and experience

### 1. One file, in one place

- The list goes into the existing website work list. The file name, the download type and its place on GitHub all stay the same, so the website team keeps one list. Everything from the 28 Nov list is carried in and nothing is dropped.
- **Where to read the details on GitHub** (after the owner presses "Save to GitHub"):
  - The list: `handoff/website_work/JEELIVE_Website_Work_List.md`
  - The detail notes, in the same folder:
    - High chance
    - Random sawaal
    - Tags pipeline (four levels)
    - 2027 Jan Attempt
    - Rank / Matched mocks / My Tests
  - The Feature Book: `handoff/feature_book/` (`BOOK.md` and the PDF)
- A new download link for the list, valid for 3 days.
- A short point-wise summary of the same list in the chat, in simple English.

### 2. The top of the list

- **Read this first** covers four points:
  - The website owns the questions, papers, attempts and results. The app only asks for them and shows them.
  - After the store build, phones get no update until July 2027. Every door shape has to be agreed before that build.
  - Live checks use TEST accounts only.
  - Nothing is ever deleted.
- **Deadlines with dates:**
  - The whole-series AITS leaderboard, before 9 Dec 2026.
  - Matched and the 2027 Jan Attempt paper list, before the first JEE Main shift on 20 Jan 2027.
  - Account deletion, before the store submission.
- **Counts:** how many features there are and how many items are open.

### 3. One block for each feature

Every block uses the same five labels:

| Label | What it says |
| --- | --- |
| What to build | each door (method and path), each field, each rule and limit, in short |
| Status | the last known state, with its date, and whether it is live or only on the website's preview |
| When it is done, the app… | whether it opens by itself, needs nothing, or needs a small change on the app's server |
| Deadline | only when there is one |
| Full detail | the file and section to read |

The features, in this order:

1. **Account and sign-in:**
   - `display_name` in the sign-in answers
   - a way to delete an account
   - two test students
   - "Meri details" kept with the account
   - answers about load testing
2. **Chapter-wise tests:**
   - time set by the subject rule, at most 180 minutes
   - Class 11 / 12 mark on each chapter, following the app's own list
   - 100 rows a page
   - chapter questions: in their real chapters, or else three groups of 50 (for example Organic mix 1, 2, 3)
3. **Student Choice:**
   - doors A, B and C
   - Random sawaal
   - "Zyada ×2"
   - a chapter's own count
   - new questions first
4. **Misfire Mock:** only what is still open, if anything.
5. **High chance questions (JEE Main):** the three doors and their rules.
6. **Four levels and question tags:**
   - each question's level in the Analysis, keeping the three old level names for older phones
   - one chapter name everywhere
   - the tags door
   - the later tags pipeline
7. **Matched:**
   - the two public doors
   - one paper for each shift
   - the super admin page
   - the matching machine
   - the new mocks list: at most 75 questions, at most 25 per subject
8. **JEE Main 2027 Jan Attempt:** the shift paper list, with the four levels on each row.
9. **All India Test Series:**
   - the whole-series leaderboard, in the app and on the website's own series page
   - optional: a day-by-day view and comparing with a friend
10. **My Tests:**
    - the paper's kind on every row
    - optional: a filter by kind
    - 100 rows a page
11. **PYQ pictures:** an empty part comes back as a "try again" answer, never as an empty success, and is never cached.
12. **Rank:**
    - the website's own Rank page, moved from its preview to live
    - JEE Advanced and WBJEE: nothing to build. The website may reuse the app's Rank service.
13. **The website's own pages:**
    - the differences in the owner's 10 screenshots
    - the Rapid Fire button that opens Google Play
    - chapter-test time and the leaderboard on the website's own pages

### 4. Waiting for the owner (the website builds nothing until he decides)

These are kept separate from the website's work. Each one shows the default its note was written with:

- colour
- Student Choice and Matched on the website itself
- Class 11 / 12 tabs on the website
- made papers longer than 3 hours
- the shortest chapter-test time
- whether Matched counts in the Dream College meter
- daily limits for made papers
- a Class 11 mock
- the level for PYQ and BITSAT papers
- the final tag list

### 5. Already done (nothing to build)

A short list of the website's finished work, so the team can see it is on record. One example is the Misfire Mock, which was checked end to end on live.

### 6. How to report back

- One word for each line: done, in work, or not started.
- For each "done": live or preview, and since when (UTC).
- Any change to a door's path or shape is told in writing before it is made.

## User flow

1. The owner opens the download link (or GitHub) and reads the top and the block headings.
2. He forwards the file to the website team's chat.
3. The website team builds and replies with one word for each line.
4. The app side updates the statuses and runs one live check with a TEST account for each finished feature.

## UI/UX feel (of the document)

- Plain English and short sentences. Hinglish appears only where it is the student's on-screen text, for example "Zyada ×2".
- Every block has the same five labels. Every door is written in full, as a method and a path.
- Easy to read on a phone: short tables, no wide tables.
- Exact numbers and rules, never "about".
- Nothing invented: every line comes from an existing note. Anything not checked says "not checked".

## Implementation phases

### Phase 1: now

- Collect every pending request from:
  - all the website notes
  - the 28 Nov list
  - the Feature Book's list of doors that were asked for but not built
- Refresh the statuses with a check on live jeelive.ai using a TEST account. The check only signs in and reads: nothing is written and no paper is started.
- Write the list, then check it line by line against the notes:
  - every request appears exactly once
  - every door that was asked for but not built appears
- Make the download link, write the chat summary and confirm the GitHub location.
- No app code changes, no server changes, no Publish, build or deployment.

### Phase 2: when the website replies

- Update the statuses.
- Run one live check with a TEST account for each finished feature, then mark it done in the list.

### Phase 3: before the store build

- A final check of every door shape that the phone build reads, because phones cannot change until July 2027.
- Any difference is fixed on the app's server or written down.
- Then the owner decides on Publish and the build.

## Assumptions

- **What counts as "all the remaining work":** everything asked of the jeelive.ai website in the app's notes and the Feature Book, including the items for the website's own pages. The JLive Command dashboard and the CEO dashboard hand-off belong to a separate project and are not in this list.
- **The existing work list file is updated in place,** with the same name and the same download type. All of its earlier content is carried in, and the 28 Nov version stays in the GitHub history.
- **The detail notes are not rewritten.** The list points to them by file and section. Where a short line in the list and a full note could differ, the note wins, and the list says so.
- **Statuses** come from the latest record for each item, refreshed by the read-only live check. Doors that could only be checked by writing (for example, making a paper) are not tried; their status comes from the records.
- **Order:** the features in the order above. Inside each block, the most urgent item comes first.
- **The download link** lasts 3 days, like the earlier links, and is never written into any file.
- **GitHub:** the files appear there only after the owner presses "Save to GitHub".
- **The chat summary** is in simple English, as chosen.
- **Owner decisions** are listed with their defaults. None of them is decided for the owner.
- **Working rules stay as they are:**
  - small, separate pockets
  - nothing already built is touched
  - website writes only with TEST accounts
  - the owner's account is read-only
  - nothing is deleted from any database
  - no Publish, build or deployment unless the owner asks
