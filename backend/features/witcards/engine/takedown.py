"""Owner (17 Dec): takedown kill switch. A blocked image or domain is swapped for the card's next-best figure within ~20 s (DB flag,
no app update). One line per complaint:
    cd /app/backend && python -m features.witcards.engine.takedown --domain example.com --why "owner complaint 17 Dec"
    cd /app/backend && python -m features.witcards.engine.takedown --image <figure key | source page URL>
    cd /app/backend && python -m features.witcards.engine.takedown --domain example.com --undo
    cd /app/backend && python -m features.witcards.engine.takedown --list"""
import argparse
from datetime import datetime, timezone

from .core import db


def block(value: str, kind: str, why: str = "", undo: bool = False) -> dict:
    v = value.strip().lower().removeprefix("www.") if kind == "domain" else value.strip()
    db()["webimg_block"].update_one({"_id": v}, {"$set": {"kind": kind, "active": not undo, "why": why, "at": datetime.now(timezone.utc).isoformat()}}, upsert=True)
    q = {"$or": [{"figure.source_url": {"$regex": v.replace(".", r"\.")}}, {"figure.image_url": {"$regex": v.replace(".", r"\.")}}]} if kind == "domain" else \
        {"$or": [{"figure.key": v}, {"figure.source_url": v}, {"figure.image_url": v}]}
    return {"blocked" if not undo else "restored": v, "kind": kind, "cards_affected": db()["witcards"].count_documents(q)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--domain")
    g.add_argument("--image")
    g.add_argument("--list", action="store_true")
    ap.add_argument("--why", default="")
    ap.add_argument("--undo", action="store_true")
    a = ap.parse_args()
    if a.list:
        for r in db()["webimg_block"].find({}):
            print(r)
    else:
        print(block(a.domain or a.image, "domain" if a.domain else "image", a.why, a.undo))
