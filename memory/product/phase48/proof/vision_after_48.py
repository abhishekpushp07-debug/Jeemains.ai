"""Phase 48: per-college live engine photos before (vision_pass_48.json) / after the vision pass + re-pick. Read-only.
    cd /app/backend && python3 /app/memory/product/phase48/proof/vision_after_48.py"""
import json, urllib.request
P = "/app/memory/product/phase48/proof/"
vp = json.load(open(P + "vision_pass_48.json"))["rows"]
out, b, a, with1_b, with1_a = {}, 0, 0, 0, 0
for cid, r in vp.items():
    d = json.load(urllib.request.urlopen(f"http://localhost:8001/api/colleges/{cid}", timeout=60))
    pics = ((d.get("stories") or [{}])[0] or {}).get("pictures") or []
    out[cid] = {"pos": r["pos"], "list": r["list"], "before": r["engine_before"], "after": len(pics),
                "rejected": [x["label"] for x in r["engine"] if x["keep"] is False], "files": [(p.get("credit") or {}).get("title") for p in pics]}
    b += r["engine_before"]; a += len(pics)
    if r["list"].startswith("engineering"):
        with1_b += r["engine_before"] > 0; with1_a += len(pics) > 0
s = {"colleges": len(out), "photos_before": b, "photos_after": a, "eng_with_photo_before": with1_b, "eng_with_photo_after": with1_a}
json.dump({"summary": s, "rows": out}, open(P + "vision_after_48.json", "w"), indent=0)
print(s)
