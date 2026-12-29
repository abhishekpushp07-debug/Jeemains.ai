"""Phase 60: the Wit Cards figure + content engine, shared parts.
- harvest cache (Mongo `wc_harvest`): every source fetch and every AI answer is stored by a hash of its request, so a
  re-run of a chapter makes 0 new source fetches and 0 new AI calls for unchanged cards (REQ-1263);
- polite fetching: robots.txt per host, 1 request / s per host, a named User-Agent; a refusal (robots, 403, TLS,
  timeout) is recorded in `wc_refusals` and the site is skipped, never bypassed (REQ-1256);
- the spend ledger (Mongo `wc_spend`): every AI $ (text, check, vision, image); the run stops at the pilot cap, and
  the global $100 figure cap (vision + images, all chapters) is enforced (REQ-1264);
- figure storage in Emergent Object Storage under `witcards/figures/` (REQ-1265)."""
import asyncio
import concurrent.futures
import hashlib
import json
import os
import time
import urllib.robotparser
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse

import re
import requests
from pymongo import MongoClient

from core.config import DB_NAME, MONGO_URL
from features.colleges import storage as _st

# Phase 61 (CTO-approved): ncert.nic.in sends its leaf + YE1 but not "ISRG Root YE" (cross-signed by ISRG Root X2, which is in
# certifi). certs/ncert_trust.pem = certifi + that cross-signed cert, fetched from the issuer's official AIA URL
# http://ye.i.lencr.org/ (sha256 0F:C0:90:1C:...:85:F0). Verification stays full; used for ncert.nic.in only.
TRUST = {"ncert.nic.in": os.path.join(os.path.dirname(__file__), "certs", "ncert_trust.pem")}


def _verify(url: str):
    return TRUST.get(urlparse(url).netloc, True)


UA = "WitCardsFigureBot/1.0 (educational app; respects robots.txt; figures@witcards.app)"
FIG_PREFIX = "witcards/figures/"
GLOBAL_FIGURE_CAP = float(os.environ.get("WC_FIGURE_CAP_USD", "100"))  # owner: $100 for all figures, all chapters
FIGURE_KINDS = ("vision", "image")
AI_IMAGE_SINCE, AI_IMAGE_CAP = "2026-12-17T22:00:00", 0.50  # owner (17 Dec): AI images last, hard cap $0.50 total
# $ per token (list prices; a conservative guess where a list price is not published) and a flat $ per image
PRICE = {
    "claude-haiku-5-5": (1.0e-6, 5.0e-6),
    "gpt-5.5": (5.0e-6, 30.0e-6),
    "gemini-2.5-flash": (0.30e-6, 2.50e-6),
}
IMAGE_USD = 0.04  # Nano Banana (gemini-3.1-flash-image-preview), booked per image
PRICE.update({"gemini-2.5-flash-lite": (0.10e-6, 0.40e-6)})  # lever 4: first screening of web thumbnails only
PRICE.update({"gemini-3.1-pro-preview": (2.0e-6, 12.0e-6), "claude-sonnet-5-5": (3.0e-6, 15.0e-6), "gemini-3-flash-preview": (0.50e-6, 3.0e-6)})

# Phase 61 (Pocket D, REQ-1279 / REQ-1280): the owner's $100 for all four subjects, all Universal Key use, in buckets.
# Every ledger row carries its bucket; rows written before Phase 61 are the pilot's.
# rebalanced by the CTO after bake-off round 2 (iteration_85): total stays $100, reserve >= $8
# root (after iteration_86): p61 4.00 -> 4.50 from reserve; rollout rebalance P 22 / C 16.5 / M 19.6 / B 25.1; reserve = the rest of $100
BUCKETS = {"pilot": 4.64, "p61": 4.50, "physics": 24.35, "chemistry": 22.84, "maths": 14.26, "biology": 20.90, "reserve": 5.16, "webimg": 6.00, "reserve→physics-kit10": 1.00}  # root (18 Dec): $1.00 of the reserve, hard cap, for the Physics Kit 10 repass  # root (post-batch 2): up to $1.50 reserve -> physics for the 60-card floor; $1.25 + $0.25 (batch 4) = $1.50 moved, the full allowance  # root (CTO, end of Physics): $0.85 biology -> physics for Atoms
GLOBAL_CAP = 500.00  # + $200 (owner-topup-200, iteration 104): quality + visuals, never padding
_GLOBAL_CAP_300 = 300.00  # owner (18-19 Dec): $100 + $60 (owner-topup-60) + $40 (owner-topup-40) + $100 (owner-topup-100, iteration 104)
# owner-topup-60: biology +28.0 (20 chapters), maths +19.5 (15 chapters incl. full Integrals XII), chemistry +5.5 (Organic basics,
# p-Block, Biomolecules, Practical), physics +1.2 (Experimental Skills), repass 3.0 (quality repass), reserve +2.8 ($3 stop rule kept).
# owner-topup-40: biology-depth 40.0 - only for deepening Biology toward 6,000 cards; no breadth bucket may borrow from it.
BUCKETS.update({"biology": round(BUCKETS["biology"] + 28.0, 2), "maths": round(BUCKETS["maths"] + 19.5, 2),
                "chemistry": round(BUCKETS["chemistry"] + 5.5, 2), "physics": round(BUCKETS["physics"] + 1.2, 2),
                "repass": 3.0, "reserve": round(BUCKETS["reserve"] + 2.8, 2), "biology-depth": 40.0})
