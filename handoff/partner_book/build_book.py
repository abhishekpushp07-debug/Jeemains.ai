#!/usr/bin/env python3
"""Builds the partner book: how to rebuild JEELIVE's Rank, Rapid Fire and Stories in the new app, exactly.

    cd /app/handoff/partner_book && python3 inventory.py && TEST_PHONE=... TEST_PIN=... python3 take_shots.py && python3 build_book.py

Reads   parts/*.md (the hand-written text), generated/*.md + facts.json (inventory.py: copied from the code and the live
        data), examples/*.json, shots/*.jpg (take_shots.py).
Writes  BOOK.md (the whole text in one file), book.html, JEELIVE_Rank_RapidFire_Stories_Build_Guide.pdf, and
        /app/handoff/JEELIVE_Rank_RapidFire_Stories_Build_Guide.zip (PDF + BOOK.md + examples + shots + README).

So that the book cannot say something the app does not do, every number the hand-written parts quote is checked here
against JEELIVE's own code (check_numbers); the build stops when one differs.
Needs python-markdown, which is not one of the app server's packages:  pip install --target /tmp/mdlib markdown"""
import asyncio
import html
import json
import re
import sys
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BACKEND = ROOT / "backend"
sys.path.insert(0, "/tmp/mdlib")
sys.path.insert(0, str(BACKEND))
try:
    import markdown
    from markdown.extensions.toc import slugify
except ImportError:
    sys.exit("python-markdown is missing:  pip install --target /tmp/mdlib markdown")
from dotenv import load_dotenv  # noqa: E402

load_dotenv(BACKEND / ".env")
import cups, daily, duels, gamify, gangs, leagues, rank_bitsat, rank_predictor, rf_guest, rooms, scope, shop, social, stories  # noqa: E402,E401
import owner_downloads, partner_feed, partner_package, partner_panel, partner_share  # noqa: E402,E401

NAME = owner_downloads.PARTNER_BOOK
VERSION = "1"
PARTS = ["00_start", "10_map", "20_rapid_fire", "30_rank", "40_neet", "50_feed", "60_students", "70_look", "80_finish", "90_stories"]
APPENDICES = [("A_screens", "Appendix A — Every screen file: its notes and every text on it"),
              ("B_server", "Appendix B — Every server module: its notes, fixed values and texts"),
              ("C_api", "Appendix C — Every route of the three features on JEELIVE's server"),
              ("D_data", "Appendix D — The datasets in full"),
              ("E_assets", "Appendix E — Every picture, sound and font")]
PDF, MD, ZIP = HERE / f"{NAME}.pdf", HERE / "BOOK.md", ROOT / "handoff" / f"{NAME}.zip"
IST = timezone(timedelta(hours=5, minutes=30))
NOW = datetime.now(IST)
TODAY = f"{NOW.day} {NOW:%b %Y}"
TITLE = "Rank, Rapid Fire and Stories: the build guide for the new app"


