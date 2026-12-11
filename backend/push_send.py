"""Notifications sent straight through the owner's own Firebase (Android) and Apple (iPhone) accounts (Phase 2, 30 Nov 2026).

No Expo push service and no Emergent credits: this server talks to Google's FCM HTTP v1 API and to Apple's APNs itself.
  - Android: FCM_SERVICE_ACCOUNT_JSON (the Firebase service account key, the whole JSON) gives a short-lived Google
    OAuth token (scope firebase.messaging); google-auth renews it a few minutes before it runs out.
  - iPhone: APNS_KEY_P8 (the text of the .p8 key), APNS_KEY_ID and APNS_TEAM_ID give an ES256 provider token, kept for
    50 minutes (Apple refuses one older than an hour). The topic is the bundle id in frontend/app.json. Store and
    TestFlight builds use Apple's production host; an address from a development build is tried once on the sandbox
    host, and the caller remembers that (`env`).
  - A key that is not set only switches its platform off (`ready()`); nothing else in the app changes.
Every answer is one of: "ok"; "dead" (the address is gone for good: that phone is switched off by the caller); "failed"
(try again later, or a key problem: `reason` says which). A token, a key or a message text never goes into a log.

The phone reads `screen` (which screen a tap opens) and `send` (which send it was) from the payload's "body" (Android:
data["body"] as JSON text; iPhone: the top-level "body" dictionary), the shape expo-notifications reads as `data`."""
import asyncio
import hashlib
import json
import logging
import os
import re
import time
from pathlib import Path

import httpx
import jwt

logger = logging.getLogger("push")
FCM_SCOPE = "https://www.googleapis.com/auth/firebase.messaging"
FCM_URL = "https://fcm.googleapis.com/v1/projects/{}/messages:send"
APNS_HOSTS = {"production": "https://api.push.apple.com", "sandbox": "https://api.sandbox.push.apple.com"}
APP_JSON = Path(__file__).resolve().parent.parent / "frontend/app.json"
BUNDLE_FALLBACK = "com.witcircle.app"  # Witcircle (owner, 11 Dec 2026); the JEELIVE iPhone app never reached the App Store
CHANNEL = "default"  # the Android channel the phone makes before asking (src/push/push.ts)
APPLE_TOKEN_SECONDS = 50 * 60
FAKE_APNS = "0" * 64  # used only by check_keys: Apple answers BadDeviceToken when the key itself is good
FAKE_FCM = "jeelive-key-check"

_http = None


def http() -> httpx.AsyncClient:
    """One shared HTTP/2 client: many sends share a few connections to Google and Apple."""
    global _http
    if _http is None or _http.is_closed:
        _http = httpx.AsyncClient(http2=True, timeout=httpx.Timeout(15, connect=10),
                                  limits=httpx.Limits(max_connections=40, max_keepalive_connections=20))
    return _http


def bundle_id() -> str:
    try:
        return json.loads(APP_JSON.read_text())["expo"]["ios"]["bundleIdentifier"]
    except Exception:  # noqa: BLE001 - the app.json of this same project; the known id if it cannot be read
        return BUNDLE_FALLBACK


class KeyTrouble(Exception):
    """The platform's key is not set, cannot be read, or Google / Apple refused it."""


