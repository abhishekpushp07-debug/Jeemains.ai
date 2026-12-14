# Phase 16.1 · Teal glass replaces baby pink (owner change, runs right after Phase 16)

Phase version: phase-16.1 (addendum; doesn't change the 100-phase count; recorded in the G2 gate entry)
Owner input (9 Dec 2026, chat): "Babypink suit nahi kr rha. Lightest faded but glass look teal use kro." (Baby pink doesn't suit. Use the lightest, faded, glass-look teal.)
This **overrides 06_BRAND.md's baby pink** everywhere. Royal blue (action), orange (now), royal red (wrong/danger), navy (dark stage), green (correct), violet (review) are unchanged. The logo is unchanged.

## The teal family (orchestrator's decision; one place to tune later)
| Token idea | Hex | Use | Rule |
|---|---|---|---|
| Teal 25 | `#F4FBFA` | page tint behind glass, soft section grounds | ground only |
| Teal 50 | `#E9F7F5` | soft cards, surface-alt, selected rows | ground only |
| Teal 100 | `#D3EFEB` | chips, soft badges, hover grounds | ground only |
| Teal 200 | `#A9E0D9` | lines, edges, glass border tint; **dark-mode brand text / active tab** | text only on navy |
| Teal 300 | `#7FCDC4` | focus-adjacent accents, chart soft fills | non-text |
| Teal Ink 700 | `#0D6B66` | the only teal allowed as text on light grounds (must measure ≥ 4.5 : 1 on white and on Teal 50) | text |
| Dark glow | Teal 300 at low alpha | replaces the baby-pink glow (bottom left) on featured dark cards | decoration |
Builder measures every pair. If a value misses its contrast rule, it adjusts the value (not the rule) and records it in TOKENS.md.

## Glass look (light + dark), used sparingly so the site stays light and fast
- Glass surface, light: background `rgba(233,247,245,0.62)`, `backdrop-filter: blur(14px) saturate(140%)`, border `1px solid rgba(255,255,255,0.55)` plus a faint Teal 200 edge, soft navy shadow. Dark: background `rgba(18,26,56,0.58)`, same blur, border `rgba(169,224,217,0.16)`.
- **Only on:** the header bar, the phone bottom bar, featured / hero cards, dialogs and sheets (incl. the start pop-up), toasts. **Never on:** list rows, the question area, the 180-question palette, tables, charts, or any Super Admin dense table (Super Admin gets the teal tints, solid, no blur, except its header).
- Fallbacks: `@supports not (backdrop-filter: blur(1px))` → solid Teal 50 (light) / `#121A38` (dark); `@media (prefers-reduced-transparency: reduce)` → solid; low-end guard: no glass layer stacked on another glass layer (max one blurred layer in view at a time where possible).
- Text on glass must still pass ≥ 4.5 : 1 against the **worst case** behind it (measure over the busiest background seen in walks, or keep the alpha high enough that it passes).

## How it's applied (pockets after Phase 16; small, isolated)
1. Owner-change note at the top of `docs/neetlive/06_BRAND.md` (dated, what changed, link to this file), plus DECISIONS.md and TOKENS.md lines.
2. Add the teal tokens (light + dark) and a `glass` utility / tokens (`--glass-bg`, `--glass-border`, `--glass-blur`, `--glass-shadow`), additive.
3. Re-point the **semantic** tokens that held baby pink (`--accent`, `--secondary`, `--surface-alt`, `--brand-soft`, `--brand-line`, `--line` pink-grey, the dark brand text / active tab, the featured-card pink glow, the Phase 14 chip "Library" pink, pink ink text) to teal. Keep token names stable. Pink-named tokens stay defined but unused, or alias to teal (hide, don't delete). Checkers updated to the new values: 0 differences.
4. COLOUR_MAP: rows of class `warmth-grouping` now target teal tokens (re-run `colour_map.py check`).
5. Apply glass to the listed surfaces only, with the fallbacks.
6. Subject colours stay: Physics `#2350D9`, Chemistry `#FA771E`, Botany `#0E7C45`, **Zoology `#A3164F`**, a deep rose ink data colour, not the baby-pink ground. It stays distinct from Botany green and from violet review; the teal stays out of the subject palette, so it never looks like Botany.
7. Proof: pictures 340 / 390 / 1440 light + dark of landing, Home, hub, series hub, start pop-up, a result, /owner-login, /super-admin, indexed beside the before-pictures; contrast walk incl. text on glass; `rg` / scan: no baby-pink value left on a rendered screen; scroll and animation smoothness: frame time on Home and series hub while scrolling, on a 4× CPU-throttled phone profile (record p95 frame time; Must ≤ 20 ms, else reduce blur or drop glass on that surface); speed median of 3 ≤ +5 %; CSS gzip ≤ +3 %.

## Journeys
- id: JRN-153a
  steps: Open landing, Home, series hub at 390 px light and dark.
  expected: No baby pink anywhere; soft grounds light faded teal; header, bottom bar and featured cards glass (translucent, blurred) with readable text; dark active tab light teal.
- id: JRN-153b
  steps: Open with backdrop-filter unsupported (emulated) and with prefers-reduced-transparency.
  expected: Solid teal / navy fallbacks; same readability.
- id: JRN-153c
  steps: Scroll Home and the series hub on a 4× CPU-throttled 390 px profile.
  expected: p95 frame time ≤ 20 ms.
- id: JRN-153d
  steps: Open the player palette, a result table and Super Admin tables.
  expected: No blur on them; teal tints only where the map says.
- id: JRN-153e
  steps: Run the token checkers, colour_map.py check and the contrast walk.
  expected: 0 differences; 0 unmapped; all text ≥ 4.5 : 1 incl. text on glass.
