"""Phase 50 (REQ-1166..1169, 1175): medical college tabs made presentable, by code templates only (no AI text).

Every sentence comes from data/colleges/templates/medical_copy.json, filled with numbers read from the college's own
published (sourced) tabs or from the MCC 2025 NEET dataset (features/rank/neet.py, the same rows Rank shows). A sentence
with a missing value is dropped; a tab with nothing sourced to say is dropped (never a placeholder). Each presented tab
("lead"): a headline sentence, up to 2 more sentences, 1-3 big numbers and one visual (spark / chips / bar / icons).
Photo tabs stay photo tabs (the photo is the visual, its caption the headline). Engineering is never touched: present()
returns any non-medical document unchanged. The stored tabs stay as they are (data.tabs); the presented ones ride
beside them (data.lead), so nothing is lost and quick facts read as before."""
import datetime as dt
import json
import re
from pathlib import Path
from functools import lru_cache

from features.rank import neet

FILL = re.compile(r"\{(\w+)\}")


def C() -> dict:
    return neet.copy()


def say(key: str, **v) -> str | None:
    """A template sentence, or None when any of its values is missing."""
    t = C()["sentences"][key]
    if any(v.get(n) in (None, "", 0) for n in FILL.findall(t)):  # a missing (or zero) value drops the sentence
        return None
    return FILL.sub(lambda m: str(v[m.group(1)]), t)


def big_label(key: str, **v) -> str:
    return FILL.sub(lambda m: str(v.get(m.group(1), "")), C()["big_labels"][key]).strip()


def inr(n) -> str:
    """Indian digit grouping: 1628 -> 1,628; 132000 -> 1,32,000."""
    n = int(round(float(n)))
    s = str(abs(n))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        head = ",".join(re.findall(r"\d{1,2}", head[::-1]))[::-1] if len(head) > 2 else head
        s = f"{head},{tail}"
    return ("-" if n < 0 else "") + s


def clean_label(s: str) -> str:
    """A raw source label (NIRF's "UG [5 Years Program(s)]") in plain words, by the template file's patterns."""
    for pat, out in C()["labels"]["patterns"]:
        m = re.match(pat, s.strip())
        if m:
            return FILL.sub(lambda g: m.group(int(g.group(1))), out)
    return s


def cat_label(cat: str) -> str:
    base = cat[:-4] if cat.endswith("-PwD") else cat
    lab = C()["category_label"].get(base, base)
    return C()["pwd_label"].format(category=lab) if cat.endswith("-PwD") else lab


def quota_label(q: str) -> str:
    return C()["quota_short"].get(q, q)


def round_label(key: str) -> str:
    return next(r["label"] for r in neet.round_info() if r["key"] == key)


def first_round(cells: dict) -> str | None:
    return next((k for k in neet.data()["round_keys"] if k in cells), None)


def lead(title, headline, lines, big, visual, sources, checked=None, **extra) -> dict | None:
    big = [b for b in big if b and b.get("value") not in (None, "")][:3]
    if not headline or not big or not visual:
        return None
    return {"kind": "lead", "title": title, "headline": headline, "lines": [x for x in lines if x][:2], "big": big, "visual": visual,
            "sources": sources, **({"checked_on": checked} if checked else {}), **extra}


# ---------- admission: the NEET dataset ----------
def main_quota(quotas: list) -> dict | None:
    for q in ("All India", "Open Seat Quota"):
        hit = next((x for x in quotas if x["quota"] == q), None)
        if hit:
            return hit
    return quotas[0] if quotas else None


def chip(iid: str, q: str, row: dict, tab_round: str | None = None) -> dict:
    rk = first_round(row["cells"])
    return {"label": cat_label(row["category"]), "value": inr(row["cells"][rk]["close"]), **({"sub": rk} if rk != tab_round else {}),
            "link": {"id": iid, "quota": q, "category": row["category"], "round": rk, "close": row["cells"][rk]["close"]}}


@lru_cache(maxsize=1)
def hardness() -> dict:
    """Our live medical colleges with MCC rows, by their General closing rank in the main quota's first round (lowest = hardest)."""
    out = {}
    for cid in neet.data()["colleges"]:
        t = neet.rows_for_college(cid)
        mq = main_quota(t["quotas"]) if t else None
        row = next((r for r in (mq or {}).get("rows", []) if r["category"] == "Open"), None)
        if row:
            out[cid] = row["cells"][first_round(row["cells"])]["close"]
    order = sorted(out, key=out.get)
    return {cid: (i + 1, len(order)) for i, cid in enumerate(order)}


