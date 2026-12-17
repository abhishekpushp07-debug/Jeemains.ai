# Phase 102 Q: label review (owner journey + empty states), 14 Dec 2026
These screens were read word for word, at 390 and 1440, from `WALK_P102.json` text dumps (empty production-like DB):
- **Owner:** Super Admin home, Content check, Handbook (all 7 sections), Master NEET UG, Fix, Student Choice settings, Witcircle + Wit Card.
- **Student:** home, Mock Tests, PYQ, Chapter-wise, Student Choice, series, leaderboard, My Tests.

Rule: fix only real mistakes; existing words and testids stay.

## Real mistakes found and fixed
1. **Handbook 01 (new in this phase, fixed before release).** It said "Super Admin › Upload (`/super-admin/upload`)", but `/super-admin/upload` is the BookRepair door and sends you to the home page. The real place is Master › NEET UG › mock type › **Upload PDF**. Fixed in 01_upload.md (plus the assets copy), and "Ab kya karna hai" › "0 paper Live hain" now links to `/super-admin/exam/neet-ug`.
2. **Content check list (new).** Raw states (`published` / `draft` / `held`) are now shown as Hinglish: Live / Off, Draft, Fix baaki, Live ke liye taiyaar.

## Checked, not a mistake (left as is)
- **Leaderboard:** while Witcircle is off, `/rank` shows "Abhi jud nahi paaya. Thodi der baad try karein." This is the Phase 84 frozen calm copy for both off and retry (`lib/witcircle.js` CALM). Words are unchanged by rule.
- **Student Choice settings:** several English helper lines (for example "Students make their own paper…"). This is existing copy, consistent and correct, not a mistake.
- **Empty student screens:** "Tests here are not live yet. Reviewed NEET UG tests will appear here when published.", "Series coming soon …", "Student Choice abhi band hai". These are calm and correct.
