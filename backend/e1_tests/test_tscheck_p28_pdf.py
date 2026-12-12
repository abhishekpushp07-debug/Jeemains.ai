from p28_helpers import *
import re, zlib
def text(pdf):
    out = pdf
    for m in re.finditer(rb"stream\r?\n(.*?)endstream", pdf, re.S):
        try: out += zlib.decompress(m.group(1))
        except Exception: pass
    return out
def test_pdfs():
    rs = [httpx.post(B + "/rank/pdf/cutoff", json={**MERI, "by": "college", "key": "25"}, timeout=60),
          httpx.post(B + "/rank/pdf/jee", json={"rank": 15000, "category": "OBC-NCL", "female": True}, timeout=60),
          httpx.post(B + "/rank/pdf/saved", json={"items": [{"exam": "jee", "id": "jee-259", "prog": 259}]}, timeout=60)]
    for r in rs:
        assert r.status_code == 200 and r.content[:4] == b"%PDF", (r.status_code, r.text[:200])
        t = text(r.content)
        assert b"JEELIVE" not in t.upper() and b"JEE LIVE" not in t.upper()
