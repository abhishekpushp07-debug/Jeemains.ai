import json, subprocess

def test_migration_report_reconciles():
    d = json.load(open("/app/memory/product/phase91/migration_report.json"))
    assert d["v0_total"] == 76 and d["migrated"] == 76 and d["rejected"] == [] and d["reconciles"] and d["empty_why"] == 0

def test_importer_pytest_db_rejections_and_countgate():
    r = subprocess.run(["python", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_match_phase91.py", "-k",
                        "migration or importer or countgate or schema_validates"], cwd="/app/backend", capture_output=True, text=True, timeout=250)
    assert r.returncode == 0 and "4 passed" in r.stdout, r.stdout[-800:]
