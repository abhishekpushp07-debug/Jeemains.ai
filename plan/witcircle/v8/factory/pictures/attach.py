"""Biology pictures, pocket 5: a picture on an existing text card. Only where the card is about what the picture shows
and never where it would give the answer away or point to a wrong option:
1. free: the question or its explanation (never the options) names what the picture shows (a diagram's own part
   names, or the photo's organism); a photo is never used when its name or group is in an option;
2. one cheap check per pair (eight pairs a call): fits the question, does not give the answer away, does not mislead.
The card's words are not touched; the picture is shown above them while the student answers. At most PER_PICTURE
cards per picture. A pair that failed is remembered on the card's record ("tried") and never asked again; nothing is
deleted (a record that failed keeps ok: false).

    cd /app/plan/witcircle/v8/factory && python3 pictures/attach.py
"""
import asyncio
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import ncert_index as N  # noqa: E402
from run import BATCH, GENERIC, name_ok  # noqa: E402

PER_PICTURE = 25
V = 2

CHECK_SYS = "You check NEET (India) biology practice cards. A picture is shown above the question while the student answers."
CHECK_ASK = """For each item: a question, its options, the correct option, and the picture that would be shown (what it is
and the names of its parts; on the card the part names are covered by letters A, B, C...). Decide:
fits: the picture is directly about what the question asks (not just the same broad subject, not a different organism or
process: a gymnosperm life cycle does not fit an angiosperm question);
gives_away: seeing the picture tells the answer without knowing it;
misleads: the picture points to a wrong option or shows something the question says is not so.
Reply JSON only: {{"<id>": {{"fits": true|false, "gives_away": true|false, "misleads": true|false}}}}
Items: {items}"""


CV = 4  # a context-only photo's pair (pictures/context.py): CONTEXT_ASK, two makers' models must both pass it (3: one model)
CONTEXT_ASK = """For each item: a question, its options, the correct option, and a photograph that would be shown above it
(what the photo library says it shows, and the photo's own title). Decide:
fits: the photo shows the very thing the question is about (the organism, organ, cell, structure or device the question
names or asks about), not just a relative of it or the same broad subject: a Gram-stained pus smear does not fit a
question on Azotobacter; a flower close-up does not fit a question matching plants to their aestivation;
gives_away: seeing the photo tells the answer without knowing it;
misleads: the photo points to a wrong option or shows something the question says is not so.
Reply JSON only: {{"<id>": {{"fits": true|false, "gives_away": true|false, "misleads": true|false}}}}
Items: {items}"""


def specific(name: str) -> bool:
    n = N.norm(name).strip()
    return bool(n) and n not in GENERIC and (len(n) >= 6 or " " in n) and name_ok(name)


def score_of(f, names, body: str, opts: list) -> int:
    if f["kind"] == "photo":
        n = N.norm(f["answer"]).strip()
        group = [w for w in N.norm(f.get("group") or "").split() if len(w) >= 5]
        in_opts = any(n in o or (o.strip() and o.strip() in n) or any(w in o for w in group) for o in opts)
        return 3 if f" {n} " in f" {body} " and not in_opts else 0
    return sum((2 if " " in N.norm(x).strip() else 1) for x in names if f" {N.norm(x).strip()} " in f" {body} ")


def view(pair):
    card, f, names = pair
    if f.get("context_only"):  # the library's own title too: "bacterium" alone could be any bacterium (iteration 225 review)
        shows = f"photo the library says shows {f['answer']}, titled \"{f['title'][5:].rsplit('.', 1)[0]}\""
    else:
        shows = (f"photo of {f['answer']} ({f.get('group')})" if f["kind"] == "photo" else
                 f"diagram \"{f['title'][5:].rsplit('.', 1)[0]}\"; its parts: {', '.join(names)}")
    return {"question": card["prompt"], "options": card["options"], "correct": card["options"][card["answer"]], "picture": shows}