# root (iteration 98): +$0.90 repass for the capped NCERT-number rewrite outside HR, taken from the reserve
BUCKETS.update({"repass": round(BUCKETS["repass"] + 0.90, 2), "reserve": round(BUCKETS["reserve"] - 0.90, 2)})
# root (iteration 98): NEET-plus Biology (beyond NCERT, inside the NMC NEET UG 2026 syllabus) - a $18 sub-bucket carved out of biology-depth
BUCKETS.update({"biology-depth": round(BUCKETS["biology-depth"] - 18.0, 2), "neet-plus": 18.0})
# root (iteration 98, budget decision (a)): "Move $10 from neet-plus to biology-depth" - depth ~$19 for the 16 remaining live chapters to 95%, neet-plus keeps ~$7.2
BUCKETS.update({"biology-depth": round(BUCKETS["biology-depth"] + 10.0, 2), "neet-plus": round(BUCKETS["neet-plus"] - 10.0, 2)})
# root (iteration 103, decisions 1-2): Ecosystem breadth (~$1.5, cap $1.6) from the biology breadth bucket first; then +$6.50 to
# biology-depth from the unspent breadth buckets - biology first (what is left beyond the Ecosystem cap: $4.637), then maths ($1.863).
# Global cap unchanged ($200), the $3 reserve untouched.
BUCKETS.update({"biology": round(BUCKETS["biology"] - 4.637, 3), "maths": round(BUCKETS["maths"] - 1.863, 3),
                "biology-depth": round(BUCKETS["biology-depth"] + 6.50, 2)})
# root (iteration 104, decision 1): Maths short-chapter fill, $4.30 total = maths 2.146 + chemistry 1.204 + neet-plus 0.95 (ledger 19 Dec)
BUCKETS.update({"maths": round(BUCKETS["maths"] - 2.146, 3), "chemistry": round(BUCKETS["chemistry"] - 1.204, 3),
                "neet-plus": round(BUCKETS["neet-plus"] - 0.95, 3), "maths-fill": 4.30})
# owner (iteration 104, owner-topup-100): JEE fill, ring-fenced - Chemistry to 90 %, Physics + Maths to 80 %, visuals first
BUCKETS.update({"chem-fill": 46.0, "phy-fill": 13.0, "math-fill2": 34.0, "visual-repass": 4.0, "reserve": round(BUCKETS["reserve"] + 3.0, 3)})
# owner (iteration 104, owner-topup-200): +$200, ring-fenced
BUCKETS.update({"chem-fill": BUCKETS["chem-fill"] + 12.0, "phy-fill": BUCKETS["phy-fill"] + 10.0, "math-fill2": BUCKETS["math-fill2"] + 9.0,
                "visual-repass": BUCKETS["visual-repass"] + 40.0, "ai-illus": 60.0, "final-audit": 35.0, "links": 5.0,
                "neet-plus": round(BUCKETS["neet-plus"] + 8.0, 3), "reserve": round(BUCKETS["reserve"] + 10.0, 3), "contingency": 11.0})
# root (iteration 106): the AI micro-pilot accepted 0/10 -> AI rung PARKED; $40 of ai-illus -> chem-fill +15, phy-fill +10, math-fill2 +15;
# ai-illus keeps the rest (~$14.7) unspent pending root's approval (no approval entry can spend it)
BUCKETS.update({"ai-illus": 20.0, "chem-fill": BUCKETS["chem-fill"] + 15.0, "phy-fill": BUCKETS["phy-fill"] + 10.0, "math-fill2": BUCKETS["math-fill2"] + 15.0})
# root (Phase 90, 20 Dec): "a new approval bucket `match-pilot`, cap $1.50" inside the $500 global cap (Match W1 content pilot)
BUCKETS.update({"match-pilot": 1.50})
# root (20 Dec): the WHOLE Match programme (30 phases) - parent cap $100 inside the $500 global; every match-* bucket counts toward it
BUCKETS.update({"match": 190.0})  # owner 21 Dec (overview.md): per-subject caps replace the $100 total - parent = their sum
# Physics 25, Chemistry 40, Maths 25, Biology 50 (Botany 25 + Zoology 25), English 25, LR 25 = 190; unspent carries to the next subject
# owner (26 Dec, launch track P107-P136): "AI budget capped at $100 in total" - six ring-fenced launch-* buckets with their own
# parent cap, counted from 26 Dec only (the $452.80 spent before that belongs to the old programme). The reserve needs root's OK
# per use: an approval row in wc_spend {kind: "approval", bucket: "launch-reserve", usd: <amount>} raises its usable cap.
LAUNCH_BUCKETS = {"launch-match-w12": 13.0, "launch-rf-jee": 30.0, "launch-rf-neet": 30.0, "launch-bitsat": 10.0, "launch-copy": 7.0, "launch-reserve": 10.0}
# root (P124, 28 Dec): the unspent RF leftovers become their own bucket `neet-rf-gap` $21.63 = rf-jee $13.43 + rf-neet $8.20 (closed at spend);
# bitsat = launch-bitsat $10; stories-copy = launch-copy $7. The parent cap stays $100 and the reserve is untouched.
LAUNCH_BUCKETS.update({"launch-rf-jee": 16.57, "launch-rf-neet": 21.80, "launch-neet-rf-gap": 21.63})
# root (P134, 29 Dec): NEET Match gets its own bucket `neet-match` $12 from the P124 leftovers: neet-rf-gap 21.63 -> 13.41 (spent 13.39)
# and bitsat 10 -> 6.22 (spent 5.05). The parent cap stays $100 and the reserve is untouched.
LAUNCH_BUCKETS.update({"launch-neet-rf-gap": 13.41, "launch-bitsat": 6.22, "launch-neet-match": 12.0})
# P134 fix (root): +$6 neet-match-2 for the chapter-wide Pro two-fit pass, carved from unallocated P124 leftovers:
# launch-copy 7.00 -> 1.18 (spent 1.171), launch-bitsat 6.22 -> 6.04 (spent 5.051). Parent $100 and the reserve unchanged.
LAUNCH_BUCKETS.update({"launch-copy": 1.18, "launch-bitsat": 6.04, "launch-neet-match-2": 6.0})
LAUNCH_CAP = 100.0
BUCKETS.update(LAUNCH_BUCKETS)
assert abs(sum(LAUNCH_BUCKETS.values()) - LAUNCH_CAP) < 1e-9


