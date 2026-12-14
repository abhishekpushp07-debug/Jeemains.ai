"""SEO Phase 1 · pocket 9 (7 Dec 2026): IndexNow. Once an hour (.emergent/crons.yml 'seo-indexnow') the live server reads its own
sitemap (INDEXNOW_SITE_URL + /sitemap.xml) and tells IndexNow (Bing and the other IndexNow engines) only the addresses that are new or changed since
its last send, so a publish reaches them within the hour. The preview never sends. Google does not use IndexNow; it reads the sitemap.
The key is configuration INDEXNOW_KEY (public by design); its file is frontend/public/<INDEXNOW_KEY>.txt. Writes only tejas_site_flags 'indexnow' (what was sent, when, the answer)."""
import logging
import os
import re
import secrets
from html import unescape
from urllib.parse import urlsplit

import httpx
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request
from pymongo.errors import DuplicateKeyError

from .auth import owner
from .db import audit, db, now

router = APIRouter(prefix='/api', tags=['SEO IndexNow'])
ENDPOINT = 'https://api.indexnow.org/IndexNow'
LOC = re.compile(r'<loc>([^<]+)</loc>\s*(?:<lastmod>([^<]*)</lastmod>)?')
CONTRACTS = {'seo_indexnow.cron_indexnow': ('cron_secret_dependency', 'batch', 'indexnow_new_addresses_once'),
             'seo_indexnow.indexnow_state': ('owner_only_indexnow_state', 'normal', 'read'),
             'seo_indexnow.send_now': ('owner_only_indexnow_send', 'control', 'indexnow_new_addresses_once_audited'),
             'seo_indexnow.key_file': ('public_indexnow_key_only_when_set', 'normal', 'read')}
flags = db.tejas_site_flags


def site():
    """The address IndexNow is told about: INDEXNOW_SITE_URL, else the LOCAL site_url (root decision A); empty = IndexNow off."""
    from .exam_site import SITE
    return (os.environ.get('INDEXNOW_SITE_URL', '').strip() or SITE.get('site_url') or '').rstrip('/')


PREVIEW_HOSTS = ('.preview.emergentagent.com', '.preview.emergentcf.cloud', 'localhost', '127.0.0.1')


def is_preview(*hosts):
    """Phase 89: any preview / pod host among this server's own addresses (FRONTEND_URL, the request's host) = preview."""
    own = [urlsplit(os.environ.get('FRONTEND_URL', '')).hostname or ''] + [h for h in hosts if h]
    return any(h.split(':')[0].lower().endswith(PREVIEW_HOSTS) or h.split(':')[0].lower() in PREVIEW_HOSTS for h in own)


def live(came_in_on=None):
    """Fail closed (Phase 89, root): sends only when (1) this is not the preview, (2) the address told about is the site's own site_url host
    (neetlive.ai on NeetLive) and (3) the host the request actually came in on (else FRONTEND_URL's host) is that host.
    Before the domain serves, every request comes in on the deployment host, so nothing is sent. The key is checked in send()."""
    from .exam_site import SITE
    home = (urlsplit(SITE.get('site_url') or '').hostname or '').lower()
    want = (urlsplit(site()).hostname or '').lower()
    host = (came_in_on or urlsplit(os.environ.get('FRONTEND_URL', '')).hostname or '').split(':')[0].lower()
    if is_preview(came_in_on) or not want or want != home:
        return False
    return host in (want, 'www.' + want)


async def _note(status, **more):
    await flags.update_one({'_id': 'indexnow'}, {'$set': {'status': status, 'at': now(), **more}}, upsert=True)
    return {'status': status, **more}


