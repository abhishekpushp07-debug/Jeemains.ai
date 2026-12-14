# Phase 38 · Picture badlo, Library, delete for good (G4 "Content in", part 6 of 10)

Phase version: phase-38
Context: `../overview.md`; pockets: `../plan/G04.md` › Phase 38 (B–X) plus side pockets S1–S3; fixed A / Y / Z: `../plan/README.md`.

What Phase 37 delivered:
- PYQ key import with an owner-decided mismatch report (Answer key tab).
- Write a mock with pictures.
- Pasted paper split by fixed rules, with no AI.
- The NEET 2027 section takes exactly one paper.
- Independent test: iteration 396, 0 critical. Routes are 495 / 538.

Carried items:
- **Storage delete:** the store has no delete path, so TEST objects remain in preview storage (planned here since G1).
- **Caching (Phase 36):** hash-named public pictures are cached immutable for a year.
- **2027 race:** two simultaneous 2027 saves could both pass (no DB lock).
- **Time-of-day test:** `series_dates_iso187` fails after 20:59 IST because it reads the real clock.

## Overall goal
**Picture badlo** on a Draft, for the question, each option piece and each solution picture:
- upload an image or PDF up to 20 MB, chunked
- crop on the page, preview, Replace
- "Machine wala wapas" restores the machine cut

On a Live mock, the picture is switched in place: the epoch is bumped and the packs are unchanged. A byte-identical picture used elsewhere is refused with 409.

**The Library:**
- counts, filters (exam, type) and search
- Restore one or "Restore all"
- a ZIP download per group, and "Sab ZIP mein download karo"
- "Delete all" only for papers that were never Live
- `book_delete` removes only its own folder
- students' old scores are kept after Library

Destructive buttons are royal red, with confirmations.

Side pockets:
- **S1 · Storage delete:** a real delete in the storage layer, scoped strictly under the `neetlive/` root and the item's own folder. It refuses any path outside it (asserted). It's used by `book_delete`, plus a TEST-only cleanup script that removes the TEST objects left in preview storage since G1, with a dry-run listing first. Record the counts before and after.
- **S2 · 2027 one-paper lock:** a database-level guarantee (e.g. a partial unique index or an atomic conditional write) so two simultaneous saves can't both land. Prove it with a concurrent test.
- **S3 · `series_dates_iso187`:** give it a fixed clock so it passes at any hour.

Decisions:
- **Live picture switch and caching (critical):** because public pictures are cached immutable, a Live picture switch MUST produce a new hash-named URL (new content → new name) and bump the epoch, so no student browser or CDN ever keeps the old picture. Test that the old URL is no longer referenced by the pack or player after the switch.
- **Uploads:** chunked like books, sha-checked, private originals.
- **Split for memory:** do it in two halves, **38a** (B–I, Q, U, S1) and **38b** (J–P, R–T, V–X, S2, S3, guards, independent test), each with a clean save point and gate note.
- Same rules as before: re-run every guard, routes ≥ 495 / 538 with none removed, speed ≤ +5% (an interleaved comparison if noisy), TEST data only, isolated databases, Hinglish labels unchanged.

## Functional requirements
- REQ-333 [event] When the owner uses Picture badlo on a Draft (question, option or solution) with an image or PDF up to 20 MB, it shall upload in chunks, allow crop and preview, and Replace. "Machine wala wapas" shall restore the machine cut.
- REQ-334 [event] When a Live mock's picture is replaced, it shall switch in place under a new hash-named URL with an epoch bump and the packs unchanged. Students shall see the new picture and never the old one.
- REQ-335 [always] A byte-identical picture already used elsewhere shall be refused with 409.
- REQ-336 [always] The Library shall show counts, filters, search, Restore one / all and ZIP downloads (per group and all). Students' old scores shall be kept.
- REQ-337 [always] "Delete all" shall be allowed only for papers that were never Live. `book_delete` and storage delete shall remove only the item's own folder under `neetlive/`, and refuse any other path.
- REQ-338 [always] Destructive buttons shall be royal red with a confirmation.
- REQ-339 [always] The 2027 one-paper rule shall hold under concurrent saves. `series_dates_iso187` shall pass at any hour.
- REQ-340 [always] The TEST storage cleanup (dry-run, then delete) shall be done with counts recorded, and the ledger written. Guards green. Routes ≥ 495 / 538. Speed ≤ +5%.

## Journeys
- id: JRN-307
  steps: As owner, on a TEST Draft mock, Picture badlo the question picture with a 15 MB PDF (crop, preview, Replace), then one option and one solution; then "Machine wala wapas" on one.
  expected: Each replaces correctly with a chunked upload, and the restore brings back the machine cut.
- id: JRN-308
  steps: On a TEST Live mock, replace one picture; reload the student player; inspect the picture URL and the pack.
  expected: A new hash-named URL, the epoch bumped, the packs unchanged. The old URL is no longer referenced, and the student sees the new picture.
- id: JRN-309
  steps: Try to use a byte-identical picture that already belongs to another question.
  expected: 409 with a reason.
- id: JRN-310
  steps: Open the Library at laptop and 390 px; filter, search, restore one, "Restore all", ZIP one group, "Sab ZIP mein download karo".
  expected: The counts are correct and every action works. The ZIPs contain the right files. No sideways scroll, no page errors.
- id: JRN-311
  steps: Try "Delete all" on a group containing a once-Live paper, then on a never-Live group (with confirmation).
  expected: Refused for the once-Live paper. The never-Live group is deleted with only its own folder removed. Students' old scores are intact.
- id: JRN-312
  steps: Attempt storage delete on a path outside the item's folder and outside `neetlive/`.
  expected: Refused, asserted.
- id: JRN-313
  steps: Fire two simultaneous saves of a 2027 paper; run `series_dates_iso187` under a late-evening fixed clock.
  expected: Exactly one saves. The suite passes.
- id: JRN-314
  steps: Run the TEST storage cleanup as a dry-run, then for real; check the ledger; run every guard; count routes; run the speed median of 5.
  expected: Counts are recorded and only TEST objects are removed. Green. Routes ≥ 495 / 538. Speed ≤ +5%.
