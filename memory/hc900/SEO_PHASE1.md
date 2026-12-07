# SEO Phase 1 (owner approved 6 Dec 2026: "Plan v2 ka Phase 1, chhote pockets mein")

Owner decisions: JEE Main 2025 + 2026, all 30 papers (no 2024 paper exists); solutions public ("Haan, poora solution sabke liye khula");
question text: reuse what AI already read, never read twice ("dekho kha save hota kuch kro ki dubara na padhna pade").

## Facts found (6 Dec)
- PYQ PDFs are pure scans (0 text layer). Import-time OCR was Tesseract (data/jee_pyq/source_audit/ocr, preview disk only): garbles maths, unusable.
- Live (deployer, counts only): 30 PYQ sets / 2250 q; tejas_yaad_cards does not exist on live; tejas_matched_reals 2250 rows, 61 with read.stem+solution;
  tejas_ai_solutions 0. => the only saved AI reading is Matched › Real papers (Astra model, owner's AI switch + daily allowance).
- Live guides were never prerendered: scripts/prerender.js runs as its own node process and never read frontend/.env (FIXED, pocket 1b).


PAUSED 7 Dec 2026 (owner: "seo ko thoda memory me rakhte hain, sham me karenge"). Resume with 6b. Live after the 6-7 Dec publish:
pockets 1-5 + 6a code (switches Off, so 0 PYQ pages). Owner questions still open (asked 6 Dec):
- Whose are the solution pictures in the PYQ folder? If a coaching/book's, show only our AI-written solution publicly, hide those pictures
  (the question picture is the paper's own and stays).
- One-paper (75 questions) Matched AI reading trial first to see real cost + quality (old estimate ~$0.10/question, NOT measured;
  ~2,189 unread on live). Only 61 live questions are read today; pages exist only for read + key-agreeing questions.
- "Redirect" question answered: no redirects; new addresses only, linked from hub/paper/chapter pages + sitemap.

## Pockets
1. DONE public/.well-known/assetlinks.json (exact body; 200 application/json in preview; in build). Live check after publish:
   curl -s -o /dev/null -w '%{http_code} %{content_type}' https://jeelive.ai/.well-known/assetlinks.json  -> 200 application/json
1b. DONE prerender.js loads frontend/.env (dotenv, existing values win) + logs when the URL is missing. Build vs live guides: 65 pages (50 guides).
2. DONE backend tejas/seo_pyq.py: GET /api/public/pyq[?full=1], /api/public/pyq/{slug}, /api/media/pyq/{slug}/{n}/{q|s}.webp (media path = public
   cache headers, no X-Robots noindex), owner GET/PUT /api/admin/seo. Switches tejas_site_flags {_id:'seo', google_pages, pyq}, both Off by default.
   Gate: not bonus, has Matched read, stem>=15, MCQ 4 options, >=1 step, key_agrees True, no problems. Test tests/seo_pyq_api.py 32/32.
3. DONE src/seo/pyqMarkup.js (CJS, shared by build + app): /jee-main/pyq/<year>, /<yyyy-mon-dd-shift-n>, /<..>/q<n>; KaTeX HTML+MathML;
   Quiz JSON-LD (MCQ 'Multiple choice' + suggestedAnswer; numerical 'Flashcard'), BreadcrumbList, ItemList; prev/next; hub links.
   prerender: fetches /api/public/pyq?full=1, writes pages + sitemap, copies katex css + woff2 to build/katex, home guard uses a regex (index.html +234 B).
   features/PyqPublic.js (routes /jee-main/pyq/:paper(/:q)); Head.js skips these paths; AppFirst ALWAYS opens them on Android. CSS in seo.css (.pyq-*).
4. DONE owner card components/admin/SeoPyqSwitch.js on Super Admin home (two switches, ready/total, held reasons).
5. DONE hub /jee-main/pyq: a paper name links to its page once built (prerender linkHub + SeoPage useHubLinks, same rule).
   Tests: backend/tests/seo_pyq_bridge.py (port 8791, TEST owner in /tmp/seo_bridge.json 0600) + /root/p2/pyq_static.py (same-origin host+proxy)
   + /root/p2/pyq_walk.py (Chrome 1440 + WebKit iPhone 390): 39/39. Testing agent iteration_339 + its files backend/tests/t1_* :
   gate unit 12/12 (tests/test_t1_seo_pyq_gate.py), build check 164/164 (t1_seo_pyq_build_check.py), adversarial walk 46/46 x2 (t1_pyq_walk_adv.py).
   Fixed after 339: empty/invalid key held ('key'); in-markup links move in-app (no reload); paper list maths via KaTeX (mathCut);
   title + canonical set in the same frame as the page; 'official NTA key' wording removed (keys come from the owner's PDF folder, not
   checked against NTA's final key): now "the paper's answer key". Known by design: after switching Off, built pages stay until the next
   publish and their pictures 404 meanwhile (owner card says: publish right after Off).
6. 6a DONE (6 Dec, preview) "Try It Free": MCQ options are buttons (pyq-option-A..D), numerical has a box + Check (pyq-num-input /
   pyq-num-check, 16px), verdict line pyq-verdict ("Correct! The answer is (B)." / "Not this one. The answer is (B)." / "Type a number, like
   12 or 2.5."), one try per question, then the solution <details> opens; the solution stays in the HTML for Google. Logic src/seo/pyqTry.js
   (in-page key from data-answer; numerical: tolerance 1e-6 and "a-b" ranges); PyqPublic.js listens on the document, so it works on the
   built page too, and a try made there stays when the app draws its copy. Nothing is sent or saved. CSS seo.css (.pyq-opt, .pyq-verdict).
   Test tests/seo_pyq_try_walk.py 37/37 (Chrome 1440 + WebKit iPhone 390, no-JS too); regressions pyq_walk 39/39, t1 adv 46/46, build 164/164.
   Build for tests: rsync src/public/scripts to /root/p2/rffe, start the bridge (8791) and pyq_static.py (8792 -> 8791) FIRST, then
   REACT_APP_BACKEND_URL=http://127.0.0.1:8792 yarn build (the build must use the same-origin 8792, not the bridge port).
   QUEUED (owner, 6 Dec: "Try It Free: Let students tap an option on each PYQ page and instantly see right or wrong before the
   solution opens").
   6b NEXT: JEELIVE student data strip (>=30 first attempts, no names). 6c NEXT: sign-up card after 3 tries (no wall, no pop-up).
7. QUEUED (owner, 6 Dec: "Chapter PYQ Pages: Add chapter-wise PYQ pages with a weightage table, built from the chapter tags Matched
   already saves") chapter-wise PYQ pages (81 + 3) from Matched read.paths, weightage table.
   Order: the app's rf v1 items first (memory/APP_RF_V1_REPLY_2026-12-06.md), then 6, then 7.
8. NEXT trust pages ("how we check") + Report a mistake on each question.
9. NEXT Search Console / Bing verification (owner gives codes), IndexNow, robots AI bots, split sitemaps.
10. NEXT owner dashboard "Search se students" card.
11. NEXT (was missing from this list; in the approved plan): paper PDF download after the free sign-in (page content stays public).

## Owner steps to make pages appear on live
- Publish (code). Then Super Admin home › "Google pages: JEE Main PYQ" › both On. Then publish again (pages are built at publish).
- Pages grow as Matched › Real papers reads more questions (its own AI switch/allowance; costs money; owner's choice).
