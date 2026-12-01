# Aage ke AITS: Owner ke test account ka private test (1 Dec 2026)

Website **PREVIEW** par bana hai. Live `jeelive.ai` par tab jayega jab Owner "deploy" kahenge. Is file mein koi PIN, token ya student data nahi hai.

## Kya hai
- Owner kisi phone account par pehle **"Test account lagao"**, phir **"Aage ke AITS"** dabate hain (Admin → Students).
- Wahi account All India JEE Mains Test Series ke **aane wale din** ka paper abhi de sakta hai, par ek **private copy** ki tarah: naam `TEST · <paper ka naam>`.
- Asli paper, uska din, window, schedule, baaki students, rank aur class figures **nahi badalte**. Copy sirf usi phone ko khulti hai, practice mode mein.
- Sirf AITS. Score 200 ismein nahi hai.
- Owner "Aage ke AITS hatao" ya "Test account hatao" dabayein to agle hi call se page band (404). Bani hui copies aur unke attempt waise hi rahte hain.

## Website ke door (same backend, app bhi yahi use kare)
Sab ke liye phone login wala `Authorization` chahiye, jaise baaki student calls mein.

| Call | Kaun | Jawab |
| --- | --- | --- |
| `GET /api/test-pass/aits` | Pass wala test account | `{series, server_now, days:[{day, date, state, opens_at, ready, title, copy_id, attempt}]}` |
| `POST /api/test-pass/aits/{YYYY-MM-DD}` | Pass wala test account | `{set_id, date}`: isi `set_id` ko normal paper ki tarah kholo |
| `POST /api/admin/students/{id}/test-pass` | Sirf Owner | Pass lagao (pehle test account hona zaroori, warna 409) |
| `DELETE /api/admin/students/{id}/test-pass` | Sirf Owner | Pass hatao |

- `state`: website ke `phase()` ki 5 halatein: `upcoming` (aane wala din), `live` (aaj live), `start_closed` (start band), `ended` (khatam), `archive` (practice). Copy sirf `upcoming` + `ready: true` din ki banti hai.
- `ready: false` → "Paper abhi nahi laga" dikhao, button nahi.
- `copy_id` hai → seedha `/sets/{copy_id}` kholo. Nahi hai → `POST` karo, mila `set_id` kholo. Dobara `POST` karne par wahi copy milti hai (paper badla ho to nayi).
- `attempt`: `{id, status, deadline, score, maximum}` ya `null`. `active` → "Resume", `completed` → "Result".
- Copy ke paper, attempt aur result mein `"test_pass": true` aur `"result_release": "immediate"` aata hai. Copy ka attempt kahin nahi ginta (My Tests, Dream meter, Misfire, series history, streak, class). Poora jawab `07_JAWAB_1DEC.md` mein.
- Paper shuru karna, jawab, submit, result, solution: **wahi purane door** (`/api/sets/{id}`, `/api/attempts/...`), koi naya kaam nahi.
- Jo account pass wala nahi hai, uske liye `GET`/`POST` ka jawab **404** "Yeh page sirf owner ke test account ke liye hai." App ko tab yeh screen ya button dikhana hi nahi chahiye.

## Errors (Hinglish message `detail` mein)
- 404: pass nahi / din series mein nahi
- 409: "Is din ka paper abhi taiyaar nahi hai." / "Yeh din khul chuka hai: asli paper series page se dijiye."

## App ko kya karna hai
1. Ek chhota screen "Aage ke AITS" (website ka `/test-pass` page jaisa): list = `GET`, button = `POST` + paper kholo.
2. Screen ka darwaza tabhi dikhao jab `GET /api/test-pass/aits` 200 de (404 par chhupa do).
3. Paper player, resume, result: app ka maujooda player hi.

Jab tak app mein yeh screen nahi banti, account 7004186276 website (`jeelive.ai/test-pass`, mobile browser bhi) se test kar sakta hai. App apne aap yeh screen nahi dikhayegi.
