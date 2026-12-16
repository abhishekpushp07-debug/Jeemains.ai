# MCC closing ranks (Phase 42b, root's call on Dec 14)

- **Source.** Only MCC's own allotment result PDFs ("NEET-UG Counselling Seats Allotment -<year> Round <n>"), read with `python -m features.colleges.research.mcc`.
  - `mcc.nic.in` turns our honest crawler away (HTTP 403, Akamai), so the tools mark it "refused" and never try to get round it.
  - Use MCC's own CDN copy instead (`cdnbbsr.s3waas.gov.in/s3e0f7a4d0ef9b84b83b693bbf3feb8e6e/uploads/...pdf`).
  - Or download the PDF by hand and run `python -m features.colleges.research.net --add <official URL> <file>`.
- **The closing rank is counted by the ALLOTTED SEAT** (quota + seat category), whoever holds it, the way MCC and JoSAA publish opening and closing ranks.
  - A PwD candidate allotted an Open seat counts toward Open's closing rank.
  - `next_highest`, the rank just below the closing rank, is given beside it so that a big gap can be looked at by hand.
- **PwD rows (Phase 43a, CTO decision 15 Dec 2026; this refines the rule above).** MCC publishes PwD as a *horizontal*
  reservation inside each category, so a category's closing rank counts **non-PwD candidates only**. Every PwD
  allotment (a PwD seat such as "ST PwD", or a candidate whose candidate category says PwD on any seat) goes into its
  own row named "<seat category>-PwD": "Open-PwD", "OBC-PwD", "SC-PwD" ... (`mcc.parse`; each row keeps
  `seat_category` and `pwd`).
  - Why: at AIIMS New Delhi (2025 R1, Open Seat Quota) one OBC PwD candidate at rank 31,622 held an OBC seat, so
    the old OBC closing rank read 31,622. Now OBC = **206** (33 seats) and OBC-PwD = 31,622 (1 seat); Open = 48 and
    Open-PwD = 4,801.
  - The medical Admission tab shows the category rows first, then the PwD rows after them.
- **AIQ** = the "All India" quota (15% of state government seats) plus the "Open Seat Quota" (AIIMS / JIPMER all-India seats).
- **Verification.**
  - A row counts only if its rank, roll number (when the PDF has one) and quota stand on one line of the PDF text, together with the institute's name.
  - A merged quota+institute cell is split only at a quota name from the PDF's own abbreviation table.
  - Everything else is counted and listed, never guessed.
- **What to store.** The closing rank with the round, the year, and the PDF URL as its source.
