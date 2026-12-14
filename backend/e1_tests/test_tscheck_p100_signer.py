"""Phase 100 JRN-515: handover JS signer == Python signer on mixed-case / non-ASCII param names."""
import hashlib, hmac, json, re, subprocess, tempfile, os
from urllib.parse import urlencode
DOC="/app/memory/neetlive/WITCIRCLE_HANDOVER.md"
def test_js_matches_python():
    js=re.search(r"```js\n(.*?)```", open(DOC).read(), re.S).group(1)
    js=js.replace('String(Math.floor(Date.now() / 1000))','"1700000000"').replace('crypto.randomBytes(12).toString("hex")','"abc"')
    cases=[{"limit":"500","Cursor":"0","cursor":"1","ZETA":"z","alpha":"a","Beta":"b"},
           {"naam":"राम","é":"1","ü":"2","Ä":"x","ñ":"y"},{"q":"a b&c=d","Subject":"Botany/Zoology"}]
    with tempfile.NamedTemporaryFile("w",suffix=".mjs",delete=False) as f:
        f.write(js+f"\nconsole.log(JSON.stringify({json.dumps(cases)}.map(c=>feedHeaders('k3y','/api/feed/v1/results',c)['X-Feed-Signature'])));")
    out=json.loads(subprocess.check_output(["node",f.name])); os.unlink(f.name)
    for c,s in zip(cases,out):
        t=f"1700000000\nabc\nGET\n/api/feed/v1/results\n{urlencode(sorted(c.items()))}"
        assert s==hmac.new(b"k3y",t.encode(),hashlib.sha256).hexdigest(), c
