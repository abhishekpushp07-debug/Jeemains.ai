# JLive Command data feed: AITS days, exact reports, registrations and finished papers

The JeeLive website becomes the trusted, owner-only source for the JLive Command dashboard. It supplies every AITS day's full learner list, each student's exact attempt and Analysis PDF, all registrations, and the newest finished papers.
Students' tests, results, ranks and PDF downloads work exactly as today. The dashboard and the app each build their own side on one shared agreement.

## Who it's for

- **JeeLive's owner:** sees every student, day and paper in the JLive Command dashboard, down to the student's own PDF.
- **The dashboard team (separate project):** reads this feed from its own server, never from the browser.
- **The app team (separate project):** supplies the Rapid Fire numbers, and checks that Android downloads the same PDF file as the website.
- **Students:** see no change. Nothing new is asked of them and nothing new is collected from them.

## Core features and experience

### 1. AITS day by day (the All India Test Series card)
- **Days list:** every scheduled day of the live series (today all-india-jee-2026-27):
  - day number and India date
  - the paper and its version
  - opening and closing time
  - state: upcoming, open, closed, paper not ready
  - future days are labelled as future
- **Day summary:**
  - distinct students who started and who submitted
  - grading: pending, failed or ready
  - how many are ranked
  - "Absent" appears only where the series has a real list of who was expected
  - "No one yet", "not available" and "still catching up" are shown as different things, never as a zero
- **Full learner list for the day:** every participant, with no cap.
  - 100 rows a page
  - sort by rank, newest or name
  - filter by status
  - search by name, phone or rank number; the search is sent privately, never in the web address
- **Each row:**
  - name ("Name not provided" if the student never gave one)
  - the student's own registered phone, in full, for the owner
  - status, start time and submit time
  - where they started and submitted: web, Android or unknown
  - score out of maximum
  - attempted, correct, wrong and left, plus subject splits
  - the day's All India Rank, the number of students ranked, and whether the rank is provisional or final
  - report state
- **Series standing:** an overall AITS rank is shown separately, only where the series has one.
- **Who counts:**
  - only real students on the live day's paper
  - practice after the day, retakes, staff, test accounts and preview fixtures stay out of official counts and ranks
  - the same exclusion list is used everywhere

### 2. One attempt in full
- Opens from any row: the exact student and the exact attempt.
- Shows score, counts and subject splits from the official grading record, never recalculated from display numbers.
- Shows topics and chapters, accuracy, time spent and question-by-question review, including answers and solutions, for the owner.
- The heavier sections load only when opened. Opening a list never makes an analysis or a PDF.

### 3. The student's exact Analysis PDF
- **The same file everywhere:** the owner gets the same Analysis PDF file the student downloads on the website and on Android, identical to the last byte.
- **How it stays identical:**
  - each PDF is made once for that attempt and its grading version
  - it is kept privately, with a fingerprint
  - the student, the app and the dashboard all receive that kept file
  - if the grading or the student's notes change, a new version is made, and the old one is kept and labelled as old
- **If no file exists yet:** the dashboard can ask for one. It is prepared in a small queue, with the same design the student gets.
- **States the dashboard shows:** not released yet, being prepared, ready, failed (try again), not available.
- **Notes:** the file includes the student's own notes, exactly as the student sees them (your choice). Every opening is logged.
- **Links:** download links are private and expire in about a minute.
- **The Solutions PDF** is a separate report and is never passed off as the Analysis PDF.
- **For students:** download, file name, sharing and grade choice stay as today.

### 4. Registrations
- **Every account,** searchable, 100 rows a page:
  - name or "Name not provided"
  - own registered phone
  - joining time
  - where they signed up: web, Android or unknown
- **One account is one signup:** a later app login to a website account stays one signup.
- **Daily counts** in India time.
- **Older accounts** show "unknown" for where they signed up. Web or Android is recorded from now on, only where JeeLive can be sure.

