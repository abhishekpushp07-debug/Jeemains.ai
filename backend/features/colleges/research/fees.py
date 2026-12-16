"""Phase 43a pocket d (REQ-1043..1045): group-level official fees (research/FEES.md), CLI + used by the engine.

    python -m features.colleges.research.fees check      every group fee: its official document re-read, its quote found

A group fee (data/colleges/group_fees.json) is one official document's fee for a whole group of colleges (all IITs, all
NITs, MCC's list for central / deemed medical colleges), with the document URL, the academic year and the exact words
of the document that state it ("quote"). It is used only while (1) the document is on an allowed official domain,
(2) it can be read as TEXT through net.py (cached, polite; a refused host is never worked around) and (3) the quote is
found in that text. Otherwise the group fee is unusable and the Fees section says "Not available" with the college's
Official website link. Nothing is ever read off a scan or an image."""
import json
import re
import sys
from pathlib import Path

from features.colleges.research import net
from features.colleges.research.nirf import pdf_text

FILE = Path(__file__).resolve().parents[3] / "data" / "colleges" / "group_fees.json"
OFFICIAL = re.compile(r"^https://([a-z0-9-]+\.)*(gov\.in|nic\.in|ac\.in|edu\.in|s3waas\.gov\.in)/", re.I)


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def verify(g: dict) -> dict:
    """-> {"ok": bool, "why": str}: allowed domain, readable as text, the quote in the text."""
    url = g.get("source") or ""
    if not OFFICIAL.match(url):
        return {"ok": False, "why": "not an allowed official domain (FEES.md)"}
    try:
        data, _ = net.fetch(url)
    except net.Unreachable as e:
        return {"ok": False, "why": e.reason}
    text = pdf_text(data) if data.startswith(b"%PDF") else re.sub(r"<[^>]+>", " ", data.decode("utf-8", "replace"))
    if len(text.strip()) < 200:
        return {"ok": False, "why": "no text layer (a scan): never read off an image"}
    if not g.get("quote") or _norm(g["quote"]) not in _norm(text):
        return {"ok": False, "why": "the quoted words are not in the document's text"}
    return {"ok": True, "why": "quote found in the official text"}


def groups() -> list:
    return json.loads(FILE.read_text())["groups"] if FILE.exists() else []


def for_college(head: dict) -> dict | None:
    """The verified group fee for this college's type / stream, or None (the Fees section then says Not available)."""
    for g in groups():
        if g.get("status") != "usable" or head.get("stream") != g.get("stream") or head.get("type") not in g.get("types", []):
            continue
        if verify(g)["ok"]:
            return g
    return None


def main(argv: list) -> int:
    if argv[:1] != ["check"]:
        print(__doc__)
        return 0 if argv[:1] in (["-h"], ["--help"]) else 2
    for g in groups():
        v = verify(g) if g.get("status") == "usable" else {"ok": False, "why": g.get("why", "not usable")}
        print(f"{g['group']}: {'OK' if v['ok'] else 'NOT USABLE'} ({v['why'][:120]})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
