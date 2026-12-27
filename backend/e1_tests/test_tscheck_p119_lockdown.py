from acc_helpers import c
def test_security_headers():
    r=c().get("/health")
    for h in ("x-content-type-options","x-frame-options","referrer-policy"): assert h in r.headers
def test_colleges_no_images():
    r=c().get("/colleges/index"); assert r.status_code==200
    assert "/colleges/img/" not in r.text and "logo_url" not in r.text.replace('"logo_url":null','')
def test_owner_routes_locked_without_token():
    r=c().get("/perf/v1/owner/sessions"); assert r.status_code in (401,403,404), r.status_code
def test_security_headers_via_ingress():
    import httpx
    r=httpx.get("https://jee-match-preview--6m5g9ita.preview.emergentagent.com/api/health",timeout=30)
    assert r.status_code==200
    for h in ("x-content-type-options","x-frame-options"): assert h in r.headers, dict(r.headers)
