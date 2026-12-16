"""Phase 46/47 (CTO): the POSITIVE photo rule. A bare "campus" is a subject only when the title names the college."""
from features.colleges.research import commons as C

COL = {"short": "IIT Guwahati", "name": "Indian Institute of Technology Guwahati"}


def why(title):
    return C.weak({"title": f"File:{title}.jpg", "in_category": ""}, title, COL, [])


def test_campus_named_after_college_is_kept():
    assert why("IIT Guwahati Campus") is None


def test_bare_campus_without_college_name_is_rejected():
    assert why("Before Rain the evenings at campus") == "no_campus_subject"


def test_plants_people_boards_rejected():
    assert why("Azadirachta indica, plants @IITG") == "plant_tree_garden"
    assert why("Trees Along a Campus Road") == "plant_tree_garden"
    assert why("CYI IIT Guwahati") is not None
    assert why("Main building") is None


def test_wikidata_p18_needs_no_subject_word_but_keeps_other_rules():
    """Phase 47 (CTO): the item's own main image (P18) is trusted for the subject word only."""
    p18 = {"title": "File:IITG skyline.jpg", "in_category": "", "trusted": "wikidata P18"}
    assert C.weak(p18, "IITG skyline", COL, []) is None
    assert C.weak({**p18, "title": "File:Trees at IITG.jpg"}, "Trees at IITG", COL, []) == "plant_tree_garden"
    assert C.weak({**p18, "title": "File:Award ceremony IITG.jpg"}, "Award ceremony IITG", COL, []) == "people_award_event"
