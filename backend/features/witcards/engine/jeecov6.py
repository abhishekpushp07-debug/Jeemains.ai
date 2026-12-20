"""Root (iteration 104): real facts, coverage and k (coverage = 1 - exp(-k * cards / facts)) on 6 JEE chapters, from maths-fill."""
import json
import math

from . import depth_lane as L
from . import factplan as FP
from . import gold as G
from . import rollout as R

CHS = ["jee-chem-12-p-block-elements", "jee-chem-11-equilibrium", "jee-chem-11-chemical-bonding-and-molecular-structure",
       "jee-phy-12-electric-charges-and-fields", "jee-phy-11-system-of-particles-and-rotational-motion",
       "jee-phy-12-ray-optics-and-optical-instruments"]
SAMPLE = 22000
OUT = "/app/memory/product/phase62/jeecov6.json"


def main(chs=CHS, bucket="maths-fill", name="jeecov-sample", prefix="jeecov", sample=None, out_path=None):
    global SAMPLE, OUT
    SAMPLE, OUT = sample or SAMPLE, out_path or OUT
    out = {}
    for ch in chs:
        p = R.run_chapter(ch, 1, L.PER_CARD, only_prep=True)
        secs = p["secs"]
        size = {k: len(v if isinstance(v, str) else json.dumps(v)) for k, v in secs.items()}
        total = sum(size.values())
        # a spread sample (every other section, P-Block's paid sections first - cached) up to SAMPLE chars: facts scale by text length
        keys = sorted(secs, key=lambda k: [int(x) if x.isdigit() else 0 for x in str(k).split(".")])
        pick, got = [], 0
        for k in keys[0::2] + keys[1::2]:
            if got >= SAMPLE:
                break
            pick.append(k); got += size[k]
        sub = {k: secs[k] for k in pick}
        facts = FP.extract(ch, sub, dict(G.SEC), bucket=bucket, run_name=f"{name}-{ch}", cap=0.12 if bucket == "maths-fill" else 0.10, cache_key=f"{ch}#jeecov6", summary=False)
        n = L.live_n(ch)
        FP.coverage(ch, facts, f"n{n}", bucket=bucket, prefix=prefix)
        cov = FP.share(facts)
        est = len(facts) * total / max(1, got)  # chapter facts, scaled from the sample by text length
        k = -math.log(1 - min(cov, 0.99)) / (n / est)
        out[ch] = {"cards": n, "sample_facts": len(facts), "sample_chars": got, "chars": total, "sections": f"{len(pick)}/{len(keys)}",
                   "facts_est": round(est), "facts_per_kchar": round(1000 * len(facts) / max(1, got), 2),
                   "coverage": cov, "k": round(k, 2), "covered_facts_per_card": round(cov * est / n, 2)}
        print("JEECOV6", ch, json.dumps(out[ch]), flush=True)
        json.dump(out, open(OUT, "w"), indent=1)


if __name__ == "__main__":
    from .supervised import require_preview
    require_preview("jee coverage measure")
    import sys
    if sys.argv[1:2] == ["maths2"]:  # owner (iteration 104): 2 Maths chapters NOT picked for being weak, whole text, from math-fill2
        main(["jee-math-11-limits-and-derivatives", "jee-math-12-matrices"], "math-fill2", "math-fill2-sample", "math-fill2-cover", 10 ** 9,
             "/app/memory/product/phase62/jeecov_maths2.json")
    else:
        main()
