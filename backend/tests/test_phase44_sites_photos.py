"""Phase 44 (CTO bugs 1 + 2): official website from an official source when Wikidata gave none; the tightened photo picker."""
import json
from pathlib import Path

from features.colleges.research import commons, official

DATA = Path(__file__).resolve().parents[1] / "data" / "colleges"


def cand(title, cats="", found="category", cat="Category:Birla Institute of Technology and Science, Pilani", author="A", w=4000, h=3000):
    return {"file_page": f"https://commons.wikimedia.org/wiki/File:{title}", "title": f"File:{title}", "categories": cats, "found_in": found,
            "in_category": cat, "author": author, "width": w, "height": h, "score": 1.0, "license": "CC BY-SA 4.0"}


BITS = {"name": "Birla Institute of Technology and Science, Pilani", "short": "BITS Pilani", "city": "Pilani"}


def test_other_campus_of_the_brand_is_rejected():
    got = commons.pick([cand("BITS GOA Panorama.jpg"), cand("BITS Dubai campus main.jpg", author="B"), cand("BITS Pilani clock tower.jpg", author="C")], BITS, 4, {"zuarinagar"})
    assert [p["title"] for p in got["picked"]] == ["File:BITS Pilani clock tower.jpg"]
    assert got["skipped"]["another_city"] == 2


def test_events_people_animals_food():
    for t in ["Bengali Wikipedia Anniversary Celebration.jpg", "Debian Sprint NIT Calicut.jpg", "Audiencevoxpop.jpg", "Nilgai at IIT Gandhinagar.jpg",
              "Football fever IIT Kanpur.jpg", "Hostel food at IIT Delhi 2017.jpg", "Entrance to ADZYA'24 at NIT Calicut.jpg", "Celebrating open software.jpg"]:
        assert commons.EVENT.search(t), t
    for t in ["Main Building IIT Kanpur.jpg", "Central Library NIT Trichy.jpg", "Aerial view of campus.jpg"]:
        assert not commons.EVENT.search(t), t


def test_a_bare_name_is_no_campus_subject():
    vit = {"name": "Vellore Institute of Technology", "short": "VIT", "city": "Vellore"}
    got = commons.pick([cand("Thomas smith.jpg", cat="Category:Vellore Institute of Technology"), cand("VIT main building.jpg", cat="Category:Vellore Institute of Technology", author="B")], vit, 4)
    assert [p["title"] for p in got["picked"]] == ["File:VIT main building.jpg"]


def test_sites_file_own_domains_and_sources():
    f = json.loads((DATA / "sites_official.json").read_text())
    for cid, e in f["colleges"].items():
        assert e["how"] == "official list" or official.OWN_SITE.search(e["site"].split("//")[1].split("/")[0]), cid  # Phase 45: a UGC row names the own site
        assert e["source"].startswith(("https://www.wikidata.org/wiki/Q", "https://deemed.ugc.ac.in/")), cid
        assert e["how"] in ("wikidata P856", "official list") and e.get("matched_by"), cid
    for cid in ("iit-kanpur", "iit-bhu-varanasi", "bits-pilani", "nit-rourkela", "s-r-m-institute-of-science-and-technology-chennai", "siksha-o-anusandhan-bhubaneswar"):
        assert cid in f["colleges"], cid