class _Google:
    def __init__(self):
        self.raw, self.creds, self.project, self.lock = None, None, None, asyncio.Lock()

    def load(self):
        raw = os.environ.get("FCM_SERVICE_ACCOUNT_JSON", "").strip()
        if raw != self.raw:  # read again when the key changes (a new key is used without a restart)
            self.raw, self.creds, self.project = raw, None, None
            if raw:
                try:
                    from google.oauth2 import service_account
                    info = json.loads(raw)
                    self.creds = service_account.Credentials.from_service_account_info(info, scopes=[FCM_SCOPE])
                    self.project = info.get("project_id") or None
                except Exception:  # noqa: BLE001 - not a service account key: Android stays off
                    self.creds = self.project = None
        return self.creds

    def ready(self) -> bool:
        return bool(self.load() and self.project)

    async def token(self) -> str:
        creds = self.load()
        if not creds or not self.project:
            raise KeyTrouble("firebase_key_missing")
        if not creds.valid:
            async with self.lock:
                if not creds.valid:
                    from google.auth.transport.requests import Request
                    try:
                        await asyncio.to_thread(creds.refresh, Request())
                    except Exception as trouble:  # noqa: BLE001
                        raise KeyTrouble("firebase_key_refused") from trouble
        return creds.token


class _Apple:
    def __init__(self):
        self.made, self.jwt, self.of = 0.0, "", ""

    @staticmethod
    def parts():
        key = os.environ.get("APNS_KEY_P8", "").strip().replace("\\n", "\n")
        kid, team = os.environ.get("APNS_KEY_ID", "").strip(), os.environ.get("APNS_TEAM_ID", "").strip()
        if key:  # however it was pasted (one line, without its first and last lines): the .p8 file's own shape again
            body = re.sub(r"-----[A-Z ]+-----|\s+", "", key)
            key = "-----BEGIN PRIVATE KEY-----\n" + "\n".join(body[i:i + 64] for i in range(0, len(body), 64)) + "\n-----END PRIVATE KEY-----"
        return key, kid, team

    def ready(self) -> bool:
        return all(self.parts())

    def token(self, fresh: bool = False) -> str:
        key, kid, team = self.parts()
        if not (key and kid and team):
            raise KeyTrouble("apple_key_missing")
        of = hashlib.sha256(f"{kid}|{team}|{key}".encode()).hexdigest()
        if fresh or of != self.of or time.time() - self.made > APPLE_TOKEN_SECONDS:
            try:
                self.jwt = jwt.encode({"iss": team, "iat": int(time.time())}, key, algorithm="ES256", headers={"kid": kid})
            except Exception as trouble:  # noqa: BLE001 - not a readable .p8 key
                raise KeyTrouble("apple_key_unreadable") from trouble
            self.made, self.of = time.time(), of
        return self.jwt


google, apple = _Google(), _Apple()


def ready() -> dict:
    return {"android": google.ready(), "ios": apple.ready()}


def _wait(response) -> float:
    try:
        return min(5.0, max(0.5, float(response.headers.get("retry-after", "1"))))
    except ValueError:
        return 1.0


async def send_fcm(token: str, note: dict, validate: bool = False):
    """(result, reason). `note`: title, body, screen, send."""
    try:
        bearer = await google.token()
    except KeyTrouble as trouble:
        return "failed", str(trouble)
    message = {"token": token, "notification": {"title": note["title"], "body": note["body"]},
               "data": {"body": json.dumps({"screen": note["screen"], "send": note["send"]}, separators=(",", ":"))},
               "android": {"priority": "high", "notification": {"channel_id": CHANNEL, "sound": "default"}}}
    payload = {"message": message, **({"validate_only": True} if validate else {})}
    for attempt in (0, 1):
        try:
            r = await http().post(FCM_URL.format(google.project), json=payload,
                                  headers={"Authorization": "Bearer " + bearer, "Content-Type": "application/json; UTF-8"})
        except httpx.HTTPError:
            if attempt:
                return "failed", "no_answer"
            await asyncio.sleep(1)
            continue
        if r.status_code == 200:
            return "ok", ""
        try:
            error = r.json().get("error", {})
        except ValueError:
            error = {}
        status = error.get("status", "")
        codes = {d.get("errorCode") for d in error.get("details", []) if isinstance(d, dict)}
        if r.status_code == 404 or status == "NOT_FOUND" or "UNREGISTERED" in codes:
            return "dead", "unregistered"
        if "SENDER_ID_MISMATCH" in codes:
            return "dead", "other_firebase_project"
        if r.status_code == 400:  # a bad address, or a bad message: only the address's own trouble makes it dead
            text = (error.get("message") or "").lower()
            return ("dead", "bad_address") if "registration token" in text else ("failed", "bad_message")
        if r.status_code in (401, 403):  # the key, or the Cloud Messaging API is off in the Firebase project
            google.raw = None  # the key is read (and a new Google token made) again next time
            return "failed", "firebase_key_refused"
        if r.status_code in (429, 500, 502, 503, 504) and not attempt:
            await asyncio.sleep(_wait(r))
            continue
        return "failed", "busy" if r.status_code in (429, 500, 502, 503, 504) else f"http_{r.status_code}"
    return "failed", "busy"


