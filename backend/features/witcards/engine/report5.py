"""Owner (19 Dec): the every-5-chapters report - cards, text-box share, true coverage, cost, projection vs $200, 3 sample ids."""
import re
import sys
from collections import defaultdict

from . import gold as G
from .bio_targets import targets
from .core import BUCKETS, GLOBAL_CAP, db

LOG = "/app/backend/.runlogs/lane160.log"
DEPTH_PER_CARD = 0.0146  # Human Reproduction pilot: $0.9752 / 67 new live cards


def main(names: list) -> str:
    W, S = db()["witcards"], db()["wc_spend"]
    log = open(LOG, errors="ignore").read()
    cov = {m.group(1): (float(m.group(2)), float(m.group(3))) for m in re.finditer(r"^PF (\S+) ([\d.]+) need ([\d.]+)", log, re.M)}
    under = set(re.findall(r"^SHIP-UNDER-BAR (\S+)", log, re.M))
    TX = set(G.TEXT_FAMILIES)
    out = ["| chapter | cards | text share | coverage / bar | cost | samples |", "|---|---|---|---|---|---|"]
    for ch in names:
        cs = list(W.find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0, "id": 1, "figure.family": 1, "figure.kind": 1}))
        if not cs:
            continue
        tx = sum((c.get("figure") or {}).get("family") in TX for c in cs)
        cost = sum(r["usd"] for r in S.find({"chapter": {"$regex": "^" + re.escape(ch)}}, {"usd": 1}))
        pics = [c["id"] for c in cs if (c.get("figure") or {}).get("family") not in TX]
        txt = [c["id"] for c in cs if (c.get("figure") or {}).get("family") in TX]
        samp = (pics[len(pics) // 3:len(pics) // 3 + 1] + pics[2 * len(pics) // 3:2 * len(pics) // 3 + 1] + txt[len(txt) // 2:len(txt) // 2 + 1])[:3]
        c_, n_ = cov.get(ch, (None, None))
        out.append(f"| {ch} | {len(cs)} | {tx / len(cs):.3f} | {c_} / {n_}{' (shipped under bar)' if ch in under else ''} | ${cost:.3f} | {', '.join(samp)} |")
    spent = defaultdict(float)
    for r in S.find({}, {"bucket": 1, "usd": 1}):
        spent[r.get("bucket") or "pilot"] += r["usd"]
    tot = sum(spent.values())
    bio_live = W.count_documents({"chapter_id": {"$regex": "^neet-bio-"}, "hidden": {"$ne": True}})
    depth_left = BUCKETS["biology-depth"] - spent.get("biology-depth", 0)
    out += ["", f"Spent ${tot:.2f} of ${GLOBAL_CAP:.0f} (left ${GLOBAL_CAP - tot:.2f}; breadth buckets left: "
            + ", ".join(f"{b} ${BUCKETS[b] - spent.get(b, 0):.2f}" for b in ("biology", "maths", "chemistry", "physics", "repass", "reserve")) + ").",
            f"Biology live {bio_live}; projected final Biology = breadth ({bio_live} now + remaining breadth chapters) + biology-depth "
            f"${depth_left:.2f} / ${DEPTH_PER_CARD} ≈ {int(depth_left / DEPTH_PER_CARD)} depth cards (target {sum(targets().values())})."]
    return "\n".join(out)


if __name__ == "__main__":
    print(main(sys.argv[1:]))
