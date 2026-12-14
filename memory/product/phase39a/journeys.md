# Phase 39a — Journeys (backend; run via CLI and API)

- id: JRN-510
  steps: Import a fixture engineering college in `college.v2` with all 12 stories sourced, 4 licensed Commons photos per picture-led story, and 4 ranking types.
  expected: All 12 stories are published. `GET /api/colleges/{id}` returns them in order campus → contact. The photos are in object storage with credits.

- id: JRN-511
  steps: Import a fixture medical college (`stream: medical`, type AIIMS) with MCC AIQ rows, fees by quota, bond, stipend and clinical data.
  expected: It is published as medical. `GET /api/colleges/index?stream=medical` lists it and the engineering index does not.

- id: JRN-512
  steps: Import a college where fees have no source, one photo is "All rights reserved", one Updates link is on a news site, and the about text contains "as an AI".
  expected: Fees is held, that photo is dropped, that update item is rejected, and about is held. The other stories go live. The report lists every reason.

- id: JRN-513
  steps: Import a college with 2 valid photos in campus and only 2 ranking types.
  expected: Campus is published with a fallback filling the gap and flagged "needs pictures". Rankings is published and flagged "fewer than 3 rankings".

- id: JRN-514
  steps: Give a ZIP containing 10 files (some as ChatGPT ```json blocks, one with a broken college).
  expected: One batch report. 9 good colleges are imported. The broken one is skipped with its reason.

- id: JRN-515
  steps: Re-import the same file; then import it with one changed fee.
  expected: First "unchanged". Then a new live version, with the old one kept `live: false`.

- id: JRN-516
  steps: Call the existing API and screens' data paths as before (the index without stream, the IIT Bombay / NIT Trichy v1 samples, Dream, Compare, cut offs).
  expected: Everything returns as before. The v1 samples now also come out as v2 stories.

- id: JRN-517
  steps: Try to reach any import from the public API.
  expected: There is no route. Import is CLI only.

- id: JRN-518
  steps: Import an engineering college whose name matches 2 base colleges, and a medical college not in any list.
  expected: The ambiguous one is skipped as before. The medical one is created with `stream: medical`.
