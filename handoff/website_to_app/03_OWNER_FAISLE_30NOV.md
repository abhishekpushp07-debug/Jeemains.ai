# Owner ke faisle (30 Nov 2026) aur app ke jawab ke baad kya tay hua

## A. Owner ke faisle — website par bane (preview)

| # | Faisla | Website par ab | App ko |
| --- | --- | --- | --- |
| 1 | Student Choice aur Misfire Mock ka time **180 minute tak**, subject wala niyam waise hi | `rules.minutes = min(180, ceil(P×2.4 + C×1.6 + M×3.2))`. 25+25+25 = 180; 3+2+2 = 17; 30 Maths = 96. Owner ke minute badle to wahi niyam. Chapter-wise, High chance, 2027 Jan Attempt pehle se 180 tak. | Paper ka `rules.minutes` hi timer. Apna hisaab mat lagao. |
| 2 | **Student Choice aur High chance par roz ki koi had nahi** | Home / bank: `daily_limit: null`, `made_today` ginti chalti rehti hai. Owner ke screen se limit hata di. Purana body `daily_limit` ke saath bhi chalta hai (andekha). Sirf bhaagta hua client ek din mein 100 paper par 429 paata hai (galti se loop). Wahi `request_key` = wahi paper. | "Aaj x / 5" mat dikhao; `daily_limit` null ho to had nahi. |
| 3 | **Misfire Mock roz 5** (alag) | Waise hi: Owner ki ginti (`misfire_daily_limit`, shuru mein 5), 429 ke saath. | Koi badlav nahi. |
| 4 | **PYQ / BITSAT ka bina level sawaal: website `medium` bheje** | Analysis mein har sawaal par `level` aata hai. Jis sawaal ka level abhi nahi bana: `difficulty: "moderate"`, `difficulty_source: "none"`, `level: "medium"`. "Not rated" ab nahi aata; `difficulty.unlock: null`, aur `difficulty.medium: {count, have, need}` batata hai kitne Medium maane gaye. Students ke jawab se level banne par asli level aata hai. Namuna: `namuna/06_level_pyq_analysis_medium.json`. | Jo `level` aaye wahi dikhao. Khud "Medium" mat banao. |
| 5 | **Matched paper Dream College meter mein** (poore paper jitna lamba), **rank nahi** | Website ka Dream meter ab 75 sawaal / 300 marks wala Matched paper full mock ginta hai; chhota nahi. Rank kahin nahi. | App ka niyam wahi, dono milte hain. |
| 6 | **Class 11 / Class 12 tabs** | JEE Main chapter-wise, ek subject: "Sab · Class 11 · Class 12" (har chapter ka `class_level` catalogue se). | App ke apne tabs pehle se. Field wahi `class_level` (11, 12 ya null). |
| 7 | **AITS: dost se compare** | Naya door: `GET /api/series/all-india-jee/compare?with=<handle>` (neeche). Website par: poori series leaderboard ki har row par "Compare". | Chahe to wahi door use karo. |
| 8 | **Store review account (B, C): delete dabane par bhi account na mite** | Owner Super Admin › Students › "Store review account". Aise account par `POST /api/me/account/delete` wahi 200 jawab deta hai aur sign out karta hai, par account **mitta nahi** (na `deleted_at`, na 30 din baad hatna). Agla review usi number aur PIN se sign in. Baaki students ka delete waise hi. | Kuch nahi badla. Kaun se number B, C hain: Owner private mein, file mein nahi. **Abhi nishaan nahi laga.** |

### Dost se compare ka door
```
GET /api/series/all-india-jee/compare?with=<16 akshar ka handle>     (signed in)
200 → { "series_id": "all-india-jee-2026-27",
        "you":  { "handle": "…", "name": "…", "days": [ {"day": 1, "date": "2026-…", "rank": 1, "n": 2, "score": 120, "maximum": 300} ] },
        "them": { "handle": "…", "name": "Learner …", "days": [ … ] },
        "updated_at": 1796… }
404 → galat / khaali / anjaan handle, apna hi handle, ya TEST account (saaf waakya ke saath)
401 → bina sign-in
```
- `handle` wahi jo poori series leaderboard (`GET /api/series/all-india-jee/leaderboard`) ki har row mein aata hai.
- Sirf live attempt, sirf woh din jinka leaderboard taiyaar hai (wahi niyam jo `my-days`). Har din ka `rank` aur `n` us din ke leaderboard ke.
- Kabhi phone number, account id ya attempt id nahi.

## B. App ke 30 Nov shaam ke jawab ke baad tay hua
| Baat | Tay |
| --- | --- |
| High chance ka tag | `concept` naam se. Website waise hi bhejti hai. |
| Highlight cards ke shabd | Website wale shabd theek. |
| 3 ya zyada shift | Card 2 baaki shifts ko jodta hai. Waise hi. |
| Card ki had | `title` 40 akshar, `text` 120 akshar, 2 card tak. Website isi had mein banati hai. |
| Cache | App ka tags cache 5 minute se 30 second. Website: server par card shift "Wapas lo" ke ~90 second mein jaata hai; website ka browser ek session tak purana yaad rakh sakta hai (reload par naya). App ki taraf ~90 second, zyada se zyada 2 minute (app ka kehna). Dono ko saath mein abhi nahi jaancha. |
| Tags switch | App ka switch Off, website ka "Tags students ko" Off. Saath On karna Owner ka faisla; deploy ke saath ho sakta hai. **Abhi koi ijazat nahi.** |
| Dono preview | Jude nahi. Owner kahenge tab. |
