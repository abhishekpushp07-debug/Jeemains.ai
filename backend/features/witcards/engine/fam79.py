"""Root (20 Dec): report-only syllabus gap check for the five NMC NEET UG 2026 Unit 2 families, $0, no writes.
For each family: live in-syllabus cards (hidden / not_in_neet excluded) - family-focused (name in title/gist) vs mentions - and what they cover;
and which cached official sources describe it (pre-2023 NCERT Morphology kebo105, current NCERT kebo105, Lab Manual kelm309)."""
import io
import json
import re
import sys

from .core import db

OLD = "/app/backend/.runlogs/ncert_old"
FAM = {  # NMC name -> (current name, family-name regex, member / hallmark regex)
    "Malvaceae": ("Malvaceae", r"Malvaceae", r"China rose|Hibiscus|Gossypium|\bcotton\b|Abutilon|Althaea|Malva\b|monadelphous|monoadelphous"),
    "Cruciferae": ("Brassicaceae", r"Brassicaceae|Cruciferae|crucifer", r"mustard|Brassica|tetradynamous|siliqua|radish|Raphanus|Iberis"),
    "Leguminosae": ("Fabaceae", r"Fabaceae|Leguminosae|Papilionaceae|Papilionoideae", r"Pisum|\bpea\b|diadelphous|vexillary|legume\b|Lathyrus|groundnut|Indigofera"),
    "Compositae": ("Asteraceae", r"Asteraceae|Compositae", r"sunflower|Helianthus|capitulum|Tridax|pappus|syngenesious|cypsela|ray flor|disc flor"),
    "Gramineae": ("Poaceae", r"Poaceae|Gramineae", r"\bgrass|wheat|Triticum|maize|Zea mays|\brice\b|Oryza|caryopsis|lodicule|spikelet"),
}
ASPECT = {
    "habit": r"habit|\bherb|shrub|\btree|climber|tendril|vegetative|stipul|leaves|\bleaf\b|root nodule|venation|phyllotaxy",
    "floral characters": r"calyx|corolla|sepal|petal|androecium|gynoecium|stamen|ovary|aestivation|placentation|inflorescence|perianth|carpel",
    "floral formula/diagram": r"floral formula|floral diagram|K\(?\d|C\d\+|A\(9\)|G\(?\d|⊕|⚥",
    "fruit/seed": r"fruit|seed|legume\b|siliqua|cypsela|caryopsis|endosperm",
    "economic": r"economic|pulses|edible oil|\boil\b|fodder|fibre|ornamental|medicin|cereal|vegetable|\bdye\b|\bfood\b",
}


def _texts() -> dict:
    out = {"pre-2023 NCERT XI Morphology (kebo105, pinned)": open(f"{OLD}/kebo105.txt").read(),
           "NCERT Lab Manual XI (kelm309, pinned)": open(f"{OLD}/kelm309.txt").read(),
           "pre-2023 kebo115 (pinned)": open(f"{OLD}/kebo115.txt").read()}
    h = db()["wc_harvest"].find_one({"kind": "fetch", "url": "https://ncert.nic.in/textbook/pdf/kebo105.pdf"}, {"_id": 0})
    raw = None
    if h and h.get("blob"):  # the PDF itself is a harvest blob; the fetch page only records it
        from .core import get_blob
        raw = get_blob(h["blob"])
    if raw and raw[:4] == b"%PDF":
        from pypdf import PdfReader
        out["current NCERT XI Morphology (kebo105, 2026-27, cached)"] = "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(raw)).pages)
    elif h and h.get("text"):
        out["current NCERT XI Morphology (kebo105, 2026-27, cached)"] = h["text"]
    return out


def report() -> dict:
    W = db()["witcards"]
    live = list(W.find({"hidden": {"$ne": True}, "not_in_neet": {"$ne": True}, "chapter_id": {"$regex": "^neet-bio"}},
                       {"_id": 0, "id": 1, "title": 1, "gist": 1, "core": 1, "example": 1, "chapter_id": 1, "beyond_ncert": 1}))
    texts = _texts()
    rep = {}
    for nmc, (now, name_rx, mem_rx) in FAM.items():
        focus, mention = [], []
        for c in live:
            head = f"{c.get('title', '')} {c.get('gist', '')}"
            body = f"{head} {c.get('core', '')} {c.get('example', '')}"
            if re.search(name_rx, head, re.I):
                focus.append(c)
            elif re.search(name_rx + "|" + mem_rx, body, re.I):
                mention.append(c)
        cov = {a: sum(1 for c in focus if re.search(rx, f"{c.get('title', '')} {c.get('gist', '')} {c.get('core', '')}", re.I))
               for a, rx in ASPECT.items()}
        src = {k: {"family_name_hits": len(re.findall(name_rx, t, re.I)), "member_hits": len(re.findall(mem_rx, t, re.I))} for k, t in texts.items()}
        rep[f"{nmc} ({now})"] = {"family_focused": len(focus), "mentions_only": len(mention), "coverage_of_focused": cov,
                                 "focused": [(c["id"], c["title"], "beyond" if c.get("beyond_ncert") else "ncert") for c in focus],
                                 "mention_ids": [c["id"] for c in mention][:25], "sources": src}
    return rep


if __name__ == "__main__":
    r = report()
    json.dump(r, open("/app/memory/product/phase76/fam79_report.json", "w"), indent=1, ensure_ascii=False)
    for k, v in r.items():
        print(k, "| focused", v["family_focused"], "| mentions", v["mentions_only"], "|", v["coverage_of_focused"])
        for s, n in v["sources"].items():
            print("   ", s, n)
    sys.stdout.flush()