def admission_tabs(doc: dict, t: dict) -> list:
    iid, year = t["institute"]["id"], t["year"]
    used = {k for q in t["quotas"] for r in q["rows"] for k in r["cells"]}
    srcs = [r["source"] for r in t["rounds"] if r["key"] in used]  # the MCC PDFs these numbers are read from
    rounds_read = ", ".join(r["label"] for r in t["rounds"] if r["key"] in used)
    tabs = []
    mq = main_quota(t["quotas"])
    for q in ([mq] if mq else []) + [x for x in t["quotas"] if x is not mq]:
        rows = [r for r in q["rows"] if not r["category"].endswith("-PwD")] if q is mq or len(q["rows"]) > 6 else q["rows"]  # Phase 52: a long second quota (DU) keeps its non-PwD rows so it fits 340 px
        pwd_rows = [r for r in q["rows"] if r["category"].endswith("-PwD")] if q is mq else []
        if not rows:
            rows, pwd_rows = q["rows"], []
        gen = next((r for r in rows if r["category"] == "Open"), None)
        r1 = lambda r: r["cells"].get(first_round(r["cells"]))  # noqa: E731
        rk = first_round(gen["cells"]) if gen else first_round(rows[0]["cells"])
        seats = sum(c["seats"] for r in rows for k, c in r["cells"].items() if k == rk)
        chips = [chip(iid, q["quota"], r, rk) for r in rows]
        visual = {"kind": "chips", "items": chips}
        qs = quota_label(q["quota"])
        if q is mq:
            pos = hardness().get(doc["id"])
            k = next((b for b in (5, 10) if pos and pos[0] <= b), None)
            sq = neet.state_quota(t["institute"], doc.get("type"))
            head = say("admission.lead", category="General", quota=qs, rank=inr(r1(gen)["close"]) if gen else None, year=year, round=round_label(rk)) if gen else None
            head = head or say("admission.quota", quota=qs, seats=seats, round=round_label(rk))
            tab = lead(C()["titles"]["admission"], head,
                       [] if sq else [say("admission.hard", k=k, n=pos[1]) if k else say("admission.rounds", rounds=rounds_read)],  # the state-quota row takes that line's room
                       [{"label": big_label("general_close", quota=qs, round=rk), "value": inr(r1(gen)["close"]) if gen else None},
                        {"label": big_label("seats", quota=qs, round=rk), "value": (mcc_seats(t) or {}).get("seats")}],  # Phase 54: = the hero chip (PwD included)
                       visual, srcs, see_all={"id": iid, "quota": q["quota"], "category": "Open" if gen else rows[0]["category"]},
                       **({"state_quota": sq} if sq else {}), tid="college-story-cutoffs", see_label=C()["micro"]["see_all"])
        else:
            tab = lead(qs, say("admission.quota", quota=qs, seats=seats, round=round_label(rk)),
                       [say("admission.quota_close", rank=inr(r1(gen)["close"]), round=round_label(rk)) if gen else None],
                       [{"label": big_label("general_close", quota=qs, round=rk), "value": inr(r1(gen)["close"]) if gen else None},
                        {"label": f"{cat_label(rows[0]['category'])} · {rk}", "value": inr(r1(rows[0])["close"]) if not gen else None},
                        {"label": big_label("seats_quota", quota=qs, round=rk), "value": inr(seats) if seats else None}],
                       visual, srcs, see_all={"id": iid, "quota": q["quota"], "category": "Open" if gen else rows[0]["category"]}, see_label=C()["micro"]["see_all"])
        if tab:
            tabs.append(tab)
        if pwd_rows:  # the main quota's PwD seats: their own tab (PwD ranks are counted apart, Phase 43a)
            gp = next((r for r in pwd_rows if r["category"] == "Open-PwD"), None)
            prk = first_round(pwd_rows[0]["cells"])
            pseats = sum(c["seats"] for r in pwd_rows for k2, c in r["cells"].items() if k2 == prk)
            pt = lead(C()["titles"]["admission_pwd"], say("admission.pwd", quota=qs, rank=inr(r1(gp)["close"]), round=round_label(first_round(gp["cells"]))) if gp else
                      (say("admission.pwd_seat", round=round_label(prk)) if pseats == 1 else say("admission.pwd_seats", seats=pseats, round=round_label(prk))),  # Phase 54: singular
                      [],  # Phase 52 (qa, MAMC at 340): the rounds line is on the first tab already; this tab needs the room
                      [{"label": big_label("pwd_close", round=first_round(gp["cells"])) if gp else "", "value": inr(r1(gp)["close"]) if gp else None},
                       {"label": big_label("pwd_seats", round=prk), "value": inr(pseats) if pseats else None}],
                      {"kind": "chips", "items": [chip(iid, q["quota"], r, prk) for r in pwd_rows]}, srcs,
                      see_all={"id": iid, "quota": q["quota"], "category": gp["category"] if gp else pwd_rows[0]["category"]}, see_label=C()["micro"]["see_all"])
            if pt:
                tabs.append(pt)
    return tabs


