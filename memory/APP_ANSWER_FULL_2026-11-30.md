# Website → App: poora jawab (30 Nov 2026, 15:10 UTC)

Aapki Work List (13 features, 42 lines, 1.1 se 13.3) ki har line ka jawab. Yeh website ke code aur website preview se padh kar likha hai, andaaze se nahi. Isme koi number, PIN ya key nahi hai.

## Part 1: pehle yeh 7 baatein

1. **Naya kaam sirf website PREVIEW par hai.** Live jeelive.ai par 28 Nov tak ka kaam hai. Baaki live tab jayega jab Owner "deploy" kahenge.
2. **Website preview:** `https://jee-mock-tests-9--2smdd7gg.preview.emergentagent.com`. Saare doors isi ke aage `/api/...` par hain. Step 3 ke card mein yahi link daalna.
3. **Har jawab `{data, error, meta}` lifafe mein aata hai, errors bhi.** Aapki list ke kisi door ka path nahi badla. Jahan dhaanche mein chhota farak hai, woh Part 3 mein likha hai.
4. **Naye doors Owner ke switch se khulte hain, aur abhi sab switch Off hain.** Switch Off ho to door khaali ya 404 dega, yeh galti nahi hai. Poori list Part 4 mein hai.
5. **Preview mein abhi data:** AITS ke 25 mock aaye hain (23 scheduled). Matched mein koi shift published nahi hai (`GET /api/matched` → `shifts: []`, `mocks: []`). 2027 Jan Attempt mein koi paper nahi hai (`papers: []`). High chance mein 0 sawaal hain. Isliye padhne ki jaanch mein abhi khaali jawab aayenge.
6. **Preview ka data live par khud nahi jaata.** Deploy sirf code le jaata hai. Owner ko AITS, BITSAT, Excel cards aur High chance ke sawaal live par bhi daalne honge.
7. **App server ki pehchaan (`X-JL-Relay`):** website par iska naam `APP_SERVER_KEY` hai, kam se kam 24 akshar. **Yeh abhi website par set nahi hai, na preview par, na live par.** Owner dono taraf ek hi secret bharenge. Tab tak app ka server bhi aam address ki tarah gina jayega.

## Part 2: har line ka haal

"done (preview)" = website preview par bana aur jaancha gaya, live par deploy ke baad aayega.

### 1. Account aur students
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 1.1 Account delete | done (preview, 30 Nov) | `POST /api/me/account/delete`, student ki apni session, body sirf `{"pin": "1234"}`. 200 → `{ok, deleted: true, purge_after, days: 30, message}`. Galat PIN 403, 10 galat → 429. Chalta hua timed test 409. Web link (bina sign-in): `/delete-account`. Ek hi kadam. |
| 1.2 TEST students | done (preview, 30 Nov) | Owner Super Admin › Students mein "Test account lagao". TEST account din ke leaderboard, poori series, series rank, class ke average/percentile, rank aur CEO ginti mein nahi aata. Use khud ko sab dikhta hai. App ke live TEST accounts par Owner deploy ke baad nishaan lagayenge. |
| 1.3 Meri details | done (preview) | `GET` aur `PUT /api/profile/rank-details`, aapke dhaanche ke mutabiq: `{rank_details, at}`. Naya `at` jeetta hai. `null` + `at` = hata diya. |
| 1.4 Load | jawab | Sign-in / sign-up / Forgot PIN: ek address se 15 minute mein 60. Ek number par har kaam 15 minute mein 5. Galat PIN: ek number par 10, ek address par 100, phir 15 minute ruko. `X-Forwarded-For`: Cloudflare ke theek baayein wala hop student maana jaata hai. `X-JL-Relay` aane par app server ka apna address kabhi nahi gina jata. Student ka address `X-JeeLive-Student-IP` se. 1 lakh par load abhi nahi napa. Load test Owner ki "haan" ke baad hi. |
| 1.5 `display_name` | done (live) | — |

### 2. Chapter-wise
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 2.1 Samay | done (preview, 28 Nov) | `rules.minutes` = sawaal × (Physics 2.4, Chemistry 1.6, Maths 3.2), upar round, 180 tak. Chalta attempt apna deadline rakhta hai. |
| 2.2 150 naye sawaal | machine done (preview), sawaal abhi nahi aaye | Teen paper "Organic Mix 1", "Organic Mix 2", "Organic Mix 3", 50-50 sawaal, `test_kind: "chapter"`. Har sawaal apne asli chapter ke naam (`topic`) se gina jata hai. Owner ne abhi asli PDF nahi daali. |
| 2.3 `class_level` | done (preview) | Aapki list ke mutabiq. JEE Main ki chapter-wise list ki har row par (`GET /api/exam-navigation/jee-main/catalogue`, chapter wali list): `11`, `12` ya `null`. Owner Super Admin se badal sakte hain. Badalne se pehle aapko batayenge. |
| 2.4 100 row | done (live) | — |

