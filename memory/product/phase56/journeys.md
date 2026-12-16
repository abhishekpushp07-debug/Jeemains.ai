# Phase 56: Journeys

- id: JRN-689
  steps: Switch to JEE and open IIT Bombay.
  expected: A gradient hero with monogram, "IIT" chip and 3 stat chips (NIRF Engineering 2025, JoSAA Open closing rank of its most-wanted branch, NIRF median package), each sourced. No photos anywhere.

- id: JRN-690
  steps: Tap Facilities on IIT Bombay, then on BITS Pilani.
  expected: It opens in place. The facilities grid shows which facilities the official site mentions. At least 6 segments (Hostels, Mess & food, Library, Labs & centres, Sports, Health, Wi-Fi & IT, Transport, Banks / ATM, Innovation), each with an icon, 2–4 fact chips (for example "17 hostels", "Library: 5 lakh+ books") and a source line linking the official page. Swiping moves between segments. Nothing scrolls vertically.

- id: JRN-691
  steps: Open 10 random facility facts across the pilots and follow their source links.
  expected: Each fact's number or phrase is on the linked official page (or Wikipedia article). No adjectives like "state-of-the-art" are shown as our words.

- id: JRN-692
  steps: Open Placements on VIT Vellore and NIT Trichy.
  expected: NIRF % placed and median with year. Highest / average package and top recruiters appear only as "As stated by the college", with the page link.

- id: JRN-693
  steps: Open Admission & Cut-offs on IIT Delhi and tap the Computer Science Open row.
  expected: Rank → JEE Cut off opens with IIT Delhi, that branch and Open preselected, showing the same closing rank.

- id: JRN-694
  steps: Go through every section of the 5 pilots in place, and once in "▶ Stories" mode, at 340×720 and 390×844.
  expected: Every section is split into segment cards with icons, with no raw labels or placeholders, and every tab fits one screen. In-place open p95 ≤ 150 ms.

- id: JRN-695
  steps: Read the ledger and the verifier report.
  expected: AI ≤ $0.05 per pilot college (≤ $0.50 cap). Every shown website fact has a verified quote. Facility segments median ≥ 6.

- id: JRN-696
  steps: Open a non-pilot engineering college (e.g. IIT Madras), a medical college (AIIMS New Delhi), then Home, Rapid Fire, Rank (JEE + NEET), Chapter Stories, Dream, Compare.
  expected: The non-pilot colleges keep their current content and no photos (Phase 55). Everything else works as before, with 0 page errors.

- id: JRN-697
  steps: Owner on his phone (Fast mode): open the 5 pilots, read Facilities and Placements, tap a cut-off.
  expected: The owner rates them ≥ 80 / 100, target 90. (human)
