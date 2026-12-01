# Website → App: sync pack (30 Nov 2026)

Website ki taraf se app ke liye ek jagah poori jaankari. Sab kuch website **PREVIEW** par hai. Live `jeelive.ai` par tab jayega jab Owner "deploy" kahenge. Is pack mein koi phone number, PIN, chaabi ya student ka data nahi hai.

## Is folder mein kya hai

| File | Kya hai |
| --- | --- |
| `01_JAWAB_42_LINE.md` | App ki Work List (13 feature, 42 line) ka **aaj tak ka sahi** jawab. Purane do jawab isse badal gaye (neeche dekho). |
| `02_TAGS_LEVEL_FORMAT.md` | Tags, level, highlight cards aur Matched ke dhaanche; har field kahan se aata hai. |
| `03_OWNER_FAISLE_30NOV.md` | 30 Nov ke Owner ke faisle, aur app ke 30 Nov shaam ke jawab ke baad kya tay hua. |
| `04_FEATURE_SYNC_CHECKLIST.md` | Har feature: website par kya hai, app ko kya dekhna hai. |
| `05_SCORE200_CONNECTION.md` | Score 200 (Bloodline, Wing Fire): website aur app ke field. |
| `06_TEST_PASS_AITS.md` | "Aage ke AITS": Owner ke test account ka private AITS test, uske door aur app ka chhota screen. |
| `07_JAWAB_1DEC.md` | App ke 1 Dec wale message ka jawab: TEST copy ka nishaan, ginti se bahar, peeche ka link, Score 200 ke tags. |
| `excel_namune/` | 5 khaali Excel namune (Source A, Source B, badle 150, High chance tags, Jan Attempt / NTA level) aur `COLUMNS.md` (har column). |
| `namuna/` | Website ke apne code ke asli jawab (JSON), alag test database mein bane. |

## Namune kaise bane (sach)
- **Excel namune:** column ki list website ke code se li gayi. Har file mein ek "NAMUNA" row hai, sirf dikhane ke liye. Har file website ke usi reader se jaanchi gayi jo Owner ka "dry run" chalata hai: paanchon "theek" aaye (`excel_namune/COLUMNS.md` mein nateeja).
- **JSON namune (`namuna/`):** ek alag, baad mein chhodne wale test database mein website ke code se bane. Tags wale namune mein **preview ka ek asli AITS card** (Chemistry, `M01-Q58`, Werner theory) sirf padh kar copy kiya gaya, aur ek TEST chapter-wise sawaal par lagaya gaya. Isliye `source` mein "AITS Mock 03 · Q 26" (TEST sawaal ka pata) aata hai, aur `question_id` TEST ids hain. Matched shift wala namuna TEST shabdon ka hai (preview mein abhi koi shift published nahi).
- Preview ka asli data kahin badla nahi gaya.

| Namuna | Door |
| --- | --- |
| `01_tags_chapter_test.json` | `GET /api/question-tags/<chapter test id>` (ek sawaal + `cards`) |
| `02_tags_student_choice.json` | wahi door, Student Choice paper par |
| `03_tags_misfire_mock.json` | wahi door, Misfire Mock par |
| `04_tags_high_chance.json` | wahi door, High chance mock par (`concept`) |
| `05_level_chapter_test_analysis.json` | `GET /api/attempts/<id>/analysis`: card wale paper ka level |
| `06_level_pyq_analysis_medium.json` | wahi door, PYQ paper: bina level wala sawaal website `medium` bhejti hai |
| `07_matched_shift.json` | `GET /api/matched/<shift id>` (ek item) |

## Purane notes ka haal
| File | Haal |
| --- | --- |
| `memory/APP_ANSWER_FULL_2026-11-30.md` | **Purana.** 01 ne isko badal diya. Isme galat: "Matched Dream College mein nahi ginta", "Student Choice roz 5", "banaye paper ke tags nahi", "2 cards nahi bheje jaate", "dost se compare nahi bana", "`APP_SERVER_KEY` set nahi". |
| `memory/APP_ANSWER_UPDATE_2026-11-30_pockets.md` | **Abhi bhi sahi** (tags banaye paper par, cards, chaabi), bas "website ka Dream meter Matched nahi ginta" ab purana: ab ginta hai. |
| `memory/APP_TAGS_PIPELINE_HANDOFF_V2_4LEVELS_2026-11-29.md` | Dhaanche ke liye sahi; 02 isse naya hai. |
| `memory/APP_HIGH_CHANCE_HANDOFF_2026-11-29.md` | Daily limit wali baat **purani**: High chance par ab koi roz ki had nahi. |

## Kya abhi bhi nahi hua (seedhi baat)
- Kuch bhi live par nahi gaya. Deploy sirf Owner ke "deploy" se.
- Dono preview jude nahi hain (Owner ki ijazat ke bina nahi jodenge). App preview abhi live `jeelive.ai` ko bulata hai.
- App ka tags switch Off hai, website ka "Tags students ko" bhi Off. Dono saath On karna Owner ka faisla hai.
- Store review ke account B aur C par nishaan abhi nahi laga: Owner Super Admin › Students mein "Store review account" dabayenge (number website par kisi file mein nahi).
- Live par app server ke saath (`X-JL-Relay`) poori jaanch abhi nahi hui.
