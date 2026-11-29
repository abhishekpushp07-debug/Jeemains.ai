"""Read only: does the website's chapter-wise list say each chapter's class (`class_level`)?
Signs TEST account A in through the app's own server and reads the chapter-wise lists of every exam and subject.
Nothing is written. Run: python3 /app/tests/class_level_peek.py"""
import collections, json, os, sys, uuid
import httpx

sys.path.insert(0, "/app/backend")
import class_levels  # noqa: E402

B = os.environ.get("BACKEND", "http://localhost:8001") + "/api"
PHONE, PIN = "9000004281", "4281"
H = {"X-JL-Sid": "cl-peek-" + uuid.uuid4().hex, "Content-Type": "application/json"}
c = httpx.Client(timeout=40)


def jl(path):
    r = c.get(f"{B}/jl/{path}", headers=H)
    j = r.json()
    return r.status_code, (j.get("data") if isinstance(j, dict) and "data" in j else j)


r = c.post(f"{B}/jl/auth/phone", headers=H, json={"phone": PHONE, "pin": PIN})
print("sign in:", r.status_code)
st, exams = jl("catalog/exams")
saved = []
for exam in [e["slug"] for e in (exams or {}).get("items", [])]:
    st, first = jl(f"exam-navigation/{exam}/catalogue?kind=chapters&subject=&q=&page=1&per_page=100")
    subjects = list((first or {}).get("subject_counts", {}) or {})
    for subject in subjects:
        st, page = jl(f"exam-navigation/{exam}/catalogue?kind=chapters&subject={subject}&q=&page=1&per_page=100")
        items = (page or {}).get("items", [])
        given = collections.Counter(repr(s.get("class_level", "<absent>")) for s in items)
        ours = collections.Counter(class_levels.level_of(exam, subject, s.get("title", "")) for s in items)
        print(f"{exam} / {subject}: {len(items)} rows (pages {page.get('pages')}) | website class_level {dict(given)} | app list {dict(ours)}")
        if items and "--keys" in sys.argv:
            print("   row keys:", sorted(items[0].keys()))
        saved += [{"exam": exam, "subject": subject, "title": s.get("title"), **({"class_level": s["class_level"]} if "class_level" in s else {})} for s in items]
if "--save" in sys.argv:
    with open("/tmp/class_rows.json", "w") as f:
        json.dump(saved, f)
    print(f"saved {len(saved)} rows to /tmp/class_rows.json")
