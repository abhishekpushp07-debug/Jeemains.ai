"""Phase 143 retest (iteration 157): flagged facts/thumbs gone, AK vertebrate coverage, no repeated image per chapter,
and hand-reviewed thumbnail defects. Read-only."""
import hashlib

import httpx
import pytest

API = "http://localhost:8001/api"
CHS = ["neet-bio-11-animal-kingdom", "neet-bio-11-body-fluids-and-circulation", "neet-bio-12-ecosystem",
       "jee-chem-11-classification-of-elements-and-periodicity-in-properties", "neet-chem-12-the-d-and-f-block-elements",
       "neet-bio-11-plant-kingdom", "neet-bio-11-biological-classification", "neet-bio-11-morphology-of-flowering-plants",
       "neet-bio-11-neural-control-and-coordination", "neet-bio-11-chemical-coordination-and-integration"]
BAD_FACTS = ["wc-bio11-pk-pyq-003", "wc-bio11-ak-v3-077", "wc-bio11-ak-v3-117", "wc-bio11-ak-v3-084",
             "wc-bio12-eco-v3-089", "wc-bio12-eco-v3-084", "wc-bio12-eco-v3-014", "wc-bio11-bfac-v3-004",
             "wc-bio11-bfac-v3-108", "wc-chem12-tdafbe-v3-072"] + [f"wc-chem11-coeapip-v3-{n}" for n in
                                                                   ("203", "204", "205", "005", "006", "007", "008", "009", "033", "144")]
NO_THUMB = ["wc-chem12-tdafbe-v3-141", "wc-chem12-tdafbe-v3-139", "wc-bio11-bfac-v3-007", "wc-bio11-bfac-v3-008",
            "wc-bio11-bfac-v3-017", "wc-bio11-bfac-v3-019", "wc-bio11-bfac-v3-021", "wc-chem11-coeapip-v3-078"]
# Hand-reviewed in iteration 157 contact sheet: generic cell schematic, and an unclear/mismatched coconut photo.
REVIEW_BAD_THUMBS = ["wc-bio11-bc-v3-016", "wc-bio11-mofp-v3-050"]


def chapter(cid):
    r = httpx.get(f"{API}/formula/chapter/{cid}", timeout=30)
    assert r.status_code == 200, (cid, r.status_code)
    return r.json()


@pytest.fixture(scope="module")
def data():
    return {c: chapter(c) for c in CHS}


def test_flagged_facts_gone(data):
    ids = {f["id"] for d in data.values() for f in d["facts"]}
    assert not ids & set(BAD_FACTS), sorted(ids & set(BAD_FACTS))


def test_flagged_thumbs_gone(data):
    figs = {f["id"]: f.get("figure") for d in data.values() for f in d["facts"]}
    assert all(not figs.get(i) for i in NO_THUMB), [i for i in NO_THUMB if figs.get(i)]


def test_animal_kingdom_vertebrates(data):
    txt = " ".join(f["title"] + " " + f["gist"] for f in data["neet-bio-11-animal-kingdom"]["facts"]).lower()
    for k in ["cyclostom", "pisces", "amphibia", "reptil", "aves", "mammal"]:
        assert k in txt, k


@pytest.mark.parametrize("cid", CHS)
def test_no_repeated_image(data, cid):
    seen = {}
    for f in data[cid]["facts"]:
        if f.get("figure"):
            r = httpx.get("http://localhost:8001" + f["figure"]["url"], timeout=30)
            assert r.status_code == 200, f["id"]
            h = hashlib.md5(r.content).hexdigest()
            assert h not in seen, (f["id"], seen.get(h))
            seen[h] = f["id"]


def test_reviewed_bad_thumbs_removed(data):
    figs = {f["id"]: f.get("figure") for d in data.values() for f in d["facts"]}
    assert all(not figs.get(i) for i in REVIEW_BAD_THUMBS), [i for i in REVIEW_BAD_THUMBS if figs.get(i)]
