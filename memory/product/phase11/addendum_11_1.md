# Phase 11.1 · Owner's new logo files (addendum to Phase 11, runs right after Phase 12)

Phase version: phase-11.1 (addendum; doesn't change the 100-phase count; recorded in Phase 11's gate entry)
Owner input (9 Dec 2026, chat): 5 high-resolution logo pictures plus 3 SVG sources written for him, and the strapline **"Crack NEET with Live Power"**.

## Owner files (downloaded by the orchestrator; private links expire, use the pod copies)
**MASTER (owner, later the same day: "Ye best hai"):** `WA0329_MASTER.webp`, 2000×1000, stacked logo (mark above "Neetlive.ai") on navy (background measured #0C112B ≈ guide navy #0B122B), no strapline. **This is the reference every shipped logo file must match.** The other five are supporting views (horizontal, icon, white ground, strapline); where they differ from the master in shape or colour, the master wins.

Pod copies: `/root/p2/owner_logo_2026-12-09/` (first pocket copies them into `docs/neetlive/brand/owner_2026-12-09/` so they reach GitHub):
| File | Size | What it is (identify by looking; the orchestrator's reading of the chat order) |
|---|---|---|
| WA0458.jpg | 1368×456 | Horizontal logo on navy (mark + "Neetlive.ai") |
| WA0459.jpg | 1600×800 | Stacked logo on navy (one of: plain / with strapline) |
| WA0460.jpg | 1600×800 | Stacked logo on navy or white |
| WA0461.jpg | 1600×800 | Stacked logo on navy or white, or with strapline "Crack NEET with Live Power" |
| WA0462.jpg | 1600×1600 | App icon: mark on a navy rounded square |

## Owner's SVG sources (verbatim, as he sent them)
### neetlive-icon.svg
```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400">
  <defs>
    <linearGradient id="orangeGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFB300"/>
      <stop offset="50%" stop-color="#FF7A00"/>
      <stop offset="100%" stop-color="#FF3D00"/>
    </linearGradient>
    <linearGradient id="redGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#A50000"/>
      <stop offset="100%" stop-color="#7A0000"/>
    </linearGradient>
  </defs>
  <rect width="400" height="400" rx="90" fill="#0F1733"/>
  <path d="M200 35 L330 110 L330 265 Q330 300 300 318 L200 375 L100 318 Q70 300 70 265 L70 160"
    fill="none" stroke="url(#orangeGrad)" stroke-width="28" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M70 235 L70 265 Q70 300 100 318 L200 375 L300 318 Q330 300 330 265 L330 185"
    fill="none" stroke="url(#orangeGrad)" stroke-width="28" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M20 230 L105 190 L145 265 L205 105 L260 305 L300 230 L365 110"
    fill="none" stroke="url(#redGrad)" stroke-width="32" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M330 85 L395 75 L380 150 L355 125 L320 145 Z" fill="#8B0000"/>
</svg>
```
### neetlive-logo.svg (stacked, with strapline)
```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 620" width="600" height="620">
  <defs>
    <linearGradient id="orangeGrad2" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFB300"/>
      <stop offset="50%" stop-color="#FF7A00"/>
      <stop offset="100%" stop-color="#FF3D00"/>
    </linearGradient>
    <linearGradient id="redGrad2" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#A50000"/>
      <stop offset="100%" stop-color="#7A0000"/>
    </linearGradient>
  </defs>
  <rect width="600" height="620" fill="#0F1733"/>
  <g transform="translate(100,20)">
    <path d="M200 35 L330 110 L330 265 Q330 300 300 318 L200 375 L100 318 Q70 300 70 265 L70 160"
      fill="none" stroke="url(#orangeGrad2)" stroke-width="28" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M70 235 L70 265 Q70 300 100 318 L200 375 L300 318 Q330 300 330 265 L330 185"
      fill="none" stroke="url(#orangeGrad2)" stroke-width="28" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M20 230 L105 190 L145 265 L205 105 L260 305 L300 230 L365 110"
      fill="none" stroke="url(#redGrad2)" stroke-width="32" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M330 85 L395 75 L380 150 L355 125 L320 145 Z" fill="#8B0000"/>
  </g>
  <text x="300" y="530" text-anchor="middle" font-family="Arial, sans-serif" font-size="72" font-weight="700" fill="#FF7A00">Neetlive.ai</text>
  <text x="300" y="575" text-anchor="middle" font-family="Arial, sans-serif" font-size="26" fill="#FFFFFF">Crack NEET with Live Power</text>
</svg>
```
### horizontal (header)
```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 240" width="900" height="240">
  <defs>
    <linearGradient id="o3" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFB300"/><stop offset="100%" stop-color="#FF3D00"/>
    </linearGradient>
  </defs>
  <rect width="900" height="240" fill="#0F1733"/>
  <g transform="translate(10,10) scale(0.55)">
    <path d="M200 35 L330 110 L330 265 Q330 300 300 318 L200 375 L100 318 Q70 300 70 265 L70 160" fill="none" stroke="url(#o3)" stroke-width="28" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M70 235 L70 265 Q70 300 100 318 L200 375 L300 318 Q330 300 330 265 L330 185" fill="none" stroke="url(#o3)" stroke-width="28" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M20 230 L105 190 L145 265 L205 105 L260 305 L300 230 L365 110" fill="none" stroke="#8B0000" stroke-width="32" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M330 85 L395 75 L380 150 L355 125 L320 145 Z" fill="#8B0000"/>
  </g>
  <text x="280" y="150" font-family="Arial, sans-serif" font-size="92" font-weight="700" fill="#FF7A00">Neetlive.ai</text>
</svg>
```

## Decisions (orchestrator)
1. **The master picture is the approved look; every vector must match it.** The SVG paths were written by hand, not traced. Render each SVG (cairosvg / rsvg-convert) and compare its mark side by side with the mark in `WA0329_MASTER.webp`, plus a pixel-diff score (same scale, aligned). Adopt the owner's SVG **only if** the mark matches the master (hexagon gaps, pulse shape, arrow head, colours). If it doesn't, make a faithful vector from the 2000 px master: colour-separate the orange and red layers, trace with potrace (installed), rebuild the orange gradient as an SVG gradient, and compare again. Horizontal and icon layouts are then composed from that one traced mark, arranged as in WA0458 (horizontal) and WA0462 (icon). Never ship a logo that looks different from the master. Record every comparison (pictures + scores) in the gate entry.
2. **Wordmark text in an SVG:** `<text>` with font-family Arial renders differently on each device. In shipped SVGs, convert the wordmark to paths (outline it from the picture, or set the text in a fixed font and convert) so "Neetlive.ai" looks identical everywhere. Otherwise use the picture for the wordmark part.
3. **Files to (re)make** with the same `neetlive-*` names and `brand.json`, so it's a swap with no layout change: header wide logo (transparent for light grounds; navy version for dark), mark, favicon set, apple-touch 180, manifest 192 / 512 / maskable, social card 1200×630, PDF / share logos. Use SVG where browsers take it (header, mark), and PNG / WebP rendered from the final vector at 1× / 2× for icons, manifest, og:image and the PDF. Transparent versions: remove the background `<rect>`.
4. **Strapline "Crack NEET with Live Power"** (owner's, closes the PENDING "tagline" item): use it only where the full stacked logo appears (splash / loader full logo, the social share card 1200×630, the PDF report cover if it has the full logo). Not in the header (too small), and not in page copy (landing words are Phase 45).
5. **Colours:** the logo keeps its own colours (orange gradient #FFB300 → #FF7A00 → #FF3D00, red #A50000 → #7A0000 / #8B0000). The UI keeps the guide's tokens (navy `#0B122B` etc.). Where a logo with its own navy ground (#0F1733) sits on a UI navy, use the transparent version, so two different navies never show side by side.
6. **Written name stays "NeetLive.ai"** in text (title, alt, footer, sentences), as the guide uses it. The wordmark artwork keeps the owner's "Neetlive.ai". Recorded as a deliberate difference (common for wordmarks); the owner may ask to change it.
7. **Weight:** header logo ≤ 20 KB on first load (SVG, gzip). Q-28 (no layout shift) and Q-29 (≤ 60 KB brand bytes) apply.
8. **For the app team (Phase 84 note):** the owner's instruction is to convert the final SVG to an Android Vector Drawable (`res/drawable/neetlive_logo.xml`), not PNG. Hand them the final faithful SVG.

## Journeys
- id: JRN-121a
  steps: Open the gate entry's comparison sheet for each SVG vs its picture.
  expected: Side-by-side pictures and a diff score per logo; the shipped vector matches the owner's picture.
- id: JRN-121b
  steps: Open landing and Home at 340 / 390 / 1440 px, light and dark, at DPR 1 and 2.
  expected: The new logo is crisp; header box within 2 px of Phase 11; header logo ≤ 20 KB.
- id: JRN-121c
  steps: Fetch favicon, apple-touch, manifest icons, og:image.
  expected: All 200, made from the final vector; the og card shows the stacked logo with "Crack NEET with Live Power".
- id: JRN-121d
  steps: Open docs/neetlive/brand/owner_2026-12-09/.
  expected: The 5 owner pictures, the 3 owner SVGs verbatim, and the final shipped SVGs.
