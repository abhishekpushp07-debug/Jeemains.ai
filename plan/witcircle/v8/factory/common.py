"""Card factory: shared pieces. Models (cheap first, strong only on disagreement), every call's tokens and cost saved
in wc_factory_cost, the database, the pilot chapters and the NCERT text used for topics and explanations.

The AI writes no question. It only: repairs PDF damage (and is checked against the original), solves blind, checks a
key, writes or checks a 1-3 sentence explanation grounded in NCERT's own text.
"""
import asyncio
import json
import os
import re
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

from dotenv import dotenv_values

HERE = Path(__file__).resolve().parent
PILOT_SRC = Path("/app/plan/witcircle/v8/pilot/src")
BACKEND = Path("/app/backend")
# The factory's large caches (downloads, figure images, the Physics/Chemistry books) live in /tmp: they can be made
# again. The environment may wipe /tmp on a restart (it did on 13 Dec 2026), so their folders are made again at every
# start, and nothing the factory must keep lives there: small outputs go to DATA, and a picture already released is
# reused from object storage when its image is no longer cached (release.py).
CACHE = Path("/tmp/wc_cache")
for _d in ("commons/files", "factory_out/figures", "ncert_pc"):
    (CACHE / _d).mkdir(parents=True, exist_ok=True)
DATA = HERE / "data"
DATA.mkdir(exist_ok=True)
ENV = dotenv_values(BACKEND / ".env")
os.environ.setdefault("EMERGENT_LLM_KEY", ENV.get("EMERGENT_LLM_KEY") or "")
sys.path.insert(0, str(HERE))

from emergentintegrations.llm.chat import LlmChat, StreamDone, TextDelta, UserMessage  # noqa: E402
from motor.motor_asyncio import AsyncIOMotorClient  # noqa: E402

CHEAP = ("openai", "gpt-5.4-mini")
CHEAP2 = ("anthropic", "claude-haiku-5-5")  # the second cheap check: another maker's model
STRONG = ("anthropic", "claude-sonnet-5-5")
# List prices, US$ per million tokens (input, output), as published Dec 2026; the tokens are the real counts.
PRICE = {"gpt-5.4-mini": (0.75, 4.50), "claude-haiku-5-5": (1.00, 5.00), "claude-sonnet-5-5": (2.00, 10.00)}
LETTERS = "ABCD"
RUN = datetime.now(timezone.utc).strftime("%Y%m%d")

PILOT = [
    {"subject": "Biology", "part": "Botany", "chapter": "Morphology of Flowering Plants", "ncert": "kebo105",
     "exemplar": ("keep405", 5), "examside": ("biology", "morphology-of-flowering-plants")},
    {"subject": "Biology", "part": "Zoology", "chapter": "Breathing and Exchange of Gases", "ncert": "kebo114",
     "exemplar": ("keep417", 17), "examside": ("biology", "breathing-and-exchange-of-gases")},
    {"subject": "Physics", "chapter": "Kinematics", "book_chapter": "Motion in a Straight Line", "ncert": "keph102",
     "exemplar": ("keep303", 3), "examside": ("physics", "motion-in-a-straight-line")},
    {"subject": "Chemistry", "chapter": "Chemical Bonding", "book_chapter": "Chemical Bonding and Molecular Structure", "ncert": "kech104",
     "exemplar": ("keep504", None), "examside": ("chemistry", "chemical-bonding-and-molecular-structure")},
]

# Batch bio-text-1: every other NEET Biology chapter. Exemplar book chapter numbers are the book's own (the old 22 + 16
# chapter books); the answers are in keep423 (XI) and leep417 (XII). No NCERT-crop pictures here: this batch's pictures
# come from the open-licence library (pictures/).
_BOTANY = {"The Living World", "Biological Classification", "Plant Kingdom", "Anatomy of Flowering Plants", "Cell: The Unit of Life",
           "Cell Cycle and Cell Division", "Photosynthesis in Higher Plants", "Respiration in Plants", "Plant Growth and Development",
           "Sexual Reproduction in Flowering Plants", "Principles of Inheritance and Variation", "Molecular Basis of Inheritance",
           "Microbes in Human Welfare", "Organisms and Populations", "Ecosystem", "Biodiversity and Conservation"}
