"""P116 REQ-11609: robots.txt and sitemap.xml for whatever host serves the app (preview or production), built from the request,
so no host is hard-coded. The web app's own /robots.txt and /sitemap.xml (frontend/public) point here."""
import re

from fastapi import APIRouter, Request
from fastapi.responses import PlainTextResponse, Response

router = APIRouter(prefix="/seo", tags=["seo"])
_HOST = re.compile(r"[A-Za-z0-9.-]{1,253}(:\d{1,5})?")
PAGES = ("/", "/api/legal/privacy.html", "/api/legal/terms.html", "/api/legal/delete-account.html")


def _base(req: Request) -> str:
    proto = req.headers.get("x-forwarded-proto", req.url.scheme).split(",")[0].strip()
    host = req.headers.get("x-forwarded-host", req.headers.get("host", req.url.netloc)).split(",")[0].strip()
    if proto not in ("http", "https") or not _HOST.fullmatch(host):  # a spoofed header can't plant another host or markup
        proto, host = req.url.scheme, req.url.netloc
    return f"{proto}://{host}"


@router.api_route("/robots.txt", methods=["GET", "HEAD"], response_class=PlainTextResponse)
async def robots(req: Request):
    return ("User-agent: *\nAllow: /\nAllow: /api/legal/\nAllow: /api/seo/\nDisallow: /api/\n\n"
            f"Sitemap: {_base(req)}/api/seo/sitemap.xml\n")


@router.api_route("/sitemap.xml", methods=["GET", "HEAD"])
async def sitemap(req: Request):
    b = _base(req)
    urls = "".join(f"<url><loc>{b}{p}</loc><changefreq>{'weekly' if p == '/' else 'monthly'}</changefreq></url>" for p in PAGES)
    return Response(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>',
                    media_type="application/xml")
