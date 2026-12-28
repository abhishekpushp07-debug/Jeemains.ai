# Production checklist: Deploy ke baad Rank check (10 minute)

`LIVE` ki jagah Deploy panel ka live address likho. API checks terminal/curl se karo. App checks Expo Go QR (Deploy panel) se phone par karo.

## A. API (curl)
| # | Command | Expected (PASS) |
|---|---|---|
| A1 | `curl -s "LIVE/api/rank/neet/state/meta"` | 12 states. `"on": true` for MH TN RJ BR PB DL MP KL WB. UP GJ KA ka `source_kind` = `"andaza"`. `"ux131": true` |
| A2 | `curl -s "LIVE/api/rank/neet/state?state=DL&course=MBBS"` | `"status":"ok"`, label `MCC · Delhi quota (DU / GGSIPU) · AIR` |
| A3 | `curl -s "LIVE/api/rank/neet/state?state=UP&course=MBBS&category=UR"` | `"status":"andaza"`. Har cell me `"chip":"Andaza · official nahi"`. KGMU, Lucknow 3001–4013 |
| A4 | `curl -s "LIVE/api/rank/neet/state?state=TN&course=MBBS"` | `"rank_ask":"Apna Tamil Nadu merit rank daalo"` |
| A5 | `curl -s "LIVE/api/rank/neet/state/lookup?state=KL&air=2829"` | line `Official Kerala list: AIR 2,829 → KEAM rank 182` |
| A6 | `curl -s "LIVE/api/rank/neet/chances?state=BR&course=MBBS&category=Open"` | `"status":"ok"`, items with `tag` AIQ and State. Sources card me BCECEB documents |
| A7 | `curl -s "LIVE/api/rank/neet/state/catalog"` | `served_colleges 439`, `with_page 439`, `silent_unmatched 0` |
| A8 | `curl -s "LIVE/api/rank/neet/state/marks"` | label me `2025 paper only`. `top_note` = `Official point 643 marks tak hai; upar andaza` |
| A9 | `curl -s -o /dev/null -w "%{http_code}" -H 'If-None-Match: <A1 ka ETag>' "LIVE/api/rank/neet/state/meta"` | `304` |

## B. App (phone, NEET profile)
| # | Step | Expected |
|---|---|---|
| B1 | Rank tab → NEET → State quota → Maharashtra | Official rows, category "OPEN" pehle se chuna. Koi andaza chip nahi (sirf "ANY GOVT" andaza lines) |
| B2 | State → Uttar Pradesh | Sab rows dashed, "Andaza · official nahi" chip. Chip tap → "Yeh official PDF se nahi hai…" |
| B3 | "Meri chances dekho" → AIR 20000 daalo | Safe / Possible / Reach counts. AIQ + State rows. Row tap → rounds R1 → final |
| B4 | Meri chances → Share | Card par "AIR 20k–25k". Exact AIR, naam, phone nahi |
| B5 | State quota row ka college naam tap (MP, Gandhi MC) | Names-only page: official naam, Madhya Pradesh, rows by round + source |
| B6 | Kerala → Meri chances | Rank sheet "Apna Kerala merit rank daalo" + official Kerala lookup line |
| B7 | JEE Rank, Home, Match, Battles kholo | Pehle jaise; koi naya badlav nahi |

## C. Edge header (CORS) check
`phase118/edge_cors_check.md` ke 4 checks chalao.
- C1: stranger origin ko allow nahi milna chahiye (`*` nahi).
- C2: apni site 200.
- C3: 4 security headers present.
- C4: svg cache header.

Check 1 fail ho to wahi file me likha message support@emergent.sh ko bhejo.

## Kuch galat dikhe to
- Pehle `rollback.md` padho. Sabse tez tareeka: flag files hatao (P131, phir P130c, phir P130) aur Deploy karo.
- Full rollback: platform ka Rollback button (git reset nahi).
