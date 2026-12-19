import os, hashlib, httpx, pytest, pymongo, subprocess, re, glob
API = "http://localhost:8001/api"
OWNER = {"email": "preview-owner@neetlive.ai", "password": "Nl-Z39OpybLpMPfGHFyyN33jAm2"}

def _env():
    e = {}
    for l in open('/app/backend/.env'):
        if '=' in l and not l.strip().startswith('#'):
            k, v = l.strip().split('=', 1); e[k] = v.strip().strip('"').strip("'")
    for k, v in os.environ.items():
        if k.startswith('SUPABASE_'): e.setdefault(k, v) if e.get(k) else e.__setitem__(k, v)
    return e

@pytest.fixture(scope="module")
def owner():
    c = httpx.Client(base_url=API, timeout=60)
    r = c.post("/auth/login", json=OWNER); assert r.status_code == 200
    c.headers["Cookie"] = "; ".join(f"{k}={v}" for k, v in r.cookies.items())
    return c

def test_jrn648_old_emergent_pic_opens(owner):
    e = _env(); db = pymongo.MongoClient(e['MONGO_URL'])[e['DB_NAME']]
    rec = db.tejas_guide_pics.find_one({'path': {'$regex': '^guides/pics/'}})
    assert rec, "no pre-114 emergent pic"
    sha = rec['_id']
    r = httpx.get(f"{API}/media/guides/{sha}.{rec['type']}", timeout=60)
    assert r.status_code == 200, r.text[:200]
    assert r.headers['content-type'].startswith('image/png')
    assert hashlib.sha256(r.content).hexdigest() == sha
    assert len(r.content) == rec['size']

def test_jrn786_storage_health_api(owner):
    r = owner.get("/admin/storage/health"); assert r.status_code == 200
    d = r.json()['data']
    assert d['mode'] == 'supabase' and d['level'] == 'green'
    assert d['bucket'] == 'neetlive-test' and 'counts' in d

def test_jrn786_storage_health_rejects_signed_out():
    assert httpx.get(f"{API}/admin/storage/health").status_code in (401, 403)

def test_jrn652_key_not_leaked(owner):
    e = _env()
    secrets = [e[k] for k in ('SUPABASE_SECRET_KEY', 'SUPABASE_SERVICE_ROLE_KEY') if len(e.get(k, '')) > 10]
    assert secrets
    bodies = [owner.get(p).text for p in ("/admin/storage/health", "/admin/storage/move/status")]
    files = glob.glob('/app/frontend/build/**/*', recursive=True) + glob.glob('/app/frontend/src/**/*', recursive=True) + glob.glob('/app/frontend/public/**/*', recursive=True) + glob.glob('/var/log/supervisor/*')
    hits = []
    for f in files:
        if os.path.isfile(f):
            try: t = open(f, errors='ignore').read()
            except Exception: continue
            if any(s in t for s in secrets): hits.append(f)
    assert not any(s in b for s in secrets for b in bodies)
    assert hits == [], hits
    names = subprocess.run(['grep', '-rnE', 'SUPABASE_(SECRET|SERVICE_ROLE)_KEY', '/app/frontend/src', '/app/frontend/public'], capture_output=True, text=True).stdout
    assert names == '', names
