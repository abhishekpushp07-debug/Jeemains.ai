"""Root (iteration 104, decision 1): coverage fill of the four short JEE Maths chapters from 'maths-fill' ($4.30), JEE-weight order,
each to 90 % of its NCERT facts or as far as the money goes. Same lane, gates, canary and approvals as Biology depth.
Run with WC_DEPTH_BUCKET=maths-fill WC_DEPTH_DONE_AT=0.90 (separate state / progress files; Biology depth is untouched)."""
import json
import os
import sys

from . import depth_lane as L
from .core import CapReached

ORDER = ["jee-math-11-introduction-to-three-dimensional-geometry", "jee-math-12-differential-equations",
         "jee-math-11-statistics", "jee-math-11-sets"]


def main():
    assert L.BUCKET == "maths-fill" and L.DONE_AT == 0.90, "run with WC_DEPTH_BUCKET=maths-fill WC_DEPTH_DONE_AT=0.90"
    out = json.load(open(L.OUT)) if os.path.exists(L.OUT) else {}
    for ch in ORDER:
        if ch in out:
            continue
        try:
            st = L.deepen(ch)
        except CapReached as e:
            print("MATHFILL-CAP", ch, str(e)[:200], flush=True)
            out[ch] = {"stopped": "maths-fill cap reached", "after": L.live_n(ch)}
            json.dump(out, open(L.OUT, "w"), indent=1, default=str)
            break
        except Exception as e:  # the Universal Key / canary: a safe stop, never a retry loop
            if L.KEYERR.search(str(e)):
                print("MATHFILL-KEYERR", str(e)[:200], flush=True)
                sys.exit(42)
            raise
        out[ch] = st
        json.dump(out, open(L.OUT, "w"), indent=1, default=str)
        print("MATHFILL-DONE", ch, st.get("before"), "->", st.get("after"), "coverage", st.get("coverage_before"), "->",
              st.get("coverage_after"), "spent", st.get("spent"), flush=True)
    print("MATHFILL-END", json.dumps({k: [v.get("coverage_after"), v.get("after")] for k, v in out.items()}), flush=True)


if __name__ == "__main__":
    from .supervised import require_preview
    require_preview("maths fill")
    main()