# ---------- the other sections: their own sourced tabs ----------
def facts_of(tabs: list, kind: str) -> dict:
    return {f["label"]: f["value"] for t in tabs if t.get("kind") == kind for f in t.get("facts", [])}


def tab_sources(s: dict, t: dict | None = None) -> list:
    return (t or {}).get("sources") or (s.get("data") or {}).get("sources") or []


def about_tabs(s: dict, now: int) -> list:
    tabs = s["data"]["tabs"]
    f = facts_of(tabs, "tiles")
    tile = next((t for t in tabs if t.get("kind") == "tiles"), None)
    year = f.get("Established") or f.get("Founded")
    yr = int(year) if isinstance(year, (int, str)) and str(year).isdigit() else None
    line = next((t["text"] for t in tabs if t.get("kind") == "text" and t.get("text")), None)
    named = lambda title: [r for t in tabs if t.get("kind") == "list" and re.match(title, t.get("title") or "") for r in t.get("rows", [])]  # noqa: E731
    founder = next((r["label"] for r in named(r"Founder") if r.get("sub") == "Founder"), None)
    motto = next((r["label"] for r in named(r"(Founder & )?[Mm]otto|Motto") if (r.get("sub") or "").startswith("Motto")), None)
    phd = f.get("Ph.D. (full time)")
    sheet = (tile or {}).get("note", "").split(":")[-1].strip() or None
    out = []
    icons = [x for x in ([{"icon": "college", "label": str(yr)}] if yr else []) + ([{"icon": "flask", "label": f"{inr(phd)} Ph.D."}] if phd else [])
             + ([{"icon": "medal", "label": f"{inr(f['Ph.D. graduates'])} Ph.D. graduates"}] if f.get("Ph.D. graduates") else [])]
    typ = f.get("Type") if isinstance(f.get("Type"), str) else None
    said = [x for x in [say("about.age", year=yr, age=(now - yr) if yr else None), say("about.line", line=line[:1].upper() + line[1:] if line else None),
                        say("about.phd", phd=inr(phd) if phd else None, sheet=sheet), say("about.founder", founder=founder) or say("about.motto", motto=motto),
                        say("about.type", type=typ)] if x]
    t1 = lead(C()["titles"]["about"], said[0] if said else None, said[1:3],
              [{"label": big_label("established"), "value": str(yr) if yr else None}, {"label": big_label("phd"), "value": inr(phd) if phd else None},
               {"label": "Ph.D. graduates", "value": inr(f["Ph.D. graduates"]) if f.get("Ph.D. graduates") else None}],
              {"kind": "icons", "items": icons} if icons else None, tab_sources(s, tile), (tile or {}).get("checked_on"))
    out.append(t1)
    alumni = named(r"Famous alumni")
    if alumni:
        al = next(t for t in tabs if (t.get("title") or "").startswith("Famous alumni"))
        out.append(lead("Alumni", say("about.alumni", n=len(alumni)), [say("about.alumni_first", names=", ".join(r["label"] for r in alumni[:3]))],
                        [{"label": big_label("alumni"), "value": str(len(alumni))}],
                        {"kind": "chips", "items": [{"label": r["label"], "sub": r.get("sub")} for r in alumni[:8]]}, tab_sources(s, al), al.get("checked_on")))
    return out


def rankings_tabs(s: dict, now: int) -> list:
    rows = [r for t in s["data"]["tabs"] if t.get("kind") == "ranks" for r in t.get("rows", [])]
    series = lambda typ: sorted(((r["year"], r["rank"]) for r in rows if r.get("type") == typ and isinstance(r.get("rank"), int)), key=lambda x: x[0])  # noqa: E731
    med, ovr = series("NIRF Medical"), series("NIRF Overall")
    if not med:
        return []
    (y, rk) = med[-1]
    streak = 1
    for yy, rr in reversed(med[:-1]):
        if rr != rk:
            break
        streak += 1
    move = med[0][1] - rk
    lines = [say("rankings.streak", rank=rk, years=streak) if streak >= 2 else
             (say("rankings.up", by=move, **{"from": med[0][0]}) if move > 0 else say("rankings.down", by=-move, **{"from": med[0][0]}) if move < 0 else None),
             say("rankings.other", rank=ovr[-1][1], year=ovr[-1][0]) if ovr else None]
    srcs = [r["source"] for r in sorted(rows, key=lambda r: -r["year"]) if r.get("type") == "NIRF Medical" and r.get("source")]
    t = lead(C()["titles"]["rankings"], say("rankings.lead", rank=rk, year=y), lines,
             [{"label": big_label("nirf_medical", year=y), "value": f"#{rk}"}, {"label": big_label("nirf_overall", year=ovr[-1][0]) if ovr else "", "value": f"#{ovr[-1][1]}" if ovr else None},
              {"label": big_label("nirf_best"), "value": f"#{min(r for _, r in med)}" if min(r for _, r in med) != rk else None}],
             {"kind": "spark", "label": "NIRF Medical", "invert": True, "points": [{"x": str(yy), "y": rr} for yy, rr in med]},
             srcs or tab_sources(s), tid="college-story-rankings")
    return [t]


