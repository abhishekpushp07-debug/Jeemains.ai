# Phase 11 journeys · Logo, icons, titles

Cumulative with phases 1–10 (JRN-1..111 stay valid; JeeLive-look before-pictures are the comparison base).

- id: JRN-112
  steps: Open landing signed out at 340, 390 and 1440 px in light mode, then in dark mode.
  expected: Header shows the NeetLive wide logo (transparent on light, navy version on dark), alt "NeetLive.ai"; header and first-content boxes within 2 px of the before-pictures; no sideways scroll.

- id: JRN-113
  steps: Sign in as a TEST student; view Home header at 390 and 1440 px.
  expected: NeetLive logo; nav items in the same places as before.

- id: JRN-114
  steps: Open /owner-login, sign in, view the /super-admin header.
  expected: NeetLive logo on both.

- id: JRN-115
  steps: Fetch the site root HTML; read <title>, meta description, theme-color, og:*, twitter:image, link rel icons, apple-touch-icon, manifest link.
  expected: Title "NeetLive.ai — Free NEET UG mock tests"; NeetLive description; theme-color #0B122B; og:image = the NeetLive social card (1200×630); icons and apple-touch point to neetlive-* files that return 200.

- id: JRN-116
  steps: Fetch /manifest.json.
  expected: name NeetLive.ai, short_name NeetLive, icons 192 / 512 / maskable 512 (each 200), theme navy.

- id: JRN-117
  steps: Build the frontend; rg src and build for jeelive-* brand file names.
  expected: 0 references.

- id: JRN-118
  steps: Read the header and footer brand text on landing and Home.
  expected: "NeetLive.ai" (no JEELIVE.AI wordmark, no © JeeLive); other in-sentence brand words listed in the copy ledger for Phase 31.

- id: JRN-119
  steps: Generate an A4 PDF report and a series share picture from the bridge TEST data.
  expected: Both carry the NeetLive logo.

- id: JRN-120
  steps: Count data-testids on landing, Home, /owner-login, /super-admin.
  expected: Equal to the Phase 4 counts.

- id: JRN-121
  steps: Screenshot the header at device pixel ratio 1 and 2, light and dark; measure first-load KB added; re-measure speed (median of 3).
  expected: Logo crisp; ≤ 60 KB added; speed within +5 %.
