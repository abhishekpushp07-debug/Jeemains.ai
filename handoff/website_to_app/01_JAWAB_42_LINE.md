# Website → App: Work List ki 42 line ka aaj ka jawab (30 Nov 2026, raat)

Yeh `memory/APP_ANSWER_FULL_2026-11-30.md` ki jagah leta hai. Website ke code aur website preview se likha hai. Isme koi number, PIN ya chaabi nahi.

## Pehle yeh baatein
1. **Naya kaam sirf website PREVIEW par hai.** Live `jeelive.ai` par 28 Nov tak ka kaam hai. Baaki Owner ke "deploy" ke baad.
2. **Website preview:** `https://jee-mock-tests-9--2smdd7gg.preview.emergentagent.com` (saare doors `/api/...`).
3. Har jawab `{data, error, meta}` mein, errors bhi. Kisi purane door ka path nahi badla.
4. Naye doors Owner ke switch se khulte hain; sab switch abhi Off. Off ho to door khaali ya 404 deta hai, yeh galti nahi.
5. Preview mein abhi: AITS ke 25 mock, Matched mein koi shift published nahi, 2027 Jan Attempt mein koi paper nahi, High chance mein 0 sawaal.
6. Preview ka data live par khud nahi jaata. Owner ko live par bhi data daalna hoga.
7. **App server ki chaabi (`X-JL-Relay`):** website par naam `APP_SERVER_KEY` (24+ akshar). Preview par bhari hai; live par Owner ke agle deploy ke baad. Sahi chaabi: student ka address `X-JeeLive-Student-IP` se gina jaata hai. Galat / koi nahi: aam address ki tarah.

"done (preview)" = website preview par bana aur jaancha gaya.

## 1. Account aur students
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 1.1 Account delete | done (preview) | `POST /api/me/account/delete`, body `{"pin": "…"}`. 200 → `{ok, deleted: true, purge_after, days: 30, message}`. Galat PIN 403, 10 galat → 429, chalta timed test 409. Web link `/delete-account`. **Naya:** Owner "Store review account" lagayein to us account par wahi 200 aur sign out, par account kabhi nahi mitta (store reviewers ke liye). |
| 1.2 TEST students | done (preview) | Owner Super Admin › Students › "Test account lagao". TEST account leaderboards, series, class ginti, rank mein nahi. |
| 1.3 Meri details | done (preview) | `GET` / `PUT /api/profile/rank-details`: `{rank_details, at}`. |
| 1.4 Load | jawab | Sign-in / sign-up / Forgot PIN: ek address se 15 min mein 60; ek number par 5. Galat PIN: number par 10, address par 100. 1 lakh ka load test Owner ki "haan" ke baad hi. |
| 1.5 `display_name` | done (live) | — |

## 2. Chapter-wise
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 2.1 Samay | done (preview) | `rules.minutes = min(180, ceil(P×2.4 + C×1.6 + M×3.2))`. |
| 2.2 150 naye sawaal | machine done, sawaal abhi nahi aaye | "Organic Mix 1 / 2 / 3", 50-50, `test_kind: "chapter"`. |
| 2.3 `class_level` | done (preview) | Catalogue ki har chapter row par `11`, `12` ya `null`. **Naya:** website par bhi "Sab · Class 11 · Class 12" tabs. |
| 2.4 100 row | done (live) | — |

## 3. Student Choice
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 3.1 Random | done (preview) | `shuffle: true` sirf switch On par; `mode: "shuffle"`. |
| 3.2 Zyada ×2 | done (preview) | `shuffle_more`. |
| 3.3 Pakki ginti | done (preview) | `shuffle_exact`, `exact`. |
| 3.4 Naye pehle | done (preview) | — |
| 3.5 Doors A, B, C | done (live) | **Naya (Owner, 30 Nov):** roz ki koi had nahi (`daily_limit: null`, `made_today` ginti chalti hai), aur paper ka time 180 minute tak (subject wala niyam). Sirf bhaagta client 100 paper / din par 429. |

## 4. Misfire Mock
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 4.1 (a) | done (preview) | 409 ke waakya mein "Misfire ke Mock tab mein dekho". |
| 4.1 (b) | jawab | Ek database mein `user.id` kabhi nahi badalta. 28 Nov se pehle ke account naye live database mein nahi. |
| — | done (preview) | Mock ka time ab 180 minute tak (subject wala niyam). **Roz 5 Mock waise hi** (alag ginti). |