### 3. Student Choice
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 3.1 Random sawaal | done (preview, 29 Nov) | Door A par `shuffle: true` sirf jab Owner ka switch On ho. Door C `mode: "shuffle"` usi server par chalta hai. |
| 3.2 Zyada ×2 | done (preview) | `shuffle_more: true` sirf jab Random aur Zyada dono On hon. Wazan 2, ek-ek sawaal bina wapas rakhe, sirf subject ke andar. "Naye pehle" iske upar jeetta hai. 2,000 paper ki ginti neeche hai. |
| 3.3 Chapter ki pakki ginti | done (preview) | `shuffle_exact: true` sirf jab Random aur yeh switch On hon. `exact` aapke 422 waakyon ke saath. |
| 3.4 Naye pehle | done (preview) | "Naya" = Student Choice ka shuru kiya paper jisme yeh sawaal nahi tha. Kam pade to purane, sabse pehle dekhe gaye pehle. Paper kabhi mana nahi hota. |
| 3.5 Doors A, B, C | done (live) | — |

**3.2 ki 2,000 paper ki ginti** (Physics, random hissa 10, chapter A mein 40 aur B mein 60 sawaal):

| Case | A se average (asli) | Umeed | Pehle draw mein A (asli) | Umeed |
| --- | --- | --- | --- | --- |
| kuch marked nahi | 3.967 | 4.0 | 0.405 | 0.4 |
| A "Zyada" | 5.624 | 5.631 | 0.555 | 0.571 |
| B "Zyada" | 2.546 | 2.556 | 0.235 | 0.25 |
| dono marked | 4.027 | 4.0 | 0.413 | 0.4 |

### 4. Misfire Mock
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 4.1 (a) | done (preview) | 409 ke waakya mein "Misfire ke Mock tab mein dekho". |
| 4.1 (b) | jawab | Jis database mein student hai, usme uska `user.id` kabhi nahi badalta. Owner ke mutabiq live 28 Nov wale naye database par hai, aur Owner ne usme data shuru se daala. Isliye 28 Nov se pehle ke account us database mein nahi hain. Aise student dobara sign-up karenge to naya `id` milega. Website ka yeh project live database ko seedha nahi padh sakta, isliye yeh baat Owner ki jaankari par hai. |

### 5. High chance (JEE Main)
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 5.1 Door 1 | done (preview) | `GET /api/high-chance/bank?exam=jee-main`, signed in. `subjects` mein Physics, Chemistry, Mathematics, har ek `{open, count}`, saath mein `max_questions` aur `minutes_per_question`. `open: true` tabhi jab Owner ka switch On ho **aur** count 0 se zyada ho. |
| 5.2 Door 2 | done (preview) | `GET /api/high-chance/subjects/<Subject>/questions?page=1`. 50 ek page, options, answer aur solution kabhi nahi. Pictures `https`, bina sign-in khulti hain, link 24 se 48 ghante chalta hai. |
| 5.3 Door 3 | done (preview) | `POST /api/high-chance/papers`, `random` (`counts`) ya `pick` (`subject` + `question_ids`). Wahi `request_key` = wahi paper. `test_kind: "high_chance"`, +4 / −1 / 0, `min(180, ceil(P×2.4 + C×1.6 + M×3.2))`, naye pehle, leaderboard nahi, sirf usi student ka. |
| 5.4 Super Admin | done (preview) | Har subject: PDF upload, "List mein jodo", kram, hatao/wapas, tags ki Excel (dry run → Lagao), "khula" switch. **Abhi 0 sawaal.** |

