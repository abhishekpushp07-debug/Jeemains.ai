# Phase 59 Q-562 helper: prepare / read test-9's Important marks (preview only, TEST account).
# usage: python marks59.py prep|read
import json, os, sys, urllib.request
sys.path.insert(0, "/app/backend")
from features.accounts.test_accounts import T  # noqa: E402

B = "http://localhost:8001/api"  # the helper talks to the backend directly


def call(method, path, body=None, token=None):
    req = urllib.request.Request(B + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json", **({"Authorization": f"Bearer {token}"} if token else {})})
    return json.loads(urllib.request.urlopen(req, timeout=30).read() or b"{}")


tok = call("POST", "/account/signin", {"phone": T.phone(9), "pin": T.pin(9)})["token"]
if sys.argv[1] == "prep":  # two cards already Important on the server; one of them will also be saved offline as guest
    call("PUT", "/me/favourites", {"cards": sys.argv[2].split(","), "chapters": []}, tok)
m = call("GET", "/me/witcards", token=tok)
print(json.dumps({"fav_cards": m["fav_cards"], "n": len(m["fav_cards"]), "unique": len(set(m["fav_cards"]))}))
call("POST", "/account/signout", {}, tok)
