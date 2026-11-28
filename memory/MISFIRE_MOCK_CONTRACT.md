# Misfire Mock — agreed contract, website side (28 Nov 2026, from the app's note + reply). BUILT IN PREVIEW 28 Nov (switch Off, NOT deployed).
Code: backend/tejas/misfire_mock.py (+ small hooks in choice.py, attempts.results, misfire.sync, cohorts, class_stats, dreams, my_tests,
mock_solutions, exam_navigation). Tests: tests/misfire_iso240.py (115), tests/misfire_adv_t1_241.py (91), UI tests/ui_misfire240.py (30).

Owner decisions: mock built on the website; own daily limit 5 (separate from Student Choice); Super Admin switch, default Off;
a wrong/left mock question never becomes a second Misfire item; mock results NOT counted in Misfire chapter report; a question
already "Samajh gaya" before the mock and wrong in it STAYS fixed. Pool = the student's whole OPEN Misfire list, subjects
Physics/Chemistry/Mathematics (JEE Main + BITSAT papers); the paper's exam is "JEE Main". Same question open twice = once in the
mock; right answer fixes both entries. Preview only until the owner says deploy.

## Door A — GET /api/choice/bank?exam=jee-main (student cookie; app server reads every 2 min)
- New field `"misfire": true` (exact boolean). All three Off = 404 as today. Only misfire On = 200 {"pick": false, "random": false, "misfire": true, ...}.

## Door C — POST /api/choice/papers
{ "exam": "jee-main", "request_key": "<uuid>", "mode": "misfire",
  "counts": { "Physics": 5, "Chemistry": 10, "Mathematics": 0 },
  "chapters": { "Physics": ["01 Units and Measurement"] } }
- counts 0..25 per subject, total >= 1; missing subject = 0. chapters only for ticked subjects, names exactly as chapters[].name
  of GET /my/misfire?status=open&subject=…; missing = every chapter; unknown name = no questions from it.
- Questions: open items only, random in chosen chapters, fewer = as many as there are.
- Same request_key = same paper and same answer. Answer 200: { set_id, title ("Misfire Mock #n"), number, asked{P,C,M}, given{P,C,M}, minutes }.
- Sentences (error.message verbatim):
  - 422 "Chune hue chapters mein abhi koi khula sawaal nahi hai. Doosre chapter chuno."
  - 422 "Har subject mein 25 tak sawaal chuno, kul kam se kam 1."
  - 409 "Misfire Mock abhi band hai."  (switch off)
  - 409 "Yeh mock pehle hi ban chuka hai. Misfire ke Mock tab mein dekho."  (same key, different body)
  - 429 "Aaj ke Misfire Mock poore ho gaye. Kal naya mock banao."  (5 a IST day, own limit)

## The paper
- Owner-only set, test_kind "misfire", exam "JEE Main", +4/−1/0, minutes = ceil(Σ count × owner's per-subject minutes), order
  P → C → M (MCQ before numerical). Each question = the copy the student saw (subject, pieces, key, solution, topic).
- Normal paper afterwards: /my/sets/<id>, /sets/<id>/start, autosave, deadline, results, analysis, My Tests (test_kind "misfire").
- Never Dream meter, rank, class, cohort, compare.

## GET /api/my/misfire/mocks?page=1 (new; app needs it for the Mock tab)
{ "items": [ { "set_id", "title", "number", "created_at", "asked", "given", "minutes",
    "attempt": null | { "id", "status", "resumable", "started_at", "submitted_at",
                        "summary": { "score", "maximum", "correct", "incorrect", "skipped" } | null } } ],
  "page": 1, "pages": 1, "total": 3 }
- Newest first, 20 a page; attempt = that mock's newest attempt. History kind=misfire NOT needed.

## Result — GET /attempts/<id>/results
- "misfire": { "understood": n, "total": m } — counts QUESTIONS of this mock (a question = 1 even if listed twice);
  understood = questions this mock moved to "Samajh gaya". Right → original entries fixed; wrong/left → stay open, tries + 1.
- Retry ("Galat sawaal dobara") attempts: no "misfire" field, Misfire untouched. A new fresh attempt of the same mock moves right ones again.

## Production DB note (answered to app)
- Since 28 Nov jeelive.ai runs on a new database (owner's choice). It holds the preview's 2 profiles (QA cfcc3ac4… and one test
  "Learner"), same ids as preview. Earlier production students are not in it; a returning person signs up again with a NEW id.
  No old→new id map exists (owner does not want old data).