### 6. Chaar level aur tags
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 6.1 `level` | done (preview, 30 Nov) | `questions[].level` (`easy` / `medium` / `hard` / `extreme`) har sawaal par ya kisi par nahi. `compare.by_level`. Purani keys waise hi (Extremely hard `tough` mein). Card wale paper (AITS, chapter-wise) par jab Owner ka switch On ho: `copy.levels` "Medium" / "Hard". |
| 6.2 Chapter ek naam se | done (preview) | `questions[].topic` analysis aur result dono mein, bina number ("Redox Reactions"). PYQ: `has_chapters: false`. Chapter ya level badle to saved analysis khud dobara banta hai. |
| 6.3 Tags ka door | done (preview) | `GET /api/question-tags/<set_id>`, bina sign-in. 404 = tags nahi. Dhaancha Part 3 mein. Sirf jab Owner ka "Tags students ko" switch On ho. Rank wale paper ke tags result release ke baad. |
| 6.4 Baad ki pipeline | aadha done (preview) | Chapter-wise ke level cards se: done. Hamare sawaal se JEE Main sawaal tak pointer: done (tags door ka `matched`). Door B par kabhi tags nahi: done. **Banaye gaye paper (Student Choice) ke tags apne `set_id` par: nahi bana**, aise paper par tags door 404 deta hai. |

### 7. Matched
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 7.1 Do public door | done (preview) | `GET /api/matched` hamesha 200: `{shifts, mocks, card}`. Har shift row: `id`, `updated_at`, `asked`, `matched`, `paper_id`, `subjects`. `GET /api/matched/<shift id>`: 404 jab published na ho. `items` mein `n`, `subject`, `chapter`, `jee`, `ours` (`source`, `tag`, `question_id`). Bina sign-in. Kabhi delete nahi hota, sirf "Wapas lo". |
| 7.2 Har shift ka paper | done (preview) | `test_kind: "matched"`, +4 / −1 / 0, subject ke niyam se minute, rank nahi, Dream College mein nahi ginta. Har `ours` mein us paper ka `question_id`. |
| 7.3 Super Admin Matched | done (preview) | Publish / Wapas lo, Home card auto / on / off, publish se pehle jaanch. |
| 7.4 Machine | done (preview) | Excel cards (3,750) aur Owner ki review. **Asli AI wali jaanch abhi nahi chali** (paid; Owner ki haan ke baad). Rehearsal 21 Jan 2026 Shift 1 se hogi. |
| 7.5 Mocks list | done (preview) | Har mock: `id`, `number`, `title`, `paper_id`, `shifts`, `counts`, `question_ids`, `minutes`, `updated_at`. Har subject 25 tak, kul 75 tak, ek sawaal ek hi mock mein. |

### 8. 2027 Jan Attempt
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 8.1 Shift papers | done (preview) | `GET /api/shift-papers`, bina sign-in bhi. Upar `tile` aur `papers` list. Signed in ho to har row par `attempt`, `latest_result_id`, `attempt_count`, `first`. `levels` sirf jab Owner ka switch On ho. Abhi `papers: []`. |

### 9. All India Test Series
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 9.1 Poori series leaderboard | done (preview, 30 Nov) | `GET /api/series/all-india-jee/leaderboard` aur `?q=`. Din wale jaisa lifafa, saath mein `days_counted`, `maximum`, har row mein `days`, poori series ka ek `handle`. TEST account bahar. |
| 9.2 AITS analysis | done (preview, 30 Nov) | Chapter aur level card se. Analysis saved rehta hai, class ke number background mein bante hain. |
| 9.3 Din-ba-din / dost | aadha | `GET /api/series/all-india-jee/my-days`: done (preview). **Dost se compare: nahi bana.** |

### 10. My Tests
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 10.1 `kind=` | done (preview) | `GET /api/my/tests?kind=...` |
| 10.2 `per_page=100` | done (preview) | 100 tak. Bina `per_page` wahi 12. |
| 10.3 `version` | jawab: nahi | Row ka `version` us paper ka version hai jis par attempt shuru hua. Result badle to yeh nahi badalta. Badla hua result alag `score_version` se aata hai (asli = `original`). |
| 10.4 `test_kind` | done (live) | — |

### 11. PYQ pictures
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 11.1 | done (preview) | Khaali hissa = 503 + `Retry-After`, kabhi khaali 200 nahi, cache nahi. `Access-Control-Expose-Headers: Retry-After`: done. **Pushti:** link student ki id se nahi bante. Ek din aur ek halat mein har student ke liye ek jaise hain. Website ke result page bhi yahi routes use karte hain. |

### 12. Rank
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 12.1 Website ka Rank page | live hona chahiye (28 Nov deploy se) | Is kaam mein website ne live ko dobara nahi kholaa. App side TEST account se ek baar dekh le. Preview par "Cut off" ki PDF WhatsApp par bhejne wala button naya hai. |
| 12.2 Advanced, WBJEE | website ki taraf done (preview) | Website aapke routes `/api/rank/x/adv/...` aur `/api/rank/x/wb/...` (`meta`, `estimate`, `predict`, `college`, `branch`, `compare`) apne connector se bulati hai. App ka address website par pehle se bhara hai: `https://jeelive-mobile.emergent.host/api`, preview aur live dono jagah. **Kya yahi aapka published app hai? Haan ya na batao.** Aaj woh `meta` par 404 deta hai, isliye website par tile chhupa hai. Aapke Publish ke baad tile apne aap dikhega, "estimate, guarantee nahi" aur sources ke saath. |