_BIO = [  # chapter, NCERT code, exemplar (code, chapter no), examside slug
    ("The Living World", "kebo101", ("keep401", 1), "the-living-world"),
    ("Biological Classification", "kebo102", ("keep402", 2), "biological-classification"),
    ("Plant Kingdom", "kebo103", ("keep403", 3), "plant-kingdom"),
    ("Animal Kingdom", "kebo104", ("keep404", 4), "animal-kingdom"),
    ("Anatomy of Flowering Plants", "kebo106", ("keep406", 6), "anatomy-of-flowering-plants"),
    ("Structural Organisation in Animals", "kebo107", ("keep407", 7), "structural-organisation-in-animals"),
    ("Cell: The Unit of Life", "kebo108", ("keep408", 8), "cell-the-unit-of-life"),
    ("Biomolecules", "kebo109", ("keep409", 9), "biomolecules"),
    ("Cell Cycle and Cell Division", "kebo110", ("keep410", 10), "cell-cycle-and-cell-division"),
    ("Photosynthesis in Higher Plants", "kebo111", ("keep413", 13), "photosynthesis-in-higher-plants"),
    ("Respiration in Plants", "kebo112", ("keep414", 14), "respiration-in-plants"),
    ("Plant Growth and Development", "kebo113", ("keep415", 15), "plant-growth-and-development"),
    ("Body Fluids and Circulation", "kebo115", ("keep418", 18), "body-fluids-and-its-circulation"),
    ("Excretory Products and their Elimination", "kebo116", ("keep419", 19), "excretory-products-and-their-elimination"),
    ("Locomotion and Movement", "kebo117", ("keep420", 20), "locomotion-and-movement"),
    ("Neural Control and Coordination", "kebo118", ("keep421", 21), "neural-control-and-coordination"),
    ("Chemical Coordination and Integration", "kebo119", ("keep422", 22), "chemical-coordination-and-integration"),
    ("Sexual Reproduction in Flowering Plants", "lebo101", ("leep402", 2), "sexual-reproduction-in-flowering-plants"),
    ("Human Reproduction", "lebo102", ("leep403", 3), "human-reproduction"),
    ("Reproductive Health", "lebo103", ("leep404", 4), "reproductive-health"),
    ("Principles of Inheritance and Variation", "lebo104", ("leep405", 5), "principles-of-inheritance-and-variation"),
    ("Molecular Basis of Inheritance", "lebo105", ("leep406", 6), "molecular-basis-of-inheritance"),
    ("Evolution", "lebo106", ("leep407", 7), "evolution"),
    ("Human Health and Disease", "lebo107", ("leep408", 8), "human-health-and-diseases"),
    ("Microbes in Human Welfare", "lebo108", ("leep410", 10), "microbes-in-human-welfare"),
    ("Biotechnology: Principles and Processes", "lebo109", ("leep411", 11), "biotechnology-principles-and-processes"),
    ("Biotechnology and its Applications", "lebo110", ("leep412", 12), "biotechnology-and-its-applications"),
    ("Organisms and Populations", "lebo111", ("leep413", 13), "organisms-and-populations"),
    ("Ecosystem", "lebo112", ("leep414", 14), "ecosystem"),
    ("Biodiversity and Conservation", "lebo113", ("leep415", 15), "biodiversity-and-conservation"),
]
# NCERT's own figures (lettered) only where the open-licence library has too few pictures (balance.py, 13 Dec)
_FEW_PICTURES = {"The Living World", "Structural Organisation in Animals", "Biomolecules", "Plant Growth and Development",
                 "Breathing and Exchange of Gases", "Excretory Products and their Elimination", "Neural Control and Coordination",
                 "Reproductive Health", "Principles of Inheritance and Variation", "Evolution", "Human Health and Disease",
                 "Microbes in Human Welfare", "Biotechnology and its Applications", "Organisms and Populations", "Biodiversity and Conservation"}
BIO = [{"subject": "Biology", "part": "Botany" if c in _BOTANY else "Zoology", "chapter": c, "ncert": n, "exemplar": ex,
        "answers": "keep423" if ex[0].startswith("keep") else "leep417", "cls": "XI" if ex[0].startswith("keep") else "XII",
        "examside": ("biology", slug), "figures": c in _FEW_PICTURES} for c, n, ex, slug in _BIO]