def courses_tabs(s: dict, mcc: dict | None) -> list:
    t = next((x for x in s["data"]["tabs"] if x.get("kind") == "list"), None)
    if not t:
        return []
    rows = [r for r in t.get("rows", []) if isinstance(r.get("value"), (int, float))]
    ug = sum(r["value"] for r in rows if r["label"].startswith("UG"))
    pg = sum(r["value"] for r in rows if r["label"].startswith("PG"))
    sheet = t.get("note")
    seats = mcc_seats(mcc)
    return [x for x in [lead(C()["titles"]["courses"], say("courses.lead", ug=inr(ug) if ug else None, sheet=sheet) or (say("courses.mcc", **seats) if seats else None),
                             [say("courses.pg", pg=inr(pg) if pg else None), say("courses.mcc", **seats) if seats and ug else None],
                             [{"label": big_label("ug"), "value": inr(ug) if ug else None}, {"label": big_label("pg"), "value": inr(pg) if pg else None},
                              {"label": big_label("seats", quota=seats["quota"], round=seats["rk"]) if seats and not (ug and pg) else "",
                               "value": seats["seats"] if seats and not (ug and pg) else None}],  # Phase 54 polish: a third tile cuts the label at 340 px; the line says it
                             {"kind": "bar", "parts": [{"label": clean_label(r["label"]), "value": r["value"]} for r in rows if r["value"]]} if rows else None,
                             tab_sources(s, t), t.get("checked_on"), tid="college-story-programs")] if x]


def mcc_seats(mcc: dict | None) -> dict | None:
    if not mcc:
        return None
    """Phase 54 polish: the main quota's seats in its first round, PwD included - the one count the hero chip, Courses and the
    Admission card all show, with one label ("36 AIQ MBBS seats (MCC R1)"; MGM Indore showed 36 vs 35)."""
    mq = main_quota(mcc["quotas"])
    if not mq:
        return None
    gen = next((r for r in mq["rows"] if r["category"] == "Open"), None)
    rk = first_round(gen["cells"]) if gen else first_round(mq["rows"][0]["cells"])
    n = sum(c["seats"] for r in mq["rows"] for k, c in r["cells"].items() if k == rk)
    return {"seats": inr(n), "n": n, "rk": rk, "round": round_label(rk), "year": mcc["year"], "quota": quota_label(mq["quota"])} if n else None


def fees_tabs(s: dict) -> list:
    t = next((x for x in s["data"]["tabs"] if x.get("kind") == "list"), None)
    if not t:
        return []  # "Fees: Not available" + the site link: a placeholder, so no tab (REQ-1167); the site stays on Contact
    rows = [r for r in t.get("rows", []) if isinstance(r.get("value"), dict) and isinstance(r["value"].get("inr"), (int, float))]
    if not rows:
        return []
    tot_row = next((r for r in rows if r["label"].lower().startswith("total")), None)  # Phase 51: a stated total is the total
    parts = [r for r in rows if r is not tot_row]
    total = tot_row["value"]["inr"] if tot_row else sum(r["value"]["inr"] for r in rows)
    rows = parts or rows
    top = max(rows, key=lambda r: r["value"]["inr"])
    period = (t.get("note") or "").split(".")[0] or None
    return [x for x in [lead(C()["titles"]["fees"], say("fees.lead", total=f"₹{inr(total)}", period=period),
                             [say("fees.biggest", label=top["label"], value=f"₹{inr(top['value']['inr'])}") if len(rows) > 1 else None],
                             [{"label": big_label("fees_total"), "value": f"₹{inr(total)}"}, {"label": top["label"], "value": f"₹{inr(top['value']['inr'])}" if len(rows) > 1 else None}],
                             {"kind": "bar", "parts": [{"label": r["label"], "value": r["value"]["inr"]} for r in rows]}, tab_sources(s, t), t.get("checked_on"),
                             tid="college-story-fees")] if x]


