"""Witcircle part 4: NEET in the Quiz (Rapid Fire), from the archived NEET bank (rf_cards with exam NEET: 8,083 cards in
84 chapters on 10 Dec 2026), never invented.

- NEET opens only for a Witcircle build's call while the owner has NEET on and safe mode is off (witcircle.neet_now;
  exam_groups.require_active_exam). An old JEELIVE build never reaches it.
- Each chapter opens only once the owner approves it (wc_neet_chapters, one record per chapter; every chapter starts
  off). Unapproved chapters are left out of the catalog, sprints, matches, the daily round and the phone's offline bank.
  Every approval is written to wc_neet_chapter_log.
- Biology is split into Botany and Zoology by NCERT chapter (below; proposed from NCERT's units, the owner approves each
  chapter). The cards keep their subject "Biology"; the split is a label and the daily round's lanes.
- All India Rapid for NEET: 45 cards, 11 Physics, 11 Chemistry, 12 Botany, 11 Zoology (plan/plan.md v4).
Nothing is deleted here and no expiry (TTL) index is made."""
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

NO_STORE = {"Cache-Control": "no-store"}

# NCERT order (Class 11, then Class 12), with the names the archived cards carry.
PHYSICS = ("Units & Measurements", "Kinematics", "Laws of Motion", "Work Energy Power", "Circular Motion", "Centre of Mass & Collisions",
           "Rotational Motion", "Gravitation", "Elasticity", "Fluid Mechanics", "Thermal Properties", "Thermodynamics", "Kinetic Theory",
           "Oscillations", "Waves", "Electrostatics", "Capacitance", "Current Electricity", "Magnetic Effects of Current", "Magnetism & Matter",
           "Electromagnetic Induction", "Alternating Current", "Electromagnetic Waves", "Ray Optics", "Wave Optics", "Dual Nature", "Atoms",
           "Nuclei", "Semiconductors")
CHEMISTRY = ("Mole Concept", "Atomic Structure", "Periodic Properties", "Chemical Bonding", "Chemical Thermodynamics", "Chemical Equilibrium",
             "Ionic Equilibrium", "Redox Reactions", "p-Block", "General Organic Chemistry", "Hydrocarbons", "Purification & Characterisation",
             "Solutions", "Electrochemistry", "Chemical Kinetics", "d & f Block", "Coordination Compounds", "Haloalkanes & Haloarenes",
             "Alcohols Phenols & Ethers", "Aldehydes Ketones & Carboxylic Acids", "Amines", "Biomolecules", "Practical Chemistry")
BOTANY = ("The Living World", "Biological Classification", "Plant Kingdom", "Morphology of Flowering Plants", "Anatomy of Flowering Plants",
          "Cell: The Unit of Life", "Cell Cycle and Cell Division", "Photosynthesis in Higher Plants", "Respiration in Plants",
          "Plant Growth and Development", "Sexual Reproduction in Flowering Plants", "Principles of Inheritance and Variation",
          "Molecular Basis of Inheritance", "Microbes in Human Welfare", "Organisms and Populations", "Ecosystem", "Biodiversity and Conservation")
ZOOLOGY = ("Animal Kingdom", "Structural Organisation in Animals", "Biomolecules", "Breathing and Exchange of Gases", "Body Fluids and Circulation",
           "Excretory Products and their Elimination", "Locomotion and Movement", "Neural Control and Coordination",
           "Chemical Coordination and Integration", "Human Reproduction", "Reproductive Health", "Evolution", "Human Health and Disease",
           "Biotechnology: Principles and Processes", "Biotechnology and its Applications")