def check_numbers():
    """Every number Parts 2, 3, 5 and 6 quote, against the code. A failure means the text must be written again."""
    assert scope.ORDER == ("Physics", "Chemistry", "Mathematics", "English", "Logical Reasoning")
    assert scope.CARD_COUNTS == (30, 50, 100) and scope.CARD_SECONDS == 20 and scope.MAX_PICKS == 150
    assert rf_guest.GUESTS_PER_HOUR == 60 and rf_guest.GRANT_MINUTES == 15
    assert rf_guest.BUSY == "Abhi is network se bahut naye guests aaye hain. Thodi der baad phir try karo, ya sign in karke khelo."
    assert duels.DUEL_CARDS == 30 and duels.WAIT_SECONDS == 120 and duels.MAX_PLAYERS == 5 and duels.MAX_WATCHERS == 100
    assert duels.entry_seconds(2) == 9.5 and duels.entry_seconds(5) == 20
    assert rooms.ROOM_SECONDS == 180 and rooms.SEATS == 5 and rooms.MAX_INVITES == 25
    assert cups.CUP_CARDS == 15 and cups.LOBBY_SECONDS == {"open": 40, "private": 300} and cups.BREAK_SECONDS == 10
    assert cups.MAX_SPECTATORS == 100 and cups.NIGHT_SEATS == 16 and cups.DOORS_SECONDS == 3600
    assert cups.ROUND_NAMES == {1: "Final", 2: "Semi-finals", 4: "Quarter-finals", 8: "Round of 16"}
    assert cups.CUP_GEMS == {4: ({"red": 3}, {"red": 1}), 8: ({"red": 3, "blue": 2}, {"red": 2}), 16: ({"blue": 3, "emerald": 1}, {"blue": 1, "red": 2})}
    assert [p["subject"] for p in cups.NIGHT_PICKS] == ["Physics", "Chemistry", "Mathematics"] and len(cups.CODE_ALPHABET) == 32
    assert daily.PER_SUBJECT == 15 and daily.TOTAL == 45 and daily.GRACE == 2.5 and daily.START_IN == 3.0
    assert daily.REVEAL == {"correct": 1.0, "incorrect": 2.4, "timed_out": 2.4, "skipped": 0.3}
    assert gamify.MILESTONES == ((3, "red"), (5, "blue"), (10, "emerald"), (15, "gold"), (20, "kohinoor"))
    assert gamify.RUSH == ((1, "Bronze", 25, None), (3, "Silver", 50, None), (6, "Gold", 80, "freeze"), (10, "Royal", 120, "blue"), (15, "Phoenix", 200, "gold"))
    assert [gamify.level_of(x) for x in (0, 99, 100, 399, 400, 900)] == [1, 1, 2, 2, 3, 4] and gamify.level_floor(4) == 900
    assert gamify.phoenix(["correct"] * 3 + ["wrong"] + ["correct"] * 5) == ({"red": 2, "blue": 1}, 5)
    assert leagues.FRIEND_PRIZES == (150, 100, 50) and leagues.BOARD_SIZE == 100
    assert gangs.MAX_MEMBERS == 20 and gangs.MAX_GANGS == 10 and gangs.EMBLEMS == ("lion", "eagle", "thunder", "crown", "shield", "dragon", "wolf", "rocket")
    assert social.MAX_FRIENDS == 500 and social.ONLINE_SECONDS == 60 and shop.FREE_ENTRY == "entry_spark"
    # Part 3.2: the chance rules, through the code itself.
    j = rank_predictor.judge
    assert (j(1150, 100, 1000, 1100), j(1149, 100, 1000, 1100), j(1100, 100, 1000, 1100), j(100, 100, 1000, 1100), j(99, 100, 1000, 1100)) == ("safe", "likely", "likely", "borderline", None)
    c = rank_bitsat.chance
    assert (c(310, 300), c(309, 300), c(300, 300), c(295, 300), c(294, 300)) == ("safe", "likely", "likely", "borderline", None)
    # Parts 5 and 6.
    assert partner_feed.SCAN_EVERY == 240 and partner_feed.RETRY == (0, 60, 120, 300, 600, 1800, 3600) and partner_feed.GIVE_UP == 24 * 3600
    assert partner_feed.INLINE_MAX == 256 * 1024 and partner_feed.PAGE == 500
    assert partner_share.LIMIT == 5 and partner_share.WINDOW == timedelta(minutes=15) and partner_share.SKEW == 120 and partner_share.PARTNER_TIMEOUT == 6
    assert partner_panel.BEHIND == 3600 and partner_panel.KEY_OVERLAP == 24 * 3600
    assert all(owner_downloads.ARTIFACTS[t][2] == 168 for t in partner_panel.LINKS.values())  # 7-day links
    assert partner_package.ZIP_NAME == "JEELIVE_Partner_Package.zip"
    assert set(partner_feed.rules()) == {"store", "gem_store", "free_entry", "avatars", "quests", "bot_names", "badges", "diamond_milestones", "rush_tiers",
                                         "cups", "leagues", "duels", "daily", "rooms", "gangs", "squads", "social"}
    assert gangs.BATCH_MEMBERS == 200
    # Part 2.8: a practice-rival match is awarded as a match (kind "duel"); the unused bot rate is +10 XP and 1 coin a right answer.
    g, d = (BACKEND / "gamify.py").read_text(), (BACKEND / "duels.py").read_text()
    assert '10 if kind == "bot"' in g and '(correct * 2 if kind != "bot" else correct)' in g and 'award(uid, "duel:" + d["id"], "duel"' in d
    # Part 9: every number of the Stories mechanism, in JEELIVE's own files.
    def ts(rel, *bits):
        src = (ROOT / "frontend" / rel).read_text()
        for b in bits:
            assert b in src, f"{rel}: {b}"
    ts("src/stories/Ring.tsx", "SPIN_MS = 4000, RAY_MS = 3600, RAY_PART = 0.32, STAGGER = 0.09, BAND = 3", "custom_storyRing5", "useReducedMotion")
    ts("src/stories/StoriesRail.tsx", "RING = 64, ITEM = 78", "RING + 4", "RING - 2", "size={11.5}", "size={9}", "JALDI", "borderWidth: 2", ", jaldi aa raha", ", nayi")
    ts("src/stories/StoryPage.tsx", "SLIDE_MS = 5000", "height: 3", "gap: space.xs", "ReduceMotion.Never", "if (active) prog.set(0)")
    ts("src/stories/Viewer.tsx", "damping: 20, stiffness: 180, mass: 0.8", "minDuration(220)", "maxDuration(300)", "W * 0.3", "e.translationY > 120 || e.velocityY > 900",
       "e.translationY < -80", "e.velocityX < -500 || moved > 0.3", "moved < -0.3", "t *= 0.3", "duration: 250", "[0.92, 1]", "[1, 0.85]", "duration: 150", "perspective: W * 3",
       "* 90}deg", "Story band karo", "Agli slide", "Pichhli slide", "minHeight: 56", "minHeight: 48", "width: 44, height: 44", "ArrowRight", "Escape")
    ts("src/stories/JewelCard.tsx", "translateY: 12", ".duration(220)", "height < 760", "size={11}", "letterSpacing: 1.5", "slice(0, compact ? 2 : 3)", "numberOfLines={compact ? 2 : 3}", "size={compact ? 48 : 60}")
    ts("src/stories/Glow.tsx", "SIZE = 340, DRIFT_MS = 14000", "DRIFT_MS * 1.3", "stopOpacity={0.42}")
    ts("src/stories/SlideCard.tsx", "insets.top + 72", "insets.bottom + 144")
    ts("src/stories/seen.ts", 'KEY = "stories.seen.v2"')
    ts("src/stories/SoonCard.tsx", "IT'S COMING SOON")
    ts("src/theme.ts", 'custom_storyRing1: "#FEDA75", custom_storyRing2: "#FA7E1E", custom_storyRing3: "#D62976", custom_storyRing4: "#962FBF"',
       'custom_storyRing5: "#4F5BD5"', 'custom_s2Muted: "rgba(255,255,255,0.68)"')
    assert stories.NAME_MAX == 24 and "a phone sees a change within a minute" in stories.__doc__.lower()
    assert {c["chapter"] for c in json.loads((HERE / "examples" / "stories_examples.json").read_text())["content"]["items"]} <= {
        ch for chs in json.loads((BACKEND / "rapidfire" / "chapters.json").read_text()).values() for ch in chs}


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