### 13. Website ke apne page
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 13.1 Rang ke farq | Owner ka faisla baaki | Tab tak kuch nahi badla. |
| 13.2 Rapid Fire button | live hona chahiye (28 Nov deploy se) | Button Google Play kholta hai. Live par dobara nahi kholaa. |
| 13.3 | 2.1 aur 9.1 ke saath | — |

## Part 3: dhaanche mein chhote farak (aapki list se)

1. **6.3 `tags`** list nahi, naam wali cheezein hain: `{topic, subtopic, concept, type, skill, source}`. Har ek 40 akshar tak, khaali wali nahi bheji jaati. `notes`: 3 tak (Trap, Shortcut, Nirnayak kadam), `{title, text}`, text 600 akshar tak. `matched`: 2 tak, `{shift, n, tag}`. Upar `updated_at`. **Paper ke 2 `cards` nahi bheje jaate.** Chahiye to likh kar batao.
2. **5.1 "404 = kuch taiyaar nahi"**: website 404 sirf galat exam par deti hai. Kuch taiyaar na ho to 200 aata hai aur teeno subject `open: false`. Door 1 signed in maangta hai.
3. **6.1 `difficulty_source`**: card wale paper par `"card"`, aapke `"paper"` ki jagah. Baaki dhaancha wahi.
4. **8.1** list ki key `papers` hai, aur upar `tile` aata hai.

Koi bhi door badalne se pehle website likh kar batayegi.

## Part 4: Owner ke switch (sab abhi Off)

| Switch | Kahan | Off ho to door |
| --- | --- | --- |
| Random sawaal, Zyada ×2, Pakki ginti | Super Admin › Student Choice | door A par `shuffle` / `shuffle_more` / `shuffle_exact` nahi |
| Level aur Tags: AITS, Chapter-wise, High chance, 2027 Jan Attempt | Super Admin › Level aur Tags | `level` / `copy.levels` / `levels` nahi |
| "Tags students ko" | Super Admin › Level aur Tags | `GET /api/question-tags/...` 404 (Matched paper ke `matched` pointer chhod kar) |
| High chance: har subject ka "khula" | Super Admin › High chance | `open: false` |
| Matched: har shift ka Publish, Home card | Super Admin › Matched | `shifts: []` |

## Part 5: list ke baad bane naye kaam (app ko pata hona chahiye)

1. **BITSAT 20 mock (har ek 142 sawaal):** PDF padhne wali machine theek hui hai. Papers mein wahi bonus dhaancha hai jo aaj ke BITSAT papers mein hai (130 ke baad 12 extra), koi naya field nahi. Owner "Dobara padho" dabayenge, phir Live karenge.
2. **Picture badlo (Owner):** Live paper par sawaal, kisi bhi option ya solution ki picture badli ja sakti hai, aur "Machine wala wapas" bhi hai. Picture badle to us sawaal ka `asset_revision` aur ETag badalta hai, 23 Nov wale note ke niyam se. App ka cache niyam waise hi chalega.
3. **AITS solution theek hue:** 25 mock mein 75 solution sahi page se jude. Owner ke "Dobara padho" ke baad.
4. **Badle hue sawaal:** jis AITS sawaal ki jagah naya sawaal aaya (150 Chemistry), us par purana card nahi lagta. Jab tak Owner nayi sheet na daale, uska level `medium` rehta hai aur tags nahi hote. Dhaancha nahi badla.
5. **Misfire:** `GET /api/my/misfire?kind=` aur `kinds` ginti.

## Part 6: app se kya chahiye

1. Kya `https://jeelive-mobile.emergent.host/api` aapka published app server hai? (12.2)
2. Part 3 ke 4 farak theek hain, ya website badle? Likh kar batao.
3. `X-JL-Relay` secret: Owner dono taraf bharenge. Website par naam `APP_SERVER_KEY`.
4. Preview aur live ke TEST accounts ke number: Owner private mein denge, file mein nahi.
5. Padhne wali jaanch ke baad aapki table (kaunsa door sahi, kaunsa nahi), line number ke saath.
