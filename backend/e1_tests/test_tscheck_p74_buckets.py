"""JRN-7401/7403/7422: bucket set-up and witcards-media restrictions."""
from p74_common import svc, ls

P = "_test74e2e"


def test_exact_buckets():
    with svc() as c:
        r = c.get("/bucket")
        assert r.status_code == 200
        b = {x["name"]: x["public"] for x in r.json()}
        print("BUCKETS", b)
        assert b == {"witcards-media": True, "research-cache": False, "backups": False}


def test_media_refuses_txt_and_big_image():
    with svc() as c:
        made = []
        try:
            r1 = c.post(f"/object/witcards-media/{P}/t.txt", content=b"hello", headers={"Content-Type": "text/plain"})
            if r1.status_code in (200, 201):
                made.append(f"{P}/t.txt")
            big = b"\x89PNG\r\n\x1a\n" + b"\0" * (5 * 1024 * 1024 + 100)
            r2 = c.post(f"/object/witcards-media/{P}/big.png", content=big, headers={"Content-Type": "image/png"})
            if r2.status_code in (200, 201):
                made.append(f"{P}/big.png")
            print("TXT", r1.status_code, r1.text[:120], "BIG", r2.status_code, r2.text[:120])
            assert r1.status_code not in (200, 201)
            assert r2.status_code not in (200, 201)
        finally:
            if made:
                c.request("DELETE", "/object/witcards-media", json={"prefixes": made})


def test_media_holds_no_student_pictures():
    with svc() as c:
        top = ls(c, "witcards-media", "")
        names = [e["name"] for e in top]
        print("MEDIA_TOP", names)
        assert all(n.startswith("_test") for n in names), names
