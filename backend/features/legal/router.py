"""Phase 71 (REQ-7106): Terms, Privacy and account deletion - one text (data/legal.json), served as JSON for the app and as plain
public HTML pages for the store listings (/api/legal/terms.html, /api/legal/privacy.html, /api/legal/delete-account.html)."""
import html
import json
from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import HTMLResponse, JSONResponse

router = APIRouter(prefix="/legal", tags=["legal"])
SRC = Path(__file__).resolve().parents[2] / "data" / "legal.json"
DOCS = ("terms", "privacy", "delete-account")


def _load() -> dict:
    return json.loads(SRC.read_text())


@router.get("/{doc}.html", response_class=HTMLResponse)
async def page(doc: str):
    d = _load()
    if doc not in DOCS:
        return HTMLResponse("<h1>Not found</h1>", status_code=404)
    x = d["docs"][doc]
    body = "".join(f"<h2>{html.escape(s['h'])}</h2><p>{html.escape(s['p'])}</p>" for s in x["sections"])
    return HTMLResponse(
        f"<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
        f"<title>{html.escape(x['title'])} · Wit Cards</title><style>body{{font-family:system-ui,sans-serif;max-width:720px;margin:32px auto;"
        f"padding:0 20px;line-height:1.55;color:#1d2430}}h1{{font-size:28px}}h2{{font-size:18px;margin-top:28px}}.d{{color:#5b6475}}</style>"
        f"</head><body><h1>{html.escape(x['title'])}</h1><p class='d'>{(html.escape(d['draft']) + ' · ') if d.get('draft') else ''}Updated {d['updated']}</p>{body}"
        f"<h2>Contact</h2><p>{html.escape(d['contact'])}</p></body></html>", headers={"Cache-Control": "public, max-age=3600"})


@router.get("/{doc}")
async def doc_json(doc: str):
    d = _load()
    if doc not in DOCS:
        return JSONResponse({"detail": "Not found"}, status_code=404)
    x = d["docs"][doc]
    return JSONResponse({"doc": doc, "title": x["title"], "draft": d["draft"], "updated": d["updated"], "contact": d["contact"],
                         "url": f"/api/legal/{doc}.html", "sections": x["sections"]}, headers={"Cache-Control": "public, max-age=3600"})
