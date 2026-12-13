"""The Physics and Chemistry books (ncert.nic.in) for index_pc.py, fetched into the /tmp cache (C.CACHE / "ncert_pc").

The environment may wipe /tmp (13 Dec 2026); the index built from these books is kept in data/ncert_pc.json, so they
are fetched again only when the index must be built again.

    cd /app/plan/witcircle/v8/factory && python3 pictures_pc/fetch_pc.py

ncert.nic.in often drops a long transfer part-way ("incomplete body"): each book comes in 1 MB pieces (HTTP Range),
each piece tried again on its own. Its certificate chain cannot be checked from here ("unable to get local issuer
certificate"); for these public books only, a failed check is tried again without it, and every file must open as a
whole PDF before it is kept.
"""
import asyncio
import ssl
import sys
from pathlib import Path

import httpx
import pymupdf

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402
from index_pc import CHAPTERS, SRC  # noqa: E402

pymupdf.TOOLS.mupdf_display_errors(False)
URL = "https://ncert.nic.in/textbook/pdf/{code}.pdf"
PIECE = 1 << 20
UA = {"User-Agent": "WitcircleCardFactory/1.0 (https://jeelive.ai; NEET practice cards, NCERT book index) python-httpx"}


def whole(path: Path) -> bool:
    try:
        return path.exists() and pymupdf.open(str(path)).page_count > 0
    except Exception:  # noqa: BLE001
        return False


async def get(c, url, headers):
    for attempt in range(6):
        try:
            r = await c.get(url, headers={**UA, **headers}, timeout=90, follow_redirects=True)
            if r.status_code in (200, 206):
                return r
        except (httpx.HTTPError, ssl.SSLError):
            pass
        await asyncio.sleep(2 * (attempt + 1))
    raise RuntimeError(f"{url}: no answer after 6 tries")


async def fetch(c, code):
    path = SRC / f"{code}.pdf"
    if whole(path):
        return "kept"
    url = URL.format(code=code)
    head = await get(c, url, {"Range": "bytes=0-0"})
    size = int(head.headers.get("content-range", "/0").rsplit("/", 1)[-1] or 0)
    if not size:  # no ranges offered: the whole file at once
        data = (await get(c, url, {})).content
    else:
        parts = []
        for start in range(0, size, PIECE):
            r = await get(c, url, {"Range": f"bytes={start}-{min(start + PIECE, size) - 1}"})
            parts.append(r.content)
        data = b"".join(parts)
    tmp = path.with_suffix(".part")
    tmp.write_bytes(data)
    if not whole(tmp):
        tmp.unlink()
        return "not a whole PDF"
    tmp.replace(path)
    return f"{len(data):,} bytes"


async def checked() -> bool:
    """Whether ncert.nic.in's certificate can be checked from here (one probe, not six tries per book)."""
    try:
        async with httpx.AsyncClient() as c:
            await c.get(URL.format(code="kech101"), headers={**UA, "Range": "bytes=0-0"}, timeout=30)
        return True
    except (httpx.ConnectError, ssl.SSLError) as e:
        return "CERTIFICATE_VERIFY_FAILED" not in str(e)


async def main():
    SRC.mkdir(parents=True, exist_ok=True)
    codes = sorted({c for cs in CHAPTERS.values() for c in cs})
    verify = await checked()  # False only when the certificate check itself fails (see the module note)
    print("certificate checked:", verify, flush=True)
    async with httpx.AsyncClient(verify=verify) as c:
        for code in codes:
            if whole(SRC / f"{code}.pdf"):
                continue
            try:
                print(code, await fetch(c, code), flush=True)
            except Exception as e:  # noqa: BLE001
                print(code, "failed:", str(e)[:120], flush=True)
    print("books", sum(whole(SRC / f"{code}.pdf") for code in codes), "of", len(codes), "in", SRC, "· cache", C.CACHE)


if __name__ == "__main__":
    asyncio.run(main())
