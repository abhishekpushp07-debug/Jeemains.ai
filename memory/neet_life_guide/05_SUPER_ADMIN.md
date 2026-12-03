# 05 · Super Admin: every page and how the owner uses it

Pictures: `03_SCREENS.md` (world 305 every owner page, 207 machine pages, 207u upload flow, write = Write a mock, gaps = upload repair /
Studio, preview = section preview link, 277 High Chance, 291 Matched / Levels, 306 Score 200, 309 Students).
Who sees it: owner and staff only (`/owner-login`); every route checks the role on the server.

| Page | Route | Owner's job there | NEET note |
|---|---|---|---|
| Master home | `/super-admin` | Pick exam → type → mock; see Draft / Live / Scheduled / Off / Library counts; storage badge; "Android par App-first" switch | Same page; exams list shows NEET |
| Exam page | `/super-admin/exam/:slug` | The exam's types (All India series, chapter-wise, PYQ, mocks…) | NEET types |
| Type page | `/super-admin/exam/:slug/:sid` | Every mock of a type with its state; "Upload PDF", "Write"; schedule a series day | Same |
| Upload / book page | `/super-admin/upload?book=` | Watch the machine read a PDF, cut questions, then the Draft mocks it made; open Fix | MCQ-only keys; Biology |
| Write | `/super-admin/write/:id` | Type or paste questions without a PDF | Same |
| Fix list / fix a mock | `/super-admin/fix`, `/fix/:bookId/:mockId` | Every question the cutter was unsure of; redraw boxes, change a picture ("Picture badlo"), approve | Same |
| Library | `/super-admin/library` | Tests taken off the website; restore or download | Same |
| Reports | `/super-admin/reports` | Students' question reports | Same |
| Students | `/super-admin/students` | Accounts, "Test account", "Aage ke AITS" pass | Same |
| Team | `/super-admin/team` | Staff accounts | Same |
| Student Choice | `/super-admin/choice` | Doors (pick / random / shuffle) on or off, limits | Same |
| High Chance | `/super-admin/high-chance` | Per-subject private "PDF upload karo" (chapter-wise or mock-wise) through the main machine; "List mein jodo" | PCB |
| Matched | `/super-admin/matched` | JEE workbooks, AI reading, review pairs, publish a shift | REMOVE for NEET year 1 |
| Level aur Tags | `/super-admin/levels` | Where levels and tags come from | NEET tag sheets |
| Final check | `/super-admin/final-check` | Steps before "deploy" | Same |
| Score 200 | `/super-admin/score-200` | Upload PDF + DNA, dry run, reconcile, Lagao, crop check (bulk "Pass all"), recipes (bulk), Live (tick + "Chune hue Live karo") | Only with NEET banks |
| Studio | `/studio/chapter-books/:id`, `/studio/imports/:id` | Older chapter-book and import tools (`/studio`, `/studio/:id`, `/book-series` now just open Super Admin / Home) | Keep chapter books and imports |
