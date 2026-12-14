# Phase 41: Tab designs for all 12 college sections (25 pockets)

Version: phase-41. Program: [colleges_program/plan.md](../colleges_program/plan.md) (pocket list). Engine: Phase 40 viewer (`src/colleges/viewer/`), unchanged in behaviour. Data: today's v2 stories through the Phase 40 adapter. The v3 format is Phase 42, so templates read fields through one mapping layer that Phase 42 can point at v3.

Owner taste: "Campus life should be very elegantly made", "focus on pictures", elegant, lucent, "less colour and more glass". Rapid Fire / Rank looks are untouched.

## Functional requirements
- REQ-984 [always] Each of the 12 sections shall have its own tab templates. Every tab fits one screen at 340×720 with the Phase 40 header visible, with no scroll.
- REQ-985 [always] The Campus tabs shall each be one full-bleed photo with a short landmark caption (≤ 60 chars), a one-line note (≤ 90 chars) and the credit.
- REQ-986 [always] The Campus Life tabs shall be split by aspect (clubs, fests and culture, sports). Each tab has its own photo, a title and up to 3 short points over a soft lower glass band, so the photo stays the hero.
- REQ-987 [always] The Hostel Life tabs shall show hostels / rooms / mess / life, each with a photo and up to 3 points. Hostel Life is absent when there are no hostels.
- REQ-988 [always] The About tabs shall be "At a glance" (established, type, city/state, campus size, attached hospital for medical, as fact tiles) and "Why it's special" (up to 4 points).
- REQ-989 [always] The Rankings tab shall show each ranking type as its own glass row with the rank in large numerals and the year chip ("Not ranked" in quiet text). At least the first 3 types fit on the first tab; more go to a second tab.
- REQ-990 [always] The Courses tabs shall list branches/programmes as compact rows (name, duration, seats), up to 5 per tab, continued across tabs. Medical shows MBBS seats split total / AIQ / state as a mini bar.
- REQ-991 [always] The Admission tabs shall show the route first (exam → counselling → steps), then closing ranks as tables of up to 5 rows (branch or quota, category, rank, year), with Rank data first for engineering.
- REQ-992 [always] The medical admission tabs shall show the quota routes (AIQ 15 % / State 85 % / Deemed / AIIMS / JIPMER / ESIC) as chips with closing ranks per quota and category.
- REQ-993 [always] The Fees tabs shall show a yearly breakdown (tuition, hostel, mess, other) with ₹ in Indian format (₹1,25,000; ₹2.1 lakh at ≥ 1 lakh in headlines) and the year. Medical adds a "By quota" tab (govt / management / NRI), a "Bond" tab (years + penalty, or "No bond") and the stipend per month.
- REQ-994 [always] The Scholarships tab shall list up to 4 schemes with who qualifies and the amount or waiver, each with a source.
- REQ-995 [always] The Placements tabs (engineering) shall show median, highest and % placed as three big numbers with the year, then a recruiters tab (names only, no logos), then a news tab (up to 3 items: our own headline, date, source link).
- REQ-996 [always] The Clinical tabs (medical) shall show hospital name, beds and daily OPD as big numbers, then the specialities as chips.
- REQ-997 [always] The Opportunities tabs shall show research / internships / exchange, then startups / incubator / alumni, each with a photo where one exists.
- REQ-998 [always] The Updates tab shall show up to 5 items as rows (kind chip, title, date) that open the official link, with a "checked on" date.
- REQ-999 [always] The Contact tab shall show address, phone, email, website and map as five tappable rows with icons.
- REQ-1000 [always] Every info tab shall show a small source chip (domain). Tapping it opens the source.
- REQ-1001 [state] While a field is "Not available", the system shall show "Not available" in quiet text, never a blank or zero.
- REQ-1002 [always] Number and date formats shall be shared: ₹ Indian grouping, lakh in headlines, years as chips, and dates as "12 Mar 2026".
- REQ-1003 [always] Templates shall use the existing Water Glass tokens, the photo credit line and the subject-free neutral palette. Navy keeps white text shades. There are no new colours beyond the exam tints. (interpreted)
- REQ-1004 [always] The templates shall be lightweight: vector icons from the existing icon set, no new fonts, no bitmaps besides the college photos.
- REQ-1005 [always] The Phase 40 behaviour (taps, swipes, timer, pause, seen, end tab, Reduce Motion, offline) shall stay unchanged.

## Quality requirements
```
Q-399  Tag: Look.Fit
       Scale: tabs that scroll, cut text or hide the header (340×720, 390×844, light + navy, JEE + NEET)
       Meter: fit script on every tab of the 5 test colleges + a new "max-length" fixture with every field at its limit
       Must: 0
       Plan: 0
Q-400  Tag: Look.Contrast
       Scale: text below 4.5:1 (body) / 3:1 (large), measured on real screenshot pixels (photos count)
       Meter: contrast script
       Must: 0
       Plan: 0
Q-401  Tag: Speed.NoRegression
       Scale: tap p95 at CPU 4× with the new templates vs the Phase 40 numbers (same harness)
       Meter: perf harness
       Must: no worse than +10 ms
       Plan: equal
Q-402  Tag: Speed.Bundle
       Scale: JS KB added by the templates
       Meter: export diff
       Must: <= 30 KB
       Plan: <= 15 KB
Q-403  Tag: Look.OwnerTaste
       Scale: owner verdict on the template sheet (one tab of every kind, light + navy)
       Meter: human (non-blocking)
       Must: owner does not call it plain or crowded
       Plan: owner calls it elegant
```

## Spec deviations carried from Phase 40
- Tap latency at CPU 4× on the preview (dev bundle) measured 75–156 ms by the independent harness (iteration_50). The web build is ~49–56 ms by the builder harness. The final per-tap gate is in Phase 43 (production export + one shared harness + a real Android). It is not re-judged in Phase 41 except as a regression (Q-401).
