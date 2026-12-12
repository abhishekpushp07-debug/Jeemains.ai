# Phase 31b: College pictures pipeline + 3 sample colleges

Version: phase-31b. Product rules: `../overview.md` → "Colleges = owner's model" (Pictures). Builds on Phase 31 (verified: 379-college base list, `college.v1` importer + checker, cut offs from Rank data, `/api/colleges/index` and `/api/colleges/{id}`). Still **no student screen** (screens = Phase 32); Home's Colleges tile keeps "Jald aa raha hai".

## Functional requirements
- REQ-810 [always] **Picture slots:** each college has 1 hero + 1 picture per section (10), stored as `college_images` records: slot, kind (`real` / `representative` / `drawing`), storage key, width/height, tiny preview (blur-hash or ≤ 2 KB inline preview), title, author, license short name, license URL, source page URL, caption.
- REQ-811 [always] **Real photos:** a command-line fetcher searches **Wikimedia Commons** (MediaWiki API, File namespace) for each college, accepts only free licences (CC0, PD, CC BY, CC BY-SA; never NC/ND/unknown), skips logos, maps, people close-ups and documents, prefers campus / building / landscape images ≥ 1200 px wide, and ranks by relevance. Respects Wikimedia's API etiquette (descriptive User-Agent, polite rate). Runs for any list of colleges (all 379 later), resumable.
- REQ-812 [always] **Storage:** every picture is downloaded once, resized and compressed (WebP: full ≈ 1080 px wide, ≤ 150 KB; thumb ≈ 360 px, ≤ 25 KB) and stored in **Emergent Object Storage**; never hot-linked, never base64 in Mongo. Served through our backend with long cache headers.
- REQ-813 [always] **Fallbacks (owner):** when a college has too few real photos for its slots, use a **representative** real photo of another campus of the same type/region, always captioned "Representative photo, not this campus" plus its own credit; never passed off as the real college. If none, an elegant **drawing** (our own, generated once per section theme, not of any real campus; at most ~12 drawings reused app-wide).
- REQ-814 [always] **Credits:** every real or representative photo carries author + licence + link, exposed in the API for the screens' credit line.
- REQ-815 [always] **3 sample colleges** written by the builder from official sources (college website, NIRF 2025 data, JoSAA / COMEDK, India Today, QS) in exactly the owner's `college.v1` format and imported through the Phase 31 importer: **IIT Bombay, NIT Tiruchirappalli, RV College of Engineering**. Every number with year + source; "Not found" where not found. Pictures fetched for these 3 (all 11 slots each).
- REQ-816 [always] API: `/api/colleges/{id}` returns each section's picture (thumb + full URL, preview, kind, credit, caption) and the hero; `/api/colleges/index` gains a hero thumb URL + preview per college that has one.
- REQ-817 [always] Nothing outside colleges changes (except storage config / env keys the integration needs); no change to app.json, symlink, requirements, deploy config, Home, Rank, Rapid Fire, themes.

## Quality requirements
```
Q-280 Tag: Licence.Safety
      Scale: stored photos with a non-free / unknown licence or missing credit
      Must: 0   Plan: 0
Q-281 Tag: Honesty
      Scale: representative photos without the "Representative photo, not this campus" caption; drawings of a real campus
      Must: 0   Plan: 0
Q-282 Tag: Relevance
      Scale: real photos for the 3 samples that are not of that campus (manual check of all 33 slots)
      Must: 0   Plan: 0
Q-283 Tag: Lightness
      Scale: full / thumb image size
      Must: ≤ 200 KB / ≤ 40 KB   Plan: ≤ 150 KB / ≤ 25 KB
Q-284 Tag: Sample.Accuracy
      Scale: figures in the 3 samples without a source, or differing from it (manual check)
      Must: 0   Plan: 0
Q-285 Tag: Isolation
      Scale: changes outside colleges files + storage config; failing earlier tests
      Must: 0   Plan: 0
```