def launch_spent() -> float:
    """Every launch-* dollar incl. live reservations (a reservation is inserted before the check, like the bucket guard)."""
    return sum(x.get("usd") or 0 for x in db()["wc_spend"].find({"bucket": {"$regex": "^launch-"}, "kind": {"$nin": ["approval", "owner-reservation"]}}, {"usd": 1}))


def launch_reserve_approved() -> float:
    return sum(x.get("usd") or 0 for x in db()["wc_spend"].find({"bucket": "launch-reserve", "kind": "approval"}, {"usd": 1}))


MATCH_SUBJECT_CAPS = {"physics": 25.0, "chemistry": 40.0, "maths": 25.0, "biology": 50.0, "english": 25.0, "lr": 25.0}
BUCKETS.update({"match-pilot2": 1.50})
BUCKETS.update({"match-pilot3": 1.50})
BUCKETS.update({"match-q0-pilot": 0.60})  # root 21 Dec: q0 + q3 over the W1 pilot facts (never had q0)
BUCKETS.update({"match-jee-chem": 44.03})  # owner 21 Dec: Chemistry $40 + $4.03 carried from Physics ($25 - $20.97); no paid run until the W4 brief
BUCKETS.update({"match-jee-math": 25.0})  # owner 21 Dec: Maths $25
BUCKETS.update({"match-jee-w10-audit": 0.0, "match-jee-w10-cov": 0.0})  # root 22 Dec (phase 99 / W10 JEE QA): $0 own cap; funded by carries from Maths (match_carries.json)
BUCKETS.update({"match-jee-phy": 21.0})  # root 21 Dec: option C, $21 total incl. the $2.23 canary  # root (21 Dec, Match W3 / phase 92): content factory v1, all JEE Physics  # owner decision C (20 Dec)  # root (20 Dec): pilot v2, under the parent match cap
MATCH_CARRIES = "/app/backend/data/match_carries.json"  # root 21 Dec: an unspent subject remainder carried to the next subject (ledger file)


def match_carries() -> list:
    """[{from, to, amount, since, at, note}] - booked by the Match lane's "carry" step; the sum of the subject caps (parent $190) never changes."""
    return json.load(open(MATCH_CARRIES)) if os.path.exists(MATCH_CARRIES) else []


for _c in match_carries():
    BUCKETS[_c["from"]] = round(BUCKETS[_c["from"]] - _c["amount"], 4)
    BUCKETS[_c["to"]] = round(BUCKETS[_c["to"]] + _c["amount"], 4)
MATCH_PARENT_CAP = BUCKETS["match"]  # owner 21 Dec: the parent guard is the sum of the per-subject caps ($190)


def match_spent() -> float:
    """All Match spend (every bucket named match or match-*), measured from the ledger."""
    return sum(x.get("usd") or 0 for x in db()["wc_spend"].find({"bucket": {"$regex": "^match(-|$)"}, "kind": {"$nin": ["reservation", "owner-reservation"]}}, {"usd": 1}))
NO_BORROW_FROM = ("biology", "biology-depth", "neet-plus")  # owner: nothing borrows from Biology or from biology-depth
# root (18 Dec): the last $38.37 split by exam weight from the ledger at that moment: chemistry 16.34 + 6.50, biology 0.90 + 20.00, maths 3.39 + 10.87

_db = None


def db():
    global _db
    if _db is None:
        _db = MongoClient(MONGO_URL)[DB_NAME]
        _db["wc_harvest"].create_index("kind")
        _db["wc_spend"].create_index([("chapter", 1), ("kind", 1)])
    return _db


LIMIT_RE = re.compile(r"daily spend limit|spend limit reached|budget (has been )?exceeded|insufficient (balance|credits|quota)|exceeded your current quota", re.I)
PAUSE_S = 1800