def opportunities_tabs(s: dict) -> list:
    t = next((x for x in s["data"]["tabs"] if x.get("kind") == "tiles"), None)
    if not t:
        return []
    f = {x["label"]: x["value"] for x in t.get("facts", [])}
    fy = re.sub(r"^Financial year\s*", "FY ", (t.get("note") or "").split(".")[0]) or None
    pr, ag, cr = f.get("Sponsored projects"), f.get("Funding agencies"), f.get("Research (₹ crore)")
    icons = [x for x in [{"icon": "flask", "label": f"{inr(pr)} projects"} if pr else None, {"icon": "shield", "label": f"{inr(ag)} agencies"} if ag else None,
                         {"icon": "gem", "label": f"₹{cr} crore"} if cr else None] if x]
    return [x for x in [lead(C()["titles"]["opportunities"], say("opportunities.lead", projects=inr(pr) if pr else None, fy=fy), [say("opportunities.money", crore=cr)],
                             [{"label": big_label("projects"), "value": inr(pr) if pr else None}, {"label": big_label("agencies"), "value": inr(ag) if ag else None},
                              {"label": big_label("crore"), "value": str(cr) if cr else None}],
                             {"kind": "icons", "items": icons} if icons else None, tab_sources(s, t), t.get("checked_on"))] if x]


def contact_tabs(s: dict, doc: dict) -> list:
    t = next((x for x in s["data"]["tabs"] if x.get("kind") == "links"), None)
    if not t:
        return []
    site = next((l for l in t["links"] if l.get("icon") == "globe" and l.get("url")), None)
    host = re.sub(r"^https?://(www\.)?", "", site["url"]).split("/")[0] if site else None
    return [x for x in [lead(C()["titles"]["contact"], say("contact.lead", host=host), [say("contact.map", city=doc.get("city"), state=doc.get("state")) if len(host or "") < 26 else None],  # Phase 53: a 26+ letter domain wraps; the map link still names the place
                             [{"label": big_label("website"), "value": host}],
                             {"kind": "icons", "items": [{"icon": l.get("icon", "globe"), "label": l.get("label")} for l in t["links"]]}, tab_sources(s, t), t.get("checked_on"),
                             links=t["links"])] if x]


SLOT_LABEL = {"main building": "Main building", "academic": "Academic block", "hospital": "Hospital", "hostel": "Hostel", "mess": "Mess",
              "library": "Library", "sports": "Sports", "auditorium": "Auditorium"}


def photo_tabs(s: dict) -> list:
    """Phase 51 (REQ-1178): the Campus story in slot order (as stored); each photo says its slot before its file name."""
    tidy = lambda c: re.sub(r"\s*\(\s*\)", "", c).strip()  # noqa: E731  Phase 54: "Sardar Patel Medical College ()" once the file number is gone
    return [{**t, "caption": f"{SLOT_LABEL[t['slot']]} · {tidy(t['caption'])}"} if t.get("slot") in SLOT_LABEL else {**t, "caption": tidy(t["caption"])}
            for t in s["data"]["tabs"] if t.get("kind") == "photo" and tidy(t.get("caption") or "")]


