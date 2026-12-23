"""Pockets r–t: GET /api/content/syllabus, /api/content/chapters/{id}, /api/content/report (ETag + 304, gzip by middleware)."""
from typing import Optional

from core.pregzip import gz, wants_gzip
from fastapi import APIRouter, Header, Query
from fastapi.responses import JSONResponse, Response

from features.content import service
from features.content.models import ChapterResponse, ErrorResponse, SyllabusResponse

router = APIRouter(prefix="/content", tags=["content"])
CACHE = "public, max-age=300"


def _answer(packed: tuple[bytes, str], if_none_match: Optional[str], cache: str = CACHE, accept_encoding: Optional[str] = None) -> Response:
    body, etag = packed
    headers = {"ETag": etag, "Cache-Control": cache}
    if if_none_match and etag in [t.strip() for t in if_none_match.split(",")]:
        return Response(status_code=304, headers=headers)
    if len(body) > 4096 and wants_gzip(accept_encoding):  # Phase 102: gzipped once per ETag
        return Response(content=gz(etag, body), media_type="application/json", headers={**headers, "Content-Encoding": "gzip", "Vary": "Accept-Encoding"})
    return Response(content=body, media_type="application/json", headers=headers)


@router.get("/syllabus", response_model=SyllabusResponse, responses={400: {"model": ErrorResponse}, 304: {"description": "Not modified"}})
async def get_syllabus(exam: Optional[str] = Query(None, description="JEE or NEET"), if_none_match: Optional[str] = Header(None),
                       accept_encoding: Optional[str] = Header(None)):
    if exam not in ("JEE", "NEET"):
        return JSONResponse(status_code=400, content={"detail": "exam must be JEE or NEET"})
    return _answer(await service.syllabus(exam), if_none_match, accept_encoding=accept_encoding)


@router.get("/chapters/{chapter_id}", response_model=ChapterResponse, responses={404: {"model": ErrorResponse}, 304: {"description": "Not modified"}})
async def get_chapter(chapter_id: str, if_none_match: Optional[str] = Header(None)):
    packed = await service.chapter(chapter_id)
    if packed is None:
        return JSONResponse(status_code=404, content={"detail": "chapter not found"})
    return _answer(packed, if_none_match)


@router.get("/report", responses={304: {"description": "Not modified"}})
async def get_report(if_none_match: Optional[str] = Header(None)):
    """Counts by exam, subject, class and chapter next to the source counts; unlinked cards; brand-flagged texts;
    Rank file checksums; Rapid Fire tables."""
    return _answer(await service.report(), if_none_match, cache="no-cache")