def arena_colours(as_html):
    theme = (ROOT / "frontend" / "src" / "theme.ts").read_text()
    rows = []
    for block in ("arena", "gemColors", "fx"):
        body = re.search(r"export const %s = \{(.*?)\n?\};" % block, theme, re.S)[1]
        for key, value in re.findall(r"(\w+): \"(#[0-9A-Fa-f]{6}|rgba?\([^)]*\))\"", body):
            swatch = f'<span class="sw" style="background:{value}"></span> ' if as_html else ""
            rows.append((f"`{block}.{key}`", f"{swatch}`{value}`"))
    assert len(rows) >= 40, len(rows)
    return '<div class="small" markdown="1">\n\n' + table(["Name", "Colour"], rows) + "\n\n</div>" if as_html else table(["Name", "Colour"], rows)


def privacy():
    legal = json.loads((ROOT / "frontend" / "src" / "legal" / "content.json").read_text())
    body = next(s for s in legal["sections"] if s["id"] == "account")["body"]
    start = body.index("Shared sign-in with JEELIVE's partner app")
    return legal["version"], body[start:].strip()


def dataset_table(facts):
    rows = []
    for name, about in partner_feed.DATASETS.items():
        rows.append((f"`{name}`", about, facts[f"N_{name.upper()}"], facts[f"R_{name.upper()}"], facts[f"MB_{name.upper()}"]))
    return table(["Dataset", "What it holds", "Live items", "Retired", "MB"], rows)


