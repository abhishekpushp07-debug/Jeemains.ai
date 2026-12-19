"""Root (iteration 99): the numfix equivalent for NEET-plus - every number on a NEET-plus card must be in its pre-2023 / Lab Manual source.
A sentence carrying an unsourced number is removed ($0); a field left too short is dropped (example) or the card is held for review."""
import re

from .core import db

NUM = re.compile(r"(?<![\w.])(?:~|≈|about )?(\d+(?:[.,]\d+)?)(?![\w.]*\d)")
SKIP = re.compile(r"\b(?:Step|step|Exp|Exercise|Fig(?:ure)?|section|Unit|Class|XI|XII)\s*\.?\s*$")
FIELDS = ("gist", "core", "shortcut", "insight", "trap", "example")


def _norm(t: str) -> str:
    return re.sub(r"(?<=\d),(?=\d{3})", "", t)


def unsourced(text: str, src: str) -> list:
    src = _norm(src)
    have = set(re.findall(r"\d+(?:\.\d+)?", src))
    out = []
    for m in NUM.finditer(_norm(text)):
        n = m.group(1).replace(",", "")
        if SKIP.search(text[:m.start()]):
            continue
        if n not in have:
            out.append(n)
    return out


def clean_card(c: dict, src: str) -> dict:
    """{field: new text} for fields whose unsourced-number sentences were removed; {} when the card is clean."""
    new = {}
    for f in FIELDS:
        t = str(c.get(f) or "")
        if not t or not unsourced(t, src):
            continue
        from .textsafe import sentences  # iteration 100: decimal- and bracket-safe
        sents = sentences(t)
        keep = [s for s in sents if not unsourced(s, src)]
        new[f] = " ".join(keep).strip()
    return new


def gate(ch: str, sub: str, src: str, apply: bool) -> dict:
    W = db()["witcards"]
    res = {"checked": 0, "cleaned": [], "held": []}
    for c in W.find({"chapter_id": ch, "subtopic_id": sub, "hidden": {"$ne": True}}, {"_id": 0}):
        res["checked"] += 1
        new = clean_card(c, src)
        if not new:
            continue
        bad = {f: unsourced(str(c.get(f) or ""), src) for f in new}
        short = [f for f, v in new.items() if f in ("gist", "core") and len(v.split()) < (8 if f == "gist" else 60)]
        if short:  # the card's own teaching rests on the number: hold it for review, never publish an unsourced figure
            res["held"].append({"id": c["id"], "numbers": bad})
            if apply:
                W.update_one({"id": c["id"]}, {"$set": {"hidden": True, "hidden_reason": f"iteration-99 NEET-plus number gate: {bad} not in the pre-2023 source"}})
            continue
        if "example" in new and len(new["example"].split()) < 15:
            new["example"] = None
        res["cleaned"].append({"id": c["id"], "numbers": bad})
        if apply:
            W.update_one({"id": c["id"]}, {"$set": new, "$push": {"text_history": {"event": "iteration-99 NEET-plus number gate", "old": {f: c.get(f) for f in new}}}})
    return res
