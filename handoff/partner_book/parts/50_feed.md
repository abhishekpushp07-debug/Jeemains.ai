# Part 5 — The live data feed and the data package

The new app's server reads JEELIVE's Rapid Fire and Rank data from JEELIVE's server, **server to server and read only**, with the new app's own **feed key**. Contract: `{{FEED_CONTRACT}}`. Every JSON answer of a door that worked carries `contract_version` and `generated_at_utc`; an error answer is `{"detail": "…"}` with its status, and the file door sends the bytes themselves (with `X-Content-SHA256` and `X-Item-Version`). Every answer has `Cache-Control: no-store`.

## 5.1 The doors

| Door | What it gives |
| --- | --- |
| `GET /api/partner/v1/feed/versions` | Every dataset's version, item count, retired count, set hash and the time it changed |
| `GET /api/partner/v1/feed/{dataset}/changes?since=N[&version=V][&after=…][&limit=…]` | What was added, changed or retired after version N, in pages (default 500, at most 1000) |
| `GET /api/partner/v1/feed/{dataset}/file?id=…` | The bytes of a file item (a Rank file, a picture, a sound, a font) or of a large JSON item |
| `GET /api/partner/v1/feed/log?limit=…` | The change log people can read: dataset, version, time, added / changed / retired |
| `POST /api/partner/v1/feed/applied` `{"dataset", "version"}` | "We applied version N." The owner's page shows it. A lower number than before is taken as said (the new app restored an older copy) |
| `POST /api/partner/v1/feed/failed` `{"dataset", "version", "message"}` | "We could not apply version N" (up to 500 characters, no student data). The owner's page shows it |

Every door needs `Authorization: Bearer <feed key>`. Without the right key: **401**. While the owner has the feed switched off: **503** on every door, no scan runs by itself and **no message is sent**; only the owner's "Send now" and a package build bring the snapshot up to date meanwhile. An unknown dataset: **404**. `POST /applied` with a version JEELIVE has not made yet: **409**. A body that does not fit (an unknown field, a message over 500 characters): **422**.

## 5.2 The six datasets

{{DATASET_TABLE}}

