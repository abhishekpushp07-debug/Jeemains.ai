"""Store review logins for the App Store and Google Play reviewers (30 Nov 2026).

Three ordinary website accounts made through the app's own sign-up; their names start with TEST, so every CEO number
leaves them out. What each one may not do is decided here, on this server, by the website account id
(review_accounts.json): no phone-number shortcut, no password inside the app. A change to the list reaches the
published app with the next Publish.
  A  the full review login: its PIN cannot be changed or reset and it cannot be deleted, so it works for every review.
  B  App Store's account-deletion test, C  Google Play's: each may be deleted (that is what it is for), but its PIN
     cannot be reset (Forgot PIN has no OTP, so anybody who knows the number could otherwise lock the reviewer out).
A deleted B or C cannot sign in again, like any student; the owner panel's "Cancel request" lets it sign in again.
Its website account is never deleted for this.
Live checks (opt-in, they use Forgot PIN tries): RUN_LIVE_REVIEW=1 pytest tests/test_iter177_ceo_numbers_review_live.py.
"""
import json
import os

from fastapi.responses import Response

with open(os.path.join(os.path.dirname(__file__), "review_accounts.json"), encoding="utf-8") as _file:
    ACCOUNTS = json.load(_file)["accounts"]  # website account id -> {"label": ..., "blocks": [...]}

DEMO = ("This is the review demo account. Its PIN cannot be changed and it cannot be deleted. "
        "To test account deletion, use the second login in the review notes.")
NO_RESET = "This is a review demo account, so its PIN cannot be reset. Use the PIN given in the review notes."


def refusal(uid, action: str) -> str:
    """The sentence the app shows when this account may not do `action` (pin_change | forgot_pin | delete), else ""."""
    if not isinstance(uid, str) or action not in ((ACCOUNTS.get(uid) or {}).get("blocks") or []):
        return ""
    return DEMO if "delete" in ACCOUNTS[uid]["blocks"] else NO_RESET


async def pin_change_refused(db, sid: str, ask_uid=None):
    """POST auth/pin (Change PIN, through the proxy) by a review login that may not: the answer, in the website's own
    shape. None for everybody else. Whose session it is: the jar says (written at every sign-in and app open); a jar
    that does not say is asked of the website (`ask_uid`, its auth/me), so it is decided by account id either way."""
    if not ACCOUNTS:
        return None
    jar = await db.jl_jars.find_one({"sid": sid}, {"_id": 0, "uid": 1})
    uid = (jar or {}).get("uid")
    if not uid and ask_uid:
        try:
            uid = await ask_uid()
        except Exception:  # the website cannot say: it decides the PIN change itself, as before
            uid = ""
    message = refusal(uid, "pin_change")
    if not message:
        return None
    return Response(json.dumps({"data": None, "error": {"code": "review_account", "message": message}, "meta": {"api_version": "1"}}),
                    status_code=403, media_type="application/json", headers={"Cache-Control": "no-store"})