ORDER = {"Physics": PHYSICS, "Chemistry": CHEMISTRY, "Biology": BOTANY + ZOOLOGY}
PART = {**{c: "Botany" for c in BOTANY}, **{c: "Zoology" for c in ZOOLOGY}}
# Botany and Zoology are what a NEET student sees and picks; their cards are Biology's.
VIRTUAL = {"Botany": BOTANY, "Zoology": ZOOLOGY}
SHOWN = (("Physics", PHYSICS), ("Chemistry", CHEMISTRY), ("Botany", BOTANY), ("Zoology", ZOOLOGY))
# All India Rapid's lanes: (subject of the cards, only these chapters (None = all), cards), 45 in all.
DAILY_LANES = (("Physics", None, 11), ("Chemistry", None, 11), ("Biology", BOTANY, 12), ("Biology", ZOOLOGY, 11))
CACHE_S = 30
_cache: dict = {"at": 0.0, "value": None}
# Cards held out of every NEET deck, daily, offline bank and public list until a person checks them: their answer key
# and explanation name different things (wc_neet_held.json, 59 on 11 Dec 2026). Nothing is deleted; a card is released
# by taking it out of that file once checked.
_HELD_FILE = json.loads((Path(__file__).resolve().parent / "wc_neet_held.json").read_text())["cards"]
HELD = frozenset(c["id"] for c in _HELD_FILE)
FILE_REASONS = {c["id"]: [c.get("why", "")] for c in _HELD_FILE}
# Version 6 Part 2: the automatic checks of every NEET card (tools/wc_card_audit.py, development), each with its
# reason. Duplicates, near-duplicates and missing figures are held; a formula's spelling is for review only.
_FINDINGS_FILE = Path(__file__).resolve().parent / "wc_card_findings.json"
FINDINGS = json.loads(_FINDINGS_FILE.read_text())["cards"] if _FINDINGS_FILE.exists() else {}
REVIEW_ONLY = frozenset({"formula"})
FINDING_HOLDS = frozenset(cid for cid, fs in FINDINGS.items() if any(f["check"] not in REVIEW_ONLY for f in fs))
CLASS_OF = {"Units & Measurements": "11", "Kinematics": "11", "Laws of Motion": "11", "Work Energy Power": "11", "Circular Motion": "11", "Centre of Mass & Collisions": "11", "Rotational Motion": "11", "Gravitation": "11", "Elasticity": "11", "Fluid Mechanics": "11", "Thermal Properties": "11", "Thermodynamics": "11", "Kinetic Theory": "11", "Oscillations": "11", "Waves": "11", "Electrostatics": "12", "Capacitance": "12", "Current Electricity": "12", "Magnetic Effects of Current": "12", "Magnetism & Matter": "12", "Electromagnetic Induction": "12", "Alternating Current": "12", "Electromagnetic Waves": "12", "Ray Optics": "12", "Wave Optics": "12", "Dual Nature": "12", "Atoms": "12", "Nuclei": "12", "Semiconductors": "12", "Mole Concept": "11", "Atomic Structure": "11", "Periodic Properties": "11", "Chemical Bonding": "11", "Chemical Thermodynamics": "11", "Chemical Equilibrium": "11", "Ionic Equilibrium": "11", "Redox Reactions": "11", "General Organic Chemistry": "11", "Hydrocarbons": "11", "Purification & Characterisation": "11", "Solutions": "12", "Electrochemistry": "12", "Chemical Kinetics": "12", "d & f Block": "12", "Coordination Compounds": "12", "Haloalkanes & Haloarenes": "12", "Alcohols Phenols & Ethers": "12", "Aldehydes Ketones & Carboxylic Acids": "12", "Amines": "12", "p-Block": "11 & 12", "Practical Chemistry": "11 & 12", "Biomolecules": "11 · 12", "The Living World": "11", "Biological Classification": "11", "Plant Kingdom": "11", "Animal Kingdom": "11", "Morphology of Flowering Plants": "11", "Anatomy of Flowering Plants": "11", "Structural Organisation in Animals": "11", "Cell: The Unit of Life": "11", "Cell Cycle and Cell Division": "11", "Photosynthesis in Higher Plants": "11", "Respiration in Plants": "11", "Plant Growth and Development": "11", "Breathing and Exchange of Gases": "11", "Body Fluids and Circulation": "11", "Excretory Products and their Elimination": "11", "Locomotion and Movement": "11", "Neural Control and Coordination": "11", "Chemical Coordination and Integration": "11", "Sexual Reproduction in Flowering Plants": "12", "Human Reproduction": "12", "Reproductive Health": "12", "Principles of Inheritance and Variation": "12", "Molecular Basis of Inheritance": "12", "Evolution": "12", "Human Health and Disease": "12", "Microbes in Human Welfare": "12", "Biotechnology: Principles and Processes": "12", "Biotechnology and its Applications": "12", "Organisms and Populations": "12", "Ecosystem": "12", "Biodiversity and Conservation": "12"}
CLASS_BY_SUBJECT = {("Chemistry", "Biomolecules"): "12", ("Biology", "Biomolecules"): "11"}
_held: dict = {"at": 0.0, "value": None}


