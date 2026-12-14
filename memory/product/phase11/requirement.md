# Phase 11 · Logo, icons, titles (G2 "Brand", part 1 of 10)

Phase version: phase-11
Context: `../overview.md`; pockets: `../plan/G02.md` › Phase 11; fixed A / Y / Z: `../plan/README.md`; guide `docs/neetlive/06_BRAND.md` §1 (logo files and rules) and §6 (proof items 4–5); brand files `docs/neetlive/brand/`. G1 closed 9 Dec: 0 JeeLive traffic (builder iteration_357 and orchestrator e2e iteration_1, 8/8). Before-pictures of the JeeLive look are in `/app/memory/neetlive/before_pictures/`.

## Overall goal
Everywhere the JeeLive **logo or brand name as a mark** appears, NeetLive's appears instead: header (light and dark), owner login, Super Admin header, loader/empty-state marks, browser tab icons, apple-touch icon, a web manifest, the share picture, `<title>` and meta, the A4 PDF report logo, and the series share-picture logo. Layout, spacing, type and every `data-testid` stay exactly as they are. Colours are Phase 12 onward. Brand-name words inside sentences are Phase 31 (G3).

Decisions:
- Files: copy `docs/neetlive/brand/*` into `frontend/public/brand/` with `neetlive-` names (e.g. `neetlive-logo-wide-transparent.png`, `neetlive-logo-wide-navy.png`, `neetlive-mark.png`, `neetlive-icon-180.png` …). Keep JeeLive's files in place, no longer referenced (hide, don't delete).
- Header: if JeeLive's header shows a text wordmark ("JEELIVE.AI"), replace it with the NeetLive wide logo image at the same height box (no layout shift; width follows the logo's aspect, min 120 px wide). On light / baby-pink grounds use transparent; on navy / dark use the navy version. Never on royal blue. `alt="NeetLive.ai"`.
- `<title>`: "NeetLive.ai — Free NEET UG mock tests". Meta description: "Free NEET UG mock tests: All India NEET Test Series, full 180-question papers, chapter-wise tests and deep analysis." `theme-color` navy `#0B122B`. og:site_name "NeetLive.ai". The owner may change these words later; record them in the copy ledger.
- Manifest: add `manifest.json` (name "NeetLive.ai", short_name "NeetLive", icons 192 / 512 / maskable 512, theme navy, background white). Don't add a service worker (that's Phase 92's decision).
- Strapline under the logo: none (owner-pending).
- SVG logo: owner-pending. Use the same file names, so the swap is one file later.
- Speed check method from now on: pocket Y measures p95 as the **median of 3 runs** of 50 trials (Phase 10 showed ±13 % noise on one run of a shared machine). +5 % applies to that median.

## Functional requirements
- REQ-126 [always] The header shall show the NeetLive wide logo (transparent on light, navy version on dark) with alt "NeetLive.ai", at 340 / 390 / 1440 px, without layout shift against the before-pictures (bounding box of the header and of the first content element unchanged ± 2 px).
- REQ-127 [always] `/owner-login` and the Super Admin header shall show the NeetLive logo.
- REQ-128 [always] Loader / splash and empty-state marks shall use the NeetLive mark.
- REQ-129 [always] The browser tab shall show the NeetLive favicon (16 / 32 / 48 / .ico), and the apple-touch icon shall be NeetLive's 180.
- REQ-130 [always] `manifest.json` shall be served with NeetLive name, icons 192 / 512 / maskable 512 and theme navy.
- REQ-131 [always] `<title>`, meta description, `theme-color`, og:title / og:site_name / og:image (the 1200×630 social card) and twitter:image shall be NeetLive's.
- REQ-132 [always] The A4 PDF report and the series share picture shall carry the NeetLive logo.
- REQ-133 [always] No served page or build file shall reference a `jeelive-*` brand file (rg on src and build).
- REQ-134 [always] Visible header and footer brand-name text (wordmark, copyright line, "© JeeLive" etc.) shall read NeetLive.ai. Brand names inside other sentences stay for Phase 31 and are listed in the copy ledger.
- REQ-135 [always] `data-testid` count on landing, Home, /owner-login and /super-admin shall equal the before count.
- REQ-136 [always] The logo shall be crisp at 1× and 2× device pixel ratio in light and dark (screenshots recorded).

## Quality requirements
Q-7, Q-9, Q-11, Q-13, Q-17–Q-20, Q-23, Q-27 apply. Q-19 now uses the median-of-3 method.
```
Q-28 Tag: Layout.NoShift
     Scale: px change of header and first-content bounding boxes vs before-pictures
     Meter: script comparing element boxes at 340 / 390 / 1440
     Must: 2
     Plan: 0
```
```
Q-29 Tag: Weight.BrandFiles
     Scale: KB added to the first load at 390 px by brand files
     Meter: network log, landing
     Must: 60
     Plan: 30
```
