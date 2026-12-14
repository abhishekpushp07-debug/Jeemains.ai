# Phase 41: Journeys

Data: test-engineering, test-medical, IIT Bombay, NIT Trichy, RVCE, plus a new test-marked "max-length" fixture with every field at its limit.

- id: JRN-546
  steps: Open test-engineering → Campus, then Campus Life, then Hostel Life.
  expected: Each tab is one big photo with a short caption, a note and the credit. Campus Life shows separate tabs for clubs, fests and sports, each with its own photo and up to 3 points on a soft lower glass band.

- id: JRN-547
  steps: Open About.
  expected: "At a glance" shows fact tiles (established, type, city, campus size). "Why it's special" shows up to 4 points.

- id: JRN-548
  steps: Open Rankings.
  expected: One glass row per ranking type: big rank, year chip. "Not ranked" is quiet text. At least 3 types are on tab 1.

- id: JRN-549
  steps: Open Courses and Admission (engineering).
  expected: Up to 5 course rows per tab. Admission starts with the route (exam → counselling → steps), then closing-rank tables of up to 5 rows, with Rank data first.

- id: JRN-550
  steps: Open test-medical → Courses, Admission, Fees.
  expected: MBBS seats total / AIQ / state as a mini bar. Quota chips (AIQ 15 % / State 85 % / …) with closing ranks. Fees has By quota, Bond and stipend-per-month tabs.

- id: JRN-551
  steps: Open Fees and Scholarships (engineering).
  expected: A yearly breakdown in ₹ Indian format with the year chip. Headlines use lakh. Up to 4 scholarships, each with who qualifies and an amount, plus a source chip.

- id: JRN-552
  steps: Open Placements (engineering) and Clinical (medical).
  expected: Placements shows 3 big numbers (median, highest, % placed) with the year, a recruiters tab with names only, and a news tab with up to 3 items, each linking to its source. Clinical shows beds and OPD as big numbers and specialities as chips.

- id: JRN-553
  steps: Open Opportunities, Updates and Contact.
  expected: Opportunities shows 2 aspect tabs with photos where they exist. Updates shows up to 5 rows with a kind chip and date that open official links, plus "checked on". Contact shows 5 tappable rows.

- id: JRN-554
  steps: On any info tab, tap the source chip.
  expected: The source opens and the tab doesn't change.

- id: JRN-555
  steps: Open the max-length fixture and step through every tab at 340×720 and 390×844, light and navy.
  expected: Nothing scrolls, nothing is cut and the header is always visible. Content over the limit flows into "(contd.)" tabs. 0 contrast failures.

- id: JRN-556
  steps: Open a college with "Not available" fields.
  expected: "Not available" shows in quiet text. There are no blanks or zeros.

- id: JRN-557
  steps: Re-run the Phase 40 checks (tap, swipe, timer, pause, seen, end tab, Reduce Motion, offline) and Chapter Stories.
  expected: All pass. Tap p95 is no worse than Phase 40 by more than 10 ms.
