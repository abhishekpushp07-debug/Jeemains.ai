# Phase 130b journeys: never blank (official first, andaza second) + Rajasthan

superseded: [JRN-12504 (aggregator values only in the internal hints table: now shown as labelled andaza where no official value exists), JRN-12805 / JRN-12704 / JRN-12903 "Not published yet" for KA / GJ / UP (now andaza ranges where the doc has them), JRN-12903's Rajasthan "Not published yet" (now ON from the board site)]

- id: JRN-13051
  steps: As a NEET student, pick Uttar Pradesh with an AIR and the General category.
  expected: The UP colleges from the owner's doc (e.g. KGMU Lucknow) show "<low> – <high>" ranges with the "Andaza · official nahi" chip, the tier and the site names, dashed look, no official source line. Tapping the chip shows the explanation text.

- id: JRN-13052
  steps: Pick Gujarat, then Karnataka.
  expected: The colleges the doc covers show andaza ranges with the chip. Colleges the doc doesn't cover don't appear as empty rows. If a state had nothing at all, it would show "Abhi data nahi mila" with the official link.

- id: JRN-13053
  steps: Pick Bihar, Kerala, Maharashtra, West Bengal, Tamil Nadu, MP and Punjab.
  expected: Every official value is exactly as before (snapshot diff 0). Where an official round or category is missing and the doc has a value (e.g. TN GQ Round 1), the andaza range fills it with the chip. Official and andaza values are never in the same cell.

- id: JRN-13054
  steps: In Tamil Nadu, with only an AIR.
  expected: The official TN rows keep their TN-rank labels. Any AIR range from the doc is labelled "Andaza AIR (state rank se convert kiya gaya)" with the chip.

- id: JRN-13055
  steps: Enter an AIR and look at the fit bands for an andaza row.
  expected: Safe / Possible / Reach are computed from low/high and labelled "andaza". Official rows keep their own bands.

- id: JRN-13056
  steps: Pick Rajasthan.
  expected: Rajasthan is ON with the board's rounds, labelled "NEET UG Medical & Dental Admission/Counseling Board, Rajasthan (rajugneet2025.in, archived)", with values that match the board's PDFs (full-row 0 mismatches).

- id: JRN-13057
  steps: Open the marks → AIR table.
  expected: The official 2025 points are shown first. The doc's ranges between them are marked andaza.

- id: JRN-13058
  steps: Look for the doc's rejected values (section 5, e.g. Sartha Gujarat "OP 1,79,936", or v4edusolution "AIQ 2026" tables).
  expected: None of them appear anywhere.

- id: JRN-13059
  steps: Read phase130b/evidence.md.
  expected: The import fidelity check shows 0 differing cells. Q-13051 shows 0 unlabelled andaza values. The official snapshot diff is 0. The RJ full-row check shows 0 mismatches.
