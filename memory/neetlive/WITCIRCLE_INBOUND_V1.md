# Witcircle inbound v1: a proposal (Witcircle → NeetLive: Rank, Dream, Mission, Rapid Fire)

Phase 84 (REQ-429–445). NeetLive's side is built and proven against a stand-in.
- Code: `backend/tejas/witcircle_relay.py`.
- Proof: `tests/witcircle_inbound_iso84.py` and `tests/witcircle_inbound_standin.py`; screens: `scripts/neetlive/p84_witcircle_walk.py`.
- The shapes reuse JeeLive's app-server relay replies (rank meta / predict, Dream meter, Mission counts, the Rapid Fire entry; `docs/APP_INTEGRATION.md` §§ 13–16, `tejas/app_connect.py`), re-scaled to NEET (0–720) and keyed by the feed pseudonym.
- **This is a proposal.** Witcircle's team confirms or changes it (PENDING_OWNER, Phase 86).

## Where and how NeetLive calls
- **Address:** `WITCIRCLE_SERVER_URL` (env; not set on the preview). Calls go to `{WITCIRCLE_SERVER_URL}/inbound/v1/neet-ug/{door}`. If the address has a path prefix (for example `https://x/api`), the signed path is the full request path (`/api/inbound/v1/…`). Nothing is ever sent to JeeLive's app server or Tribe: on NeetLive, `app_connect`'s JeeLive address is forced blank.
- **Signature:** the same HMAC-SHA256 and key as feed v1 (`WITCIRCLE_FEED_KEY`).
  - Headers: `X-Feed-Timestamp`, `X-Feed-Nonce`, `X-Feed-Signature`.
  - Signed text: `"{ts}\n{nonce}\n{METHOD}\n{path}\n{sorted url-encoded query}"`.
  - For a POST, the text also ends with `"\n{sha256(body)}"`, and the header `X-Feed-Body-SHA256` carries that hash.
  - Witcircle should check the signature (±5 min, nonce once), as NeetLive does for the feed.
- **Student:** only `student=p_<32 hex>`, the same pseudonym as in feed v1 `results` / `rank`. Never a phone, PIN, name, session or cookie.
- **Speed and failures:** the timeout is 3 s. 5 failures in 60 s open a breaker for 30 s; while it is open, the website answers at once without calling.
  - Any timeout, non-200, malformed reply or rejected signature makes the website show "Abhi jud nahi paaya. Thodi der baad try karein." with Try again. It never signs the student out.

## Doors (Witcircle implements)
| Door | Method | Query / body | Reply (200, JSON) |
|---|---|---|---|
| `rank/meta` | GET | none | `{exam: "neet-ug", year, max: 720, categories[], states[]}` |
| `rank/predict` | POST | `{score: 0..720, category, state}` (no student id) | `{exam, rank {low, expected, high}, note?, colleges[{name, state, quota, course, closing_rank, chance}]}` |
| `dream` | GET | `student=p_…` | `{exam, meter {score: 0..720, max: 720, mocks}, dreams[{college, needed}]}` |
| `mission` | GET | `student=p_…` | `{exam, counts {shared, joined, playing, …: integers}}` |
| `rapid-fire` | GET | `student=p_…` | `{exam, title, play_url: "https://…", live_players?}` |

## What the website does with a reply
- **Allowlist:** only the fields in the table above reach the website. Numbers are kept only below 10⁹ (a phone-like number never passes) and strings are cut at 300 characters.
- **Sanitise:**
  - Drop any `phone / mobile / pin / email / session / token / cookie / user_id`, any other student's name (`student_name / display_name / full_name / first_name / last_name / students / friends / leaderboard / contacts`, and `name` outside a college row), and any string with a phone number.
  - Drop rows whose `exam` is not NEET, and rows naming JEE / IIT / JoSAA / BITSAT / COMEDK / NIT / IIIT / Maths.
- **Shape check:** the table above; Dream must be on 0–720. A failed check becomes the calm 503.

## NeetLive's own doors (website)
- `GET /api/witcircle/status` returns `{rank, rapid_fire}`, the owner's switches. Off = the entry is hidden from navigation and Home.
- Public: `GET /api/witcircle/rank/meta` and `POST /api/witcircle/rank/predict`. These are limited to 30 a minute per address; above that the answer is a calm 429.
- Signed in: `GET /api/witcircle/dream`, `/mission` and `/rapid-fire`.
- Off, no address or no key: 503 `{off: true, message}`. A failure: 503 `{retry: true, message}`.
- The direct addresses `/rank` and `/rapid-fire` show a calm shell; `/rank` is titled "NEET rank & college predictor".
- **Owner:** `PUT /api/admin/witcircle-relays {rank?, rapid_fire?}`. Both default Off. Turning one On without the address and the key is refused with 409. Every press is audited. Students get 403.
- **Super Admin › Witcircle feed** also shows the Rank and Rapid Fire switches, "Server: set / not set", relay errors (24 h) and the breaker state.
- **Log:** `tejas_relay_log` (7 days) holds the door, reason and ms only.
