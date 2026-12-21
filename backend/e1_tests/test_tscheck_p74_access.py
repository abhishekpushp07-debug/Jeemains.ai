"""JRN-7402/7404/7405: anonymous access control."""
import random
from p74_common import svc, anon, ls, live, URL

P = "_test74e2e"


def _backup_paths(c):
    m = c.get("/object/backups/preview/daily/2026-12-20/manifest.json")
    assert m.status_code == 200
    man = m.json()
    paths = [p["path"] for v in man["collections"].values() for p in v["parts"]]
    return paths


def test_public_media_downloads_anonymously():
    with svc() as c:
        made = f"{P}/probe.png"
        png = bytes.fromhex("89504e470d0a1a0a0000000d4948445200000001000000010806000000"
                            "1f15c4890000000d49444154789c6360000002000154a24f5d0000000049454e44ae426082")
        r = c.post(f"/object/witcards-media/{made}", content=png, headers={"Content-Type": "image/png", "x-upsert": "true"})
        assert r.status_code in (200, 201), r.text[:200]
        try:
            with anon() as a:
                g = a.get(f"/object/public/witcards-media/{made}")
                print("PUBLIC GET", g.status_code, len(g.content))
                assert g.status_code == 200 and g.content == png
        finally:
            c.request("DELETE", "/object/witcards-media", json={"prefixes": [made]})


def test_private_objects_refused_anonymously():
    db = live()
    rc = [d["supa"]["path"] for d in db.wc_harvest.aggregate([{"$match": {"kind": "fetch", "supa.path": {"$exists": True}}},
                                                                 {"$sample": {"size": 10}}, {"$project": {"supa.path": 1}}])]
    with svc() as c:
        bk = random.sample(_backup_paths(c), 10)
        # sanity: they exist for the service role
        assert c.get(f"/object/research-cache/{rc[0]}").status_code == 200
        assert c.get(f"/object/backups/{bk[0]}").status_code == 200
    with anon() as a:
        codes = []
        for b, p in [("research-cache", x) for x in rc] + [("backups", x) for x in bk]:
            for path in (f"/object/public/{b}/{p}", f"/object/{b}/{p}", f"/object/authenticated/{b}/{p}"):
                r = a.get(path)
                codes.append(r.status_code)
                assert r.status_code != 200, (b, path)
        print("ANON PRIVATE CODES", sorted(set(codes)), len(codes))


def test_anonymous_uploads_refused():
    with anon() as a:
        for b in ("witcards-media", "research-cache", "backups"):
            r = a.post(f"/object/{b}/{P}/anon.png", content=b"\x89PNG", headers={"Content-Type": "image/png"})
            print("ANON PUT", b, r.status_code)
            assert r.status_code not in (200, 201)
    with svc() as c:
        for b in ("witcards-media", "research-cache", "backups"):
            c.request("DELETE", f"/object/{b}", json={"prefixes": [f"{P}/anon.png"]})
