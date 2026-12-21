"""Phase 91 (REQ-9122): the ONE identity adapter. Maps the app's signed-in account or guest to an opaque Match player id, so the
Match module never stores app ids and can be lifted out (replace this file only). The only import from outside features/match."""
import hashlib
import re
from typing import Optional

from core.db import get_db
from features.accounts.router import current  # app adapter boundary (module-boundary check allows it here only)

GUEST = re.compile(r"[A-Za-z0-9_-]{8,64}")


class NoPlayer(Exception):
    pass


def _mp(app_id: str) -> str:
    return "mp_" + hashlib.sha256(f"witcards:{app_id}".encode()).hexdigest()[:24]


async def player(authorization: Optional[str], guest: Optional[str]) -> dict:
    """{"player_id": "mp_…", "kind": "account" | "guest"}; NoPlayer when neither a live session nor a valid guest id."""
    if authorization:
        acc, _ = await current(get_db(), authorization)
        if acc:
            return {"player_id": _mp(f"a:{acc['_id']}"), "kind": "account"}
    if guest and GUEST.fullmatch(guest):
        return {"player_id": _mp(f"g:{guest}"), "kind": "guest"}
    raise NoPlayer()