### 5. Finished papers
- **Total:** the count of every finished paper of the chosen kinds, over all time or a chosen date range.
- **Paper kinds** (your choice): full mocks, Misfire Mock, Student Choice, High Chance, PYQ papers, chapter quizzes, AITS and every other kind JeeLive has. Each kind is one choice in a multi-select filter with "All".
- **The list:**
  - the newest 1,000 finished papers of the chosen kinds, newest first
  - the owner can raise the limit up to 10,000
  - it is read 100 rows at a time
  - with 738 papers, all 738 show; with 12,000 papers, the total says 12,000 and the list holds the newest 1,000 (or up to 10,000)
- **Steady while paging:** the list is frozen while the owner pages through it, so no row repeats or goes missing, even when two papers finished in the same second.
- **Each row:**
  - student name and phone
  - paper kind and paper name
  - finish time
  - score out of maximum
  - attempted, correct, wrong and left
  - rank where that paper has one, otherwise "no rank" with the reason
  - report state
  - it opens the same full attempt and PDF as AITS

### 6. Dashboard access, owner only
- **A new "Dashboard access" page in Super Admin:**
  - make the dashboard's private key (shown once)
  - see when it was last used
  - replace it or switch it off at once
- **The key is read-only.** It works only from the dashboard's server. It is separate from the existing CEO key, and the existing CEO numbers keep working as today.
- **Sensitive actions** (phone search, opening an attempt, opening a PDF) need a short-lived permission for that one action.
- **Access log in Super Admin:** what was opened, when, and whether it was allowed. It never stores PDFs or raw private data.
- **Kept out of** web addresses, analytics, notifications and public pages: names, phone numbers and PDFs.
- **Protected answers** are never stored in shared caches.
- **Live exams come first:** this feed only reads. It is limited and lightly cached, so it never slows a live AITS, grading or a student's submit.

### 7. Handshake with the dashboard and the app
- **A handoff pack for the other two teams,** as files plus a PDF you forward:
  - the agreed contract (jeelive.ceo.execution.v1)
  - every route and how it is protected, with no secret values
  - sample answers and the error cases
  - the meaning of every number
  - rank and version rules
  - the PDF type and its fingerprint check
  - rollout and rollback steps
- **Two additions to the shared contract, stated clearly in the pack:**
  - the paper-kind filter applies before the newest-N limit
  - the limit can be 1,000 to 10,000, at 100 rows a page
- **Practice answers built from the shared examples:**
  - 75 questions, 50 attempted, 36 right, 14 wrong, 25 left: 130 marks
  - scores 130, 130, 125: ranks 1, 1, 3; a search for rank 2 finds no one
  - 1,001 papers with shared timestamps: a steady newest 1,000
  - The dashboard can build and test against these without touching real students.
- **A health answer for the dashboard:** how fresh each part is, what it covers, and whether it is live, stale, partial or unavailable.
- **What the app must keep:** Android asks for the Analysis PDF by attempt and grading version, and receives the same kept file.

## User flow

**The owner checks today's AITS:**
1. Opens JLive Command, then AITS, then Day 2.
2. Sees started, submitted, graded and ranked, with "provisional" until the day is settled.
3. Searches a phone number, opens the student, opens the attempt, then opens the PDF.
4. Gets the same file the student has. The opening is logged.

**The owner checks recent papers:**
1. Opens Finished papers.
2. Ticks Full mocks and PYQs, or All.
3. Sets "newest 5,000" and pages through 100 at a time.
4. Opens any row's attempt or PDF.

**Setting up the dashboard (once):**
1. Super Admin, then Dashboard access, then Make key.
2. You paste the key into the dashboard project's secret settings. It is never put in chat or files.
3. You forward the handoff pack to the dashboard and app teams.
4. The dashboard turns on after its numbers match the website's on the practice examples.

## UI/UX feel

- **On the website, only one new screen:** "Dashboard access" in Super Admin. It uses the same calm Super Admin look, with a key card, a last-used line, Replace and Switch off buttons, and a simple access log table that works from 340 px.
- **No change for students:** no new pages, prompts, fields or tracking. The PDF looks exactly as today.
- **Plain words in every answer** the dashboard receives, such as "Name not provided", "provisional" and "not released yet", so its screens read clearly without guessing.

## Implementation phases

