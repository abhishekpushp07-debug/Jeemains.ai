"""TEST-ONLY T1: count API paths / operations on the built app (isolated harness), drop its DB."""
import asyncio, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import book_publishing_iso170 as T  # noqa
from book_publishing_iso170 import H  # noqa
from fastapi.routing import APIRoute


async def run():
    try:
        async with H.app.router.lifespan_context(H.app) if False else _null():
            pass
        paths, ops = set(), 0
        import server; print(type(server.app.routes[-1]).__name__, len(server.app.routes))
        for r in server.app.routes:
            if getattr(r, 'methods', None) and hasattr(r, 'endpoint'):
                paths.add(r.path); ops += len(r.methods - {'HEAD', 'OPTIONS'})
        import server as S
        o = S.app.openapi()['paths']
        print('paths', len(o), 'ops', sum(len([m for m in v if m in ('get', 'post', 'put', 'patch', 'delete')]) for v in o.values()))
    finally:
        assert H.TEST_DB.startswith('tejas_isolated_')
        await H.tdbmod.client.drop_database(H.TEST_DB); print('dropped', H.TEST_DB)


class _null:
    async def __aenter__(self): return self
    async def __aexit__(self, *a): return False


asyncio.run(run())
