import uuid, csv
SET = "TEST_NEET_FIXTURE_MOCK_1"
KEY = {int(r["number"]): r for r in csv.DictReader(open("/app/memory/neetlive/TEST_FIXTURE_NEET_MOCK_KEY.csv"))}
WRONG = {"A": "B", "B": "C", "C": "D", "D": "A"}


def d(r):
    j = r.json()
    return j.get("data", j) if isinstance(j, dict) else j


def test_neet_scoring_720(runner):
    student = runner   # a fresh TEST student: never the preview fixture students
    r = student.post(f"/api/sets/{SET}/start", json={"start_key": "tscheck-" + uuid.uuid4().hex, "device_checked": True})
    assert r.status_code == 200, r.text[:300]
    a = d(r)
    if a["status"] != "active":
        r = student.post(f"/api/attempts/{a['id']}/retry", json={})
        assert r.status_code == 200, r.text[:300]
        a = d(r)
    aid = a["id"]
    qs = a["questions"]
    assert len(qs) == 180 and all(q["type"] == "mcq" for q in qs)
    assert a["rules"]["minutes"] == 180
    subj = {}
    for q in qs:
        subj.setdefault(q["subject"], 0); subj[q["subject"]] += 1
    assert subj == {"Physics": 45, "Chemistry": 45, "Botany": 45, "Zoology": 45}, subj
    student.post(f"/api/attempts/{aid}/begin", json={})
    correct = list(range(1, 11)) + list(range(46, 51)) + list(range(91, 96)) + list(range(136, 141))
    wrong = [11, 12, 13, 14, 15, 141, 142]
    for n in correct + wrong:
        k = KEY[n]
        v = k["answer"] if n in correct else WRONG[k["answer"]]
        r = student.put(f"/api/attempts/{aid}/answers/{k['question_id']}",
                        json={"value": v, "revision": 1, "request_id": "tscheck-" + uuid.uuid4().hex})
        assert r.status_code == 200, (n, r.text[:300])
    # numeric value refused on MCQ
    r = student.put(f"/api/attempts/{aid}/answers/{KEY[20]['question_id']}",
                    json={"value": "42", "revision": 1, "request_id": "tscheck-" + uuid.uuid4().hex})
    print("numeric on mcq:", r.status_code, r.text[:200])
    assert r.status_code >= 400 or d(r)["accepted"]["normalized_value"] in ("",)
    r = student.post(f"/api/attempts/{aid}/submit", json={"manual": True})
    assert r.status_code in (200, 202), r.text[:300]
    r = student.get(f"/api/attempts/{aid}/results")
    assert r.status_code == 200, r.text[:300]
    res = d(r)
    print("RESULT", str(res)[:1500])
    s = res["summary"]
    assert set(s["subjects"]) == {"Physics", "Chemistry", "Botany", "Zoology"}
    assert sum(v["score"] for v in s["subjects"].values()) == s["score"]
    assert s["correct"] == 25 and s["incorrect"] == 7
    an = student.get(f"/api/attempts/{aid}/analysis")
    print("ANALYSIS", an.status_code, an.text[:800])
    assert an.status_code == 200 and "Mathematics" not in an.text
    expected = 4 * len(correct) - len(wrong)
    assert s["score"] == expected, (s.get("score"), expected)
    assert s.get("max_score", s.get("maximum")) == 720