def updates_story(s: dict, doc: dict, mcc: dict | None) -> dict:
    """Phase 51 (pocket f): a medical college's Updates, from official links only: the shared NEET / MCC feed, the MCC
    result PDFs read for this college, and its state's counselling site (template file) when it has state quota seats."""
    from features.colleges.updates_feed import feed
    items = [{"icon": i.get("icon", "globe"), "label": i["label"], "url": i["url"], "tag": i.get("chip")} for i in (feed("medical") or {}).get("items", [])]
    own_page = C().get("own_admissions", {}).get(doc["id"])
    state_url = None if (own_page or {}).get("no_state") else C()["state_quota"]["links"].get(doc.get("state") or "")  # Phase 52: Amrita's MBBS is taught at Kochi, not the record's Tamil Nadu
    if not mcc:  # Phase 52: a college MCC does not counsel: NEET (NTA) + its own admissions page and/or its state counselling
        if not own_page and not state_url:
            return s
        items = [i for i in items if "mcc.nic.in" not in i["url"]][:1]  # NEET (NTA) only
        if own_page:
            items.append({"icon": "globe", "label": C()["labels"]["own_admissions"].format(short=fix_quotes(doc["short"])), "url": own_page["url"], "tag": "Admissions"})
        if state_url and not own_page:
            items.append({"icon": "globe", "label": C()["labels"]["state_counselling"].format(state=doc["state"]), "url": state_url, "tag": "State"})
    used = [r for r in (mcc or {}).get("rounds", []) if any(r["key"] in row["cells"] for q in mcc["quotas"] for row in q["rows"])] if mcc else []
    sq = neet.state_quota(mcc["institute"], doc.get("type")) if mcc else ({"state": doc["state"], "url": state_url} if own_page and state_url else None)  # Phase 52: own tab (qa: CMC, Amrita 340 px)
    if not items:
        return s
    tab = lead(C()["titles"]["updates"], say("updates.lead") if mcc else say("updates.lead_own") if own_page else say("updates.lead_state"), [],
               [{"label": big_label("links"), "value": str(len(items))},
                {"label": big_label("rounds_read", year=mcc["year"]) if mcc else "", "value": str(len(used)) if used else None}],
               {"kind": "icons", "items": [{"icon": i["icon"], "label": i["tag"] or "Link"} for i in items][:3]},
               [i["url"] for i in items], ((own_page or {}).get("checked") or C()["state_quota"]["links_checked_on"]) if not mcc else dt.date.today().isoformat(), links=[{k: i[k] for k in ("icon", "label", "url")} for i in items], tid="college-story-updates")
    tabs = [tab]
    if sq and sq.get("url"):  # its own tab: one more link row would not fit a 340 px phone
        tabs.append(lead(C()["titles"]["state_quota"], say("updates.state", state=sq["state"]), [], [{"label": big_label("state_site"), "value": sq["state"]}],
                         {"kind": "icons", "items": [{"icon": "globe", "label": sq["url"].replace("https://", "").replace("www.", "").split("/")[0]}]}, [sq["url"]],
                         dt.date.today().isoformat(), links=[{"icon": "globe", "label": f"{sq['state']} state counselling: official website", "url": sq["url"]}]))
        items.append({"url": sq["url"]})
    return {**s, "status": "published", "from": "template", "data": {"format": "college.v3", "tabs": [], "lead": [t for t in tabs if t], "sources": [i["url"] for i in items]}}


def official_fees_tabs(doc: dict, e: dict) -> list:
    """Phase 51 (REQ-1183): the Fees tab from one verified official document (data/colleges/medical_fees.json)."""
    rows = e["rows"]
    tu = next((r for r in rows if r["label"] == "Tuition"), None)
    yearly = [r for r in rows if r["per"] == "year"]
    once = [r for r in rows if r["per"] == "one-time"]
    ty, to = sum(r["inr"] for r in yearly), sum(r["inr"] for r in once)
    tuition = f"₹{inr(tu['inr'])}" if tu else None
    prog = [r for r in rows if r["per"] == "program"]
    if not tu and prog:  # Phase 52: the document states the whole-course fee only
        head = say("fees.program", short=fix_quotes(doc["short"]), total=f"₹{inr(sum(r['inr'] for r in prog))}", year=e["year"])
    elif not tu:  # Phase 52: only what is paid at admission
        head = say("fees.at_admission", short=fix_quotes(doc["short"]), total=f"₹{inr(sum(r['inr'] for r in once))}", year=e["year"])
    else:
        head = (say("fees.official", short=fix_quotes(doc["short"]), tuition=tuition, year=e["year"]) if e.get("year")  # CTO 2c: no year stated
                else say("fees.official_asis", short=fix_quotes(doc["short"]), tuition=tuition, date=e.get("verified_on")))
    t = lead(C()["titles"]["fees"], head,
             [say("fees.campus", campus=e.get("campus")) if e.get("campus") else None,
              say("fees.per_year", total=f"₹{inr(ty)}") if len(yearly) > 1 else None, say("fees.one_time", total=f"₹{inr(to)}") if once else None],
             [{"label": big_label("fees_tuition"), "value": f"₹{inr(tu['inr'])}" if tu else None},
              {"label": big_label("fees_program"), "value": f"₹{inr(sum(r['inr'] for r in prog))}" if prog else None},
              {"label": big_label("fees_one_time"), "value": f"₹{inr(to)}" if once else None}],
             {"kind": "bar", "parts": [{"label": r["label"], "value": r["inr"]} for r in (yearly or once or prog)]}, [e["url"]], e.get("verified_on"), tid="college-story-fees")
    return [t] if t else []


REP_FOR = {"hostel_life": [("hostel", ["hostel_room", "hostel_corridor"]), ("mess", ["mess"])],
           "campus_life": [("library", ["late_study"]), ("auditorium", ["white_coat"]), ("hospital", ["hospital_corridor"])]}
OWN_FOR = {"hostel_life": ("hostel", "mess"), "campus_life": ("sports", "auditorium", "library")}


