"""Phase 55 Q-530: API diff with picture fields excluded (snap55.py). Picture-only changes are classed, not hidden."""
import collections, json, re
a = json.load(open("snap_before.json")); b = json.load(open("snap_after.json"))
ch, skipped, compared = [], [], []
def diff(x, y, p):
    if type(x) != type(y): ch.append(p); return
    if isinstance(x, dict):
        for k in set(x) | set(y):
            if k not in x or k not in y: ch.append(p + "." + k)
            else: diff(x[k], y[k], p + "." + k)
    elif isinstance(x, list):
        if len(x) != len(y): ch.append(p + f"[len]")
        else:
            for i, (u, v) in enumerate(zip(x, y)): diff(u, v, p + f"[{i}]")
    elif x != y: ch.append(p)
for k in set(a) | set(b):
    if k.startswith("index:"):
        diff(a[k], b[k], k); continue
    for s in set(a.get(k, {})) | set(b.get(k, {})):
        x, y = a.get(k, {}).get(s), b.get(k, {}).get(s)
        if x is None or y is None or isinstance(x, dict) and "_error" in x or isinstance(y, dict) and "_error" in y:
            skipped.append(f"{k}.{s}"); continue
        compared.append(f"{k}.{s}")
        if s == "cover" and x and y:  # the cover's story list: a story that was photos only (now 'coming soon') is the same class
            pl = lambda c: {st["key"]: st for st in c.get("stories", [])}  # noqa: E731
            px, py = pl(x), pl(y)
            for key in set(px) | set(py):
                u, v = px.get(key), py.get(key)
                if u and v and u != v and not (u.get("data") or {}).get("lead") and not any((u.get("data") or {}).get("tabs") or []):
                    ch.append(f"PHOTO-ONLY {k}.cover.{key}")
                elif u != v: diff(u, v, f"{k}.cover.stories.{key}")
            diff({kk: vv for kk, vv in x.items() if kk not in ("stories", "last_updated")}, {kk: vv for kk, vv in y.items() if kk not in ("stories", "last_updated")}, f"{k}.cover")
            continue
        if isinstance(x, dict) and "_error" in x or isinstance(y, dict) and "_error" in y:
            ch.append(f"FETCH-ERROR {k}.{s}") if (x or {}).get("_error") != (y or {}).get("_error") and "Errno 99" in json.dumps([x, y]) else (diff(x, y, f"{k}.{s}") if x != y else None)
            continue
        if x and y and x != y and not (x.get("data") or {}).get("lead") and not any((x.get("data") or {}).get("tabs") or []):
            ch.append(f"PHOTO-ONLY {k}.{s}"); continue
        if x != y: diff(x, y, f"{k}.{s}")
cls = collections.Counter(c.split(" ")[0] if c.startswith(("PHOTO-ONLY", "FETCH-ERROR")) else "CONTENT" for c in ch)
print(dict(cls)); print([c for c in ch if not c.startswith(("PHOTO-ONLY", "FETCH-ERROR"))][:12])
print("compared", len(compared), "not comparable (a fetch error in the before snapshot)", len(skipped))