def shots(line, as_html):
    figures = [tuple(x.strip() for x in part.split("|", 1)) for part in line.split(" ; ")]
    for name, _ in figures:
        assert (HERE / "shots" / f"{name}.jpg").exists(), f"picture missing: {name}"
    if not as_html:
        return "\n".join(f"- Picture `shots/{name}.jpg`: {caption}" for name, caption in figures)
    return '<div class="shots">' + "".join(f'<figure><img src="shots/{name}.jpg" alt=""><figcaption>{html.escape(caption, quote=False)}</figcaption></figure>'
                                           for name, caption in figures) + "</div>"


def text(as_html):
    facts = json.loads((HERE / "generated" / "facts.json").read_text())
    version, paragraph = privacy()
    kinds = facts["ASSET_KINDS"]
    values = {**facts, "TODAY": TODAY, "BOOK": NAME, "FEED_CONTRACT": partner_feed.CONTRACT, "SHARE_CONTRACT": partner_share.CONTRACT,
              "DATASET_TABLE": dataset_table(facts), "ARENA_COLOURS": arena_colours(as_html), "PRIVACY_VERSION": version, "PRIVACY_PARAGRAPH": paragraph,
              "ASSET_KINDS_LINE": f"{facts['ASSET_FILES']} files ({kinds})."}
    body = "# Part 0 — Read this first\n\n" + "\n\n".join((HERE / "parts" / f"{p}.md").read_text().strip() for p in PARTS) + "\n"
    body = re.sub(r"\{\{([A-Z_0-9]+)\}\}", lambda m: values[m.group(1)], body)
    body = re.sub(r"^\[\[shots: (.+)\]\]$", lambda m: shots(m.group(1), as_html), body, flags=re.M)
    assert "{{" not in body and "[[shots" not in body
    # The appendices are copied from the code as they are (a text may hold "{{" of its own): nothing is filled in there.
    for stem, heading in APPENDICES:
        inner = (HERE / "generated" / f"{stem}.md").read_text().strip()
        body += f"\n\n# {heading}\n\n" + (f'<div class="appendix" markdown="1">\n\n{inner}\n\n</div>' if as_html else inner) + "\n"
    if not as_html:
        body = re.sub(r"^</?div[^>]*>\n\n?", "", body, flags=re.M)
    return body


