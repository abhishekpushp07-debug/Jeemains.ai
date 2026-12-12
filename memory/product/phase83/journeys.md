# Phase 83 journeys · Witcircle outbound feed

- id: JRN-384
  steps: Read WITCIRCLE_FEED_INVENTORY.md and WITCIRCLE_FEED_V1.md.
  expected: The inventory lists the JeeLive app-facing doors. The contract names every feed from goal 2 (catalogue/sections, mocks, PYQ, chapter-wise, Choice blocks, series days + papers, Score 650, High Chance, Misfire, Matched cards + tags, pictures, keys/solutions, key corrections, results/analysis, Rank attempt data). Each feed has its fields, cursor rule and release rule, and marks where it reuses a JeeLive shape.
- id: JRN-385
  steps: With no WITCIRCLE_FEED_KEY set, call every feed door (signed with a TEST key and unsigned).
  expected: Every door answers 503 {off: true} with no data.
- id: JRN-386
  steps: With the TEST key set but the owner's Witcircle feed switch Off, call every feed door with a valid signature.
  expected: Every door answers 503 {off: true} with no data. The switch is Off by default.
- id: JRN-387
  steps: With the key set and the switch On (TEST DB), send unsigned, wrong-key, 6-minute-old and replayed requests; also call from a signed-in student and an owner browser session.
  expected: Every one gets 401 with no data.
- id: JRN-388
  steps: The stand-in Witcircle server pulls every feed from an empty cursor.
  expected: It rebuilds the NEET catalogue, papers (180 = 45 × P/C/B/Z, MCQ A–D, +4/−1, 720), series days, Score 650, High Chance, Misfire, Matched cards (MCQ only, 4 subjects) and pictures. 0 mismatches with the source.
- id: JRN-389
  steps: On the TEST DB, change a question picture, add a paper, hide another paper, then the stand-in pulls with its last cursor.
  expected: Only the changed records come back. The hidden paper arrives as a tombstone {id, gone: true}. The changed picture has a new hash URL and the old URL still serves the old bytes. There is a new cursor.
- id: JRN-390
  steps: Fetch several feed picture URLs twice.
  expected: Every URL is content-hash-named. The headers include Cache-Control public, max-age=31536000, immutable. The bytes are identical each time. Original uploads are not reachable.
- id: JRN-391
  steps: Pull a series paper before its result release, then after release.
  expected: Before release there is no answer key, no solutions and no correct flag. After release the keys and solutions are present.
- id: JRN-392
  steps: The owner corrects one answer key on a TEST paper that has attempts, then the stand-in pulls the delta.
  expected: The delta carries the new key version and the regraded results (latest version as default, the original still listed).
- id: JRN-393
  steps: Scan every attempt/result record and the whole feed output for personal data.
  expected: A student appears only as a stable pseudonym (the same across pulls). There is no phone, PIN, name or session anywhere.
- id: JRN-394
  steps: Put a Draft paper, a Library paper and an owner-only file on the TEST DB; full pull.
  expected: None of them appear in any feed.
- id: JRN-395
  steps: Run the student start/save timing while the stand-in pulls nonstop; then make the feed fail (kill the stand-in mid-pull, force a feed error).
  expected: Student p95 changes by ≤ +5%. Website students see no errors. The feed failure is logged.
- id: JRN-396
  steps: As owner, open Super Admin › Witcircle feed; as student, try to open it.
  expected: The owner sees the switch Off, "Key: not set" on preview, the last pull time and the error count, and never a key value. The student gets 403 and the page is not shown.
- id: JRN-397
  steps: Read the feed log after the stand-in runs.
  expected: Every request is listed with its time, door, cursor, count and outcome, and no key or signature value appears.
- id: JRN-398
  steps: Run guards, all G3–G8 suites, the route count and the speed comparison; check spend.
  expected: Green (except the inherited test_iter105 / test_iter135). Routes ≥ 501 / 545. Speed ≤ +5%. Spend 0. JeeLive suites unchanged.
