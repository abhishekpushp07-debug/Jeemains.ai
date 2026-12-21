import json
import pytest
from pymongo import MongoClient
from p92_helpers import pack
import features.match.sim as sim

db = MongoClient()["test_database"]


def test_spend_cap():
    usd = sum(x.get("usd", 0) for x in db.wc_spend.find({"bucket": "match-jee-phy"}, {"usd": 1}))
    print("spend", usd)
    assert usd <= 21.0, usd


@pytest.mark.parametrize("ch", ["jee-phy-11-laws-of-motion", "jee-phy-11-gravitation", "jee-phy-12-experimental-skills"])
def test_sims(ch):
    sim.CONTENT[ch] = pack(ch)["sets"]
    out = []
    for band in range(3):
        r = sim.run(ch, band, "random", 200)
        out.append(r)
    print(json.dumps(out))
    for r in out:
        for k in ("orphan", "frozen", "unended", "rescue_under5"):
            assert r[k] == 0, (k, r)
        assert r["len_max"] <= 1000, r
