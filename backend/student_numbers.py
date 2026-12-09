"""Students' mobile numbers for the CEO dashboard (30 Nov 2026).

Every student whose website session goes through this server gets one row in `app_students`: a sign-up or a sign-in
through the proxy (jl_proxy.py), and every app open, when Rapid Fire's pass is made from the website's own session answer
(rf_access.py; the browser copy of Rapid Fire too). The row: website account id, mobile number, the name the student
chose, exam, when the app first saw them, and whether (and when) the account was made through the app. Students who
signed up before this existed join the next time they open the app. Friends join only when they use JEELIVE themselves:
nothing here comes from anybody's contacts (what a student shares through "Dost dhundo" is kept apart, in contacts.py).

- The number always comes from the website's own answer (its `phone`), never from what a phone says. It is NOT OTP
  verified: the website signs in with mobile number + PIN only.
- It is kept encrypted (AES-GCM) with a key made from this server's CEO_API_TOKEN. A new token cannot open numbers kept
  under the old one: each is kept again, under the new token, the next time that student opens the app (`phone_kid`
  says which token kept it). With no token set no number is kept at all.
- It is never sent to a phone, written to a log or put in an analytics event. Only GET /api/ceo/signups (CEO token,
  ceo_api.py) reads it.
- Noting runs after the student's answer has gone out (later.py) and its trouble is only logged, without the number:
  it can never slow down or fail a sign-in. A row is written only when something in it changed (or is new); each
  process looks at a student's row at most once a day.
- Deleting the account wipes the number and the name from the row (`erase`, from account_deletion.erase_companion), as
  the privacy policy says. The row itself stays without them (owner: nothing is deleted from the database).
"""
import base64
import hashlib
import hmac
import logging
import os
import re
import time
from datetime import datetime, timedelta, timezone

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from later import later

logger = logging.getLogger("student_numbers")
IST = timezone(timedelta(hours=5, minutes=30))
AAD = b"app_students.phone"
SEEN_MEMORY = 200_000
_seen: dict = {}  # uid -> what this process last found in the row today (nothing is written when nothing changed)


def _key():
    """(key, key id) made from CEO_API_TOKEN, or (None, "") when it is not set."""
    token = os.environ.get("CEO_API_TOKEN", "").strip()
    if not token:
        return None, ""
    key = hashlib.sha256(b"jeelive app_students phone v1|" + token.encode()).digest()
    return key, hashlib.sha256(b"kid|" + key).hexdigest()[:12]


def seal(key: bytes, number: str) -> str:
    nonce = os.urandom(12)
    return base64.b64encode(nonce + AESGCM(key).encrypt(nonce, number.encode(), AAD)).decode()


def number_of(row: dict):
    """The row's mobile number in plain text, for the CEO API only. None when none is kept, or when it was kept under an
    older CEO token (it is kept again at the student's next app open)."""
    key, kid = _key()
    if not key or not row.get("phone") or row.get("phone_kid") != kid:
        return None
    try:
        raw = base64.b64decode(row["phone"])
        return AESGCM(key).decrypt(raw[:12], raw[12:], AAD).decode()
    except Exception:  # damaged or not ours: as if none were kept
        return None


def _mac(key: bytes, number: str) -> str:
    """Says whether the number changed without opening it (keyed: it cannot be guessed back from the row)."""
    return hmac.new(key, number.encode(), hashlib.sha256).hexdigest()[:32]


def _number(user: dict) -> str:
    raw = user.get("phone")
    plain = re.sub(r"[\s()-]", "", raw) if isinstance(raw, str) else ""
    return plain if re.fullmatch(r"\+?[0-9]{8,15}", plain) else ""


def _text(value, most: int):
    plain = re.sub(r"\s+", " ", value).strip()[:most] if isinstance(value, str) else ""
    return plain or None


def _unwrap(body):
    return body.get("data") if isinstance(body, dict) and isinstance(body.get("meta"), dict) and body["meta"].get("api_version") else body


async def note_later(db, uid: str, user, created: bool = False):
    """`user`: the website's account answer (a dict), or its whole sign-in answer (read in the background).
    `created`: the account was just made through the app (the website's sign-up answered with it)."""
    await later(note(db, uid, user, created))


async def note(db, uid: str, user, created: bool = False):
    try:
        if not isinstance(user, dict):
            user = _unwrap(user.json())
        if isinstance(uid, str) and uid and isinstance(user, dict):
            await _note(db, uid, user, created)
    except Exception as trouble:  # never the number, never the answer: only what kind of trouble it was
        logger.warning("a student's row could not be noted (%s)", type(trouble).__name__)