async def send(by='cron', came_in_on=None):
    """Tell IndexNow the live sitemap's new or changed addresses; remember them only once IndexNow accepted them."""
    KEY = os.environ.get('INDEXNOW_KEY', '').strip()
    if not live(came_in_on) or not KEY:
        logging.getLogger(__name__).warning('IndexNow skipped: preview, INDEXNOW_SITE_URL or INDEXNOW_KEY not set; nothing sent.')
        return {'status': 'Preview: kuch nahi bheja (sirf live site bhejti hai).', 'last_sent': 0, 'skipped': True}
    SITE = site()
    HOST = urlsplit(SITE).hostname
    try:
        async with httpx.AsyncClient(timeout=30, follow_redirects=False) as c:
            k = await c.get(f'{SITE}/{KEY}.txt')   # Phase 89: the build writes the key file only while the key is set; no file = no send
            if k.status_code != 200 or k.text.strip() != KEY:
                return await _note(f'Key file nahi mila ({SITE}/{KEY}.txt). Agle deploy ke baad phir.', last_sent=0)
            r = await c.get(SITE + '/sitemap.xml')
            if r.status_code != 200:
                return await _note(f'Sitemap nahi mila ({r.status_code}). Agli baar phir.', last_sent=0)
            locs = {unescape(u).strip(): (m or '').strip() for u, m in LOC.findall(r.text) if unescape(u).startswith(SITE + '/')}
            doc = await flags.find_one({'_id': 'indexnow'}, {'sent': 1}) or {}
            have = set(doc.get('sent') or [])
            fresh = [u for u, m in locs.items() if f'{u}|{m}' not in have]
            for i in range(0, len(fresh), 10000):
                a = await c.post(ENDPOINT, json={'host': HOST, 'key': KEY, 'keyLocation': f'{SITE}/{KEY}.txt', 'urlList': fresh[i:i + 10000]},
                                 headers={'Content-Type': 'application/json; charset=utf-8'})
                if a.status_code not in (200, 202):
                    return await _note(f'IndexNow ne mana kiya ({a.status_code}). Agli baar phir.', last_sent=0)
    except httpx.HTTPError as e:
        return await _note(f'Network: {type(e).__name__}. Agli baar phir.', last_sent=0)
    return await _note('Theek: IndexNow ko bata diya.' if fresh else 'Theek: koi naya page nahi tha.', last_sent=len(fresh), total=len(locs),
                       sent=[f'{u}|{m}' for u, m in locs.items()], by=by)


@router.post('/cron/indexnow')
async def cron_indexnow(request: Request, bg: BackgroundTasks):
    # Cron endpoints must ack 2xx immediately; enqueue/background the actual work.
    expected = os.environ.get('WEBHOOK_CRON_SECRET', '')
    if not expected or not secrets.compare_digest(request.headers.get('authorization', ''), 'Bearer ' + expected):
        raise HTTPException(401, 'Unauthorized')
    try:
        body = await request.json()
        rid = request.headers.get('x-webhook-id') or (body.get('run_id') if isinstance(body, dict) else None)
        if not isinstance(body, dict) or body.get('event') != 'schedule.triggered' or not isinstance(rid, str) or not 1 <= len(rid) <= 200:
            raise ValueError()
    except Exception:
        raise HTTPException(400, 'Invalid schedule envelope')
    try:
        await db.tejas_cron_receipts.insert_one({'_id': 'indexnow:' + rid, 'at': now()})
    except DuplicateKeyError:
        return {'accepted': True, 'duplicate': True}
    bg.add_task(cron_send, rid, request.url.hostname)
    return {'accepted': True}


async def cron_send(rid, came_in_on=None):
    """The cron's send; its receipt keeps what came of it (skipped / sent / failed) for the Machine screen and Final check."""
    r = await send(came_in_on=came_in_on)
    result = 'skipped' if r.get('skipped') else 'sent' if r['status'].startswith('Theek') else 'failed'
    await db.tejas_cron_receipts.update_one({'_id': 'indexnow:' + rid}, {'$set': {'result': result, 'status': r['status'], 'done_at': now()}})


@router.get('/admin/seo/indexnow')
async def indexnow_state(request: Request, u=Depends(owner)):
    d = await flags.find_one({'_id': 'indexnow'}, {'_id': 0, 'sent': 0}) or {}
    return {'live': live(request.url.hostname), 'at': d.get('at'), 'status': d.get('status') or 'Abhi tak nahi chala.', 'last_sent': d.get('last_sent', 0),
            'total': d.get('total', 0), 'by': d.get('by')}


@router.post('/admin/seo/indexnow')
async def send_now(request: Request, u=Depends(owner)):
    r = await send('owner', request.url.hostname)
    await audit(u['id'], 'IndexNow send', 'indexnow', r['status'])
    return {'status': r['status'], 'last_sent': r.get('last_sent', 0), **({'refused': 'preview never sends', 'sent': False} if r.get('skipped') else {})}


@router.get('/public/indexnow-key')
async def key_file():
    """Phase 89: the IndexNow key for the build (scripts/prerender.js writes build/<key>.txt, the file IndexNow reads at the site's root).
    The key is public by design; 404 while INDEXNOW_KEY is unset, so no key file exists then."""
    from fastapi.responses import JSONResponse
    KEY = os.environ.get('INDEXNOW_KEY', '').strip()
    if not re.fullmatch(r'[A-Za-z0-9-]{8,128}', KEY):
        raise HTTPException(404, 'Not found')
    return JSONResponse({'key': KEY, 'file': f'/{KEY}.txt'}, headers={'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex'})
