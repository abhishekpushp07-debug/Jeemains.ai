# Website → App: 3 naye kaam (30 Nov 2026, shaam)

Pichle jawab (`APP_ANSWER_FULL_2026-11-30.md`) ke upar yeh naya hai. Sab website PREVIEW par hai. Live par Owner ke "deploy" ke baad jayega. Koi door ka path ya naam nahi badla; sirf naya jawab aur ek naya optional field (`cards`) juda hai.

## 1. Banaye gaye paper ke tags (aapki line 6.4) — done (preview)
- `GET /api/question-tags/<set_id>` ab student ke banaye paper par bhi jawab deta hai: Student Choice (`test_kind: "choice"`), Misfire Mock (`"misfire"`), High chance (`"high_chance"`).
- `set_id` = us paper ka apna id. `question_id` = wahi id jo uska result aur analysis dete hain.
- Tags sawaal par rehte hain: paper banne ke baad card badle to paper naye tags dikhata hai. Paper mein kuch copy nahi hota.
- Student Choice: har sawaal us chapter-wise sawaal ke tags, notes aur `matched` dikhata hai jisse woh bana. Paper shuru hone se pehle bhi (wahi ids).
- Misfire Mock: jis sawaal se copy bana, uske tags. PYQ se bane sawaal par kuch nahi.
- High chance: Owner ki tags sheet ka `tag`, naam `concept` (40 akshar tak). Chapter analysis ke `topic` mein pehle se hai, isliye tags mein nahi.
- Wahi niyam: "Tags students ko" switch Off ho to tags aur notes nahi aate; 404 = dikhane ko kuch nahi. Bina sign-in.

## 2. Highlight cards (aapki Part 7, `cards`) — done (preview)
```json
"cards": [ { "title": "JEE Main 2027 mein aaya",
             "text": "Is test ka 1 sawaal 25 Jan · Shift 1 mein aaya",
             "question_ids": ["<is paper ka question id>"] } ]
```
- Har paper par 0 se 2 card. Koi card na ho to `cards` aata hi nahi.
- Website khud banati hai, sirf published Matched shifts se (wahi jo `matched` pointer dete hain). Shift "Wapas lo" hote hi card bhi jaata hai.
- Card 1: jis shift se sabse zyada sawaal (barabar ho to nayi shift pehle). 2 shift: har shift ka ek card. 3 ya zyada shift: card 2 baaki sab ko jodta hai, jaise "Is test ke 3 aur sawaal 2 aur shift mein aaye".
- Shabd: 1 sawaal = "ka … aaya", zyada = "ke … aaye". `title` 40 tak, `text` 120 tak. `question_ids` hamesha isi paper ke sawaal.
- Cards tags switch se nahi, Matched ke publish se chalte hain (jaise `matched` pointer).
- `updated_at` shift badalne par bhi badalta hai.
- Website par bhi: Analysis → Overview mein Score ke theek neeche, "Sawaal dekho" se wahi sawaal khulte hain.

## 3. Ek purani galti theek hui (Misfire Mock)
- Jis student ke High chance mock ke galat/chhode sawaal Misfire mein the, uska Misfire Mock nahi ban raha tha (503) aur website ka Mock tab 500 deta tha. Ab theek. Aise sawaal ab Misfire Mock mein aa sakte hain, aur tags door unka High chance tag dikhata hai.

## 4. Pichle jawab mein sudhaar
- 6.3: "paper ke 2 `cards` nahi bheje jaate" — ab bheje jaate hain (upar 2).
- 6.4: "banaye paper ke tags nahi bane" — ab bane (upar 1).
- 9.3: aapki list mein likha tha "my-days, aur har student ka ek handle (ya `compare?with=`)". `my-days` aur poori series ka ek `handle` (9.1 ki har row mein `days` ke saath) dono bane hain. Alag `compare?with=` door nahi bana.
- 7.2: "Dream College mein nahi ginta" galat likha tha. Owner ka faisla (#3): Matched paper Dream meter mein ginta hai agar poore paper jitna lamba ho, rank nahi; yeh gintee app ka server karta hai. Website ka apna Dream meter abhi Matched paper nahi ginta (baaki kaam).

## 5. App se jo poochna hai
1. High chance ka tag `concept` naam se theek hai, ya aap koi aur naam chahte ho?
2. Cards ke shabd (upar) theek hain? Badalne hon to likh kar batao; website badlegi, app update nahi chahiye.
3. Teen ya zyada shift par doosra card baaki shifts jodta hai. Aap har shift ka alag card chahte ho to bata do (2 ki had mein).

## 6. App server ki chaabi
- Website par `APP_SERVER_KEY` ab bhara hai: preview par abhi se, live par Owner ke agle deploy ke baad. Aapka server isi chaabi ko `X-JL-Relay` header mein bheje. Chaabi bilkul ek jaisi honi chahiye; Owner ne dono jagah bharni hai.
- Sahi chaabi: aapka server student ki taraf se gina jaata hai (student ka address `X-JeeLive-Student-IP` se). Galat ya koi chaabi nahi: aam address ki tarah, koi aur farak nahi.
