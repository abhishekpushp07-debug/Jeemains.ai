"""Phase 143 retest (iteration 156): 17 bad facts gone, hr-v3-167 has no thumbnail, Plant Kingdom spread. Read-only."""
import collections

import httpx
import pytest

API = "http://localhost:8001/api"
BAD = ["wc-bio12-hr-v3-185", "wc-bio12-hr-v3-157", "wc-bio12-hr-v3-184", "wc-bio12-hr-v3-158",
       "wc-bio12-bpap-v3-092", "wc-bio12-bpap-v3-093", "wc-bio12-bpap-v3-010", "wc-bio12-bpap-v3-014",
       "wc-bio12-bpap-v3-083", "wc-bio12-bpap-v3-003", "wc-chem12-cc-v3-168", "wc-chem12-cc-v3-075",
       "wc-chem12-cc-v3-113", "wc-chem12-cc-v3-070", "wc-chem12-pbe-v3-176", "wc-chem12-pbe-v3-016",
       "wc-bio11-pk-v3-099"]
CHS = ["neet-bio-12-human-reproduction", "neet-bio-12-biotechnology-principles-and-processes",
       "neet-chem-12-coordination-compounds", "jee-chem-12-coordination-compounds", "neet-chem-12-p-block-elements",
       "jee-chem-12-p-block-elements", "neet-bio-11-plant-kingdom"]


def chapter(cid):
    r = httpx.get(f"{API}/formula/chapter/{cid}", timeout=30)
    assert r.status_code == 200, (cid, r.status_code)
    return r.json()


@pytest.mark.parametrize("cid", CHS)
def test_bad_ids_gone(cid):
    ids = {x["id"] for x in chapter(cid)["facts"]}
    assert not ids & set(BAD), sorted(ids & set(BAD))


def test_hr_167_no_thumb():
    f = [x for x in chapter("neet-bio-12-human-reproduction")["facts"] if x["id"] == "wc-bio12-hr-v3-167"]
    assert all(not x.get("figure") for x in f)


def test_plant_kingdom_spread():
    d = chapter("neet-bio-11-plant-kingdom")
    c = collections.Counter(x["sec"] for x in d["facts"])
    groups = {t["key"]: t["title"] for t in d["fact_topics"] if t["key"] != "s93"}
    assert set(groups.values()) >= {"Algae", "Bryophytes", "Pteridophytes", "Gymnosperms", "Angiosperms"}
    assert all(c[k] >= 3 for k in groups), c
    assert c["s01"] / len(d["facts"]) < 0.4, c
