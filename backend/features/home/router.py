"""Pocket c: GET /api/app/home — the Stories row config (4 stories, names, state)."""
from fastapi import APIRouter, Response

from features.home.models import HomeResponse
from features.home.service import get_home

router = APIRouter(tags=["home"])


@router.get("/app/home", response_model=HomeResponse)
async def app_home(response: Response) -> HomeResponse:
    response.headers["Cache-Control"] = "public, max-age=30"
    return await get_home()
