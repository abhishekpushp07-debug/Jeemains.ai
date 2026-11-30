# Feature sync checklist (website ↔ app), 30 Nov 2026

"Website" = website preview par bana aur website ke apne test se jaancha. "App dekhe" = app ki taraf ek baar milaana. Live par kuch nahi gaya.

| # | Feature | Website | App dekhe |
| --- | --- | --- | --- |
| 1 | Paper ka time (Student Choice, Misfire Mock) | `min(180, ceil(P×2.4 + C×1.6 + M×3.2))`, `rules.minutes` | timer `rules.minutes` se; apna hisaab nahi |
| 2 | Student Choice roz ki had | koi nahi, `daily_limit: null` | "x / 5" kahin na dikhe |
| 3 | High chance roz ki had | koi nahi | wahi |
| 4 | Misfire Mock roz ki had | 5 (Owner badal sakte) | 429 ka waakya dikhaye |
| 5 | Wahi `request_key` | wahi paper, ek hi baar gina | dobara bhejne par naya paper na bane |
| 6 | PYQ / BITSAT ka bina level sawaal | `level: "medium"`, `difficulty_source: "none"` | jo `level` aaye wahi; "Not rated" na dikhe |
| 7 | Card wala level | `easy` / `medium` / `hard` / `extreme` | wahi chaar naam |
| 8 | Tags door (chapter, AITS, Choice, Misfire, High chance, Matched) | `GET /api/question-tags/<set_id>` | `concept` naam; khaali field na aaye to kuch na dikhe |
| 9 | Highlight cards | 0–2, `title` ≤ 40, `text` ≤ 120 | "Sawaal dekho" se `question_ids` wale sawaal |
| 10 | Shift "Wapas lo" | card ~90 s mein jaata hai (website server) | app cache 30 s |
| 11 | Matched paper aur Dream College | poore paper jitna lamba ginta hai, rank nahi | app ka niyam wahi |
| 12 | Class 11 / 12 | `class_level` (11, 12, null); website par tabs | null wale "Sab" mein hi |
| 13 | AITS dost se compare | `GET /api/series/all-india-jee/compare?with=<handle>` | 404 ka waakya dikhaye; phone number kabhi nahi |
| 14 | Store review account | delete dabane par sign out, account nahi mitta | kuch nahi badalna |
| 15 | Account delete (baaki students) | waise hi, 30 din | — |
| 16 | App server chaabi | `X-JL-Relay` = `APP_SERVER_KEY` (preview par bhari) | live par deploy ke baad dono taraf ek jaisi |
| 17 | Tags switch | Off | Off; saath On Owner ke din |
| 18 | Excel sheets | 5 namune `excel_namune/`, sab website ki jaanch se "theek" | — |

## Kya abhi nahi hua
- Live par deploy (Owner ka "deploy").
- Dono preview jodna (Owner ki ijazat).
- App preview se website preview tak poori jaanch.
- Store review B, C par nishaan (Owner).
- Matched ki asli AI jaanch (paid, Owner ki haan).
- High chance aur Organic Mix ke asli sawaal (Owner daalenge).
