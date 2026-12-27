"""P116 triage (real content defect, tex77 rule "explicit per-item edits only", $0): 8 formulas added after the 20 Dec TeX pass
wrote units in italics (39.6^{\\circ}C, 535nm, 10mA ...). Each edit below is exact and per card; svg, glyphs and hash are
re-derived the tex77 way, and the old formula goes to text_history. python -m features.witcards.engine.tex116 [--apply]"""
import hashlib
import json
import sys
from datetime import datetime, timezone

from features.witcards.engine.core import db
from features.witcards.engine.tex77 import _svg

U = r"\,^{\circ}\mathrm{C}"
EDITS = {
    "wc-chem12-hah-v3-147": (r"39.6^{\circ}C", r"39.6" + U),
    "wc-chem12-cc-v3-118": (r"E_{535nm} = \frac{hc}{535 \times 10^{-9} m}", r"E_{535\,\mathrm{nm}} = \frac{hc}{535 \times 10^{-9}\,\mathrm{m}}"),
    "wc-chem12-e-v3-171": (r"1\,\Omega = ", r"1\,\mathrm{\Omega} = "),  # second pass: the scanner wants the Ω upright too
    "wc-chem12-e-v3-173": (r"1\,\Omega\,\mathrm{m} = 100\,\Omega\,", r"1\,\mathrm{\Omega\,m} = 100\,\mathrm{\Omega}\,"),
    "wc-chem12-prtpc-v3-227": (r"40^{\circ}C \le T \le 45^{\circ}C", r"40" + U + r" \le T \le 45" + U),
    "wc-chem12-prtpc-v3-231": (r"T = 40^{\circ}C \text{ to } 50^{\circ}C", r"T = 40" + U + r" \text{ to } 50" + U),
    "wc-phy12-semdasc-v3-068": (r"_{10mA}^{20mA}", r"_{10\,\mathrm{mA}}^{20\,\mathrm{mA}}"),
    "wc-phy11-mpof-v3-156": (r"\rho_{water, 4^\circ C}", r"\rho_{\mathrm{water},\,4\,^{\circ}\mathrm{C}}"),
}


# P118 restore (27 Dec): an accidental production-mode start re-applied the 26 Dec content bundle and undid these edits. Two
# cards had been edited in two passes, and only the second pass was kept above; RESTORE118 maps the bundle text straight to
# the same final text. Applied once with EDITS.update(RESTORE118) (see phase118/evidence.md).
RESTORE118 = {
    "wc-chem12-e-v3-171": (r"1\, \Omega = ", r"1\,\mathrm{\Omega} = "),
    "wc-chem12-e-v3-173": (r"1\, \Omega\text{ m} = 100\, \Omega\text{ cm}", r"1\,\mathrm{\Omega\,m} = 100\,\mathrm{\Omega}\,\mathrm{cm}"),
}


def run(apply: bool) -> dict:
    W, now = db()["witcards"], datetime.now(timezone.utc).isoformat()
    todo = {}
    for i, (a, b) in EDITS.items():
        d = W.find_one({"id": i, "hidden": {"$ne": True}}, {"_id": 0, "formula": 1})
        if d and a in d["formula"]:
            todo[i] = (d["formula"], d["formula"].replace(a, b))
    svgs = _svg({i: v[1] for i, v in todo.items()}) if todo else {}
    out = {"changed": [], "errors": [], "missing": sorted(set(EDITS) - set(todo))}
    for i, (f0, f2) in todo.items():
        s = svgs.get(i) or {"error": "no svg"}
        if s.get("error"):
            out["errors"].append({"id": i, "error": s["error"]})
            continue
        out["changed"].append({"id": i, "before": f0, "after": f2})
        if apply:
            d = W.find_one({"id": i}, {"_id": 0})
            doc = {k: v for k, v in d.items() if k not in ("hash", "created_at")}
            doc.update(formula=f2, formula_svg=s["svg"], glyphs=s["glyphs"])
            h = hashlib.sha256(json.dumps(doc, sort_keys=True, default=str).encode()).hexdigest()[:16]
            W.update_one({"id": i}, {"$set": {"formula": f2, "formula_svg": s["svg"], "glyphs": s["glyphs"], "hash": h},
                                     "$push": {"text_history": {"at": now, "field": "formula", "event": "P116 TeX unit fix (tex116)", "old": f0}}})
    return out


if __name__ == "__main__":
    print(json.dumps(run("--apply" in sys.argv), indent=1, ensure_ascii=False)[:3000])
