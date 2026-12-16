from features.colleges.research import mcc


def test_mcc_category_that_wraps_onto_the_next_line():  # iteration_58: MMC "Open" / "PwD" under it read as Open
    head = ["Quota Abbrevation", "  OS   Open Seat Quota", "Category Abbrevations",
            "SNo  Rank  Allotted Quota  Allotted Institute  Course  Allotted Category  Candidate Category  Remarks"]
    row = lambda i, r, cat, cc: f"{i}    {r}    Open Seat Quota    MADRAS MEDICAL COLLEGE,    MBBS    {cat:<8}    {cc:<8}    Allotted"
    lines = head + [row(1, 600, "Open", "Open"), "                       CHENNAI", row(2, 695, "Open", "Open"),
                    row(3, 293085, "Open", "Open"), "                       CHENNAI" + " " * 32 + "PwD         PwD"]
    rows = {r["category"]: r["closing_rank"] for r in mcc.parse("\n".join(lines), "u", quota="any")["closing_ranks"]}
    assert rows == {"Open": 695, "Open-PwD": 293085}


# Phase 43b (REQ-1066..1069): official types + official fee documents (research/official.py), offline.
import pytest

from features.colleges.research import net
from features.colleges.research import official as O

PAGE = ("UNIVERSITY GRANTS COMMISSION list. Vellore Institute of Technology Katpadi Thiruvalam Road, Vellore 632 014 "
        "Vellore Tamil Nadu 19-06-2001 http://www.vit.ac.in " * 5).encode()
FEE = ("Fee Structure Tuition Fee – Statutory Fees 100000 300000 Total I (B) 107750 307750 Total I (A) 10500 10500 "
       "TOTAL 1,22,950 62,500 " * 5).encode()


def test_amounts_must_be_in_their_own_quote():
    assert O._amount_in(122950, "TOTAL 1,22,950 62,500") and O._amount_in(107750, "Total I (B) 107750 307750")
    assert O._amount_in(18073, "Total :18,073/-") and O._amount_in(5000, "Deposit of INR 5,000")
    assert not O._amount_in(12295, "TOTAL 1,22,950") and not O._amount_in(1000, "Rs. 10000")


def test_only_official_hosts_never_aggregators():
    hosts = {"tnmedicalselection.net": "Selection Committee"}
    assert O.host_ok("https://acad.iitb.ac.in/x.pdf", {}) and O.host_ok("https://tnmedicalselection.net/news/1.pdf", hosts)
    assert not O.host_ok("https://www.shiksha.com/vit-fees", hosts) and not O.host_ok("https://collegedekho.com/x", hosts)
    assert not O.host_ok("https://vit.edu.example.com/x", hosts) and not O.host_ok("http://acad.iitb.ac.in/x.pdf", {})  # https only


def _files(monkeypatch, tmp_path, types=None, fees=None):
    import json
    t, f = tmp_path / "t.json", tmp_path / "f.json"
    t.write_text(json.dumps(types or {"colleges": {}, "official_hosts": {}}))
    f.write_text(json.dumps(fees or {"colleges": {}, "official_hosts": {}}))
    monkeypatch.setattr(O, "TYPES", t)
    monkeypatch.setattr(O, "FEES", f)


def test_type_from_the_official_page_only(monkeypatch, tmp_path):
    e = {"type": "Deemed", "shown": "Deemed to be University", "source": "https://deemed.ugc.ac.in/Home/List", "says": "UGC",
         "quote": "Vellore Institute of Technology Katpadi Thiruvalam Road, Vellore 632 014", "website": "https://vit.ac.in/",
         "website_quote": "19-06-2001 http://www.vit.ac.in"}
    _files(monkeypatch, tmp_path, types={"colleges": {"vit": e, "nit": {**e, "type": "NIT"}}, "official_hosts": {}})
    monkeypatch.setattr(net, "fetch", lambda u: (PAGE, {}))
    assert O.type_for("vit", "engineering")["type"] == "Deemed" and O.site_for("vit") == "https://vit.ac.in/"
    assert O.type_for("nit", "medical") is None  # not one of the stream's types
    assert O.type_for("nobody", "engineering") is None  # REQ-1067: no entry, no type (held)

    def refused(u):
        raise net.Unreachable(u, "refused (HTTP 403)")
    monkeypatch.setattr(net, "fetch", refused)
    assert O.type_for("vit", "engineering") is None and O.site_for("vit") is None  # a refusal is never worked around


def test_fee_needs_every_quote_and_amount(monkeypatch, tmp_path):
    good = {"source": "https://acad.iitb.ac.in/fee.pdf", "year": "2025-26", "label": "IITB circular", "title": "Fees per semester",
            "head": {"label": "Tuition / semester", "inr": 100000, "quote": "Tuition Fee – Statutory Fees 100000 300000"},
            "rows": [{"label": "All semester fees", "inr": 107750, "quote": "Total I (B) 107750 307750"}]}
    wrong_amount = {**good, "rows": [{"label": "All semester fees", "inr": 107000, "quote": "Total I (B) 107750 307750"}]}
    missing_quote = {**good, "rows": [{"label": "Mess", "inr": 22500, "quote": "Mess advance 22500"}]}
    aggregator = {**good, "source": "https://www.shiksha.com/iitb-fees"}
    _files(monkeypatch, tmp_path, fees={"colleges": {"a": good, "b": wrong_amount, "c": missing_quote, "d": aggregator}, "official_hosts": {}})
    monkeypatch.setattr(net, "fetch", lambda u: (FEE, {}))
    a = O.fee_for("a")
    assert a["head"] == {"label": "Tuition / semester", "value": {"inr": 100000}} and a["rows"][0]["value"] == {"inr": 107750} and a["year"] == "2025-26"
    assert "why" in O.fee_for("b") and "why" in O.fee_for("c") and "why" in O.fee_for("d") and "why" in O.fee_for("none")


def test_curated_files_are_well_formed():
    from features.colleges import v2
    t, f = O._load(O.TYPES), O._load(O.FEES)
    for cid, e in t["colleges"].items():
        assert any(e["type"] in v2.TYPES[s] for s in v2.TYPES) and e["source"].startswith("https://") and e["quote"]
    for cid, e in f["colleges"].items():
        quotes, bad = O._fee_quotes(e)
        assert not bad and all(quotes) and O.host_ok(e["source"], f["official_hosts"]), cid
        assert len(f"Academic year {e['year']}. {e.get('note') or ''}") <= 90, cid


@pytest.mark.parametrize("cid", ["iit-bombay", "aiims-delhi-new-delhi"])
def test_pilot_fee_entries_exist(cid):
    assert cid in O._load(O.FEES)["colleges"]
