"""Phase 42b (REQ-1019): check every source and Updates link: HTTP status, and the official-domain rule for Updates
(CLI only; it never changes anything).

    python -m features.colleges.research.links                       all live college sections / stories in the database
    python -m features.colleges.research.links --college iit-bombay  one college
    python -m features.colleges.research.links --drafts PATH         draft files / a folder / a ZIP (college.v2 / v3 JSON)
    python -m features.colleges.research.links --urls URL [URL ...]  just these links
    add --no-net to apply only the official-domain rule; --out FILE to write the report

A link is "dead" when it answers HTTP 404 / 410 / other 4xx / 5xx or cannot be reached; "refused" when the site turns
automated checks away (401 / 403 / 429: check it by hand); "non-official" when it is an Updates link outside
gov.in, nic.in, ac.in, edu.in, nta.ac.in and the college's own website (the v2 rule). Links robots.txt does not let us
check are listed apart, never called dead. Each link is checked once per run (1 request a second per host)."""
import asyncio
import json
import re
import sys

from features.colleges import v2
from features.colleges.importer import read_batch
from features.colleges.research import net


def walk(obj, path=""):
    """Every web link in a JSON value -> [(path, url)]."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from walk(v, f"{path}.{k}" if path else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            key = v.get("key") if isinstance(v, dict) and isinstance(v.get("key"), str) else i
            yield from walk(v, f"{path}[{key}]")
    elif isinstance(obj, str) and re.match(r"https?://", obj.strip()):
        yield path, obj.strip()


def is_update(path: str) -> bool:
    """An Updates item link (v2 story "updates" items / v3 section "updates" links), not its sources list."""
    return bool(re.search(r"(^|[.\[])updates([.\]])", path)) and not re.search(r"sources(\[|$)", path)


def own_site(obj) -> str:
    """The college's own website, from its Contact (v2 website / v3 globe link)."""
    for path, u in walk(obj):
        if "contact" in path and re.search(r"website|links\[\d+\]\.url", path) and not re.search(r"sources", path):
            return v2.host(u)
    return ""


async def _db_items(only: str | None) -> list:
    from core.db import get_db
    from features.colleges.importer import STORIES_COLL
    db, items = get_db(), {}
    q = {"live": True, **({"college_id": only} if only else {})}
    from features.colleges.importer import SECTIONS_COLL
    async for s in db[SECTIONS_COLL].find(q, {"_id": 0, "college_id": 1, "section": 1, "data": 1}):  # college.v1 sections
        items.setdefault(s["college_id"], {})[s["section"]] = s["data"]
    async for s in db[STORIES_COLL].find(q, {"_id": 0, "college_id": 1, "story": 1, "data": 1}):  # college.v2 / v3 stories
        items.setdefault(s["college_id"], {})[s["story"]] = s["data"]
    return [(cid, stories) for cid, stories in items.items()]


def _drafts(path: str) -> list:
    files, problems = read_batch(path)
    out = []
    for name, text in files:
        for block in re.findall(r"```json\s*(.*?)```", text, re.S) or [text]:
            try:
                c = json.loads(block)
            except json.JSONDecodeError:
                continue
            for one in c if isinstance(c, list) else [c]:
                if isinstance(one, dict):
                    secs = {s.get("key"): s for s in one.get("sections", [])} if isinstance(one.get("sections"), list) else one.get("stories") or one.get("sections") or {}
                    out.append((f"{name}: {one.get('name', '?')}", {**secs, "_top": {k: v for k, v in one.items() if k not in ("sections", "stories")}}))
    return out


def check(items: list, net_on: bool = True) -> dict:
    seen: dict = {}
    rep = {"checked_on": net.today(), "links": 0, "unique": 0, "ok": 0, "dead": [], "refused": [], "non_official": [], "not_checked": []}
    for who, stories in items:
        own = own_site(stories)
        for path, url in walk(stories):
            rep["links"] += 1
            if is_update(path) and not v2.official(url, own):
                rep["non_official"].append({"college": who, "where": path, "url": url, "host": v2.host(url)})
            if not net_on:
                continue
            if url not in seen:
                seen[url] = net.status(url)
            r = seen[url]
            if "robots" in r.get("error", ""):
                rep["not_checked"].append({"college": who, "where": path, "url": url, "why": r["error"]})
            elif r.get("status") in (401, 403, 429):  # the site turns automated checks away: not proof the page is gone
                rep["refused"].append({"college": who, "where": path, "url": url, "status": r["status"]})
            elif r.get("error") or r.get("status", 0) >= 400:
                rep["dead"].append({"college": who, "where": path, "url": url, **{k: r[k] for k in ("status", "error", "final") if k in r}})
            else:
                rep["ok"] += 1
    rep["unique"] = len(seen) if net_on else len({u for _, s in items for _, u in walk(s)})
    return rep


def main(argv: list) -> int:
    if "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0
    opt = lambda k: argv[argv.index(k) + 1] if k in argv else None
    if "--urls" in argv:
        urls = [a for a in argv[argv.index("--urls") + 1:] if not a.startswith("--") and a != opt("--out")]
        items = [("given links", {"sources": urls})]
    elif opt("--drafts"):
        items = _drafts(opt("--drafts"))
    else:
        items = asyncio.run(_db_items(opt("--college")))
    rep = check(items, "--no-net" not in argv)
    net.out(rep, opt("--out"))
    return 1 if rep["dead"] or rep["non_official"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
