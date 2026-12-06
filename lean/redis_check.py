# Read-only check that the preview server's REDIS_URL works. Never prints the URL or any stored value.
# Writes one probe key that expires by itself in 30 s (nothing to delete). Run through the env wrapper.
import asyncio, os, sys, time, uuid
sys.path.insert(0, "/app/backend")
import aiohttp
import shared_cache


async def main():
    url = os.environ.get("REDIS_URL", "").strip()
    print("REDIS_URL set:", bool(url), "| scheme:", url.split("://", 1)[0] if "://" in url else "?",
          "| TLS:", url.startswith("rediss://"))
    client = shared_cache._redis()
    if client is None:
        print("RESULT: shared cache OFF (no client)")
        return
    t = time.monotonic()
    try:
        pong = await asyncio.wait_for(client.ping(), 3)
    except Exception as exc:
        print("RESULT: ping failed:", type(exc).__name__, str(exc)[:80].replace(url, "<url>"))
        return
    print(f"ping: {pong} in {(time.monotonic() - t) * 1000:.0f} ms")
    probe = f"probe:{uuid.uuid4().hex[:8]}"
    await shared_cache.put(probe, b'{"ok":1}', 30)
    got = await shared_cache.get(probe)
    print("probe round trip:", bool(got) and got[0] == b'{"ok":1}', "| seconds left:", round(got[1], 1) if got else None)
    ns = shared_cache.namespace()
    print("namespace kind:", ns.split(":")[2])

    async def count():
        n = 0
        async for _ in client.scan_iter(match=ns + "*", count=500):
            n += 1
        return n
    before = await count()
    async with aiohttp.ClientSession() as s:
        for p in ("/api/matched", "/api/rf/catalog?exam=JEE", "/api/shift/home", "/api/app/switches"):
            async with s.get("http://localhost:8001" + p) as r:
                await r.read()
                print("GET", p, r.status)
    await asyncio.sleep(1)
    after = await count()
    print("shared keys in this namespace: before", before, "-> after", after)
    print("stats:", dict(shared_cache.stats))
    await shared_cache.close()
    print("RESULT: OK")


asyncio.run(main())