async def send_apns(token: str, note: dict, env: str = "production"):
    """(result, reason, env): env is where the address answered ("sandbox" for a development build)."""
    token = re.sub(r"[<>\s]", "", token).lower()
    payload = {"aps": {"alert": {"title": note["title"], "body": note["body"]}, "sound": "default"},
               "body": {"screen": note["screen"], "send": note["send"]}}
    hosts = [env] + [e for e in APNS_HOSTS if e != env] if env in APNS_HOSTS else list(APNS_HOSTS)
    fresh = False
    for i, where in enumerate(hosts[:2]):
        for attempt in (0, 1):
            try:
                headers = {"authorization": "bearer " + apple.token(fresh), "apns-topic": bundle_id(), "apns-push-type": "alert",
                           "apns-priority": "10", "apns-expiration": str(int(time.time()) + 86400)}
            except KeyTrouble as trouble:
                return "failed", str(trouble), env
            try:
                r = await http().post(f"{APNS_HOSTS[where]}/3/device/{token}", json=payload, headers=headers)
            except httpx.HTTPError:
                if attempt:
                    return "failed", "no_answer", env
                await asyncio.sleep(1)
                continue
            if r.status_code == 200:
                return "ok", "", where
            try:
                reason = r.json().get("reason", "")
            except ValueError:
                reason = ""
            if reason == "ExpiredProviderToken" and not fresh:
                fresh = True
                continue
            if reason in ("InvalidProviderToken", "ExpiredProviderToken", "MissingProviderToken"):
                return "failed", "apple_key_refused", env
            if r.status_code == 410 or reason in ("Unregistered", "ExpiredToken"):
                return "dead", "unregistered", where
            if reason == "BadDeviceToken" and i == 0:
                break  # perhaps a development build's address: try the other host once
            if reason in ("BadDeviceToken", "DeviceTokenNotForTopic", "TopicDisallowed"):
                return "dead", "bad_address", env
            if r.status_code in (429, 500, 503) and not attempt:
                await asyncio.sleep(_wait(r))
                continue
            return "failed", "busy" if r.status_code in (429, 500, 503) else (reason or f"http_{r.status_code}"), env
    return "dead", "bad_address", env


async def check_keys() -> dict:
    """Asks Google and Apple whether the saved keys work, with no phone involved: a made-up address is refused as an
    address (the key was accepted) or the key itself is refused. Sends nothing to anybody."""
    out = {}
    note = {"title": "Key check", "body": "Key check", "screen": "home", "send": "check"}
    if not google.ready():
        out["android"] = {"state": "not_set"}
    else:
        result, reason = await send_fcm(FAKE_FCM, note, validate=True)
        out["android"] = {"state": "ready" if result == "dead" or result == "ok" else "trouble", "reason": "" if result != "failed" else reason,
                          "project": google.project}
    if not apple.ready():
        out["ios"] = {"state": "not_set"}
    else:
        result, reason, _ = await send_apns(FAKE_APNS, note)
        out["ios"] = {"state": "ready" if result == "dead" else "trouble", "reason": "" if result == "dead" else reason, "bundle": bundle_id()}
    return out
