# Phase 18 · Component colours: JS, charts, PDF, share picture (G2 part 8 of 10)

Phase version: phase-18
Context: `../overview.md`; pockets: `../plan/G02.md` › Phase 18; fixed A / Y / Z: `../plan/README.md`. Phases 15–17 put every stylesheet on tokens (Phase 17: 151 swapped, 91 kept, badge rule split, Super Admin solid, 17,727 texts ≥ 4.5 : 1). The colour change of 16.1 (teal glass replaces baby pink) applies here too. Open from earlier: the share picture's long preview address is cut off at the right edge (Phase 11); the PDF's single red does two jobs (Phase 14 flag); high-chance sideways scroll at 340 px (→ Phase 19).

## Overall goal
Every Phase 18 COLOUR_MAP row (≈ 130 rows) uses its token or its NeetLive value: inline colours in JS components (features/*, components/home, series, analysis charts, rank, mission, studio, admin master / matched / score200 / levels), SVG fills and strokes, toast colours, lucide icon colours, and the **backend picture makers** (A4 PDF report, result share picture, series share picture). Charts draw each subject in its own colour: Physics `#2350D9`, Chemistry `#FA771E`, Botany `#0E7C45`, Zoology `#A3164F` (4 subjects ready, even though the bridge paper has 3). There's no baby pink left anywhere rendered.

Decisions:
- JS: read colours from CSS variables at runtime (`getComputedStyle(document.documentElement).getPropertyValue('--token')`) through one small helper (MACHINE), so charts follow light / dark. No new chart library.
- Backend PDF / share (no CSS there): one Python palette module, `brand_palette.py` (MACHINE: values from configuration with JeeLive's as the default, NeetLive's set here; LOCAL values). Split the PDF red into `action` (royal blue) and `wrong` (royal red).
- Share picture address line: show only the host (no scheme, no path), shrink-to-fit with a minimum font, ellipsis in the middle if still too long. It must never be cut at the edge.
- Colour is never the only signal in charts (legend labels / patterns already present: verify).

## Functional requirements
- REQ-178 [always] Every Phase 18 COLOUR_MAP row shall use its token / palette value (check 0 remaining; kept rows with reasons).
- REQ-179 [always] Charts shall draw subjects in the four subject colours and switch correctly between light and dark without reload.
- REQ-180 [always] The A4 PDF report shall use royal blue for action / headings, royal red for wrong, green for correct, teal for soft grounds, navy text; no baby pink or JeeLive red.
- REQ-181 [always] The result and series share pictures shall use the NeetLive palette, and their address line shall fit fully inside the picture at every address length tested (short domain, the long preview host).
- REQ-182 [always] JS colour reads shall go through one helper; a test fails if a chart component carries a raw hex for a subject colour.
- REQ-183 [always] No layout, spacing, font, testid or Hinglish change.

## Quality requirements
Q-9, Q-13, Q-19, Q-27, Q-28, Q-32 apply; JS bundle gzip ≤ +1 %.
