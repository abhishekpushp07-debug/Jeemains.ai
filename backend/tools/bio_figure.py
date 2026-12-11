"""The NEET figure cards' pictures as students see them (frontend src/components/BiologyDiagram.tsx draws the same
letters over the same picture), for the one-time AI checks: tools/wc_card_fix.py, tools/wc_card_ncert.py and
tools/wc_bio_check.py. The pictures and positions come from plan/witcircle/v6/part3/tools/bio_art.py."""
import base64
import io
import json
from pathlib import Path

FRONT = Path(__file__).resolve().parents[2] / "frontend"
SPEC = FRONT / "src" / "components" / "bioArt.json"
TARGET, INK, PAPER = "#B45309", "#374151", "#FFFFFF"  # the same three colours as the app (fixed: they sit on a white picture)


def spec() -> dict:
    return json.loads(SPEC.read_text()) if SPEC.exists() else {}


def markers(labels: dict, r: float, target: str | None) -> str:
    """A line to the part (with a white edge, so it reads on any colour), a dot on the part, the letter in a circle;
    the letter asked about in amber."""
    out = []
    for letter, p in labels.items():
        on = letter == target
        ink = TARGET if on else INK
        (ax, ay), (tx, ty) = p["at"], p["to"]
        out.append(f'<line x1="{ax}" y1="{ay}" x2="{tx}" y2="{ty}" stroke="{PAPER}" stroke-width="{r * 0.36}" stroke-linecap="round"/>')
        out.append(f'<line x1="{ax}" y1="{ay}" x2="{tx}" y2="{ty}" stroke="{ink}" stroke-width="{r * (0.2 if on else 0.13)}" stroke-linecap="round"/>')
        out.append(f'<circle cx="{tx}" cy="{ty}" r="{r * 0.28}" fill="{ink}" stroke="{PAPER}" stroke-width="{r * 0.1}"/>')
        out.append(f'<circle cx="{ax}" cy="{ay}" r="{r}" fill="{ink if on else PAPER}" stroke="{ink}" stroke-width="{r * 0.14}"/>')
        out.append(f'<text x="{ax}" y="{ay + r * 0.38}" text-anchor="middle" font-family="DejaVu Sans, sans-serif" font-weight="bold" '
                   f'font-size="{r * 1.12}" fill="{PAPER if on else "#111827"}">{letter}</text>')
    return "".join(out)


def page(png: bytes, box: list, labels: dict, r: float, target: str | None) -> str:
    x, y, w, h = box
    data = base64.b64encode(png).decode()
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="{x} {y} {w} {h}" width="{w}" height="{h}">'
            f'<image x="{x}" y="{y}" width="{w}" height="{h}" xlink:href="data:image/png;base64,{data}"/>{markers(labels, r, target)}</svg>')


def figure_png(kind: str, target: str | None, width: int = 900) -> str | None:
    """The card's picture with its letters, as base64 PNG; None for a kind that has no picture here."""
    import cairosvg
    from PIL import Image
    a = spec().get(kind)
    if not a:
        return None
    buf = io.BytesIO()
    Image.open(FRONT / "assets" / "images" / "bio" / a["image"]).convert("RGB").save(buf, "PNG")
    out = cairosvg.svg2png(bytestring=page(buf.getvalue(), a["box"], a["labels"], a["r"], target).encode(), output_width=width)
    return base64.b64encode(out).decode()
