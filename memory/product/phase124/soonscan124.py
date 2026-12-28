"""P124 root fix 1: every JEE + NEET chapter - verified (non-hidden) Wit Cards linked vs what the chapter page gets, and every
subtopic that would say "Soon" while cards of the chapter exist (a card whose subtopic key matches no subtopic of the page)."""
import json
import urllib.request

from content_build.quality import db

d = db()
out = {"chapters": 0, "chapter_soon_with_cards": [], "subtopic_soon_with_orphan_cards": []}
for ex in ("JEE", "NEET"):
    s = json.loads(urllib.request.urlopen(f"http://127.0.0.1:8001/api/content/syllabus?exam={ex}", timeout=60).read())
    for sub in s["subjects"]:
        for g in sub.get("groups") or [{"classes": sub.get("classes") or []}]:
            for cl in g["classes"]:
                for ch in cl["chapters"]:
                    out["chapters"] += 1
                    linked = d.witcards.count_documents({"links": ch["id"], "hidden": {"$ne": True}})
                    r = json.loads(urllib.request.urlopen(f"http://127.0.0.1:8001/api/witcards/chapter/{ch['id']}", timeout=120).read())
                    keys = {st["id"].split("-")[-1] for st in ch.get("subtopics") or []}
                    got = [c.get("subtopic_key") for c in r["cards"]]
                    if linked and not got:
                        out["chapter_soon_with_cards"].append({"chapter": ch["id"], "linked": linked})
                    orphan = [k for k in got if k not in keys]
                    if orphan:
                        out["subtopic_soon_with_orphan_cards"].append({"chapter": ch["id"], "cards": len(got), "orphan_cards": len(orphan), "keys": sorted(set(orphan))[:8]})
print(json.dumps({"chapters": out["chapters"], "chapter_soon_with_cards": len(out["chapter_soon_with_cards"]),
                  "subtopic_orphans": len(out["subtopic_soon_with_orphan_cards"])}))
open("/app/memory/product/phase124/soonscan124.json", "w").write(json.dumps(out, indent=1))
print(json.dumps(out["chapter_soon_with_cards"][:10]), json.dumps(out["subtopic_soon_with_orphan_cards"][:10]))
