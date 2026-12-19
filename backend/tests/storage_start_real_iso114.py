"""TEST-ONLY Phase 114 (REQ-781 / 782 / 785, JRN-650, Q-130): boots the REAL app (uvicorn + server:app, real lifespan) on a disposable
tejas_isolated_* DB under each Supabase setting case and proves NeetLive always starts on Emergent storage, with the Storage card naming
the missing or wrong setting. Supabase addresses here point at 127.0.0.1:9 (nothing listens): no Supabase project is contacted.
Under the JeeLive profile the start check is unchanged: Supabase set without a bucket is still refused.
Run: cd /app/backend && python tests/storage_start_real_iso114.py"""
import asyncio, os, secrets, sys, uuid
from pathlib import Path
import httpx
from motor.motor_asyncio import AsyncIOMotorClient
sys.path.insert(0, str(Path(__file__).resolve().parent))
import site_flags_real_iso107 as F  # noqa: E402

NOWHERE = 'https://127.0.0.1:9'
F.ENV = {k: v for k, v in F.ENV.items() if not k.startswith('SUPABASE_')}
F.ENV.update({k: os.environ[k] for k in ('EMERGENT_LLM_KEY', 'INTEGRATION_PROXY_URL') if os.environ.get(k)})   # Emergent storage works in the booted server
F.DB_NAME = 'tejas_isolated_storage114_' + uuid.uuid4().hex[:8]
KEY = 'TEST-srk-' + secrets.token_urlsafe(30)
ONLY = os.environ.get('ONLY_CASE')
CASES = (('SUPABASE_URL missing', {'SUPABASE_SERVICE_ROLE_KEY': KEY, 'SUPABASE_BUCKET': 'neetlive-iso'}, 'SUPABASE_URL'),
         ('no key', {'SUPABASE_URL': NOWHERE, 'SUPABASE_BUCKET': 'neetlive-iso'}, 'SUPABASE_SERVICE_ROLE_KEY / SUPABASE_SECRET_KEY'),
         ('SUPABASE_BUCKET missing', {'SUPABASE_URL': NOWHERE, 'SUPABASE_SERVICE_ROLE_KEY': KEY}, 'SUPABASE_BUCKET'),
         ('SUPABASE_BUCKET empty', {'SUPABASE_URL': NOWHERE, 'SUPABASE_SECRET_KEY': KEY, 'SUPABASE_BUCKET': ''}, 'SUPABASE_BUCKET'),
         ('a JeeLive bucket name', {'SUPABASE_URL': NOWHERE, 'SUPABASE_SERVICE_ROLE_KEY': KEY, 'SUPABASE_BUCKET': 'jeelive-jeelive-ai'}, 'JeeLive ka bucket'),
         ('nothing set', {}, None))


async def card(base, email, pw):
    async with httpx.AsyncClient(base_url=base, timeout=90) as c:
        r = await c.post('/api/auth/login', json={'email': email, 'password': pw})
        if r.status_code != 200:
            return r.status_code, None, ''
        jar = '; '.join(f'{k}={v}' for k, v in r.cookies.items())   # the session cookie is Secure: sent by hand over this local http
        h = await c.get('/api/admin/storage/health', params={'fresh': 'true'}, headers={'cookie': jar})
        if h.status_code != 200:
            print('health answered', h.status_code, h.text[:300], flush=True)
        return r.status_code, h.json().get('data'), h.text


async def main():
    db = AsyncIOMotorClient(F.ENV['MONGO_URL'])[F.DB_NAME]
    assert F.DB_NAME.startswith('tejas_isolated_') and F.DB_NAME != F.ENV.get('DB_NAME')
    email, pw = f'qa114-own-{uuid.uuid4().hex[:6]}@example.com', 'Qa114-' + secrets.token_urlsafe(12)
    base_env = dict(F.ENV)
    try:
        for label, extra, word in [c for c in CASES if not ONLY or c[0] == ONLY]:
            F.ENV = {**base_env, **extra}
            try:
                proc, base, _ = F.boot('neet', email, pw)
            except RuntimeError as e:
                F.check(f'Q-130 NeetLive starts with {label}', False, str(e)[-300:])
                continue
            try:
                st, d, text = await card(base, email, pw)
                reasons = ' '.join((d or {}).get('reasons') or [])
                F.check(f'Q-130 NeetLive real server starts with {label} (owner sign-in {st})', st == 200 and d is not None, st)
                F.check(f'JRN-650 {label}: Emergent storage, the card names it', d and d['mode'] in ('emergent', 'unknown', 'down') and d['supabase']['configured'] is False
                        and (word is None or (word in reasons and word in d['supabase']['error'])), (d or {}).get('mode'), )
                F.check(f'Q-129 {label}: the key value is not in the Storage card', KEY not in text)
            finally:
                F.stop(proc)
        # REQ-785 JeeLive: the start check is unchanged (Supabase set without a bucket is refused)
        F.ENV = {**base_env, 'SUPABASE_URL': NOWHERE, 'SUPABASE_SECRET_KEY': KEY}
        try:
            proc, base, _ = F.boot('jee', email, pw)
            F.stop(proc)
            F.check('REQ-785 JeeLive: Supabase set without a bucket is still refused at start', False, 'started')
        except RuntimeError as e:
            F.check('REQ-785 JeeLive: Supabase set without a bucket is still refused at start (unchanged)', 'SUPABASE_BUCKET is missing' in str(e), str(e)[-200:])
            F.check('Q-129 JeeLive refusal line carries no key value', KEY not in str(e))
    finally:
        await db.client.drop_database(F.DB_NAME)
        print('dropped', F.DB_NAME, flush=True)
        bad = [r for r in F.RESULTS if not r[1]]
        print(f'TOTAL {len(F.RESULTS)} PASS {len(F.RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(main())
