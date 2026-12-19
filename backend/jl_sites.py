"""Which website a student's account lives on (owner, 20 Dec 2026): in the app's NEET section a student signs in and signs
up with NeetLive's number + PIN; JEE students with jeelive.ai's, as always; and a student already signed in keeps their
account (a NEET student on a jeelive.ai account stays on it). NeetLive answers the same API as jeelive.ai, in the same
shape: only the address and the key change (memory/neetlive_app/NEETLIVE_APP_API_V1.md).

- jeelive: JEELIVE_API, key APP_SERVER_KEY; a student's player id is the website's id, as always.
- neetlive: NEETLIVE_API (default https://neetlive.ai/api, the address rf_website.py uses too) and NEETLIVE_SERVER_KEY,
  NeetLive's accounts/tests key (NEETLIVE_APP_KEY is its Rapid Fire key: neither opens the other's doors). A student's
  player id is "nl-" + NeetLive's id, the one the browser arena gives the same student (rf_website.py), so one student is
  one player in the app and in the browser, and never shares a record with a jeelive.ai student.

A phone's session (its jar in jl_jars) carries its site; a jar without one is jeelive.ai's. A sign-in or a sign-up goes to
the site the phone asks for (X-JL-Site: neetlive, sent by a NEET run of the app); NeetLive is given only while the owner's
NEET switch is on (and safe mode off) and NeetLive's key is in. Every other call goes to the jar's own site. Each site has
its own shield (website_shield.py), so one website's trouble never shuts the other. Nothing is deleted here."""
import json
import os
from dataclasses import dataclass, field

from website_shield import Shield, shield as jeelive_shield

RELAY_MIN = 24  # both websites take a key of 24 characters or more


@dataclass(frozen=True)
class AccountSite:
    key: str
    api_env: str
    api_default: str
    key_env: str
    uid_prefix: str
    shield: Shield = field(compare=False)

    @property
    def api(self) -> str:
        return (os.environ.get(self.api_env) or self.api_default).rstrip("/")

    def relay_key(self) -> str:
        key = os.environ.get(self.key_env, "").strip()
        return key if len(key) >= RELAY_MIN else ""

    def uid(self, website_id) -> str:
        """The player id this server keeps for the website's id ("" for no id)."""
        return self.uid_prefix + website_id if isinstance(website_id, str) and website_id else ""


JEELIVE = AccountSite("jeelive", "JEELIVE_API", "https://jeelive.ai/api", "APP_SERVER_KEY", "", jeelive_shield)
NEETLIVE = AccountSite("neetlive", "NEETLIVE_API", "https://neetlive.ai/api", "NEETLIVE_SERVER_KEY", "nl-", Shield())
SITES = {s.key: s for s in (JEELIVE, NEETLIVE)}
HEADER = "X-JL-Site"  # asked by the phone, and told back on every relayed answer


def of_url(url: str) -> AccountSite:
    """The site a call goes to, by its address (jeelive.ai for every address that is not NeetLive's)."""
    n = NEETLIVE.api
    if n and n != JEELIVE.api and (url == n or url.startswith(n + "/")):
        return NEETLIVE
    return JEELIVE


def of_jar(jar) -> AccountSite:
    return SITES.get((jar or {}).get("site") or JEELIVE.key, JEELIVE)


async def asked(db, request) -> AccountSite:
    """The site this phone asks to sign in on: NeetLive only from a NEET run, while NEET is open and its key is in."""
    if request.headers.get("x-jl-site", "").strip().lower() != NEETLIVE.key or not NEETLIVE.relay_key():
        return JEELIVE
    import witcircle  # the owner's switches (read again every 30 s); imported here, as witcircle's own users do
    return NEETLIVE if (await witcircle.public(db)).get("neet") else JEELIVE


async def session_site(db, request) -> AccountSite | None:
    """The site of the account this phone is signed in to (its jar), or None when it has no session."""
    sid = request.headers.get("x-jl-sid", "")
    jar = await db.jl_jars.find_one({"sid": sid}, {"_id": 0, "site": 1, "cookies": 1}) if sid else None
    return of_jar(jar) if (jar or {}).get("cookies") else None


async def of_request(db, request) -> AccountSite:
    """The site of the account this phone is signed in to (its jar), else the one it asks for."""
    return await session_site(db, request) or await asked(db, request)


def player_ids(site: AccountSite, path: str, content: bytes) -> bytes:
    """NeetLive's account answers name the student by NeetLive's id; the app knows every student by their player id (the
    one Rapid Fire and every record here use), so its auth answers carry that id. jeelive.ai's answers pass untouched."""
    if not site.uid_prefix or not path.startswith("auth/") or not content:
        return content
    try:
        body = json.loads(content)
    except ValueError:
        return content
    inner = body.get("data") if isinstance(body, dict) and isinstance(body.get("meta"), dict) else body
    changed = False
    for user in (inner, inner.get("user") if isinstance(inner, dict) else None):
        uid = user.get("id") if isinstance(user, dict) else None
        if isinstance(uid, str) and uid and ("phone" in user or "role" in user) and not uid.startswith(site.uid_prefix):
            user["id"] = site.uid_prefix + uid
            changed = True
    return json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode() if changed else content