### Phase 1: the website's side of the feed (built now)
Built in small, separate pockets. Each is finished and tested before the next, and none disturbs the others or what is already built.
1. **Source map:** pin the exact AITS series, days, papers, grading and rank rules and the exclusion list, and write them into the handoff pack for the dashboard team to sign off.
2. **Dashboard access:** the Super Admin key page, read-only scope, short-lived action permissions and the access log.
3. **AITS days:** days list, day summary, the full learner list with search and sorting, and the series standing where one exists.
4. **One attempt in full:** the official grading record and the analysis, loaded in parts.
5. **The exact Analysis PDF:**
   - one kept file per attempt and version, with a fingerprint
   - the student's download served from the same kept file
   - prepare on request, and download links that expire
6. **Registrations:** the full searchable list and daily counts, with signup source recorded from now on.
7. **Finished papers:**
   - the total
   - the multi-select paper-kind filter with All
   - the newest 1,000 to 10,000 list, 100 a page, frozen while paging
8. **Start and submit source:** web or Android recorded on each new attempt, only where certain.
9. **Handshake:** the practice examples, the health answer and the handoff pack, with the website's own numbers checked against them.

### Phase 2: matching all three projects
- A joint check with the app: the same PDF fingerprint from the website, signed Android and the dashboard.
- The dashboard's numbers checked against the website's own pages. The dashboard switch turns on only after they match.
- **The correction flow:** when a question is corrected after a day, new grades and ranks are prepared beside the old ones. They become official only after they add up, and the old version stays readable and labelled.
- Measured response times written into the handoff, plus a read-only check on the live site after you publish.

### Phase 3: more for the dashboard
- Instant updates to the dashboard when a day closes or ranks become final, instead of the dashboard asking again and again.
- Ready-made daily summaries built for 1 lakh students at once, so the dashboard stays fast at any size.
- Class comparisons (how a student stands against the class on each chapter), where the analysis supports it.
- The same feed for NeetLive when that project is ready.

## Assumptions

- **Owner only:** only Super Admin and the dashboard key reach this data. No coaching staff, students or other admins get it.
- **Separate key:** the dashboard key is new, separate from the existing CEO key. The existing CEO routes and numbers stay exactly as today.
- **PDF notes:** the owner receives the student's exact PDF, notes included (your choice). Every opening is logged, and notes are never shown as a separate field.
- **Release rules:** the owner sees a report only once the student can see it. Before that it shows "not released yet".
- **When a rank is final:** automatically, once the day has closed and every attempt is graded (your choice). Until then it is "provisional".
- **Ties:** the dashboard shows exactly the rank students see. With the usual rule, two students on 130 are both rank 1 and the next is rank 3.
- **Finished papers:** every kind, including PYQs, chapter quizzes and AITS (your choice). Two things stay out:
  - coaching (Run Your Institute) tests, because they stay inside the coaching
  - Rapid Fire games, which come from the app's own feed
- **List rows are papers, not people:** a student with three finished papers appears three times. Newest 1,000 by default, up to 10,000, 100 a page.
- **Which accounts are left out:** JeeLive's existing test-account list, staff and admin accounts, and preview fixtures. The same list is used everywhere.
- **Phone numbers:** the student's own registered number, shown in full to the owner. Never taken from contacts, game names or matching numbers.
- **Time:** India time for every day and date filter, from midnight to midnight.
- **Signup and attempt source:** "unknown" for the past. Web or Android is recorded from now on, only where JeeLive can be sure, and never guessed from the browser.
- **PDF keeping:** each kept PDF stays as long as its attempt does. A student's older file shows by version if it was kept, otherwise "not available".
- **Publishing:** nothing is published until you say `deploy`, and never during a live AITS window.
- **Rapid Fire:** its numbers belong to the app team's feed. No Rapid Fire code changes here.
- **Earlier plan:** the Run Your Institute plan is kept unchanged in its own file. Its Phase 3 still waits for your word.
- **Already built and unchanged:** every student feature, AITS, grading, ranks, the student's PDF downloads, Run Your Institute, Matched and Super Admin as they are today.
