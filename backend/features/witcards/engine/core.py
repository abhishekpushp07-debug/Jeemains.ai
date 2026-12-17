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
# $ per token (list prices; a conservative guess where a list price is not published) and a flat $ per image
PRICE = {
    "claude-haiku-5-5": (1.0e-6, 5.0e-6),
    "gpt-5.5": (5.0e-6, 30.0e-6),
    "gemini-2.5-flash": (0.30e-6, 2.50e-6),
}
IMAGE_USD = 0.04  # Nano Banana (gemini-3.1-flash-image-preview), booked per image
PRICE.update({"claude-sonnet-5-5": (3.0e-6, 15.0e-6), "gemini-3-flash-preview": (0.50e-6, 3.0e-6)})

# Phase 61 (Pocket D, REQ-1279 / REQ-1280): the owner's $100 for all four subjects, all Universal Key use, in buckets.
# Every ledger row carries its bucket; rows written before Phase 61 are the pilot's.
# rebalanced by the CTO after bake-off round 2 (iteration_85): total stays $100, reserve >= $8
# root (after iteration_86): p61 4.00 -> 4.50 from reserve; rollout rebalance P 22 / C 16.5 / M 19.6 / B 25.1; reserve = the rest of $100
BUCKETS = {"pilot": 4.64, "p61": 4.50, "physics": 24.35, "chemistry": 16.50, "maths": 19.60, "biology": 24.25, "reserve": 6.16}  # root (post-batch 2): up to $1.50 reserve -> physics for the 60-card floor; $1.25 + $0.25 (batch 4) = $1.50 moved, the full allowance  # root (CTO, end of Physics): $0.85 biology -> physics for Atoms
GLOBAL_CAP = 100.00

_db = None


def db():
    global _db
    if _db is None:
        _db = MongoClient(MONGO_URL)[DB_NAME]
        _db["wc_harvest"].create_index("kind")
        _db["wc_spend"].create_index([("chapter", 1), ("kind", 1)])
    return _db


def _chat_backoff(provider, model, system, prompt, images, params, tries: int = 4):
    """Root (concurrency): transient proxy errors (502 / 503 / 429 / rate limit) back off and retry instead of failing the chapter."""
    import time
    for k in range(tries):
        try:
            return _run(_chat(provider, model, system, prompt, images, params))
        except concurrent.futures.TimeoutError:
            raise
        except Exception as e:  # noqa: BLE001 - the provider SDK wraps these in its own types
            msg = f"{type(e).__name__} {e}"
            if k == tries - 1 or not re.search(r"\b(502|503|429)\b|BadGateway|ServiceUnavailable|RateLimit|rate limit|overloaded", msg, re.I):
                raise
            time.sleep(5 * 3 ** k)


class CapReached(Exception):
    pass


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
        return sum(d["usd"] for d in db()["wc_spend"].find(q, {"usd": 1}))

    @staticmethod
    def spent_total() -> float:
        return sum(d["usd"] for d in db()["wc_spend"].find({}, {"usd": 1}))

    def guard(self, kind: str, est: float):
        if self.bucket != "pilot":
            # root (concurrency): reserve the estimate in the shared ledger FIRST (an atomic insert), then check the bucket with
            # every other process's reservations included - two chapters running at once can never both pass the cap
            self._release()
            old = (datetime.now(timezone.utc) - timedelta(minutes=20)).isoformat()
            db()["wc_spend"].delete_many({"kind": "reservation", "at": {"$lt": old}})  # a killed process's reservation expires
            self._resv = db()["wc_spend"].insert_one({"chapter": self.chapter, "bucket": self.bucket, "kind": "reservation", "usd": round(est, 6),
                                                      "tag": "reservation", "at": datetime.now(timezone.utc).isoformat()}).inserted_id
            b = self.spent_bucket(self.bucket)
            if b > BUCKETS[self.bucket]:
                self._release()
                raise CapReached(f"Spend cap reached: ${b - est:.4f} spent of the ${BUCKETS[self.bucket]:.2f} {self.bucket} bucket")
            if self.spent_total() > GLOBAL_CAP:  # (includes this call's reservation)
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
            r = requests.get(url, headers={"User-Agent": UA}, timeout=60, verify=_verify(url))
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
        self.store("fetch", key, r.text, {"url": url})
        return r.text

    # ---------- AI calls through the cache + ledger ----------
    # (root, concurrency) proxy 502 / 503 / 429 back off 5, 15, 45 s before failing; see _chat_backoff
    def ai(self, kind: str, provider: str, model: str, system: str, prompt: str, images: list[str] | None = None, est: float = 0.01, params: dict | None = None) -> str:
        key = self._key("ai", kind, provider, model, system, prompt, [hashlib.sha256(i.encode()).hexdigest() for i in images or []], *([params] if params else []),
                        *([self.salt] if getattr(self, "salt", None) else []))  # a salted run (cost measurement) never reuses a cached answer
        hit = self.cached("ai", key)
        if hit is not None:
            self.cached_ai += 1
            return hit
        self.guard(kind, est)
        try:
            text, tin, tout = _chat_backoff(provider, model, system, prompt, images, params)
        except concurrent.futures.TimeoutError:  # hung call: book it at the estimate (it may still be billed) and retry once
            self.book(kind, model, 0, 0, est, "TIMEOUT " + prompt[:110])
            self.guard(kind, est)
            text, tin, tout = _run(_chat(provider, model, system, prompt, images, params))
        pin, pout = PRICE.get(model, (5e-6, 30e-6))
        usd = tin * pin + tout * pout if (tin or tout) else est
        self.ai_calls += 1
        self.book(kind, model, tin, tout, usd, prompt[:120])
        self.store("ai", key, text, {"model": model, "ai_kind": kind})
        return text

    def image(self, prompt: str) -> bytes | None:
        """Nano Banana, text-free figure. Cached by prompt; booked at IMAGE_USD."""
        key = self._key("img", prompt)
        hit = db()["wc_harvest"].find_one({"_id": key})
        if hit and hit.get("blob"):
            self.cached_ai += 1
            return get_blob(hit["blob"])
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
    from emergentintegrations.llm.chat import ImageContent, LlmChat, UserMessage
    chat = LlmChat(api_key=os.environ["EMERGENT_LLM_KEY"], session_id=f"wc-{time.time_ns()}", system_message=system).with_model(provider, model)
    if params:
        chat = chat.with_params(**params)
    r = await chat.send_message_with_tools(UserMessage(text=prompt, file_contents=[ImageContent(image_base64=i) for i in images] if images else None))
    u = r.usage
    return r.content or "", int(getattr(u, "input_tokens", 0) or 0), int(getattr(u, "output_tokens", 0) or 0)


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