def _wait_for_key(msg: str):
    """Root (resilience): checkpoint is implicit (every finished call is cached, every finished stage is on disk / in Mongo), so the run
    just stops calling: one tiny probe call every 30 min until the key works again, then the caller retries the call that failed."""
    import time
    import json as _j
    log = "/app/memory/product/phase62/key_pauses.jsonl"
    open(log, "a").write(_j.dumps({"paused_at": time.strftime("%Y-%m-%d %H:%M:%S"), "why": msg[:200]}) + "\n")
    while True:
        time.sleep(PAUSE_S)
        try:
            _run(_chat("gemini", "gemini-2.5-flash", "Reply OK.", "OK?", None, {"max_tokens": 5}))
            open(log, "a").write(_j.dumps({"resumed_at": time.strftime("%Y-%m-%d %H:%M:%S")}) + "\n")
            return
        except Exception as e:  # noqa: BLE001
            if not LIMIT_RE.search(f"{type(e).__name__} {e}"):
                return  # a different error: let the normal path handle it


def _chat_backoff(provider, model, system, prompt, images, params, tries: int = 4):
    """Root (concurrency): transient proxy errors (502 / 503 / 429 / rate limit) back off and retry instead of failing the chapter."""
    import time
    k = 0
    while k < tries:
        k += 1
        try:
            return _run(_chat(provider, model, system, prompt, images, params))
        except concurrent.futures.TimeoutError:
            raise
        except Exception as e:  # noqa: BLE001 - the provider SDK wraps these in its own types
            msg = f"{type(e).__name__} {e}"
            if LIMIT_RE.search(msg):  # root: a provider spend limit is a PAUSE, not a crash - wait, re-probe, retry this same call
                _wait_for_key(msg)
                k -= 1  # a pause is not a failed try
                continue
            if k >= tries or not re.search(r"\b(502|503|429)\b|BadGateway|ServiceUnavailable|RateLimit|rate limit|overloaded", msg, re.I):
                raise
            time.sleep(5 * 3 ** (k - 1))


_MEASURED: dict = {}


def _measured_cost(model: str) -> float:
    """Mean of the model's last 20 paid calls (cached per process for 10 minutes); 0 when it has none."""
    import time
    hit = _MEASURED.get(model)
    if hit and time.time() - hit[1] < 600:
        return hit[0]
    rs = [r["usd"] for r in db()["wc_spend"].find({"model": model, "kind": {"$nin": ["reservation", "owner-reservation"]}, "usd": {"$gt": 0}},
                                                  {"usd": 1}).sort("at", -1).limit(20)]
    v = sum(rs) / len(rs) if rs else 0.0
    _MEASURED[model] = (v, time.time())
    return v


def _canary_fault(text: str, tout: int, system: str, prompt: str, params: dict | None) -> str:
    """'' when the reply is complete and (for a JSON prompt) parses; else the reason. Root (iteration 99): a token-starved reply
    (thinking ate max_tokens) cost a whole $0.15 pass once - a canary catches it on the first call."""
    t = str(text or "").strip()
    if not t:
        return "empty reply"
    mx = (params or {}).get("max_tokens")
    if mx and tout and tout >= 0.97 * mx:
        return f"output hit max_tokens ({tout}/{mx}) - truncated"
    if "JSON" in (system or "") or re.search(r"Reply (with )?(JSON|\{|\[)", prompt or ""):
        body = re.sub(r"^```(?:json)?\s*|\s*```$", "", t)
        try:
            json.loads(body)
            return ""
        except Exception:  # noqa: BLE001
            m = re.search(r"(\{.*\}|\[.*\])", body, re.S)
            try:
                json.loads(m.group(1)) if m else None
                return "" if m else "reply is not JSON"
            except Exception:  # noqa: BLE001
                return "reply JSON does not parse (truncated?)"
    return ""


def _disk_wait(who: str):
    """Below 400 MB free on /app: log DISK-LOW once and wait (checked every 60 s) until it is above 800 MB again."""
    import shutil
    free = lambda: shutil.disk_usage("/app").free // (1024 * 1024)  # noqa: E731
    if free() >= 400:
        return
    print(f"DISK-LOW {who}: /app {free()} MB free - paid calls paused until > 800 MB", flush=True)
    while free() <= 800:
        time.sleep(60)
    print(f"DISK-OK {who}: /app {free()} MB free - resuming", flush=True)


class CapReached(Exception):
    pass


def _get_resumable(url: str, tries: int = 8):
    """18 Dec: NCERT drops long downloads mid-file (IncompleteRead); a binary GET continues with Range requests from the bytes it has."""
    buf, total, r = bytearray(), None, None
    for _ in range(tries):
        h = {"User-Agent": UA, **({"Range": f"bytes={len(buf)}-"} if buf else {})}
        try:
            r = requests.get(url, headers=h, timeout=60, verify=_verify(url), stream=True)
            if r.status_code not in (200, 206):
                return r
            if r.status_code == 200 and buf:  # the server ignored Range: start again
                buf = bytearray()
            if total is None:
                total = int(r.headers.get("Content-Length") or 0) + len(buf) or None
            for chunk in r.iter_content(1 << 16):
                buf.extend(chunk)
            if not total or len(buf) >= total:
                break
        except (requests.exceptions.ChunkedEncodingError, requests.exceptions.ConnectionError, requests.exceptions.ReadTimeout):
            if total and len(buf) >= total:
                break
            continue
    if r is None:  # every try failed before any response: a normal connection error the caller already handles
        raise requests.exceptions.ConnectionError(f"no response after {tries} tries: {url[:80]}")
    if total and len(buf) < total:
        raise requests.exceptions.ChunkedEncodingError(f"incomplete after {tries} tries: {len(buf)}/{total}")
    r.status_code, r._content = 200, bytes(buf)
    return r


