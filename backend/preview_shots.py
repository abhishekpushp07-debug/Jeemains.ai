"""A page on the owner's preview only (plan.md, Phase 1, pocket 5): the screenshots the website team asked for, to be
saved from the phone one by one and uploaded to the website's job. The server students use answers 404 (workspace.own()
is false there). Not a screen of the app; reads only the pictures in plan/screens_for_website_5dec, never the database.
   GET /api/preview/shots          the page
   GET /api/preview/shots/{name}   one picture (only a name the page lists)"""
from html import escape
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, HTMLResponse

import workspace

DIR = Path(__file__).resolve().parents[1] / "plan" / "screens_for_website_5dec"
NO_STORE = {"Cache-Control": "no-store", "X-Robots-Tag": "noindex"}
# The page's order and words; a picture the folder has but this list does not still shows, at the end, under its file name.
SHOTS = [
    ("dream_meter_home.jpeg", "Dream College meter (dream college chuna hua)"),
    ("dream_home_2.jpeg", "Home par Dream College ka card"),
    ("solution_button_in_paper.png", "Paper mein Solution button (sawaal ke upar)"),
    ("solution_sheet_open.png", "Solution sheet khuli hui"),
    ("solution_question_locked.png", "Solution dekhne ke baad sawaal ka jawab pakka"),
    ("get_ready_solution_toggle.png", "Get Ready: Solution ka toggle"),
    ("score200_tags_solutions.jpeg", "Score 200 result: solutions par tags"),
    ("score200_tags_solutions_more.jpeg", "Score 200 result: aur tags"),
    ("score200_hub_1.jpeg", "Score 200 ka page (1)"), ("score200_hub_2.jpeg", "Score 200 ka page (2)"), ("score200_hub_3.jpeg", "Score 200 ka page (3)"),
    ("bloodline_track_1.jpeg", "Bloodline ke andar (1)"), ("bloodline_track_2.jpeg", "Bloodline ke andar (2)"), ("bloodline_track_3.jpeg", "Bloodline ke andar (3)"),
    ("wingfire_track_1.jpeg", "Wing Fire ke andar (1)"), ("wingfire_track_2.jpeg", "Wing Fire ke andar (2)"), ("wingfire_track_3.jpeg", "Wing Fire ke andar (3)"),
    ("bitsat_page_1.jpeg", "BITSAT ke andar (1)"), ("bitsat_page_2.jpeg", "BITSAT ke andar (2)"), ("bitsat_page_3.jpeg", "BITSAT ke andar (3)"),
]


def _shots() -> list:
    """(file name, words) of every picture in the folder, in the page's order."""
    have = {p.name for p in DIR.glob("*") if p.is_file() and p.suffix in (".jpeg", ".png")} if DIR.is_dir() else set()
    named = [(n, w) for n, w in SHOTS if n in have]
    return named + [(n, n) for n in sorted(have - {n for n, _ in named})]


def _page(shots: list) -> str:
    figures = "".join(
        f'<figure><figcaption>{i}. {escape(words)}</figcaption><img src="/api/preview/shots/{escape(name)}" alt="{escape(words)}" loading="lazy">'
        f'<a download="{escape(name)}" href="/api/preview/shots/{escape(name)}">Save karein</a></figure>'
        for i, (name, words) in enumerate(shots, 1))
    return f"""<!doctype html><html lang="hi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Website ke liye screenshots</title><style>
body{{margin:0;padding:16px;font-family:system-ui,-apple-system,sans-serif;background:#F6F4EF;color:#16161C}}
h1{{font-size:20px;margin:0 0 6px}} p{{margin:0 0 16px;font-size:14px;line-height:20px;color:#3C3C44}}
figure{{margin:0 0 20px;padding:12px;background:#FFF;border:1px solid #E6E2D8;border-radius:16px}}
figcaption{{font-weight:700;font-size:15px;margin-bottom:10px}} img{{display:block;width:100%;height:auto;border-radius:10px;border:1px solid #E6E2D8}}
a{{display:block;margin-top:10px;padding:12px;text-align:center;font-weight:700;font-size:15px;color:#FFF;background:#16161C;border-radius:12px;text-decoration:none}}
</style></head><body><h1>Website ke liye screenshots ({len(shots)})</h1>
<p>Har tasveer ko dabakar rakhein aur "Image save karein" chunein, ya neeche "Save karein" dabayein. Phir website job mein upload karein.
Ye app ke preview ki tasveerein hain (Android jaisa web view), asli phone ki nahi.</p>{figures}</body></html>"""


def make_router() -> APIRouter:
    router = APIRouter()

    @router.get("/preview/shots", include_in_schema=False)
    async def shots_page():
        if not workspace.own():
            raise HTTPException(404, "Not found")
        return HTMLResponse(_page(_shots()), headers=NO_STORE)

    @router.get("/preview/shots/{name}", include_in_schema=False)
    async def shot(name: str):
        if not workspace.own() or name not in {n for n, _ in _shots()}:
            raise HTTPException(404, "Not found")
        return FileResponse(DIR / name, media_type="image/png" if name.endswith(".png") else "image/jpeg", headers=NO_STORE)

    return router
