"""Physics and Chemistry pictures, pocket 4: a picture on an existing NEET Physics or Chemistry text card, as
pictures/attach.py does for Biology (the same rules): only where the question or its explanation (never the options)
names what the picture shows, never where it gives the answer away or points to a wrong option; one cheap check per
eight pairs, asked of two makers' models (both must pass it); at most PER_PICTURE cards per picture; a failed pair is remembered and never asked again; nothing deleted.

    cd /app/plan/witcircle/v8/factory && python3 pictures_pc/attach_pc.py
"""
import asyncio
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "pictures"))
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import index_pc as X  # noqa: E402
import ncert_index as N  # noqa: E402
from attach import PER_PICTURE, V, both, score_of, view  # noqa: E402
from run import name_ok  # noqa: E402
from run_pc import BATCH, FIGS, GENERIC_PC  # noqa: E402

CHECK_SYS = "You check NEET (India) physics and chemistry practice cards. A picture is shown above the question while the student answers."
CHECK_ASK = """For each item: a question, its options, the correct option, and the picture that would be shown (what it is
and the names of its parts; on the card the part names are covered by letters A, B, C...). Decide:
fits: the picture is directly about what the question asks (the same device, set-up, substance or phenomenon, not just
the same broad subject);
gives_away: seeing the picture tells the answer without knowing it;
misleads: the picture points to a wrong option or shows something the question says is not so.
Reply JSON only: {{"<id>": {{"fits": true|false, "gives_away": true|false, "misleads": true|false}}}}
Items: {items}"""


def specific(name: str) -> bool:
    n = N.norm(name).strip()
    return bool(n) and n not in GENERIC_PC and (len(n) >= 5 or " " in n) and name_ok(name)


async def main():
    d, idx = C.db(), X.load()
    by_ch = {}
    async for f in d[FIGS].find({"status": "ready"}):
        names = [m["text"] for m in f.get("marks", []) if m["letter"] in set(f.get("kept", []))] if f["kind"] == "label" else [f["answer"]]
        by_ch.setdefault(f["chapter"], []).append((f, [n for n in names if specific(n)]))
    used = Counter()
    async for a in d.wc_factory_attach.find({"ok": True, "batch": BATCH}, {"picture": 1}):
        used[a["picture"]] += 1
    made, checked = Counter(), 0
    for chapter, v in idx.items():
        cand = by_ch.get(chapter) or []
        if not cand:
            continue
        cards = await d.rf_cards.find({"exam": "NEET", "subject": v["subject"], "chapter": chapter, "retired": {"$ne": True}, "diagram": None,
                                       "batch": {"$exists": False}}, {"_id": 0, "id": 1, "prompt": 1, "options": 1, "answer": 1, "explain": 1}).to_list(None)
        pairs = []
        for c in cards:
            rec = await d.wc_factory_attach.find_one({"_id": c["id"]}) or {}
            if rec.get("ok") and rec.get("v") == V:
                continue
            tried = set(rec.get("tried") or [])
            body = N.norm(c["prompt"] + " " + (c.get("explain") or ""))
            opts = [N.norm(str(o)) for o in c["options"]]
            best = None
            for f, names in cand:
                if f["_id"] in tried or used[f["_id"]] >= PER_PICTURE:
                    continue
                s = score_of(f, names, body, opts)
                if s >= 1 and (best is None or (s, -used[f["_id"]]) > (best[0], -used[best[1]["_id"]])):
                    best = (s, f, names)
            if best:
                used[best[1]["_id"]] += 1
                pairs.append((c, best[1], best[2], best[0], rec))
        for i in range(0, len(pairs), 8):
            part = pairs[i:i + 8]
            items = [{"_id": p[0]["id"], "pair": p} for p in part]
            got = await C.ask(d, "pc-attach", C.CHEAP, CHECK_SYS, CHECK_ASK, items, lambda it: view(it["pair"][:3]))
            # two makers' models must both pass a pair ("water" is in many questions a water model would only decorate)
            got = both(got, await C.ask(d, "pc-attach", C.CHEAP2, CHECK_SYS, CHECK_ASK, items, lambda it: view(it["pair"][:3])))
            checked += len(part)
            for it in items:
                c, f, names, s, rec = it["pair"]
                r = got.get(c["id"])
                if r is None:
                    used[f["_id"]] -= 1
                    continue
                ok = bool(r.get("fits")) and not r.get("gives_away") and not r.get("misleads")
                if not ok:
                    used[f["_id"]] -= 1
                doc = {"_id": c["id"], "picture": f["_id"], "kind": f["kind"], "chapter": chapter, "batch": BATCH, "score": s, "v": V,
                       "ok": ok, "check": r, "tried": sorted(set(rec.get("tried") or []) | ({f["_id"]} if not ok else set()))}
                if rec and rec.get("picture") != f["_id"]:
                    doc["before"] = {k: rec.get(k) for k in ("picture", "ok", "v", "check")}
                await d.wc_factory_attach.replace_one({"_id": c["id"]}, doc, upsert=True)
                made[chapter] += ok
        print(f"{chapter[:40]:40} pairs {len(pairs):4} ok {made[chapter]:4}", flush=True)
    print("checked", checked, "ok now", sum(made.values()), "ok in all", await d.wc_factory_attach.count_documents({"ok": True, "batch": BATCH}))


if __name__ == "__main__":
    asyncio.run(main())