MISS = object()


def cached_page(rec: dict):
    """A saved page from Supabase research-cache, SHA-256 checked; MISS on any problem (never raises, never a paid call)."""
    try:
        import gzip as _gz
        from features.storage import supa
        raw = supa.get("research-cache", rec["path"], timeout=10.0)
        if raw is None:
            return MISS
        body = _gz.decompress(raw)
        if hashlib.sha256(body).hexdigest() != rec.get("sha256"):
            print("SUPA research-cache page failed its SHA-256 check - using the local copy", rec.get("path", "")[-24:], flush=True)
            return MISS
        return json.loads(body).get("value")
    except Exception as e:  # noqa: BLE001 - REQ-7418: a storage problem must never stop a lane
        print("SUPA research-cache read warning:", type(e).__name__, flush=True)
        return MISS


_LIC = re.compile(r'<span[^>]*class="licensetpl(?:_|&#95;)short"[^>]*>.*?</span>', re.S)
_AUT = re.compile(r'<[^>]*id="fileinfotpl(?:_|&#95;)aut"[^>]*>.*?</td>\s*<td[^>]*>.*?</td>', re.S)


def slim_commons(url: str, html: str) -> str:
    """Disk (root): a Commons file page is ~100 KB of HTML, but figures.commons_one reads only the licence spans and the
    author cell. Cache just those (the same regexes find the same values), not the page - 3.9 GB of the 4.6 GB fetch cache."""
    if not url.startswith("https://commons.wikimedia.org/wiki/File:") or not html:
        return html
    return "<!-- slim: licence + author only -->\n" + "\n".join(_LIC.findall(html) + _AUT.findall(html)[:1])