def headings(body):
    out, fenced = [], False
    for line in body.splitlines():
        if line.startswith("```"):
            fenced = not fenced
        found = None if fenced else re.match(r"^(#{1,2}) (.+)$", line)
        if found and not (found[1] == "##" and re.match(r"^(The|Rapid|Rank|Stories|D\.)", found[2]) and "Appendix" in "".join(o[1] for o in out[-1:])):
            out.append((len(found[1]), found[2]))
    return [(lvl, t) for lvl, t in out if lvl == 1 or not t.startswith(("`", "Rapid Fire on", "Rank on", "Stories on", "Stories (", "Rapid Fire's parts", "Rank's parts", "The browser", "The Rapid Fire tab", "The texts that"))]


LEAD = ("How to rebuild JEELIVE's Rank and Rapid Fire in the new app, exactly: every screen, every rule and number, every text word for word, "
        "every table, picture, sound and font. Then the live data feed that keeps the new app up to date, shared students (one phone and PIN in both apps), "
        "the NEET Rank brief, the look, the finish list, and Stories: JEELIVE's mechanism with the new app's own fixed formulae and concepts. A large part of it is copied out of JEELIVE's code and live data by programs, not retyped.")


def cover(body):
    toc = "".join(f'<li class="{"part" if level == 1 else "sec"}"><a href="#{slugify(title, "-")}">{html.escape(title, quote=False)}</a></li>' for level, title in headings(body))
    strip = "".join(f'<img src="shots/{name}.jpg" alt="">' for name in ("g02_lobby", "g07_sprint_card", "g12_match_result", "k02_rank_world_result", "s02_story_slide"))
    return (f'<section class="cover"><div class="brand">JEELIVE.AI</div><div class="eyebrow">For the new app\'s team</div>'
            f'<div class="title">Rank, Rapid Fire<br>and Stories:<br>the build guide</div><p class="lead">{LEAD}</p>'
            f'<div class="meta"><span>FOR <b>the new app\'s team</b></span><span>FOR <b>JEELIVE\'s owner</b></span>'
            f'<span>WRITTEN <b>{TODAY}</b></span><span>VERSION <b>{VERSION}</b></span></div><div class="strip">{strip}</div>'
            f'<div class="toc-title">Contents</div><ul class="toc">{toc}</ul></section>')


FOOT = ('<div style="width:100%;font-family:Figtree,Arial,sans-serif;font-size:8px;color:#8C8C96;padding:0 48px;display:flex;justify-content:space-between">'
        f'<span>JEELIVE.AI &middot; {TITLE} &middot; v{VERSION} &middot; {TODAY}</span>'
        '<span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')
README = f"""# {TITLE} (v{VERSION}, {TODAY})

For the team that builds the new app (Rank, Rapid Fire and Stories), and for JEELIVE's owner.
Nothing in this ZIP is a password, a key or a student's data.

- `{owner_downloads.PARTNER_MISSION}.pdf` and `MISSION.md`: the mission. Read it first.
- `{NAME}.pdf`: the book, with the screens. Start with Part 0.
- `BOOK.md`: the same text in one plain file.
- `shots/`: JEELIVE's screens from its web preview, at 390 x 844 and (names ending `_340`) at 340 x 720, with a guest and a TEST account.
- `examples/`: JSON of real cards, a day of All India Rapid, every Rapid Fire table, the Rank files' index, and the requests and answers of the
  live data feed (Part 5) and of the shared-students door (Part 6), and the Stories content file with 13 checked items (Part 9).
  The feed message example is signed with a made-up secret.
- `stories_example.py`, `stories_source.json`, `tex2svg.js`: how `examples/stories_examples.json` is made (Part 9.4): the items as written,
  each formula drawn to SVG with MathJax, then the checksums. Your content build does the same with your 800 items.

The data itself (every card, every Rank file, every picture, sound and font) is the separate data package, JEELIVE_Partner_Package.zip.
"""


STORIES_TOOLS = ("stories_example.py", "stories_source.json", "tex2svg.js")
MISSION_MD = HERE / "MISSION.md"
MISSION_PDF = HERE / f"{owner_downloads.PARTNER_MISSION}.pdf"
MISSION_FOOT = ('<div style="width:100%;font-family:Figtree,Arial,sans-serif;font-size:8px;color:#8C8C96;padding:0 48px;display:flex;justify-content:space-between">'
                f'<span>JEELIVE.AI &middot; Mission: the new app &middot; {TODAY}</span>'
                '<span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>')