## 5. High chance (JEE Main)
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 5.1 Door 1 | done (preview) | `GET /api/high-chance/bank?exam=jee-main`. `open: true` sirf switch On aur count > 0. |
| 5.2 Door 2 | done (preview) | 50 ek page, answer / solution nahi. |
| 5.3 Door 3 | done (preview) | `POST /api/high-chance/papers`, 180 tak. **Naya:** roz ki koi had nahi. |
| 5.4 Super Admin | done (preview) | Abhi 0 sawaal. |

## 6. Chaar level aur tags
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 6.1 `level` | done (preview) | `questions[].level`: `easy` / `medium` / `hard` / `extreme`. **Naya:** PYQ / BITSAT par bina level sawaal ko website `medium` bhejti hai (`difficulty_source: "none"`). Dekho `02_TAGS_LEVEL_FORMAT.md`. |
| 6.2 Chapter ek naam se | done (preview) | `questions[].topic`. |
| 6.3 Tags ka door | done (preview) | `GET /api/question-tags/<set_id>`; `cards` bhi (2 tak). |
| 6.4 Baad ki pipeline | done (preview) | Banaye paper (Student Choice, Misfire, High chance) ke tags apne `set_id` par: **ab bane**. |

## 7. Matched
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 7.1 Do public door | done (preview) | `GET /api/matched`, `GET /api/matched/<shift id>`. |
| 7.2 Har shift ka paper | done (preview) | `test_kind: "matched"`, rank nahi. **Sudhaar:** poore paper jitna lamba Matched paper Dream College meter mein ginta hai (website par bhi ab), chhota nahi. |
| 7.3 Super Admin | done (preview) | — |
| 7.4 Machine | done (preview) | Asli AI jaanch abhi nahi chali (paid; Owner ki haan ke baad). |
| 7.5 Mocks list | done (preview) | — |

## 8. 2027 Jan Attempt
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 8.1 Shift papers | done (preview) | `GET /api/shift-papers`; abhi `papers: []`. Level sheet ka namuna `excel_namune/Shift_level_namuna.xlsx`. |

## 9. All India Test Series
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 9.1 Poori series leaderboard | done (preview) | `GET /api/series/all-india-jee/leaderboard`, har row mein `handle`. |
| 9.2 AITS analysis | done (preview) | — |
| 9.3 Din-ba-din / dost | **done (preview)** | `my-days` waise hi. **Naya:** `GET /api/series/all-india-jee/compare?with=<handle>` (`03_OWNER_FAISLE_30NOV.md` mein poora). |

## 10. My Tests
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 10.1 `kind=` | done (preview) | — |
| 10.2 `per_page=100` | done (preview) | — |
| 10.3 `version` | jawab: nahi | Badla result `score_version` se. |
| 10.4 `test_kind` | done (live) | — |

## 11. PYQ pictures
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 11.1 | done (preview) | Khaali hissa = 503 + `Retry-After`. Link student ki id se nahi bante. |

## 12. Rank
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 12.1 Website ka Rank page | live hona chahiye (28 Nov) | App TEST account se ek baar dekh le. |
| 12.2 Advanced, WBJEE | website ki taraf done | App ka address website par `https://jeelive-mobile.emergent.host/api`. **Kya yahi published app hai?** Abhi `meta` 404, tile chhupa. |

## 13. Website ke apne page
| Line | Haal | Kya jaanna hai |
| --- | --- | --- |
| 13.1 Rang | Owner ka faisla baaki | — |
| 13.2 Rapid Fire button | live hona chahiye (28 Nov) | — |
| 13.3 | 2.1 aur 9.1 ke saath | — |

## Dhaanche ke farak (aapki list se)
1. 6.3 `tags` naam wali cheezein `{topic, subtopic, concept, type, skill, source}` hain, list nahi. `cards` ab aate hain.
2. 5.1: 404 sirf galat exam par; kuch taiyaar na ho to 200 aur `open: false`.
3. 6.1: card wale paper par `difficulty_source: "card"`; PYQ ke Medium par `"none"`.
4. 8.1: list ki key `papers`, upar `tile`.

## App se kya chahiye
1. `https://jeelive-mobile.emergent.host/api` aapka published app server hai? (12.2)
2. Store review ke account B, C: Owner website par nishaan lagayenge; aapki taraf kuch nahi badalna.
3. Tags switch saath On karne ka din: Owner tay karenge.
4. Padhne wali jaanch ke baad aapki table (kaunsa door sahi, kaunsa nahi), line number ke saath.