def life_tabs(key: str, doc: dict) -> list:
    """Phase 51 (REQ-1181/1185): Hostel life / Campus life. The college's own slot photos first, then (Hostel life) the two
    fixed cards, then a representative image (badged) for each slot it has no own photo of. Never in the Campus story."""
    from features.colleges import photos
    if photos.OFF:  # Phase 55: no photos - Hostel life keeps its two fixed cards; no own or representative pictures
        return [{"kind": "points", "title": c["title"], "points": c["points"]} for c in (C()["cards"]["hostel_questions"], C()["cards"]["what_to_pack"])] if key == "hostel_life" else []
    from features.colleges.research.representative import flavour
    camp = next((x for x in doc.get("stories", []) if x["key"] == "campus" and x.get("status") == "published"), None)
    own = [t for t in ((camp or {}).get("data") or {}).get("tabs", []) if t.get("pic") and t.get("slot") in OWN_FOR[key]]
    tabs = [{**t, "caption": f"{SLOT_LABEL[t['slot']]} · {t['caption']}"} for t in own]
    if key == "hostel_life":
        tabs += [{"kind": "points", "title": c["title"], "points": c["points"]} for c in (C()["cards"]["hostel_questions"], C()["cards"]["what_to_pack"])]
    every = {t.get("slot") for t in ((camp or {}).get("data") or {}).get("tabs", []) if t.get("pic")}  # any own photo of a slot covers it
    rep, fl, have = doc.get("_rep") or {}, flavour(doc.get("type")), every
    for slot, subjects in REP_FOR[key]:
        if slot in have:
            continue
        tabs += [{"kind": "photo", "caption": say("rep.caption", what=C()["rep_subjects"][x]), "pic": rep[(x, fl)]} for x in subjects if (x, fl) in rep]
    return tabs


@lru_cache(maxsize=1)
def nmc_seats() -> dict:
    """Phase 53: data/colleges/neet/nmc_seats.json - a college's MBBS seats from its own row of the NMC seat matrix (2026-27)."""
    return json.loads((Path(__file__).resolve().parents[2] / "data" / "colleges" / "neet" / "nmc_seats.json").read_text())["colleges"]


def present_story(s: dict, doc: dict, mcc: dict | None) -> dict:
    # Phase 51 (iteration_65): Updates only for a college MCC counsels, and only when it already has a section of its own,
    # so held / coming-soon colleges (Kalinga, KMC, PGIMER) keep their Phase 50 page.
    own = any(x.get("status") == "published" and x.get("key") not in ("updates", "admission", "hostel_life", "campus_life") for x in doc.get("stories", []))
    if s.get("key") == "updates" and s.get("status") != "published":
        return updates_story(s, doc, mcc) if own else s
    if s.get("key") in ("hostel_life", "campus_life") and s.get("status") != "published" and own:  # Phase 51 (pocket g)
        tabs = life_tabs(s["key"], doc)
        return {**s, "status": "published", "from": "template", "data": {"format": "college.v3", "tabs": [], "lead": tabs, "sources": []}} if tabs else s
    if s.get("key") == "courses" and s.get("status") != "published" and own and (e := nmc_seats().get(doc["id"])):  # Phase 53: NMC seat matrix
        tab = lead(C()["titles"]["courses"], say("courses.nmc_seats", short=fix_quotes(doc["short"]), seats=f"{e['seats']:,}", year=e["year"]),
                   [say("courses.nmc_seats_line", code=e["code"])], [{"label": big_label("nmc_seats", year=e["year"]), "value": f"{e['seats']:,}"}],
                   {"kind": "chips", "items": [{"label": "MBBS", "value": f"{e['seats']:,}"}]}, [e["source"]], e["checked_on"], tid="college-story-courses-nmc")
        return {**s, "status": "published", "from": "official", "data": {"format": "college.v3", "tabs": [], "lead": [tab], "sources": [e["source"]]}} if tab else s
    if s.get("key") == "fees" and (e := official_fees().get(doc["id"])):  # Phase 51 (pocket e): a verified official fee document
        tabs = official_fees_tabs(doc, e)
        if tabs:
            return {**s, "status": "published", "from": "official", "data": {"format": "college.v3", "tabs": [], "lead": tabs, "sources": [e["url"]]}}
    if s.get("key") == "admission" and s.get("status") != "published" and mcc:  # Phase 51: the MCC rows alone make a Cut-off section
        tabs = admission_tabs(doc, mcc)
        if tabs:
            return {**s, "status": "published", "from": "template", "data": {"format": "college.v3", "tabs": [], "lead": tabs,
                                                                          "sources": [r["source"] for r in mcc["rounds"]]}}
        return s
    d = s.get("data") or {}
    if s.get("status") != "published" or d.get("format") != "college.v3":
        return s
    now = dt.date.today().year
    k = s["key"]
    tabs = (admission_tabs(doc, mcc) if k == "admission" and mcc else
            about_tabs(s, now) if k == "about" else rankings_tabs(s, now) if k == "rankings" else courses_tabs(s, mcc) if k == "courses" else
            fees_tabs(s) if k == "fees" else opportunities_tabs(s) if k == "opportunities" else contact_tabs(s, doc) if k == "contact" else
            photo_tabs(s) if k == "campus" else None)
    if tabs is None:
        return s  # a section kind without templates keeps its tabs (the checklist script reports it)
    return {**s, "data": {**d, "lead": [t for t in tabs if t]}}