async def main():
    d = C.db()
    figs = await d.wc_factory_figures.find({"status": "ready"}).to_list(None)
    by_ch = {}
    for f in figs:
        names = [m["text"] for m in f.get("marks", []) if m["letter"] in set(f.get("kept", []))] if f["kind"] == "label" else [f["answer"]]
        by_ch.setdefault(f["chapter"], []).append((f, [n for n in names if specific(n)]))
    used = Counter()
    async for a in d.wc_factory_attach.find({"ok": True}, {"picture": 1}):
        used[a["picture"]] += 1
    made, checked = Counter(), 0
    for chapter in N.CHAPTERS:
        cand = by_ch.get(chapter) or []
        if not cand:
            continue
        # Biology's own cards: Chemistry has a "Biomolecules" chapter too (its pictures: pictures_pc/attach_pc.py)
        old = await d.rf_cards.find({"exam": "NEET", "subject": "Biology", "chapter": chapter, "retired": {"$ne": True}, "diagram": None, "batch": {"$exists": False}},
                                    {"_id": 0, "id": 1, "prompt": 1, "options": 1, "answer": 1, "explain": 1}).to_list(None)
        new = [{"id": it["card_id"], "prompt": it["stem"], "options": it["options"], "answer": it["key"], "explain": it.get("explain") or ""}
               async for it in d.wc_factory_items.find({"chapter": chapter, "status": {"$in": ["ready", "waiting"]}, "batch": {"$in": ["pilot-1", "bio-text-1"]},
                                                        "picture": {"$exists": False}, "figure": None})]
        pairs = []
        for c in old + new:
            rec = await d.wc_factory_attach.find_one({"_id": c["id"]}) or {}
            if rec.get("ok") and rec.get("v") in (V, CV):
                continue  # recheck() takes the context pairs still at V
            tried = set(rec.get("tried") or [])
            body = N.norm(c["prompt"] + " " + (c.get("explain") or ""))
            opts = [N.norm(o) for o in c["options"]]
            best = None
            for f, names in cand:
                if f["_id"] in tried or used[f["_id"]] >= PER_PICTURE:
                    continue
                s = score_of(f, names, body, opts)
                if s >= 1 and (best is None or (s, -used[f["_id"]]) > (best[0], -used[best[1]["_id"]])):
                    best = (s, f, names)
            if best:
                used[best[1]["_id"]] += 1  # held for this card while it is checked
                pairs.append((c, best[1], best[2], best[0], rec))
        ctx = [p for p in pairs if p[1].get("context_only")]
        rest = [p for p in pairs if not p[1].get("context_only")]
        for part, ask, v in [(ctx[i:i + 8], CONTEXT_ASK, CV) for i in range(0, len(ctx), 8)] + [(rest[i:i + 8], CHECK_ASK, V) for i in range(0, len(rest), 8)]:
            items = [{"_id": p[0]["id"], "pair": p} for p in part]
            got = await C.ask(d, "pic-attach", C.CHEAP, CHECK_SYS, ask, items, lambda it: view(it["pair"][:3]))
            if v == CV:  # the second maker's model too: a pair passes only when both pass it
                got = both(got, await C.ask(d, "pic-attach", C.CHEAP2, CHECK_SYS, ask, items, lambda it: view(it["pair"][:3])))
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
                doc = {"_id": c["id"], "picture": f["_id"], "kind": f["kind"], "chapter": chapter, "batch": BATCH, "score": s, "v": v,
                       "ok": ok, "check": r, "tried": sorted(set(rec.get("tried") or []) | ({f["_id"]} if not ok else set()))}
                if rec and rec.get("picture") != f["_id"]:
                    doc["before"] = {k: rec.get(k) for k in ("picture", "ok", "v", "check")}
                await d.wc_factory_attach.replace_one({"_id": c["id"]}, doc, upsert=True)
                made[chapter] += ok
        print(f"{chapter[:40]:40} pairs {len(pairs):4} ok {made[chapter]:4}", flush=True)
    print("checked", checked, "ok now", sum(made.values()), "ok in all", await d.wc_factory_attach.count_documents({"ok": True, "v": V}))


def both(a: dict, b: dict) -> dict:
    """Two models' verdicts per card: it fits only when both say so, gives away or misleads when either does."""
    out = {}
    for k, x in a.items():
        y = b.get(k)
        if isinstance(x, dict) and isinstance(y, dict):
            out[k] = {"fits": bool(x.get("fits")) and bool(y.get("fits")), "gives_away": bool(x.get("gives_away")) or bool(y.get("gives_away")),
                      "misleads": bool(x.get("misleads")) or bool(y.get("misleads")), "a": x, "b": y}
    return out


async def recheck():
    """Every passed pair on a context-only photo checked again with CONTEXT_ASK (the photo's own title shown). A pair
    that fails now is switched off (ok: false, the earlier verdict kept in "before"); its card can take another picture."""
    d = C.db()
    figs = {f["_id"]: f async for f in d.wc_factory_figures.find({"context_only": True})}
    recs = await d.wc_factory_attach.find({"ok": True, "v": {"$ne": CV}, "picture": {"$in": list(figs)}}).to_list(None)
    off = 0
    for i in range(0, len(recs), 8):
        part = recs[i:i + 8]
        items = []
        for rec in part:
            c = await d.rf_cards.find_one({"id": rec["_id"]}, {"_id": 0, "prompt": 1, "options": 1, "answer": 1})
            if not c:
                it = await d.wc_factory_items.find_one({"card_id": rec["_id"]}, {"stem": 1, "options": 1, "key": 1}) or {}
                c = {"prompt": it.get("stem", ""), "options": it.get("options", []), "answer": it.get("key", 0)}
            items.append({"_id": rec["_id"], "pair": (c, figs[rec["picture"]], [figs[rec["picture"]]["answer"]]), "rec": rec})
        got = await C.ask(d, "pic-attach", C.CHEAP, CHECK_SYS, CONTEXT_ASK, items, lambda it: view(it["pair"]))
        got = both(got, await C.ask(d, "pic-attach", C.CHEAP2, CHECK_SYS, CONTEXT_ASK, items, lambda it: view(it["pair"])))
        for it in items:
            r, rec = got.get(it["_id"]), it["rec"]
            if r is None:
                continue
            ok = bool(r.get("fits")) and not r.get("gives_away") and not r.get("misleads")
            before = {k: rec.get(k) for k in ("picture", "ok", "v", "check")}
            await d.wc_factory_attach.update_one({"_id": rec["_id"]}, {"$set": {"ok": ok, "v": CV, "check": r, "before": before,
                **({} if ok else {"tried": sorted(set(rec.get("tried") or []) | {rec["picture"]}), "why": "the stricter context check, two models (iteration 225)"})}})
            off += not ok
    print("context pairs checked again", len(recs), "switched off", off)


if __name__ == "__main__":
    asyncio.run(recheck() if sys.argv[1:] == ["recheck"] else main())