async def held(db, fresh: bool = False) -> frozenset:
    """Every NEET card held now: the reviewed list, the checks' holds, and the holds kept in wc_card_holds (a card the
    owner released there is out of every list). Read again within 30 seconds on every copy of the server."""
    now = time.monotonic()
    if fresh or _held["value"] is None or now - _held["at"] > CACHE_S:
        out = set(HELD) | set(FINDING_HOLDS)
        async for h in db.wc_card_holds.find({}, {"held": 1}):
            (out.add if h.get("held") else out.discard)(h["_id"])
        import wc_factory  # V8: sourced cards wait for their batch's approval; their older twins step aside once dealt
        waiting = await wc_factory.waiting(db)
        _held.update(at=now, value=frozenset(out | waiting), waiting=waiting)
    return _held["value"]


def waiting_now() -> frozenset:
    """The card factory's share of held() (read with it): sourced cards whose batch is not approved yet, or whose source
    is off, and older twins of dealt sourced cards. The owner's held lists leave them out."""
    return _held.get("waiting") or frozenset()


def forget_held():
    _held["value"] = None


def class_of(subject: str, chapter: str) -> str:
    return CLASS_BY_SUBJECT.get((subject, chapter)) or CLASS_OF.get(chapter, "")


def options_of(card: dict) -> list:
    o = card.get("options")
    return list(o) if isinstance(o, list) else []


def key_of(subject: str, chapter: str) -> str:
    return f"{subject}|{chapter}"


def part_of(subject: str, chapter: str) -> str | None:
    """'Botany' or 'Zoology' for a Biology chapter; None for everything else."""
    return PART.get(chapter) if subject == "Biology" else None


def real_subject(subject: str) -> str:
    """The subject the cards carry: Biology for Botany and Zoology, else the subject itself."""
    return "Biology" if subject in VIRTUAL else subject


async def approved(db, fresh: bool = False) -> dict:
    """{subject: set of NEET chapters open to play}. Every chapter is open by default (owner, 11 Dec 2026: everything on);
    a chapter the owner closes (on: false) stays closed until opened again. Every copy re-reads it within 30 seconds."""
    now = time.monotonic()
    if fresh or _cache["value"] is None or now - _cache["at"] > CACHE_S:
        on: dict = {s: set(chs) for s, chs in ORDER.items()}
        async for d in db.wc_neet_chapters.find({"on": False}, {"_id": 0, "subject": 1, "chapter": 1}):
            on.get(d["subject"], set()).discard(d["chapter"])
        _cache.update(at=now, value=on)
    return _cache["value"]


async def open_chapters(db, exam: str, subject: str):
    """The chapters of a subject that may be played: None = all of them (JEE), else the owner's approved NEET chapters
    (for Botany and Zoology, the approved Biology chapters of that part)."""
    if exam != "NEET":
        return None
    on = (await approved(db)).get(real_subject(subject), set())
    return on & set(VIRTUAL[subject]) if subject in VIRTUAL else set(on)


async def daily_lanes(db) -> list:
    """NEET's All India Rapid lanes with only approved chapters: [(subject, chapters, cards), ...], 45 cards in all."""
    on = await approved(db)
    return [(s, sorted(on.get(s, set()) & set(only or ORDER[s])), n) for s, only, n in DAILY_LANES]


async def catalog(db, rows: list) -> dict:
    """NEET's catalog (GET /api/rf/catalog?exam=NEET): Physics, Chemistry, Botany, Zoology in NCERT order, each with only
    the chapters the owner has approved; a subject with none is left out. `rows` are card_bank's counts by chapter."""
    counts = {(r["_id"]["s"], r["_id"]["c"]): r["n"] for r in rows}
    diagrams = {(r["_id"]["s"], r["_id"]["c"]): r.get("diagrams", 0) for r in rows}
    on = await approved(db)
    subjects, pictures = [], 0
    for name, chapters in SHOWN:
        real = real_subject(name)
        listed = [{"name": c, "count": counts.get((real, c), 0)} for c in chapters if c in on.get(real, set()) and counts.get((real, c))]
        pictures += sum(diagrams.get((real, c["name"]), 0) for c in listed)
        if listed:
            subjects.append({"name": name, "total": sum(c["count"] for c in listed), "chapters": listed})
    return {"exam": "NEET", "diagram_count": pictures, "subjects": subjects, "exams": {"NEET": [s for s, _ in SHOWN]},
            "review_status": "pilot_review_pending",
            "note": "Every NEET chapter is open unless the owner closes it; cards held for checking are left out. Answer time is an editorial estimate, not a student timing guarantee."}


