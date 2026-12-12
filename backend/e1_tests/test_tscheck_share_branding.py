import re, zlib
from tscheck_p29_helpers import c, WHO
def _text(raw):
    out=[raw.decode("latin-1")]
    for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", raw, re.S):
        try: out.append(zlib.decompress(m.group(1)).decode("latin-1"))
        except zlib.error: pass
    return "\n".join(out)
def test_pdf_branding(c):
    p = c.post("/rank/pdf/target/jee", json={"inst": 0, **WHO})
    assert p.status_code == 200 and "WitCards-" in p.headers["content-disposition"]
    t = _text(p.content); assert "jeelive" not in t.lower() and "Wit Cards" in t and "estimate" in t
