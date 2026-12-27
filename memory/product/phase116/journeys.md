# Phase 116 journeys: Play Store and web readiness

superseded: none.

- id: JRN-11601
  steps: Run the full backend suite sequentially, then in parallel.
  expected: Green both ways. Every skip or update has a written reason in the triage table.

- id: JRN-11602
  steps: Play a first Match round of the day, then read the results screen and the wallet ledger.
  expected: The "credited" coins equal the ledger, including the first-round bonus.

- id: JRN-11603
  steps: Open the NEET chapter sheet at 320, 360, 390 and 412 px widths.
  expected: Every subject tab, Biology included, is reachable, and the active one is fully in view.

- id: JRN-11604
  steps: Open phase116/play.md and /app/store-screenshots/v1/manifest.json.
  expected: All Play fields, policy answers, URLs, texts (English + Hindi), screenshots, the feature graphic and the icon are present and within the size limits.

- id: JRN-11605
  steps: Fetch /robots.txt, /sitemap.xml and the home page head on the preview.
  expected: They are present, with the title, description, OG image and manifest.

- id: JRN-11606
  steps: Inspect the Android config (`npx expo config`).
  expected: It shows the current target API, 16 KB support, the justified permissions only, and release shrinking on.