class Run:
    """One chapter run: counters for the report; the pilot cap for this run's chapter."""

    def __init__(self, chapter: str, cap: float, bucket: str = "pilot"):
        assert bucket in BUCKETS, bucket
        self.chapter, self.cap, self.bucket = chapter, cap, bucket
        self.fetches = self.cached_fetches = self.ai_calls = self.cached_ai = 0
        self.refused: dict[str, str] = {}
        self.rejected: list[dict] = []  # candidates turned down (licence), for the report
        self.tag = ""  # the figure group / subtopic being worked on, written into the ledger
        self.started = datetime.now(timezone.utc).isoformat()

    # ---------- the ledger ----------
    def spent(self) -> float:
        return sum(d["usd"] for d in db()["wc_spend"].find({"chapter": self.chapter}, {"usd": 1}))

    @staticmethod
    def spent_figures_all() -> float:
        return sum(d["usd"] for d in db()["wc_spend"].find({"kind": {"$in": list(FIGURE_KINDS)}}, {"usd": 1}))

    @staticmethod
    def spent_bucket(bucket: str) -> float:
        q = {"bucket": bucket} if bucket != "pilot" else {"$or": [{"bucket": "pilot"}, {"bucket": {"$exists": False}}]}
        return sum(d["usd"] for d in db()["wc_spend"].find({**q, "kind": {"$ne": "approval"}}, {"usd": 1}))  # Phase 110: approvals are not spend

    @staticmethod
    def spent_total() -> float:
        return sum(d["usd"] for d in db()["wc_spend"].find({}, {"usd": 1}))

    def guard(self, kind: str, est: float):
        _disk_wait(self.chapter)  # root (iteration 106): no paid call while /app is low on space (safe point: before the call)
        if self.bucket != "pilot":
            # root (concurrency): reserve the estimate in the shared ledger FIRST (an atomic insert), then check the bucket with
            # every other process's reservations included - two chapters running at once can never both pass the cap
            self._release()
            old = (datetime.now(timezone.utc) - timedelta(minutes=20)).isoformat()
            db()["wc_spend"].delete_many({"kind": "reservation", "at": {"$lt": old}})  # a killed process's reservation expires
            self._resv = db()["wc_spend"].insert_one({"chapter": self.chapter, "bucket": self.bucket, "kind": "reservation", "usd": round(est, 6),
                                                      "tag": "reservation", "at": datetime.now(timezone.utc).isoformat()}).inserted_id
            b = self.spent_bucket(self.bucket)
            if self.bucket.startswith("launch-"):  # Phase 110 (REQ-11010): the launch parent cap, and the reserve only as far as root approved
                if launch_spent() > LAUNCH_CAP:
                    self._release()
                    raise CapReached(f"Spend cap reached: ${launch_spent() - est:.4f} spent of the ${LAUNCH_CAP:.0f} launch budget")
                if self.bucket == "launch-reserve" and b > launch_reserve_approved():
                    self._release()
                    raise CapReached(f"Spend cap reached: launch-reserve needs root's approval (approved ${launch_reserve_approved():.2f})")
            if b > BUCKETS[self.bucket]:
                self._release()
                raise CapReached(f"Spend cap reached: ${b - est:.4f} spent of the ${BUCKETS[self.bucket]:.2f} {self.bucket} bucket")
            if (self.bucket == "match" or self.bucket.startswith("match-")) and match_spent() + est > MATCH_PARENT_CAP:  # the whole-programme parent cap
                self._release()
                raise CapReached(f"Spend cap reached: ${match_spent():.4f} spent of the ${MATCH_PARENT_CAP:.0f} Match programme cap")
            if not self.bucket.startswith("launch-") and self.spent_total() > GLOBAL_CAP:  # (includes this call's reservation); launch-* has its own $100
                self._release()
                raise CapReached(f"Spend cap reached: the global ${GLOBAL_CAP:.0f} Wit Cards cap")
        if self.spent() + (0 if getattr(self, "_resv", None) is not None else est) > self.cap:
            self._release()
            raise CapReached(f"Spend cap reached: ${self.spent():.4f} spent of the ${self.cap:.2f} chapter cap")
        if kind in FIGURE_KINDS and self.spent_figures_all() + est > GLOBAL_FIGURE_CAP:
            self._release()
            raise CapReached(f"Spend cap reached: the global ${GLOBAL_FIGURE_CAP:.0f} figure cap")

    def _release(self):
        if getattr(self, "_resv", None) is not None:
            db()["wc_spend"].delete_one({"_id": self._resv})
            self._resv = None

    def book(self, kind: str, model: str, tin: int, tout: int, usd: float, what: str):
        self._release()  # the reservation becomes the booked actual
        db()["wc_spend"].insert_one({"chapter": self.chapter, "bucket": self.bucket, "kind": kind, "model": model, "tin": tin, "tout": tout,
                                     "usd": round(usd, 6), "tag": self.tag, "what": what[:120], "at": datetime.now(timezone.utc).isoformat()})

    # ---------- the harvest cache ----------
    @staticmethod
    def _key(*parts) -> str:
        return hashlib.sha256(json.dumps(parts, sort_keys=True, default=str).encode()).hexdigest()[:32]

    def cached(self, kind: str, key: str):
        d = db()["wc_harvest"].find_one({"_id": key})
        return d["value"] if d else None

    def store(self, kind: str, key: str, value, meta: dict | None = None):
        db()["wc_harvest"].update_one({"_id": key}, {"$set": {"kind": kind, "value": value, "chapter": self.chapter, **(meta or {}),
                                                              "at": datetime.now(timezone.utc).isoformat()}}, upsert=True)

    # ---------- polite fetching ----------
    _robots: dict = {}
    _last: dict = {}

    def refuse(self, host: str, reason: str):
        self.refused.setdefault(host, reason)
        db()["wc_refusals"].update_one({"_id": f"{self.chapter}:{host}"}, {"$set": {"host": host, "reason": reason, "chapter": self.chapter,
                                                                                    "at": datetime.now(timezone.utc).isoformat()}}, upsert=True)

    def _allowed(self, url: str) -> bool:
        p = urlparse(url)
        host = f"{p.scheme}://{p.netloc}"
        if host not in self._robots:
            rp = urllib.robotparser.RobotFileParser()
            try:
                r = requests.get(host + "/robots.txt", headers={"User-Agent": UA}, timeout=20, verify=_verify(host))
                rp.parse(r.text.splitlines() if r.status_code == 200 else [])  # no robots.txt = allowed
                self._robots[host] = rp
            except requests.RequestException as e:
                self._robots[host] = None
                self.refuse(p.netloc, f"network: {type(e).__name__}")
        rp = self._robots[host]
        if rp is None:
            return False
        if not rp.can_fetch(UA, url):
            self.refuse(p.netloc, f"robots.txt disallows {p.path[:40]}")
            return False
        return True

    def fetch(self, url: str, binary: bool = False):
        """GET through the cache. Returns text / bytes, or None when refused or failed (recorded)."""
        key = self._key("fetch", url, binary)
        hit = db()["wc_harvest"].find_one({"_id": key})
        if hit:
            self.cached_fetches += 1
            if hit.get("blob"):
                return get_blob(hit["blob"])
            if hit.get("supa"):  # Phase 74d (REQ-7415..7418): research-cache first, then the local copy, then a fresh fetch
                got = cached_page(hit["supa"])
                if got is not MISS:
                    return got
            if "value" in hit:
                return hit["value"]
        host = urlparse(url).netloc
        if host in self.refused or not self._allowed(url):
            return None
        wait = 1.0 - (time.time() - self._last.get(host, 0))
        if wait > 0:
            time.sleep(wait)
        self._last[host] = time.time()
        self.fetches += 1
        try:
            r = _get_resumable(url) if binary else requests.get(url, headers={"User-Agent": UA}, timeout=60, verify=_verify(url))
        except requests.exceptions.SSLError:
            self.refuse(host, "network: TLS error")
            return None
        except requests.RequestException as e:
            self.refuse(host, f"network: {type(e).__name__}")
            return None
        if r.status_code in (401, 403, 429):
            self.refuse(host, f"HTTP {r.status_code}")
            return None
        if r.status_code != 200:
            self.store("fetch", key, None, {"url": url, "status": r.status_code})
            return None
        if binary:
            path = FIG_PREFIX + "harvest/" + key + ".bin"
            try:  # the fetch cache is best-effort: a storage outage must not stop a run that already has the bytes
                put_blob(path, r.content, r.headers.get("Content-Type", "application/octet-stream"))
                self.store("fetch", key, None, {"url": url, "blob": path})
            except requests.RequestException:
                pass
            return r.content
        self.save_page(key, url, slim_commons(url, r.text))
        return r.text

    def save_page(self, key: str, url: str, text: str) -> None:
        """Phase 74 (REQ-7438..7440): a NEW saved page goes to Supabase research-cache; Mongo keeps the index row (url, object
        path, SHA-256 - and for a Commons file page its few-hundred-byte licence / author spans). An upload that fails keeps the
        text locally (supa_pending) and `migrate74 fetch` retries it. Never raises into a lane."""
        at = datetime.now(timezone.utc).isoformat()
        rec = None
        try:
            from features.storage import migrate74
            rec = migrate74.copy_page({"_id": key, "url": url, "value": text, "at": at, "chapter": self.chapter})
        except Exception as e:  # noqa: BLE001
            print("SUPA research-cache upload warning:", type(e).__name__, flush=True)
        if not rec:
            self.store("fetch", key, text, {"url": url, "supa_pending": True})
            return
        keep = url.startswith("https://commons.wikimedia.org/wiki/File:")  # the licence / author spans stay in the index row
        db()["wc_harvest"].update_one({"_id": key}, {"$set": {"kind": "fetch", "chapter": self.chapter, "url": url, "at": at, "supa": rec,
                                                              "remote_only": not keep, **({"value": text} if keep else {})},
                                                     "$unset": {"supa_pending": "", **({} if keep else {"value": ""})}}, upsert=True)

    # ---------- AI calls through the cache + ledger ----------
    # (root, concurrency) proxy 502 / 503 / 429 back off 5, 15, 45 s before failing; see _chat_backoff
    def ai(self, kind: str, provider: str, model: str, system: str, prompt: str, images: list[str] | None = None, est: float = 0.01, params: dict | None = None) -> str:
        key = self._key("ai", kind, provider, model, system, prompt, [hashlib.sha256(i.encode()).hexdigest() for i in images or []], *([params] if params else []),
                        *([self.salt] if getattr(self, "salt", None) else []))  # a salted run (cost measurement) never reuses a cached answer
        hit = self.cached("ai", key)
        if hit is not None:
            self.cached_ai += 1
            return hit
        est = max(est, _measured_cost(model))  # iteration 95: the guard uses the model's real recent cost per call, never a low guess
        from .supervised import require_preview
        require_preview("paid model call")  # root (iteration 98): content spend happens only in the preview, never in production
        self.guard(kind, est)
        try:
            text, tin, tout = _chat_backoff(provider, model, system, prompt, images, params)
        except concurrent.futures.TimeoutError:  # hung call: book it at the estimate (it may still be billed) and retry once
            self.book(kind, model, 0, 0, est, "TIMEOUT " + prompt[:110])
            self.guard(kind, est)
            text, tin, tout = _chat_backoff(provider, model, system, prompt, images, params, tries=1)
        pin, pout = PRICE.get(model, (5e-6, 30e-6))
        usd = tin * pin + tout * pout if (tin or tout) else est
        self.ai_calls += 1
        self.book(kind, model, tin, tout, usd, prompt[:120])
        if self.ai_calls == 1:  # root (iteration 99): the first real call of every paid pass is the canary
            bad = _canary_fault(text, tout, system, prompt, params)
            if bad and ("max_tokens" in bad or "does not parse" in bad):  # root (iteration 104): a truncated reply retries ONCE - double max_tokens, low thinking
                p2 = dict(params or {})
                p2["max_tokens"] = 2 * int(p2.get("max_tokens") or 8000)
                if provider == "gemini":
                    p2["extra_body"] = {**(p2.get("extra_body") or {}), "thinking_config": {"thinking_level": "low"}}
                print(f"CANARY-RETRY {self.chapter}: {bad} - once more with max_tokens {p2['max_tokens']}, low thinking", flush=True)
                self.guard(kind, est)
                text, tin, tout = _chat_backoff(provider, model, system, prompt, images, p2)
                usd = tin * pin + tout * pout if (tin or tout) else est
                self.ai_calls += 1
                self.book(kind, model, tin, tout, usd, "CANARY-RETRY " + prompt[:100])
                bad = _canary_fault(text, tout, system, prompt, p2)
            if bad:
                print(f"CANARY-FAILED {self.chapter}: {bad} - stopping before any further paid call", flush=True)
                raise SystemExit(42)  # BaseException: no 'except Exception' swallows it; the watchdog stops on 42, never loops
        self.store("ai", key, text, {"model": model, "ai_kind": kind})
        return text

    def image(self, prompt: str) -> bytes | None:
        """Nano Banana, text-free figure. Cached by prompt; booked at IMAGE_USD."""
        key = self._key("img", prompt)
        hit = db()["wc_harvest"].find_one({"_id": key})
        if hit and hit.get("blob"):
            self.cached_ai += 1
            return get_blob(hit["blob"])
        # owner (17 Dec): images come from the web first. AI images only after every web source failed AND no exact code drawing
        # exists (the caller sets run.web_failed = True), under their own hard cap of $0.50 in total from now on.
        since = db()["wc_spend"].aggregate([{"$match": {"kind": "image", "at": {"$gte": AI_IMAGE_SINCE}}}, {"$group": {"_id": 1, "usd": {"$sum": "$usd"}}}])
        used = next(iter(since), {}).get("usd", 0.0)
        if not getattr(self, "web_failed", False) or used + IMAGE_USD > AI_IMAGE_CAP:
            self.rejected.append({"source": "ai-image", "why": "AI images off: web lane first" if not getattr(self, "web_failed", False) else f"AI image cap ${AI_IMAGE_CAP}"})
            return None
        self.guard("image", IMAGE_USD)
        raw = _run(_gen_image(prompt))
        self.ai_calls += 1
        self.book("image", "gemini-3.1-flash-image-preview", 0, 0, IMAGE_USD, prompt[:120])
        if not raw:
            return None
        path = FIG_PREFIX + "harvest/" + key + ".png"
        put_blob(path, raw, "image/png")
        self.store("img", key, None, {"blob": path})
        return raw


