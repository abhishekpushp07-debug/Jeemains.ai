# Phase 48q: Quality round: fees, updates, campus and hostel life, clean labels

Version: phase-48q. Runs right after Phase 48's independent test, before Phase 49. It covers every live engine college (engineering 1–100, the pilots, medical 1–25), and every later batch gets it automatically through [batch_workflow.md](../colleges_program/batch_workflow.md) "Standing rules". Cost rules: [cost_plan.md](../colleges_program/cost_plan.md) "OWNER DECISIONS". No AI writing about any college.

## Why
The owner asked whether the content is good enough. Trust is strong, but richness is not. (1) Fees say "Not available" almost everywhere, and fees are what students care about most. (2) Campus life, Hostel life and Updates are missing, so students see about 8 of 12 sections. (3) Placement labels show raw NIRF text such as "UG [4 Years Program(s)]".

## CTO decisions (binding)
- **Fees: search to find, official to quote.** The builder's web search finds a college's own fee page or PDF. The fee is quoted only from that official document (its URL + academic year). Reddit, Quora and aggregator sites (Shiksha, Careers360, Collegedunia) are never sources: their terms forbid it, and their numbers are old and personal. Group documents are read once and cover many colleges:
  - each IIT's / NIT's own fee notice;
  - MCC "College Information" fee entries (fees the colleges submit to MCC), read from MCC's official CDN PDFs where mcc.nic.in itself refuses;
  - state counselling brochures (for example TN selection committee, KEA, Maharashtra CET) for government colleges.
  
  At most 1 search + 2 official reads per college. Not found → "Not available" + the Official website link, as today.
- **Updates for every college:** the shared official exam feed for its stream (engineering: JoSAA, CSAB, JEE Main, JEE Advanced, WBJEE; medical: NEET, MCC), plus its state counselling site where an official one is known. Official URLs with checked_on.
- **Campus life and Hostel life for every college, honest and beautiful:**
  - **The college's own real facts and photos come first:** Wikidata fests and clubs, the hostel count or capacity when the official site or NIRF states it, and its own campus-life / hostel photos that pass the photo rules and the vision check.
  - **Representative images fill the gaps.** About 14 beautiful images are generated **once**: hostel room, hostel corridor, mess, late-night study, library, fest stage, sports ground, clubs, friends on campus; medical variants include a hospital corridor, a white-coat ceremony and a skills lab. They follow the Water Glass look, with no real college names, logos or text, and no real identifiable people. Teen-safe: no alcohol, smoking or romance, mixed genders, modest clothes. They are stored once in object storage and reused, so the cost is a one-time few dollars, about $0.01 per college.
  - **Always labelled.** Every representative image carries a clear "Representative image" badge. It never appears in the **Campus** story (that is the college's own campus only), and it is never mixed into a story so that it looks like the college's own.
  - **No other college's real photo is ever used** (for example Manipal's photos in another college), because a student who visits would feel cheated. Its Commons credit would also name the other college.
  - **Type flavour ("sabka thoda customization"):** 4 sets by college type: central technical (IIT / NIT / IIIT / INI), private / deemed university, government medical, private / deemed medical.
  - **Fixed cards, written once by us:** "Hostel: questions to ask" (room sharing in 1st year, AC rules, mess timings, curfew, laundry, Wi-Fi) and "What to pack". They are true everywhere and claim nothing about one college. This is not per-college AI text.
- **Clean labels:** NIRF programme labels are mapped by code: "UG [4 Years Program(s)]" → "4-year UG", "UG [5 Years Program(s)]" → "5-year UG", "PG [2 Years Program(s)]" → "2-year PG", and so on. A medical college's 5½-year UG is shown as "MBBS" only when NIRF's medical sheet says MBBS. No other degree names are guessed.

## Functional requirements
- REQ-1138 [always] The engine shall quote a college's fee only from an official document found for it, with its URL and academic year.
- REQ-1139 [unwanted] If no official fee document is found within 1 search and 2 reads, then the Fees section shall show "Not available" with the Official website link.
- REQ-1140 [always] The Fees tab shall show tuition per year, and hostel + mess per year and one-time fees when the document states them.
- REQ-1141 [always] Every live college shall have an Updates section built from the official exam feed for its stream, with each link's checked_on date.
- REQ-1142 [always] Every live college shall have a Campus life section and a Hostel life section.
- REQ-1143 [always] Campus life and Hostel life shall show the college's own facts and own photos first.
- REQ-1144 [state] While a college has no own photo for Campus life or Hostel life, that section shall show representative images matching the college's type.
- REQ-1145 [always] Every representative image shall show a visible "Representative image" badge.
- REQ-1146 [unwanted] If a story is the college's Campus story, then the system shall show no representative image in it.
- REQ-1147 [unwanted] If a photo belongs to a different college, then the system shall not show it in this college's stories.
- REQ-1148 [always] The Hostel life section shall include the fixed "Hostel: questions to ask" card and the "What to pack" card.
- REQ-1149 [always] Placement and course tabs shall show clean programme labels ("4-year UG", "2-year PG", "MBBS" where NIRF says so).
- REQ-1150 [always] The release bundle shall include the representative image keys.
- REQ-1151 [always] Everything else shall stay unchanged: Home, Rapid Fire, Rank, Chapter Stories, Dream, Compare.

## Quality requirements
```
Q-470  Tag: Content.Fees (breaks: "looks empty")
       Scale: live colleges whose Fees tab shows an official tuition amount with year
       Meter: count over all live engine colleges
       Must: >= 60 %
       Plan: >= 80 % (estimate)
Q-471  Tag: Trust.FeeSource (breaks: trust)
       Scale: fee amounts not found verbatim in their official document, or from a non-official site
       Meter: fee verifier (the amount appears in the quoted line, the quote appears in the document) + domain check
       Must: 0
       Plan: 0
Q-472  Tag: Content.Coverage
       Scale: published sections per live college
       Meter: count
       Must: >= 10 of 12 median
       Plan: 11–12
Q-473  Tag: Trust.Representative (breaks: trust)
       Scale: representative images without the badge, inside a Campus story, or another college's real photo in a college
       Meter: script over live data + the independent visual check
       Must: 0
       Plan: 0
Q-474  Tag: Looks.Beautiful (breaks: cosmetic)
       Scale: representative images that look off-brand, have text / logos, show unsafe content or a distorted face or hands
       Meter: independent visual check of all ~14 images
       Must: 0
       Plan: 0
Q-475  Tag: Cost.PerCollege (breaks: money)
       Scale: AI $ per college (vision check + share of the one-time image set) + search cost
       Meter: ledger
       Must: <= 0.50
       Plan: <= 0.05
Q-476  Tag: Trust.Fit
       Scale: failing tabs after the new sections
       Meter: qa.py on all live engine colleges, 4 variants
       Must: 0
       Plan: 0
Q-477  Tag: Speed.ColdOpen
       Scale: ms to cover, production export, low-end profile, 5 colleges
       Meter: shared harness
       Must: <= 1200
       Plan: <= 800
```
