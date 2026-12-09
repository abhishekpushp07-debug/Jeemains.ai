# Phase 6 journeys · Addresses in code

Cumulative with phases 1–5 (JRN-1..59 stay valid).

- id: JRN-60
  steps: Run a fresh rg for jeelive.ai, jeelive-mobile.emergent.host, tribeapp.pro, jeelive-jeelive-ai over backend/, frontend/src, frontend/public, scripts/, tests/ and compare with HOST_LEDGER.csv.
  expected: Every hit is in the ledger; every remaining hit is classed harmless with a reason; 0 hits in live code, public files or served data.

- id: JRN-61
  steps: Fetch the site root HTML and read canonical, og:url, og:image, twitter tags and any verification tag.
  expected: All hosts are this preview's own; no JeeLive Search Console tag.

- id: JRN-62
  steps: Fetch /robots.txt and /sitemap.xml.
  expected: Every host in them is this preview's own.

- id: JRN-63
  steps: As a TEST student, open a result and a series page share; read the share link text.
  expected: Links use this preview's own host.

- id: JRN-64
  steps: Request a former JeeLive app packet URL under /downloads/.
  expected: 404; the files exist under docs/jeelive_archive/downloads/.

- id: JRN-65
  steps: Run a backend/tools live script with a JeeLive target host (isolated, dry).
  expected: Refuses to run with one line; no request made.

- id: JRN-66
  steps: Build the frontend and scan the build output for JeeLive hosts.
  expected: 0.

- id: JRN-67
  steps: Walk landing → sign-up → Home → series hub → a result → /super-admin with the browser network log and the backend outbound log.
  expected: 0 requests to any JeeLive host; no collector script loaded; no new console errors.

- id: JRN-68
  steps: Compare data-testid counts and visible text on landing, Home and /super-admin with the Phase 4 before-pictures.
  expected: Same testid count; same visible words (no brand/word change yet).

- id: JRN-69
  steps: Re-measure the speed baseline (incl. catalogue).
  expected: Within +5 % of SPEED_BASELINE.md on start, save, submit, result, landing; catalogue re-measured and recorded.
