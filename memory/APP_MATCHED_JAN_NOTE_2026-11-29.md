# App ka message (29 Nov 2026): Matched + 2027 Jan Attempt. Website ke kaam

Owner ne yeh sirf padhne ke liye diya. Phase nahi toota: neeche ka sab **Phase 3** (showcase / app) mein banega, jab tak Owner alag se na kahe.
App ke screen, button aur shabd June 2027 tak band (frozen) hain; app ka server data ke shape / naam / switch badal sakta hai.

## Website ko Phase 3 mein dena hai (app ka contract)
- Shift id: `2027-01-21-s1` (India ki tareekh, `-s`, shift 1 se 9). 2027 Jan Attempt ke paper bhi yahi id lenge (`pyq_date` + `pyq_shift` se banti hai).
- `GET /api/matched` -> `{card:"auto", shifts:[{id, updated_at}]}`; `GET /api/matched/<shift>` -> `{id, asked, updated_at, paper_id, items:[{n, subject, chapter, jee, ours:[... source, tag, question_id]}]}`. Bina sign-in.
- `updated_at`: list aur shift mein **wahi number**, har edit par badle.
- `question_id` = us sawaal ki id **shift ke paper ke andar** (`questions[].id` of the attempt).
- Shift ka paper: har signed-in student ke liye khula, +4 / −1, `test_kind: "matched"` paper ke page, attempt, result aur My Tests ki row par.
- Shift kabhi delete nahi (sirf "Wapas lo").
- Shift ki pictures: https link, bina sign-in khulein, kabhi expire na hon (aaj ke signed link nahi chalenge: alag public jagah chahiye).
- **Owner ka faisla:** Matched paper Dream College meter mein kabhi nahi gina jata. Aaj `tejas/dreams.py` sirf chapter / choice / misfire hata-ta hai: `matched` paper bante waqt wahan jodna hai.
- Home card ka switch `auto` hi rahe.
- Pehle asli shift se pehle: ek rehearsal shift publish (card off), app team ko batana, jaanch ke baad wapas lena.
- Poora shape: docs/app_book_v3/BOOK.md Part 2 (2.3 se 2.11).

## App ki soch jo website ke approved plan se alag hai (Owner tay karega, abhi kuch nahi bana)
| App | Website ka plan (plan/plan.md) |
| --- | --- |
| Har shift par All India mock rank + WhatsApp rank card, sirf pehla attempt | "Koi naya rank nahi banta"; rank ke niyam PYQ paper wale |
| 12 tay slot (20–24 aur 28 Jan, 2 shift) | Tareekh Owner bharta hai, koi tay calendar nahi |
| Expected JEE rank sirf poore 75 sawaal wale paper par | abhi kuch nahi |
| 1 March ko April ka tile | April attempt Phase 3 mein |
| Ruby-gold card | Owner ki manzoori baaki |
| Update / NTA = naya paper, purana badalta nahi | wahi: NTA naya paper hai, memory-based chhupta hai, kuch delete nahi |

## App ne jo sudhara
- Student Choice ka live app test **abhi nahi hua**; sirf Misfire Mock ka hua hai.
- January ka poora data note app build ke baad aayega (abhi nahi aaya).
