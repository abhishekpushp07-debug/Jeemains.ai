# Phase 111 journeys · launch switches On, no automatic AI

- id: JRN-624
  steps: Start NeetLive on an empty disposable DB, restart it, have the owner turn Rank Off, then restart again.
  expected: The first start turns the "On" list On, writes the marker and audits each change. The restarts change nothing, and Rank stays Off after the owner turned it Off.
- id: JRN-625
  steps: Read the Switches summary on Super Admin home as the owner (preview).
  expected: Every switch shows On or Off with a plain reason and a link. "AI sirf aapke button dabane par chalta hai" is visible.
- id: JRN-626
  steps: Run the AI audit, then start the app, leave it idle 30 minutes (or the sweepers' equivalent cycles), and run a full student journey and an owner browse with no AI button pressed.
  expected: Every AI call site is listed with its trigger. 0 AI calls are counted (stand-in LLM). Student-triggered AI and background AI are Off.
- id: JRN-627
  steps: As a student on the preview after the apply, open /rank, a public PYQ / Guide page, and Home.
  expected: Rank shows the NTA tables and marks→AIR, with the college tools on "Jaldi aa raha hai". Public pages with content appear, and empty ones are absent from the sitemap and noindex. The Quiz button is still hidden (no Rapid Fire address). Nothing is paused.
- id: JRN-628
  steps: Run the same start under the JeeLive profile.
  expected: No marker and no switch changes.
- id: JRN-629
  steps: Full regression (guards, e1_tests, smoke104, site_flags_real_iso107, rank_relay_iso108, app_api_parity_iso107, JeeLive suites, yarn build).
  expected: All green.
