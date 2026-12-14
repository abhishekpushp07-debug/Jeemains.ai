"""Q-31 meter: gzip size of a synthetic 120-card, formula-heavy chapter payload, built in memory exactly as the API
builds it (nothing is imported or served). Run: cd /app/backend && python /app/content_kit/tools/measure_payload.py"""
import gzip
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, "/app/backend")
from features.witcards.importer import chapter_body, shrink_svg, tex_to_svg  # noqa: E402

cards = json.loads(Path("/app/content_kit/samples/sample_phase4.json").read_text())["cards"]
with_f = [c for c in cards if c.get("formula")]
chem = [c for c in cards if "chem" in c["chapter_id"]]


WORDS = sorted({w for c in cards for k in ("core", "shortcut", "insight", "trap", "title") for w in str(c.get(k, "")).split()})


def build(src: list[dict], n: int, vary: bool) -> list[dict]:
    rnd = random.Random(7)
    out = []
    for i in range(n):
        c = dict(src[i % len(src)])
        c["id"] = f"synthetic-{i:03d}"
        if vary and c.get("formula"):  # every card a different formula: change the numbers so glyph runs differ card to card
            c["formula"] = c["formula"].replace("2", str(2 + i % 7)).replace("1", str(1 + i % 5)) + (f" + {i}" if i % 3 else "")
        if vary:  # unique text of the same length per card, so gzip cannot win by repeated sentences
            for k in ("title", "core", "shortcut", "insight", "trap"):
                if c.get(k):
                    c[k] = " ".join(rnd.choice(WORDS) for _ in c[k].split())
        out.append(c)
    return out


def payload(syn: list[dict]) -> int:
    svgs = tex_to_svg({c["id"]: c["formula"] for c in syn if c.get("formula")})
    docs, glyphs = [], {}
    for c in syn:
        f = svgs.get(c["id"])
        svg, g = shrink_svg(f["svg"]) if f and f.get("svg") else (None, {})
        glyphs.update(g)
        d = {k: v for k, v in c.items() if k != "formula"}
        d.update(formula_svg=svg, subtopic_key=c["subtopic_id"].rsplit("-", 1)[1], hash="0123456789abcdef")
        docs.append(d)
    return len(gzip.compress(chapter_body("synthetic", docs, glyphs), 6))


if __name__ == "__main__":
    worst = payload(build(with_f, 120, vary=True))      # every card has a (different) formula: worst case
    chem120 = payload(build(chem, 120, vary=True))      # Chemistry-like mix
    avg = payload(build(cards, 120, vary=True))         # the sample's real mix of subjects (Biology has no formulas)
    print(json.dumps({"worst_all_formulas_kb": round(worst / 1024, 1), "chemistry_mix_kb": round(chem120 / 1024, 1),
                      "average_mix_kb": round(avg / 1024, 1)}))
