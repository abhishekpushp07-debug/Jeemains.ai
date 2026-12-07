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
   6b DONE (7 Dec, preview): line "On JEELIVE, X% of N students got this right in their first attempt at this paper." (pyq-stats, above the
   options) from each real student's FIRST completed attempt (tejas_attempts answers, one aggregation, cached 10 min, ceo.left_out() drops
   staff + TEST_ + CEO_EXCLUDE_PHONES), only from 30 answers up (seo_pyq.MIN_STUDENTS). Test tests/seo_pyq_stats_check.py 12/12.
   6c DONE (7 Dec, preview): after 3 tries in one browser (localStorage jl_pyq_tries) a signed-out student gets one quiet card under the
   answer (pyq-invite: Sign up free / Sign in -> next=/exams/jee-main/pyq, "Not now" hides it for the visit via sessionStorage); never for
   signed-in; no pop-up, no wall. src/seo/pyqTry.js countTry/invite/dismiss. Test tests/seo_pyq_invite_walk.py 25/25.
7. DONE (7 Dec, preview) chapter-wise: /jee-main/pyq/<physics|chemistry|mathematics> and /jee-main/pyq/<subject>/<chapter-slug>.
   A chapter page needs 3+ public questions (MIN_CHAPTER); a subject page needs 1+ chapter page. "How often" (questions per paper, share
   of the subject, per year) counts ONLY papers whose every question has a Matched chapter tag (papers_counted, said on the page); until
   then the page says it appears once whole papers are read. APIs /api/public/pyq/subject/<s>[/<chapter>]; the build gets all in
   /api/public/pyq?full=1 'subjects'. Question pages link their chapter (meta + Keep practising) when it has a page; paper pages link
   the subject. Number of chapter pages = what the data allows (the plan's "81 + 3" is the ceiling once all papers are read), no
   empty pages. AppFirst ALWAYS + PYQ regex extended. Test tests/seo_pyq_chapter_check.py 34/34.
8. DONE (7 Dec, preview) /how-we-check (pages.json page: where questions/answers/solutions come from, AI disclosed, the gate, the
   students line, chapter counting, report, who runs it; no "official" claim) + under every solution "Report a mistake" (mailto the
   Contact page address, subject "Mistake: <paper>, Question n", body with the page address) and "How we check solutions"; every PYQ
   page's Keep practising links /how-we-check. Test tests/seo_trust_check.py 28/28.
   All SEO walks in one go: bash tests/runners/seo_pyq_build_walk.sh "<cmd>" ... (bridge + static server + build + cmds + cleanup).
   Regressions 7 Dec: build check 164/164 (sitemap now 26, originals 15), try 37/37, invite 25/25, pyq_walk 39/39, adv walk 46/46,
   adversarial API 51/51, seo_pyq_api 32/32.
9. DONE (7 Dec, preview) IndexNow: tejas/seo_indexnow.py. Key file frontend/public/a32d1aaef965f4a45233cd0c11928cf1.txt (public by
   design). Cron 'seo-indexnow' (.emergent/crons.yml, "7 * * * *" Asia/Kolkata) -> POST /api/cron/indexnow (WEBHOOK_CRON_SECRET,
   receipt 'indexnow:<run_id>' in tejas_cron_receipts) reads the LIVE https://jeelive.ai/sitemap.xml and sends only new/changed
   (url|lastmod) jeelive.ai addresses to api.indexnow.org; remembered only after 200/202 (tejas_site_flags 'indexnow'). Sends ONLY
   when FRONTEND_URL host is jeelive.ai / www.jeelive.ai / *.emergent.host (fail closed; preview never). The cron secret is checked
   before the body (http_limits CRON_KEYS). Super Admin Google-pages card shows the last send + "Abhi bhejo"
   (GET/POST /api/admin/seo/indexnow, owner, audited). Google ignores IndexNow (it reads the sitemap). Test tests/seo_indexnow_api.py
   22/22 (fake sitemap + fake IndexNow, nothing leaves the machine). robots.txt already allows every bot incl. AI search: unchanged.
   One sitemap is enough (<50,000 URLs): no split. Google verification meta already live; Bing: owner imports the site from Search
   Console in Bing Webmaster Tools (no code needed). OWNER STEP still open: none required for IndexNow.
10. DONE (7 Dec, preview) Super Admin "Search se students" card (components/admin/SeoSearchStudents.js, under the Google-pages card):
   GET /api/admin/seo/search-students?days=7|30|90 (owner; tejas/seo_students.py) counts new students whose saved signup_source
   referrer is Google (incl. the Google app)/Bing/DuckDuckGo/Yahoo/other search, split by engine, by first-page kind (PYQ question,
   paper, list, chapter, guide, home, other) and top 5 first pages. ceo.left_out exclusions; counts only. A floor (browsers can hide
   the referrer). Test tests/seo_students_api.py 13/13.
11. DONE (7 Dec, preview) paper pages "Save as PDF (free sign-in)" (data-pyq-pdf, pyq-pdf). Signed out: link to
   /login?next=<paper page>. Signed in: label "Save as PDF"; click builds #pyq-print (src/seo/pyqPrint.js + pyqMarkup printOf: every
   public question, options (A)-(D), figure description + printed picture when the question has a figure, answer key, steps) and
   calls window.print(); print CSS hides the site; removed on afterprint. No server PDF, no cost. Test tests/seo_pyq_pdf_walk.py.
12. DONE (7 Dec, preview) the two cosmetic points the owner asked to fix: /how-we-check card headings were squeezed by the site-wide
   `h1, h2 { letter-spacing:-1.8px }` -> pages.json "class": "seo-trust" (SeoPage + prerender add it) and `.seo-trust .seo-section h2
   { letter-spacing:-.01em }` (other Google pages untouched, tested). PDF: .pp-q may break across pages (h2 kept with its text; stem,
   options, picture, each step stay whole; orphans/widows 3), PDF h1/h2 letter-spacing normal. Tests trust 34/34, pdf walk 30/30.
   LIVE 7 Dec ~13:15 IST: owner switched Google pages On; /api/public/pyq on=true, 1 paper (2026-jan-28-shift-2, 46/75 ready); the live
   sitemap still has 0 PYQ (66 URLs) until the next publish rebuilds the static pages. IndexNow key file live 200, cron route live (401).
   Deployer RCA 7 Dec 07:50 UTC: 'seo-indexnow' cron registered + enabled on live, prod FRONTEND_URL passes live() (YES); first run due
   08:07 UTC (13:37 IST); no 'indexnow' flag doc / receipts yet (not fired yet, no defect). Re-check after that run.


## Owner steps to make pages appear on live
- Publish (code). Then Super Admin home › "Google pages: JEE Main PYQ" › both On. Then publish again (pages are built at publish).
- Pages grow as Matched › Real papers reads more questions (its own AI switch/allowance; costs money; owner's choice).
