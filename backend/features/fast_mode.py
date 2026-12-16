"""Phase 49 (REQ-1162, Fast mode): the PREVIEW-only Expo Go manifest that loads the app's production-mode (minified,
dev=false) JavaScript from the SAME Metro the preview already runs — no second Metro, no supervisor change, no restart.

GET /api/fast  (Expo Go: open  exp://<preview host>/api/fast )
It asks the running Metro (localhost:3001) for its normal manifest and rewrites only the bundle URL's flags
(dev=true -> dev=false, + minify=true). Everything else (headers, ids, assets) is Metro's own answer.
In production there is no Metro: the endpoint answers 404, so nothing ships."""
import re

import httpx
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import Response

router = APIRouter()
METRO = "http://localhost:3001/"


def fast_url(url: str) -> str:
    url = url.replace("dev=true", "dev=false")
    return url if "minify=" in url else url + "&minify=true"


@router.get("/fast", summary="Preview only: Expo Go manifest for production-mode (minified) JS from the running Metro")
async def fast_manifest(request: Request):
    platform = request.headers.get("expo-platform", "android")
    try:
        async with httpx.AsyncClient(timeout=20) as cx:
            r = await cx.get(METRO, headers={"expo-platform": platform, "accept": "application/expo+json,application/json"})
    except httpx.HTTPError:
        raise HTTPException(404, "Fast mode is only for the preview (no Metro here).")
    if r.status_code != 200:
        raise HTTPException(404, "Fast mode is only for the preview.")
    body = re.sub(r'"(https?://[^"]+\.bundle\?[^"]+)"', lambda m: '"' + fast_url(m.group(1)) + '"', r.text)
    keep = {k: v for k, v in r.headers.items() if k.lower() in ("content-type", "expo-protocol-version", "expo-sfv-version", "cache-control")}
    return Response(body, headers=keep, media_type=r.headers.get("content-type", "application/expo+json"))
