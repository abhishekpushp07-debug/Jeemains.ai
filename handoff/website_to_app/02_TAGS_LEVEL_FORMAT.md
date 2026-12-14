# Tags, level, cards aur Matched: dhaancha aur har field kahan se aata hai

Sab doors `{data, error, meta}` lifafe mein. Neeche sirf `data` dikhaya hai. Asli jawab `namuna/` mein.

## Part 1. Tags ka door

`GET /api/question-tags/<set_id>` — bina sign-in. 404 = is paper par dikhane ko kuch nahi.

```json
{ "updated_at": 1796063516,
  "questions": [
    { "question_id": "<isi paper ka question id>",
      "tags":  { "topic": "Werner theory", "subtopic": "Ionizable counterions, silver nitrate", "concept": "Outer-sphere chloride precipitates",
                 "type": "Numerical", "skill": "Calculation", "source": "AITS Mock 03 · Q 26" },
      "notes": [ { "title": "Trap", "text": "…" }, { "title": "Shortcut", "text": "…" }, { "title": "Nirnayak kadam", "text": "…" } ],
      "matched": [ { "shift": "2026-01-21-s1", "n": 12, "tag": "Same concept" } ] } ],
  "cards": [ { "title": "JEE Main 2026 mein aaya", "text": "Is test ka 1 sawaal 21 Jan · Shift 1 mein aaya", "question_ids": ["…"] } ] }
```

| Field | Kahan se | Had |
| --- | --- | --- |
| `tags.topic`, `tags.subtopic` | sawaal ke AITS card ka Primary topic / subtopic (Owner ka badla hua jeetta hai) | 40 akshar, shabd par kata |
| `tags.concept` | card ka "Decisive concept"; High chance par Owner ki tags sheet ka `tag` | 40 |
| `tags.type` | card ka "Question style" | 40 |
| `tags.skill` | card ke chhe score mein sabse bada (Concept, Reasoning, Calculation, Recall, Interpretation) | 40 |
| `tags.source` | "AITS Mock NN · Q N", sirf jab us AITS din ka result khul chuka ho | 40 |
| `notes` | card ke "Traps", "Shortcut", "Decisive step" | 3 tak, `text` 600 |
| `matched` | Owner ki published Matched shifts: is sawaal se mila JEE Main sawaal | 2 tak |
| `cards` | website `matched` se khud banati hai (neeche) | 2 tak, `title` 40, `text` 120 |
| `updated_at` | dikhaye gaye card, tags sheet ya shift mein sabse naya | — |

Niyam:
- Khaali field nahi bheje jaate. "unknown" / "not applicable" bhi nahi.
- Tags aur notes sirf jab Owner ka "Tags students ko" switch On ho. Off ho to bhi `matched` aur `cards` aate hain (woh Matched ke publish se chalte hain).
- Card tabhi lagta hai jab sawaal aur card ka subject, MCQ / numerical aur printed key teeno milein. Na milein to us sawaal ke tags nahi.
- Kaun se paper: chapter-wise test, AITS paper (result ke baad), Student Choice (`test_kind: "choice"`), Misfire Mock (`"misfire"`), High chance (`"high_chance"`), Matched paper (`"matched"`, sirf `matched`).
- Banaye paper mein kuch copy nahi hota: har sawaal jis sawaal se bana, uske **aaj** ke tags. Student Choice paper shuru hone se pehle bhi, wahi ids.
- PYQ se bane Misfire sawaal par kuch nahi.
- Server ka cache 60 second (Matched pointer 30 second): shift "Wapas lo" ke baad ~90 second tak purana dikh sakta hai.

### Highlight cards
- Card 1: jis shift se sabse zyada sawaal (barabar par nayi shift). Do shift: har shift ka ek card. Teen ya zyada: card 2 baaki sab jodta hai ("Is test ke 3 aur sawaal 2 aur shift mein aaye").
- 1 sawaal: "ka … aaya"; zyada: "ke … aaye". Saal tabhi jab sab ek saal ke hon.
- `question_ids` hamesha isi paper ke.

## Part 2. Level

`GET /api/attempts/<id>/analysis` — har `questions[]` par:

| Field | Matlab |
| --- | --- |
| `level` | app ke liye: `easy` / `medium` / `hard` / `extreme` |
| `difficulty` | purani key: `easy` / `moderate` / `tough` (Extremely hard bhi `tough`) |
| `difficulty_source` | `card` (card wala paper), `paper` (paper ka apna tag), `students` (students ke jawab se, pakka), `early` (shuruaati, kam students), `none` (abhi koi nahi: website ne Medium maana) |
| `band` | sirf card wale paper par: `easy` / `medium` / `hard` / `extremely_hard` |

- **Card wala paper** (AITS, chapter-wise), Owner ka level switch On: level card ke score se: 0–37 Easy, 38–50 Medium, 51–59 Hard, 60–100 Extremely hard. Card na lage to Medium.
- **PYQ / BITSAT:** paper ka tag ya students ke jawab se. Dono na hon to `level: "medium"`, `difficulty_source: "none"`; `difficulty.medium = {count, have, need}` (kitne sawaal, kitne students ne diya, kitne chahiye). "Not rated" ab nahi.
- **Student Choice / Misfire / High chance** (switch Off): pehle jaisa, `level` field nahi.
- `compare.by_level` (jahan compare ho): `[{level, you, them}]`, wahi chaar naam.

## Part 3. Matched shift
`GET /api/matched/<shift id>` — `{id, asked, updated_at, paper_id, items}`. Har item: `n`, `subject`, `chapter`, `jee` (`text`, `images`, `options`, `correct`, `solution`), `ours` (2 tak: `text`, `images`, `options`, `correct`, `solution`, `source`, `tag`, `question_id`). Namuna: `namuna/07_matched_shift.json`.

## Part 4. Excel
Paanchon namune aur har column: `excel_namune/COLUMNS.md`. Owner har sheet pehle "dry run" se jaanchte hain, phir "Lagao". Ek bhi galat row ho to (150 wali, High chance tags, level sheet) kuch nahi lagta.