async def _chat(provider, model, system, prompt, images, params=None):
    from features.llm import provider as llm

    async def emergent():  # the exact Emergent LlmChat call (owner task: the automatic fallback)
        from emergentintegrations.llm.chat import ImageContent, LlmChat, UserMessage
        chat = LlmChat(api_key=os.environ["EMERGENT_LLM_KEY"], session_id=f"wc-{time.time_ns()}", system_message=system).with_model(provider, model)
        if params:
            chat = chat.with_params(**params)
        r = await chat.send_message_with_tools(UserMessage(text=prompt, file_contents=[ImageContent(image_base64=i) for i in images] if images else None))
        return r.content, r.usage
    content, u = await llm.complete(model, system, [llm.user_message(prompt, images)], fallback=emergent, with_usage=True, params=params)
    _probe_cache(model, u)
    return content or "", int(getattr(u, "input_tokens", 0) or 0), int(getattr(u, "output_tokens", 0) or 0)


def _probe_cache(model, u):
    """Lever 3 (root, 18 Dec): record whether the provider reports cached input tokens, so caching is kept only if it is really billed lower."""
    try:
        d = u.model_dump() if hasattr(u, "model_dump") else dict(getattr(u, "__dict__", {}) or {})
        flat = str(d)
        cached = 0
        for k in ("cache_read_input_tokens", "cached_tokens", "cached_content_token_count", "cache_read_tokens"):
            m = re.search(rf"'{k}': (\d+)", flat)
            if m:
                cached = max(cached, int(m.group(1)))
        db()["wc_cache_probe"].insert_one({"model": model, "input": int(getattr(u, "input_tokens", 0) or 0), "cached": cached,
                                           "fields": sorted(d.keys())[:20], "at": datetime.now(timezone.utc).isoformat()})
    except Exception:  # noqa: BLE001  a probe never breaks a call
        pass


