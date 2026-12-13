"""Phase 100 JRN-513/509: owner Infra card on preview (no infra env), student 403, no secret values."""
import os, json
def test_owner_card_not_set_env_names_only(owner):
    r=owner.get("/api/admin/infra"); assert r.status_code==200, r.text[:200]
    d=r.json()["data"]; body=json.dumps(d)
    st={p["piece"]:p["status"] for p in d["pieces"]}
    for p in ("cdn","queue"): assert st[p]=="not set", st
    redis=[p for p in d["pieces"] if any("REDIS" in e for e in p["env"])]
    assert redis and redis[0]["status"]=="not set", d["pieces"]
    assert d["alerts"]==[]
    for k in ("MONGO_URL","ADMIN_PASSWORD","WEBHOOK_CRON_SECRET","SUPABASE_SECRET_KEY","JWT_SECRET"):
        v=os.environ.get(k,"").strip()
        if len(v)>6: assert v not in body, k
def test_student_403(student):
    assert student.get("/api/admin/infra").status_code==403
def test_preview_has_no_infra_env():
    env=dict(l.split("=",1) for l in open(os.path.join(os.path.dirname(__file__),"..",".env")).read().splitlines() if "=" in l and not l.startswith("#"))
    for k in ("REDIS_URL","QUEUE_URL","MEDIA_CDN_URL"): assert not env.get(k,"").strip().strip('"'), k
