import httpx
def chapters(exam):
    out=[]
    def walk(o,sub,grp):
        if isinstance(o,dict):
            if "ncert" in o and "id" in o and "name" in o: out.append((sub,o.get("group"),o["name"],o.get("class") or o.get("class_name"))); return
            for v in o.values(): walk(v,sub,grp)
        elif isinstance(o,list):
            for v in o: walk(v,sub,grp)
    for s in httpx.get(f"http://localhost:8001/api/content/syllabus?exam={exam}").json()["subjects"]: walk(s,s["name"],None)
    return out
def test_counts():
    from collections import Counter
    j=Counter(c[0] for c in chapters("JEE")); n=Counter(c[0] for c in chapters("NEET"))
    assert dict(j)=={"Physics":29,"Chemistry":21,"Mathematics":25}, j
    assert dict(n)=={"Physics":29,"Chemistry":21,"Biology":32}, n
    names={c[2] for c in chapters("NEET")}
    for must in ["Experimental Skills","Principles Related to Practical Chemistry","p-Block Elements","Evolution","Human Health and Disease"]: assert must in names
    for gone in ["Transport in Plants","Mineral Nutrition","Digestion and Absorption","States of Matter","Solid State","Surface Chemistry","Polymers"]: assert gone not in names