async def chapter_scope(db, exam: str, subject: str) -> dict:
    """A query's part that keeps NEET to approved chapters ({} for JEE)."""
    on = await open_chapters(db, exam, subject)
    return {} if on is None else {"chapter": {"$in": sorted(on)}}


async def open_scope(db, exam: str, subject: str | None = None) -> dict:
    """A whole query part for NEET cards anyone may be shown: approved chapters only (of one subject, Botany and Zoology
    being Biology's halves, or of all), held cards left out. {} for JEE. Use it inside "$and" (it sets "id")."""
    if exam != "NEET":
        return {}
    not_held = {"id": {"$nin": sorted(await held(db))}}
    if subject:
        return {"subject": real_subject(subject), "chapter": {"$in": sorted(await open_chapters(db, exam, subject))}, **not_held}
    either = [{"subject": s, "chapter": {"$in": sorted(chs)}} for s, chs in sorted((await approved(db)).items()) if chs]
    return {"$or": either, **not_held} if either else {"id": {"$in": []}}


class ChapterIn(BaseModel):
    subject: str
    chapter: str
    on: bool


class ChaptersIn(BaseModel):
    items: list[ChapterIn]


def make_router(db):
    router = APIRouter()

    @router.get("/owner/witcircle/neet/chapters")
    async def owner_list(request: Request):
        from owner_panel import owner_session
        await owner_session(db, request)
        counts = {(r["_id"]["s"], r["_id"]["c"]): r["n"] for r in await (await db.rf_cards.aggregate([
            {"$match": {"exam": "NEET", "retired": {"$ne": True}}}, {"$group": {"_id": {"s": "$subject", "c": "$chapter"}, "n": {"$sum": 1}}}])).to_list(500)}
        kept = {key_of(d["subject"], d["chapter"]): d async for d in db.wc_neet_chapters.find({}, {"_id": 0})}

        def row(s, c):
            k = kept.get(key_of(s, c), {})
            return {"subject": s, "part": part_of(s, c), "chapter": c, "cards": counts.get((s, c), 0), "on": k.get("on") is not False,
                    "by": k.get("by"), "at": k["at"].isoformat() if k.get("at") else None}
        rows = [row(s, c) for s, chs in ORDER.items() for c in chs]
        return JSONResponse({"chapters": rows, "on": sum(r["on"] for r in rows), "total": len(rows)}, headers=NO_STORE)

    @router.post("/owner/witcircle/neet/chapters")
    async def owner_save(body: ChaptersIn, request: Request):
        from owner_panel import owner_session
        who = (await owner_session(db, request, write=True)).get("who", "")
        if not body.items or len(body.items) > 100:
            raise HTTPException(422, "Send 1 to 100 chapters.")
        for it in body.items:
            if it.chapter not in ORDER.get(it.subject, ()):
                raise HTTPException(422, f"{it.subject} · {it.chapter} is not a NEET chapter here.")
        now = datetime.now(timezone.utc)
        for it in body.items:
            await db.wc_neet_chapters.update_one({"_id": key_of(it.subject, it.chapter)},
                                                 {"$set": {"subject": it.subject, "chapter": it.chapter, "on": it.on, "by": who, "at": now}}, upsert=True)
        await db.wc_neet_chapter_log.insert_one({"changes": [it.model_dump() for it in body.items], "by": who, "at": now})
        on = await approved(db, fresh=True)
        return JSONResponse({"on": sum(len(v) for v in on.values())}, headers=NO_STORE)

    return router


async def ensure_indexes(db):
    await db.wc_neet_chapters.create_index("on")
    await db.wc_neet_chapter_log.create_index("at")
