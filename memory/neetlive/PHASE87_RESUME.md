# Phase 87 resume note (safe point for the owner's GitHub save + deploy, 12 Dec 2026)

## State right now (preview)
- **Switches:** "Google pages" and "PYQ pages" are Off (`tejas_site_flags 'seo'` has no row, so the default is Off). The TEST scope (`'seo_test'`) is Off.
  - Every `/api/pages/neet-ug/pyq/{year}[/q{n}]` returns 404 noindex, `/api/public/neet-ug/pyq` returns `{on: false, pages: []}`, and the PYQ sitemap is empty.
  - The Witcircle feed / Rank / Rapid Fire switches are Off, and Witcircle has no key or server. IndexNow sends nothing (`last_sent 0`). Spend is 0.
- **Phase 87 fixtures are removed** (`seed_preview_p87.py --remove` ran), so `tejas_guides` is empty, `/guides` lists none, and no TEST 2024 PYQ paper or hold exists.
  - The older TEST NEET UG PYQ 2025 fixture (Phase 37) is untouched, and it is closed by the switches.
  - To bring the Phase 87 fixtures back for the independent check: `cd /app/backend && set -a && . ./.env && set +a && python ../scripts/neetlive/seed_preview_p87.py` (see test_credentials.md › "Phase 87 G10 fixtures").
- **Old public behaviour is unchanged:**
  - JeeLive's `seo_pyq.py` is byte-identical.
  - `/neet-ug/pyq` and the other SEO pages are as before (the hub only gains a "Papers with free question pages" section while year pages are open).
  - The guides API and pages show published guides only.

## Pockets done (code in, gated Off)
- **Phase 87 PYQ pages (B–S, U, V, X):**
  - `backend/tejas/seo_pyq_neet.py`: year-only pages from the published paper; the current-ledger key; "Sirf mera hal" for the owner's solution; holds; the reasons list; the 10-page sample; the word / phone / id scan; the TEST scope; no-JS HTML; the app JSON; the build list; the sitemap; canonical on neetlive.ai; Quiz / Question / ItemList / BreadcrumbList JSON-LD; `public, max-age=300` cache.
  - `server.py` `Protections.PAGES` keeps the cache and robots headers of the page routes.
  - Frontend: `features/NeetPyqPage.js`, `seo/texSpans.js`, Super Admin card `components/admin/NeetSeoPyq.js` (NeetLive only), prerender for NEET pages.
  - IndexNow on preview answers `refused: "preview never sends"`.
- **Phase 88 Guides (B–M):** the .docx pictures (Emergent storage `neetlive/guides/pics/`, `/api/media/guides/<sha>.<ext>`), tables and Hindi; image / table blocks in the app and the build; `/api/pages/guides[/slug]` no-JS HTML with Article JSON-LD; the "NEET Guides" title from the profile; the NEET article format on the desk; a picture count in the upload log.
- **Proof:**
  - `tests/seo_pyq_guides_iso87.py` gives `TOTAL 53 PASS 53 FAIL 0` (TTFB p95: PYQ warm 3.3 / cold 5.2 ms, guides 1.4 ms). It is added to REGRESSION_SET.txt.
  - The walk `scripts/neetlive/p87_walk.py` gives `screens 44 BAD 0` (340 / 390 / 1440 × light + dark, with screenshots in `p87_eye/`).
  - Guards `p62_guards.sh` (`/root/p2/p87_guards.log`) are green apart from the inherited `test_iter105` (11 failed / 42) and `test_iter135` (3 failed in the run, 4 failed / 18 alone = baseline).
  - JeeLive `m75j` is the same as `m84j` (only set order differs). The e1 suite has 62 passing.
  - Routes: 523 paths / 568 operations (was 512 / 557; none removed).
  - Speed ×10 interleaved: health +0.0%, catalogue −20.2%, start +0.0%, save +0.0%, submit −4.0%, result −2.4%.
  - Hinglish diff 0. `yarn build` passes (exit 0; prerender 15 pages, 0 guides, 0 PYQ).

## Resume work (12 Dec 2026, after the owner's deploy)
- Fixtures are re-seeded. The TEST scope and the real switches are Off; the tester turns the TEST scope On.
- Pocket T is done, the pocket Q note is recorded, and root's "shift" decision is in (see DECISIONS.md).
- iso87: 59/59.

## Next (was not started at the safe point)
1. Re-seed the Phase 87 fixtures, then run the independent testing agent on JRN-409–419 (TEST scope On only during the test, then Off).
2. Write the `G10_GATE.md` Phase 87 record, the owner summary and the CHANGELOG entry.
3. Plan pocket T ("Search se students" counts): the existing SeoSearchStudents card is unchanged and was not re-proven for NEET pages.
4. Plan pocket Q (dark): recorded only. The app's copy follows the app theme, and the no-JS HTML is light only.
5. Owner pending items: see PENDING_OWNER.md › Phase 87.
