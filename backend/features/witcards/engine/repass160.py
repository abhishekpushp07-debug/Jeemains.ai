"""Owner (19 Dec): quality repass, $3.00 'repass' bucket - kit second pass on the lowest-coverage live chapters, every gate + the
per-card vision judge; a figure is replaced only when it passes. Then content_audit (value-match etc.) runs over the result."""
import json
from .rollout import refigure

CHS = ["neet-bio-11-body-fluids-and-circulation", "neet-bio-12-molecular-basis-of-inheritance", "jee-math-11-probability",
       "jee-math-12-vector-algebra", "jee-math-11-conic-sections", "jee-chem-11-equilibrium", "jee-chem-11-hydrocarbons"]
if __name__ == "__main__":
    from .supervised import require
    require("repass160")  # root (iteration 96): lanes run only under the watchdog
    out = {}
    for ch in CHS:
        try:
            out[ch] = refigure(ch, 0.42, tag="-repass160", bucket="repass")
        except Exception as e:
            out[ch] = {"error": str(e)[:200]}
        print("REPASS", ch, json.dumps(out[ch], default=str)[:300], flush=True)
    json.dump(out, open("/app/memory/product/phase62/repass160.json", "w"), indent=1, default=str)