- An item has an `id`, a `state` (`live` or `retired`), a `kind` (`json` or `file`), a `hash` (SHA-256 of its bytes; for JSON, of its canonical form: keys sorted, no spaces, UTF-8), a `size` and the `version` it last changed in.
- A JSON item up to 256 KB comes inline as `data`; a bigger one, and every file, comes as a `file` link to the file door.
- **A card** (`rf_cards`): `id`, `exam`, `subject`, `chapter`, `topic`, `prompt`, `options` (a list), `answer` (the 0-based position in `options`), `explain`, `formula`, `diagram` (numbers the app draws from, or nothing), and the other fields of Appendix D.2. Its id is stable for ever.
- **A day** (`rf_daily`): id `<exam>:<YYYY-MM-DD>`; the cards of that day in order (`card_ids`).
- **A table** (`rf_rules`): one item per table, id = the table's name (`store`, `gem_store`, `avatars`, `quests`, `badges`, `diamond_milestones`, `rush_tiers`, `cups`, `leagues`, `duels`, `daily`, `rooms`, `gangs`, `squads`, `social`, `bot_names`, `free_entry`).
- **A file** (`rank_tables`, `assets`): id = its path (`rank_data/…`, `app/…` = JEELIVE's `frontend/assets/…`, `rf_art/…`).

## 5.3 How a change reaches the new app

1. While the feed is on, JEELIVE's server compares every dataset with its last snapshot **every 4 minutes** (one server copy at a time, and one scan of a dataset at a time: the loop, "Send now" and a package build never write the same dataset together). So **an edit by the owner, a new question, a new cut-off or a new picture is seen within about 5 minutes.**
2. Any difference raises that dataset's **version by one** and keeps each changed item as it is now, so a version is one consistent snapshot. A log line is written.
3. A signed **"data changed" message** goes to the new app's address (5.6), repeated until their server answers 2xx, **for up to 24 hours**.
4. **The new app also asks `/versions` every 15 minutes**, so a lost message costs at most 15 minutes.

## 5.4 Nothing is ever deleted

An item that went away at the source, or a card marked retired, **stays in the feed with `state: "retired"`** in a new version. The new app keeps it too, marked: a retired card is never dealt again, but an old result that points to it still shows it.

## 5.5 Applying a version: all of it or nothing

The new app's server applies a version like this, for each dataset whose `/versions` number is higher than the one it applied:

1. Read `/changes?since=<applied>&version=<the new version>` page after page (follow `next_after` with `&after=`). If JEELIVE answers **409** ("Version V has moved on…"), a newer version was written meanwhile: start again from the same `since`. If it answers **503** with `Retry-After`, a version is being written: wait that long.
2. Fetch every `file` link. Check each item's bytes against its `hash` (the file door also sends `X-Content-SHA256` and `X-Item-Version`; a 409 there means the file changed since: read `/changes` again).
3. Write everything into a **new copy** of the dataset, beside the one students use. Only when every item is in and every hash matched, switch students to the new copy in one step.
4. Then `POST /applied` with the dataset and version. If anything failed, keep the old copy, `POST /failed` with a short message, and try again later.

## 5.6 The "data changed" message

JEELIVE's server sends `POST <the new app's address>` (https only):

- Headers: `Content-Type: application/json`, `User-Agent: JEELIVE-Partner-Feed/1`, `X-JEELIVE-Delivery: <delivery id>`, `X-JEELIVE-Signature: t=<unix seconds>,v1=<hex>`.
- **The same message can arrive twice** (for example when your 200 reached JEELIVE too late and it tried again). Keep the `X-JEELIVE-Delivery` ids you have answered and answer 200 again, without applying anything twice. Applying a version you already have changes nothing anyway (5.5).
- Body: `{"contract_version", "event": "data.changed", "delivery_id", "dataset", "version", "changed_at"}`.
- **Check it:** `v1` must equal HMAC-SHA256 of `"<t>." + the body's exact bytes`, keyed with the **message secret**; refuse a `t` more than 5 minutes from your clock; treat a `delivery_id` seen before as done. The example in `examples/feed_examples.json` is signed with a made-up secret so that a check can be tested.
- **Answer 2xx at once** and apply in the background (5.5). Any other answer, or none in 10 seconds, is tried again after 1, 2, 5, 10 and 30 minutes, then every hour, until 24 hours have passed. A newer version of the same dataset replaces a message still waiting.

## 5.7 Changes to the contract

- Today's contract is `{{FEED_CONTRACT}}`. Fields may be **added** to it at any time; a reader ignores fields it does not know.
- A change that would break a reader (a field renamed or removed, a meaning changed) comes as a **new contract version** beside the old one, and **both run for 30 days**, announced in the change log and to the new team before the start.

## 5.8 What the owner sees and does

The "Partner app" page (`/api/owner/partner`, JEELIVE's owner sign-in):

- For every dataset: JEELIVE's version and the version the new app applied, when each changed, the messages sent, confirmed, waiting and given up, and the last errors from either side. **A warning shows when the new app is behind by more than 1 hour**, counted from the oldest version it has not applied.
- "Send now" (a scan and the messages at once); the feed switch; the new app's message address; **"Make a new partner key"** (the feed key) and **"Make a new signing secret"** (the message secret), each shown once. The old feed key keeps working for 24 hours, so the new app's server can switch without a break; a new signing secret signs every message from that moment. None of it needs a new build of either app.

## 5.9 The data package

`JEELIVE_Partner_Package.zip`, built by the owner from the live data on the "Partner app" page and handed over by a 7-day link. The build first brings the feed's snapshot up to date, then writes it, so **the package is exactly version N of every dataset** and the new app's server continues the feed from there (`manifest.json` → `datasets.<name>.feed_version`).

| In the ZIP | What it is |
| --- | --- |
| `README.md` | What is where, and how to check the copy |
| `manifest.json` | Every dataset (feed version, items, retired, set hash) and every file (path, bytes, sha256) |
| `SHA256SUMS` | The same checksums: `sha256sum -c SHA256SUMS` must say OK on every line |
| `data/rf_cards.json`, `.csv` | Every card, JEE and NEET, retired ones too, marked |
| `data/rf_daily.json`, `.csv` | All India Rapid's days |
| `data/rf_chapters/*.json` | The chapter lists |
| `data/rf_rules/*.json` (lists also `.csv`) | Every Rapid Fire table |
| `data/rank/*` | Every Rank file as it is, and `<file>__<table>.csv` for each table inside |
| `assets/app/…`, `assets/rf_art/…` | Every picture, sound and font |

The CSV files start with a byte-order mark, so a spreadsheet reads Hindi and symbols right. **Never in the package or the feed:** any student's data (names, phones, scores, contacts), keys or passwords.