async def _gen_image(prompt: str) -> bytes | None:
    import base64

    from emergentintegrations.llm.chat import LlmChat, UserMessage
    chat = (LlmChat(api_key=os.environ["EMERGENT_LLM_KEY"], session_id=f"wc-img-{time.time_ns()}", system_message="You draw clean educational figures.")
            .with_model("gemini", "gemini-3.1-flash-image-preview").with_params(modalities=["image", "text"]))
    _, imgs = await chat.send_message_multimodal_response(UserMessage(text=prompt))
    return base64.b64decode(imgs[0]["data"]) if imgs else None


def _run(coro):
    ex = concurrent.futures.ThreadPoolExecutor(1)  # works inside or outside a running event loop
    try:
        return ex.submit(asyncio.run, coro).result(timeout=240)
    finally:
        ex.shutdown(wait=False)  # a hung provider call must not block the run (Phase 62)


# ---------- object storage ----------
def put_blob(path: str, data: bytes, content_type: str) -> str:
    assert path.startswith(FIG_PREFIX)
    import time as _t
    for attempt in range(4):  # 404: refresh the key once; 5xx: the storage is briefly unavailable, back off and retry
        r = requests.put(f"{_st._url()}/objects/{path}", headers={"X-Storage-Key": _st.init(force=attempt == 1), "Content-Type": content_type},
                         data=data, timeout=120)
        if r.status_code < 500 and r.status_code != 404:
            break
        _t.sleep(2 * (attempt + 1))
    r.raise_for_status()
    return path


def get_blob(path: str) -> bytes:
    assert path.startswith(FIG_PREFIX)
    for attempt in (0, 1):
        r = requests.get(f"{_st._url()}/objects/{path}", headers={"X-Storage-Key": _st.init(force=bool(attempt))}, timeout=60)
        if r.status_code != 404 or attempt:
            break
    r.raise_for_status()
    return r.content