async def _note(db, uid: str, user: dict, created: bool):
    key, kid = _key()
    number = _number(user)
    mac = _mac(key, number) if key and number else ""
    name, exam = _text(user.get("display_name"), 60), _text(user.get("exam"), 40)
    told_name, told_exam = "display_name" in user, "exam" in user  # an answer without them changes neither
    now = time.time()
    day = datetime.fromtimestamp(now, IST).strftime("%Y-%m-%d")
    mark = (mac, kid if mac else "", name, exam, day)
    if not created and _seen.get(uid) == mark:
        return
    row = await db.app_students.find_one({"uid": uid}, {"_id": 0, "phone_mac": 1, "phone_kid": 1, "name": 1, "exam": 1, "app_created": 1, "erased_ts": 1})
    fields = {}
    if mac and (not row or row.get("phone_mac") != mac or row.get("phone_kid") != kid):
        fields.update(phone=seal(key, number), phone_kid=kid, phone_mac=mac)
    if told_name and (not row or row.get("name") != name or "erased_ts" in row):
        fields["name"] = name
    if told_exam and (not row or row.get("exam") != exam):
        fields["exam"] = exam
    if created and not (row or {}).get("app_created"):
        fields["app_created"] = True
    if row and "erased_ts" in row and not fields:  # the owner cancelled the deletion: the row is in use again
        fields["exam"] = row.get("exam")
    if fields:
        update = {"$set": {**fields, "changed_ts": now}, "$setOnInsert": {"first_seen_ts": now}}
        if row and "erased_ts" in row:  # only an account that is not being deleted is noted: the owner cancelled
            update["$unset"] = {"erased_ts": ""}
        if created:
            update["$min"] = {"app_created_ts": now}
        elif "app_created" not in fields:
            update["$setOnInsert"]["app_created"] = False
        await db.app_students.update_one({"uid": uid}, update, upsert=True)
    _seen[uid] = mark
    if len(_seen) > SEEN_MEMORY:
        _seen.clear()


def forget(uid: str):
    """The account is being deleted: this process looks at the row again the next time (if the owner cancels)."""
    _seen.pop(uid, None)


async def erase(db, uid: str) -> int:
    """Account deletion: the number (and its check value) and the chosen name are wiped from the row. The row itself
    stays, without them, so the day counts stay true; nothing is deleted from the database. If the owner cancels the
    request, the student's next app open fills the row again (and takes `erased_ts` away)."""
    forget(uid)
    wiped = await db.app_students.update_one({"uid": uid, "erased_ts": {"$exists": False}},
                                             {"$unset": {"phone": "", "phone_kid": "", "phone_mac": "", "name": ""}, "$set": {"erased_ts": time.time()}})
    return wiped.modified_count


async def ensure_indexes(db):
    await db.app_students.create_index("uid", unique=True)
    await db.app_students.create_index([("first_seen_ts", -1), ("uid", 1)])  # CEO list: newest first, a stable page order
    await db.app_students.create_index("changed_ts")  # CEO list: ?since=
    await db.app_students.create_index("app_created_ts", sparse=True)  # CEO daily: accounts made through the app


FIRST_FRIEND_DAYS = 7


async def first_friends(db, rows: list) -> dict:
    """uid -> the student's first Rapid Fire friend made within FIRST_FRIEND_DAYS of first opening the app (with a
    Friend Code or by joining a match link), who was already using the app before them. Likely the one who brought them;
    not confirmed (the student never said so). Read only."""
    first = {r["uid"]: r["first_seen_ts"] for r in rows if isinstance(r.get("first_seen_ts"), (int, float))}
    if not first:
        return {}
    window = FIRST_FRIEND_DAYS * 86400
    edges = await db.rf_friends.find({"uid": {"$in": list(first)}, "ts": {"$gte": min(first.values()), "$lte": max(first.values()) + window}},
                                     {"_id": 0, "uid": 1, "fid": 1, "ts": 1}).sort("ts", 1).to_list(20_000)
    edges = [e for e in edges if first[e["uid"]] <= e.get("ts", 0) <= first[e["uid"]] + window]
    if not edges:
        return {}
    fids = list({e["fid"] for e in edges})
    since = {r["uid"]: r.get("first_seen_ts") for r in await db.app_students.find({"uid": {"$in": fids}}, {"_id": 0, "uid": 1, "first_seen_ts": 1}).to_list(len(fids))}
    links = {(n["uid"], n["from_uid"]) for n in await db.rf_notices.find(
        {"kind": "friend_added", "via": "link", "$or": [{"uid": {"$in": fids}, "from_uid": {"$in": list(first)}}, {"uid": {"$in": list(first)}, "from_uid": {"$in": fids}}]},
        {"_id": 0, "uid": 1, "from_uid": 1}).to_list(20_000)}
    out = {}
    for e in edges:
        uid, fid = e["uid"], e["fid"]
        theirs = since.get(fid)  # no row: they have not opened the app since this began, so they were there before
        if uid in out or (theirs is not None and theirs >= first[uid]):
            continue
        out[uid] = {"uid": fid, "at": datetime.fromtimestamp(e["ts"], timezone.utc).isoformat(timespec="seconds"),
                    "via": "match_link" if (fid, uid) in links or (uid, fid) in links else "friend_code"}
    return out