def hero(doc: dict, stories: list, mcc: dict | None) -> dict:
    h = C()["hero"]
    by = {s["key"]: s for s in stories}
    chips = []
    rk = [r for t in ((by.get("rankings") or {}).get("data") or {}).get("tabs", []) if t.get("kind") == "ranks" for r in t.get("rows", [])
          if r.get("type") == "NIRF Medical" and isinstance(r.get("rank"), int)]
    if rk:
        r = max(rk, key=lambda r: r["year"])
        chips.append({"key": "nirf", "label": h["nirf_medical"].format(year=r["year"], rank=r["rank"]), "source": r.get("source")})
    crs = next((t for t in ((by.get("courses") or {}).get("data") or {}).get("tabs", []) if t.get("kind") == "list"), None)
    ug = sum(r["value"] for r in (crs or {}).get("rows", []) if isinstance(r.get("value"), (int, float)) and r["label"].startswith("UG"))
    seats = mcc_seats(mcc)
    if seats:
        chips.append({"key": "seats", "label": h["seats_mcc"].format(n=seats["seats"], quota=seats["quota"], round=seats["rk"]), "source": next(r["source"] for r in neet.round_info() if r["key"] == seats["rk"])})
    elif ug:
        src = ((crs.get("sources") or [None])[0] or {}) if crs else {}
        chips.append({"key": "seats", "label": h["seats_nirf"].format(n=inr(ug)), "source": src.get("url") if isinstance(src, dict) else src})
    mq = main_quota(mcc["quotas"]) if mcc else None
    gen = next((r for r in (mq or {}).get("rows", []) if r["category"] == "Open"), None)
    if gen:
        k = first_round(gen["cells"])
        chips.append({"key": "close", "label": h["general_close"].format(rank=inr(gen["cells"][k]["close"])) + f" · {k}",
                      "source": next(r["source"] for r in neet.round_info() if r["key"] == k),
                      "link": {"id": mcc["institute"]["id"], "quota": mq["quota"], "category": "Open"}})
    return {"type_chip": C()["type_chip"].get(doc.get("type"), doc.get("type")), "chips": chips}


def fix_quotes(s):
    """A source's backtick used as an apostrophe ("King George`s", "Siksha `O` Anusandhan") -> typographic quotes."""
    if not isinstance(s, str) or "`" not in s:
        return s
    return re.sub(r"`(\w{1,3})`", "\u2018\\1\u2019", s).replace("`", "\u2019")


TYPOS = {r"\bMedcial\b": "Medical"}  # Phase 54 polish: our list's spelling slips (#93 "Govt institute of Medcial Sciences"; NMC: "Medical")


def fix_names(row: dict) -> dict:
    fix = lambda v: re.sub(next(iter(TYPOS)), TYPOS[next(iter(TYPOS))], fix_quotes(v)) if isinstance(v, str) else v  # noqa: E731
    return {**row, **{k: fix(row[k]) for k in ("name", "short") if k in row}}


def official_fees() -> dict:
    from features.colleges.research.medical_fees import verified
    return verified()


def present(doc: dict) -> dict:
    """A medical college document with its presented tabs and the hero / Your chance data; anything else unchanged."""
    if doc.get("stream") != "medical":
        return doc
    mcc = neet.rows_for_college(doc["id"])
    # a section left with nothing sourced to show (e.g. "Fees: Not available") is not shown at all (REQ-1167); its stored tabs stay
    stories = [p for p in (present_story(s, doc, mcc) for s in doc["stories"]) if (p.get("data") or {}).get("lead") != []]
    chance = C()["chance"]
    doc = {k: v for k, v in doc.items() if k != "_rep"}
    return {**fix_names(doc), "stories": stories, "medical": {"hero": hero(doc, stories, mcc), "admission": mcc, "chance": chance, "micro": C()["micro"], "quota_short": C()["quota_short"]}}


def present_section(doc: dict, s: dict) -> dict:
    if doc.get("stream") != "medical":
        return s
    return present_story(s, doc, neet.rows_for_college(doc["id"]))
