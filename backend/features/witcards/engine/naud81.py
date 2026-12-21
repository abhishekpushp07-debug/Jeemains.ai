"""Root (20 Dec): every live NEET-plus card at the TOP of the final strong-model audit queue, $0. Each sentence of the card's text is
checked against the card's OWN quoted source (pre-2023 NCERT section / Lab Manual Ex 11 + 5.11 / the linked NEET question + answer /
fam80 notes); a sentence whose content words the source does not carry, or that reads as speculative filler, is flagged for the audit.
Report-only: no card is changed.   python -m features.witcards.engine.naud81"""
import json
import re

from .core import db

OUT = "/app/memory/product/phase62/final_audit_queue_neetplus.json"
LOW = 0.4  # calibrated 20 Dec: the hand-caught filler sentences score 0.12-0.38; ~20 % of s91/s92 sentences fall below 0.4
FIELDS = ("gist", "core", "example", "insight", "trap", "shortcut")
STOP = set("""this that these those with from into onto upon over under than then there their they them which while where when what
whose also only very more most such each every other some many much into within without about after before between because being
been were have has had does done will would shall should could must thus hence here like same both either neither often usually
typically generally always never just even still well example illustrative called known means mean refers refer termed term form forms
found seen shows show given gives give type types part parts case cases kind kinds role note remember think imagine used uses using""".split())
FILLER = re.compile(r"\b(adaptation|adapted|ensures?|ensuring|protects?|protection|optimi[sz]e|efficient|efficiency|strategy|strategies|"
                    r"evolutionar\w*|advantage\w*|fixed within|ceases to|genetic trait|predictable|herbivor\w*|helps? (?:the|to)|"
                    r"designed to|in order to)\b", re.I)


def _stem(w: str) -> str:
    for suf in ("ations", "ation", "ings", "ing", "ies", "es", "ed", "s"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def _toks(t: str) -> set:
    return {_stem(w) for w in re.findall(r"[a-z][a-z\-]{3,}", (t or "").lower()) if w not in STOP}


def _sources() -> dict:
    """subtopic suffix / chapter -> source text."""
    from .neetplus import TOPICS, old_text
    from .fam80 import GROUPS
    out = {}
    for t in TOPICS:
        ch, pdf, sha, secs, sid = t[:5]
        txt = old_text(pdf, sha, secs)
        if len(t) > 7 and t[7]:
            txt += "\n" + old_text(*t[7]["also"])
        out[f"{ch}-{sid}"] = out.get(f"{ch}-{sid}", "") + "\n" + txt
    out["fam80"] = "\n".join(g["notes"] + " " + " ".join(g["briefs"]) for g in GROUPS.values())
    return out


def _pyq(qids: list) -> str:
    from .pyq3 import answer_text, q_text
    C = db()["content_cards"]
    parts = []
    for q in C.find({"id": {"$in": qids}}, {"_id": 0}):
        parts += [q_text(q), answer_text(q), str(q.get("explain") or ""), str(q.get("options") or ""), str(q.get("topic") or "")]
    return "\n".join(parts)


def audit() -> dict:
    W = db()["witcards"]
    src = _sources()
    queue = []
    for c in W.find({"pocket": "neet-plus", "hidden": {"$ne": True}}, {"_id": 0}):
        sub = c["subtopic_id"]
        if sub.endswith("-s94"):
            s = src["fam80"]
        elif sub.endswith("-s93") or c.get("source_kind") == "neet-pyq":
            s = _pyq([a.get("qid") for a in c.get("asked_in") or [] if a.get("qid")])
        else:
            s = src.get(sub, "")
        have = _toks(s)
        flags = []
        for f in FIELDS:
            for sent in re.split(r"(?<=[.!?;])\s+", str(c.get(f) or "")):
                tk = _toks(sent)
                if len(tk) < 3:
                    continue
                miss = sorted(tk - have)
                sup = round(1 - len(miss) / len(tk), 2)
                fill = FILLER.search(sent)
                terms = [w for w in miss if len(w) >= 9]  # a technical term the source never uses ('multicarpellary', 'heterostyly')
                if sup < LOW or fill or terms:
                    flags.append({"field": f, "sentence": sent[:400], "support": sup, "unsourced_words": miss[:12],
                                  "why": [x for x, on in (("low_support", sup < LOW), ("filler", bool(fill)), ("term_not_in_source", bool(terms))) if on],
                                  **({"filler": fill.group(0)} if fill else {}), **({"terms": terms} if terms else {})})
        queue.append({"id": c["id"], "title": c["title"], "chapter": c["chapter_id"], "subtopic": sub, "source_kind": c.get("source_kind"),
                      "source_line": c.get("source_line"), "source_chars": len(s), "flagged": flags,
                      "flag_count": len(flags), "core_flags": sum(1 for x in flags if x["field"] in ("gist", "core")),
                      "severity": sum((3 if {"filler", "low_support"} & set(x["why"]) else 2) if x["field"] in ("gist", "core") else 1
                                      for x in flags)})
    queue.sort(key=lambda q: (-q["severity"], -q["flag_count"], q["id"]))
    for i, q in enumerate(queue):
        q["rank"] = i + 1
    rep = {"priority": "TOP - root 20 Dec: audit every live NEET-plus card before any other final-audit item",
           "why": "the model verifier passed ungrounded sentences in fam80 cards 190/191 ('multicarpellary and syncarpous', "
                  "'protection from herbivores'), caught by hand",
           "method": ("$0: each sentence's content words vs the card's own source text - low support (< 0.4), a speculative-filler "
                      "pattern, or a 9+ letter term the source never uses. Calibrated on the hand-caught cases: filler scores 0.12-0.38; "
                      "a WRONG RELATION between sourced words ('china rose ... syncarpous', 0.85) is invisible to word overlap - so every card "
                      "is in the queue and the strong model must check each claim, flagged or not"),
           "cards": len(queue), "cards_flagged": sum(1 for q in queue if q["flag_count"]),
           "cards_core_flagged": sum(1 for q in queue if q["core_flags"]), "sentences_flagged": sum(q["flag_count"] for q in queue),
           "no_source_text": [q["id"] for q in queue if q["source_chars"] < 80], "queue": queue}
    json.dump(rep, open(OUT, "w"), indent=1, ensure_ascii=False)
    return {k: v for k, v in rep.items() if k != "queue"}


if __name__ == "__main__":
    print(json.dumps(audit(), ensure_ascii=False)[:2000])