async def mission_pdf(browser):
    """The mission (MISSION.md) as its own short PDF, in the book's look; the first heading does not start a new page."""
    page_html = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>JEELIVE.AI: Mission</title>'
                 '<link rel="stylesheet" href="book.css"><style>h1{break-before:auto}</style></head><body>'
                 + markdown.markdown(MISSION_MD.read_text(), extensions=["tables", "sane_lists"]) + "</body></html>")
    (HERE / "mission.html").write_text(page_html)
    page = await browser.new_page(viewport={"width": 794, "height": 1123})
    await page.emulate_media(media="print")
    await page.goto((HERE / "mission.html").as_uri(), wait_until="load")
    await page.evaluate("document.fonts.ready")
    await page.pdf(path=str(MISSION_PDF), width="210mm", height="297mm", print_background=True, display_header_footer=True,
                   header_template="<span></span>", footer_template=MISSION_FOOT, margin={"top": "12mm", "bottom": "14mm", "left": "0", "right": "0"})
    await page.close()


async def build():
    from playwright.async_api import async_playwright
    check_numbers()
    md_text = text(as_html=False)
    MD.write_text(f"# JEELIVE.AI — {TITLE}\n\nFor the new app's team and JEELIVE's owner. Written by JEELIVE's app side on {TODAY}. Version {VERSION}.\n\n{LEAD}\n\n" + md_text)
    body = text(as_html=True)
    page_html = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>JEELIVE.AI: {TITLE}</title>'
                 '<link rel="stylesheet" href="book.css"></head><body>' + cover(body)
                 + markdown.markdown(body, extensions=["tables", "fenced_code", "md_in_html", "sane_lists", "toc"]) + "</body></html>")
    (HERE / "book.html").write_text(page_html)
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        page = await browser.new_page(viewport={"width": 794, "height": 1123})
        await page.emulate_media(media="print")
        await page.goto((HERE / "book.html").as_uri(), wait_until="load")
        await page.evaluate("document.fonts.ready")
        broken = await page.evaluate("[...document.images].filter(i => !i.complete || !i.naturalWidth).length")
        dead = await page.evaluate("[...document.querySelectorAll('a[href^=\"#\"]')].filter(a => !document.getElementById(decodeURIComponent(a.getAttribute('href').slice(1)))).map(a => a.textContent)")
        assert not broken and not dead, (broken, dead[:5])
        await page.pdf(path=str(PDF), width="210mm", height="297mm", print_background=True, display_header_footer=True,
                       header_template="<span></span>", footer_template=FOOT, margin={"top": "12mm", "bottom": "14mm", "left": "0", "right": "0"})
        await mission_pdf(browser)
        await browser.close()
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(f"{NAME}/README.md", README)
        z.write(MISSION_PDF, f"{NAME}/{MISSION_PDF.name}")
        z.write(MISSION_MD, f"{NAME}/MISSION.md")
        z.write(PDF, f"{NAME}/{PDF.name}")
        z.write(MD, f"{NAME}/BOOK.md")
        for folder in ("examples", "shots"):
            for f in sorted((HERE / folder).iterdir()):
                z.write(f, f"{NAME}/{folder}/{f.name}")
        for name in STORIES_TOOLS:  # next to examples/, so stories_example.py runs as it is from the unzipped folder
            z.write(HERE / name, f"{NAME}/{name}")
    pages = len(re.findall(rb"/Type\s*/Page[^s]", PDF.read_bytes()))
    print(f"wrote {PDF.name} ({PDF.stat().st_size // 1024} KB, {pages} pages), BOOK.md ({len(md_text.split())} words), {ZIP.name} ({ZIP.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    asyncio.run(build())
