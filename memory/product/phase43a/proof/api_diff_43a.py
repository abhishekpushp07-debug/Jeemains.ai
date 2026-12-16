"""Phase 43a (Q-416): the 42c diff unchanged, run against the same 42a snapshot. Planned 43a additions: list_pos on the 24
newly settled index rows (70 in all) and the Contact stub's quick `website` on the cover (the Official website link).
Phase 42c (Q-409): api_diff.py with the two 42c additions allowed and counted: the Updates section's "shared" exam feed
(section URL only) and the index rows' "list_pos" (the Top rail order). Everything else must be equal, as in 42a.
Phase 42a (Q-409): the API after 42a against before.jsonl.gz (taken before any 42a change).
For every college in the snapshot: (1) the plain URL equals the old answer exactly; (2) the light cover (?cover=1) + every section
fetched from /section/{key}, put back together, gives the same stories, head, hero, sources and Rank-data cut-off rows;
(3) both indexes equal the old ones apart from the new TEST colleges. Prints counts; writes api_diff.json."""
import gzip, json, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
API = "http://localhost:8001/api/colleges/"
get = lambda u: json.loads(urllib.request.urlopen(u, timeout=120).read())
before = [json.loads(l) for l in gzip.open(sys.argv[1] if len(sys.argv) > 1 else "before.jsonl.gz", "rt")]
bad, n = [], {"full_equal": 0, "rebuilt_equal": 0, "sections_fetched": 0, "cover_gzip_max": 0}

def one(row):
    cid, old = row["id"], row["body"]
    out = []
    if get(API + cid) != old:  # the plain URL is still the whole page
        out.append((cid, "full differs"))
    cv = get(API + cid + "?cover=1")
    size = len(gzip.compress(json.dumps(cv, ensure_ascii=False, separators=(",", ":")).encode()))
    stories, rr, k = [], None, 0
    for s in cv["stories"]:
        if s["status"] == "coming soon" and not s.get("data"):
            stories.append({x: v for x, v in s.items() if x not in ("lazy", "tabs")} | {"data": {}, "pictures": []}); continue
        full = get(API + cid + "/section/" + s["key"]); k += 1
        if full.pop("shared", None) is not None:
            n["shared_feed_sections"] = n.get("shared_feed_sections", 0) + 1
        if "rank_rows" in full:
            rr = full.pop("rank_rows")
        stories.append(full)
    old_stories = [{**s, "pictures": s.get("pictures", [])} for s in old["stories"]]
    if stories != old_stories:
        diff = [s["key"] for s, o in zip(stories, old_stories) if s != o]
        out.append((cid, f"stories differ: {diff}"))
    head_old = {x: v for x, v in old.items() if x not in ("sections", "stories")}
    if {x: v for x, v in cv.items() if x != "stories"} != head_old:
        out.append((cid, "head differs"))
    want = ((old["sections"].get("cutoffs") or {}).get("data") or {}).get("rows") if any(s.get("cutoffs_from") == "rank_data" and s["status"] == "published" for s in old["stories"]) else None
    if want is not None and rr != want:
        out.append((cid, "rank rows differ"))
    return out, size, k

rows = [r for r in before if "id" in r]
with ThreadPoolExecutor(8) as ex:
    for out, size, k in ex.map(one, rows):
        bad += out
        n["sections_fetched"] += k
        n["cover_gzip_max"] = max(n["cover_gzip_max"], size)
n["colleges"] = len(rows)
n["full_equal"] = len(rows) - sum(1 for b in bad if b[1] == "full differs")
n["rebuilt_equal"] = len(rows) - len({b[0] for b in bad if b[1] != "full differs"})
new_ids = set()
for r in before:
    if "index" in r:
        now = get(API + "index?stream=" + r["index"])
        keep = [c for c in now["colleges"] if c["id"] in {x["id"] for x in r["body"]["colleges"]}]
        n["index_list_pos"] = n.get("index_list_pos", 0) + sum("list_pos" in c for c in keep)
        keep = [{x: v for x, v in c.items() if x != "list_pos"} for c in keep]
        new_ids |= {c["id"] for c in now["colleges"]} - {x["id"] for x in r["body"]["colleges"]}
        if keep != r["body"]["colleges"]:
            bad.append((r["index"], "index differs"))
n["index_new_ids"] = sorted(new_ids)
n["problems"] = bad
json.dump(n, open("api_diff_43a.json", "w"), indent=1)
print(json.dumps({k: v for k, v in n.items() if k != "problems"}), "problems:", len(bad), bad[:8])
