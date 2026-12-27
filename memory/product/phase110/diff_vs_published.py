"""Append 'diff vs the last published bundle (git HEAD)' to a release's notes. python3 diff_vs_published.py <release>"""
import gzip, hashlib, json, subprocess, sys
sys.path.insert(0, "/app/backend")
from content_build import quality as Q
rel = sys.argv[1]; d = Q.db(); out = {}
for n in ("witcards", "content_cards"):
    head = subprocess.run(["git", "-C", "/app", "show", f"HEAD:backend/data/bundle/{n}.jsonl.gz"], capture_output=True).stdout
    def ids(lines): return {json.loads(ln)["id"]: hashlib.sha256(ln.encode()).hexdigest() for ln in lines}
    a = ids(gzip.decompress(head).decode().splitlines(True)); b = ids(gzip.open(f"/app/backend/data/bundle/{n}.jsonl.gz", "rt", encoding="utf-8"))
    out[n] = {"added": sorted(set(b) - set(a)), "removed": sorted(set(a) - set(b)), "changed": sorted(k for k in set(a) & set(b) if a[k] != b[k])}
wa, wc = out["witcards"]["added"], out["witcards"]["changed"]
vis_add = d.witcards.count_documents({"id": {"$in": wa}, "hidden": {"$ne": True}}); vis_ch = d.witcards.count_documents({"id": {"$in": wc}, "hidden": {"$ne": True}})
marks = d.content_cards.count_documents({"id": {"$in": out["content_cards"]["changed"]}, "$or": [{"wc.synced.at": {"$gte": "2026-12-26"}}, {"wc.removed.at": {"$gte": "2026-12-26"}}]})
json.dump(out, open(f"/app/memory/product/phase110/releases/{rel}.diff_vs_published.json", "w"), indent=1)
p = f"/app/memory/product/phase110/releases/{rel}.md"
s = open(p).read().split("\n## Diff against the last published bundle")[0]
s += f"""
## Diff against the last published bundle (git HEAD): what production students will notice on the next Publish
- **witcards**: {len(wa)} added ({vis_add} visible; the preview already shows these cards from the earlier JEE fill lanes, but they were never exported), {len(wc)} changed ({vis_ch} visible now), {len(out['witcards']['removed'])} removed. Production applies these through its hash resync.
- **content_cards**: {len(out['content_cards']['changed'])} lines differ, but production re-applies only the **{marks}** that carry a newer sync mark (this release's fixes and quarantines). The other lines differ in bookkeeping only (history/format) and are left alone.
- Ids: `{rel}.diff_vs_published.json`.
"""
open(p, "w").write(s); print(len(wa), vis_add, len(wc), vis_ch, len(out["content_cards"]["changed"]), marks)
