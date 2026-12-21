"""Owner (iteration 104, owner-topup-100): JEE fill - Chemistry to 90 % (chem-fill $46), Physics chapters below 80 % to 80 %
(phy-fill $13), one Physics chapter after every three Chemistry chapters; Maths (math-fill2) runs as its own lane after the sample.
The proven depth pipeline (facts -> uncovered facts -> single-fact cards, planning dedup + fact check, NCERT-only numbers, canary,
approvals) with the FULL figure ladder (gold.FULL_LADDER: kit template on the card's own values > web image >= 8 > card face).
Run under the watchdog:  WC_CONTENT_LANES_PREVIEW=1 python -m features.witcards.engine.watchdog jeefill -- python -m
features.witcards.engine.jeefill104 [chem-phy|maths]"""
import json
import os
import sys

from . import depth_lane as L
from .core import CapReached

ORDER = "/app/memory/product/phase62/jeefill104_order.json"
TARGET = {"chem-fill": 0.95, "phy-fill": 0.90, "math-fill2": 0.90}  # owner-topup-200: Chemistry 95 %, Physics + Maths 90 %


def plan(which: str) -> list:
    o = json.load(open(ORDER))
    hold = set(o.get("hold", []))  # root (20 Dec): chapters under an independent check are never touched
    if which == "maths":
        return [(c, "math-fill2") for c in o.get("maths", []) if c not in hold]
    if o.get("chem_hold"):  # root (20 Dec): no more Chemistry text until the $0 Chemistry kits exist - Physics runs now
        return [(c, "phy-fill") for c in o["phy"] if c not in hold]
    chem, phy, seq = [c for c in o["chem"] if c not in hold], [c for c in o["phy"] if c not in hold], []
    est = o.get("est", {})
    if o.get("chem_order") == "gain_per_dollar":  # root (20 Dec): expected coverage points per dollar, best first
        chem.sort(key=lambda c: -((0.95 - est[c][0]) * 100 / max(1, est[c][2])) if c in est else 0)
    while chem or phy:
        seq += [(c, "chem-fill") for c in chem[:3]]
        chem = chem[3:]
        if phy:
            seq.append((phy.pop(0), "phy-fill"))
    return seq


def main(which: str):
    tag = "_jeefill104" + ("_maths" if which == "maths" else "")
    L.OUT, L.STATE, L.BASE = (f"/app/memory/product/phase62/depth_progress{tag}.json", f"/app/memory/product/phase62/depth_state{tag}.json",
                              f"/app/memory/product/phase62/depth_chapter_base{tag}.json")
    L.SUFFIX = tag  # iteration 104: the non-Biology paths (bucket-named facts / coverage runs, no NEET PYQ step) key off SUFFIX
    L.PER_CARD, L.BATCH = 0.025, 60  # full ladder: template pre-flight + web judge per card; 60 x 0.025 = $1.50 < the $1.60 approval
    out = json.load(open(L.OUT)) if os.path.exists(L.OUT) else {}
    spent_out = set(out.get("_exhausted", []))
    for ch, bucket in plan(which):
        if ch in out or bucket in spent_out:
            continue
        L.BUCKET, L.DONE_AT = bucket, TARGET[bucket]
        if bucket in ("chem-fill", "phy-fill"):  # root (iteration 105): kit-gap clusters BEFORE drafting the chapter ($0.02, visual-repass)
            try:
                from . import kitgap
                kg = json.load(open(kitgap.OUT)) if os.path.exists(kitgap.OUT) else {}
                if ch not in kg:
                    kg[ch] = kitgap.chapter(ch)
                    json.dump(kg, open(kitgap.OUT, "w"), indent=1)
                    print("KITGAP", ch, json.dumps([(c.get("idea", "")[:50], len(c.get("cards") or []), c.get("existing"), (c.get("new") or {}).get("name")) for c in kg[ch]["clusters"]]), flush=True)
            except Exception as e:  # noqa: BLE001 - the clustering is a report; it never blocks the fill
                print("KITGAP-FAIL", ch, str(e)[:120], flush=True)
        try:
            st = L.deepen(ch)
        except CapReached as e:
            print("JEEFILL-CAP", bucket, ch, str(e)[:160], flush=True)
            if " bucket" not in str(e) and "global" not in str(e):  # a single run's own cap: the chapter stops, the bucket goes on
                continue  # not recorded: the chapter is retried when the runner next starts (a code reload / restart)
            spent_out.add(bucket)
            out["_exhausted"] = sorted(spent_out)
            out[ch] = {"stopped": f"{bucket} cap reached", "after": L.live_n(ch)}
            json.dump(out, open(L.OUT, "w"), indent=1, default=str)
            continue
        except Exception as e:  # the Universal Key / canary: a safe stop (watchdog exit 42), never a retry loop
            if L.KEYERR.search(str(e)):
                print("JEEFILL-KEYERR", str(e)[:200], flush=True)
                sys.exit(42)
            raise
        st["bucket"], st["target"] = bucket, TARGET[bucket]
        out[ch] = st
        json.dump(out, open(L.OUT, "w"), indent=1, default=str)
        print("JEEFILL-DONE", ch, bucket, st.get("before"), "->", st.get("after"), "coverage", st.get("coverage_before"), "->",
              st.get("coverage_after"), "spent", st.get("spent"), "per card", st.get("cost_per_card"), "mix", json.dumps(st.get("visual_mix")),
              flush=True)
    print("JEEFILL-END", which, flush=True)


if __name__ == "__main__":
    from .supervised import require_preview
    require_preview("jee fill")
    main(sys.argv[1] if len(sys.argv) > 1 else "chem-phy")