SETS = {"pilot-1": PILOT, "bio-text-1": BIO}


def db():
    return AsyncIOMotorClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]


async def call(d, step: str, model, system: str, text: str, images=()) -> str:
    """One model call; its tokens and cost are saved (wc_factory_cost) before the reply is used."""
    from emergentintegrations.llm.chat import ImageContent
    chat = LlmChat(api_key=os.environ["EMERGENT_LLM_KEY"], session_id=f"wc-factory-{uuid.uuid4()}", system_message=system).with_model(*model)
    msg = UserMessage(text=text, file_contents=[ImageContent(image_base64=b) for b in images]) if images else UserMessage(text=text)
    parts, usage = [], None
    async for ev in chat.stream_message(msg):
        if isinstance(ev, TextDelta):
            parts.append(ev.content)
        elif isinstance(ev, StreamDone):
            usage = ev.usage
            break
    tin, tout = (usage.input_tokens, usage.output_tokens) if usage else (len(system + text) // 4, len("".join(parts)) // 4)
    pin, pout = PRICE[model[1]]
    await d.wc_factory_cost.insert_one({"run": RUN, "step": step, "model": model[1], "in": tin, "out": tout,
                                        "usd": round(tin * pin / 1e6 + tout * pout / 1e6, 6), "at": datetime.now(timezone.utc).isoformat()})
    return "".join(parts)


def parse(text: str) -> dict:
    a, b = text.find("{"), text.rfind("}")
    if a < 0 or b < 0:
        return {}
    try:
        return json.loads(text[a:b + 1])
    except json.JSONDecodeError:
        return {}


async def ask(d, step, model, system, prompt, batch: list, view) -> dict:
    """The same question about a few items at once ({id: answer}), asked again (3 times at most) for any it missed."""
    got, left = {}, list(batch)
    for attempt in range(3):
        if not left:
            break
        try:
            reply = await call(d, step, model, system, prompt.format(items=json.dumps({i["_id"]: view(i) for i in left}, ensure_ascii=False, indent=1)))
            out = parse(reply)
            got.update({k: v for k, v in out.items() if k in {i["_id"] for i in left} and isinstance(v, dict)})
        except Exception as e:  # noqa: BLE001  (network or proxy: wait and ask again)
            print(f"    {model[1]} {step}: {type(e).__name__}: {str(e)[:140]}", flush=True)
            await asyncio.sleep(10 * (attempt + 1))
        left = [i for i in left if i["_id"] not in got]
    return got


_NCERT: dict = {}


def ncert_text(code: str) -> str:
    if code not in _NCERT:
        _NCERT[code] = (PILOT_SRC / f"{code}.txt").read_text(errors="replace")
    return _NCERT[code]


def ncert_topics(code: str) -> list:
    """The chapter's section headings as printed ("5.2 The Stem" ...), for tagging."""
    heads = []
    for line in ncert_text(code).splitlines():
        m = re.match(r"^\s*(\d+\.\d+(?:\.\d+)?)\s+([A-Z][A-Za-z ,’'\-–()]{3,60})\s*$", line)
        if m and not m.group(2).strip().endswith(("Figure", "Table")):
            title = m.group(2).strip()
            heads.append(f"{m.group(1)} {title.title() if title.isupper() else title}")
    return list(dict.fromkeys(heads))[:40]


WORD = re.compile(r"[a-z][a-z₀-₉]{2,}")
STOP = set("the and are which with from that this these those for following given below correct option options choose statement statements "
           "incorrect true false not all none one two its their have has been was were into than then also only most more less".split())


def passages(code: str, query: str, n: int = 2) -> list:
    """The n passages (about 90 words) of the NCERT chapter sharing most words with the question."""
    words = ncert_text(code).replace("\n", " ").split()
    chunks = [" ".join(words[i:i + 90]) for i in range(0, len(words), 60)]
    q = {w for w in WORD.findall(query.lower()) if w not in STOP}
    scored = sorted(chunks, key=lambda c: -len(q & set(WORD.findall(c.lower()))))
    return scored[:n]
