# Phase 62: end of Physics (template-first batch)

Physics bucket: $23.17 of $23.50 spent. $0.33 is left, which cannot fund another chapter.

## Per chapter

All values are live, after a single figure pass at the end of each chapter (EMI, AC and Ray optics had extra passes before root's "at most one" rule).

| Chapter | Cards | Sections | Text share | Cap | First-pass (template cards) | Spend |
|---|---|---|---|---|---|---|
| Electromagnetic Induction | 68 | 7/7 | 63.2 % ✗ | 15 % | 36 % (5/14, top-up; the first run hit the plan-format bug) | $0.89 |
| Alternating Current | 85 | 7/7 | 34.1 % ✗ | 15 % | 30 % (22/73) | $0.80 + $0.16 pass |
| Electromagnetic Waves | 85 | 3/3 | 18.8 % ✓ | 25 % | 26 % (13/50) | $0.77 |
| Ray Optics | 64 | 6/6 | 67.2 % ✗ | 15 % | 14 % (7/51) | $0.68 |
| Wave Optics | 64 | 6/6 | 46.9 % ✗ | 15 % | 42 % (24/57) | $0.76 |
| Dual Nature | 68 | 7/7 | 50.0 % ✗ | 25 % | 41 % (15/37) | $0.92 |
| Nuclei | 70 | 5/6 | 72.9 % ✗ | 25 % | 23 % (7/31) | $0.93 |
| Semiconductors | 59 (1 under the 60 floor) | 6/6 | 44.1 % ✗ | 15 % | 33 % (15/45) | $0.96 |

- **Not run:** Atoms (no Physics money left, needs about $0.85), and Experimental Skills (no NCERT chapter; on the end-of-project top-up list, to be grounded on the NCERT Lab Manual).
- **Gates on these chapters:** editor leaks 0, LaTeX and script glyphs 0, tag headings 0, duplicate fields 0.
- **Tests:** 105 passed. API returns 200.

## Why first-pass is low
1. Pre-flight coverage counts which template the planner assigns, not whether the template can draw the idea. For example, Ray optics ideas were assigned "optics", which can only draw lens and mirror image formation.
2. The vision judge rejects pictures that don't show the card's own case. Template defaults left in place of the card's numbers, and a DC cell drawn for an AC circuit, are typical.
3. Concept cards always get text figures.

Fixes already in code ($0):
- Over 30 new templates. Class 12 kit: `kit_p12.py`.
- A caption on every template naming the card's exact case.
- Drafting must give every numeric parameter.
- New AC source element.

## Proposed next step (not run)
Make pre-flight an actual capability test: for each planned idea, render its template with the card's own numbers and run the gate before any drafting spend.

## Commons lane
- About 62 licensed photos placed so far.
- Now running continuously on every live chapter's text-figure cards.
- Capped so the reserve stays at or above $4.38.
