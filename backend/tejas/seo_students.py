"""SEO Phase 1 · pocket 10 (7 Dec 2026): Super Admin "Search se students" card. Reads only what sign-up already saves on each student
(signup_source: the site that sent them and the first page they opened, tejas/phone.py signup_origin); no new tracking. Students only
(staff, TEST_ and CEO_EXCLUDE_PHONES left out, ceo.left_out). Counts only, never names or numbers. A browser may hide where it came
from, so search numbers are a floor."""
import re
from collections import Counter
from datetime import timedelta

from fastapi import APIRouter, Depends, Query

from .auth import owner
from .ceo import day_of, left_out, profiles, start_of
from .db import now

router = APIRouter(prefix='/api', tags=['SEO search students'])
CONTRACTS = {'seo_students.search_students': ('owner_only_search_students_counts', 'normal', 'read')}
ENGINES = [('Google', re.compile(r'^(www\.)?google\.[a-z]{2,3}(\.[a-z]{2})?$|googlequicksearchbox')), ('Bing', re.compile(r'(^|\.)bing\.com$')),
           ('DuckDuckGo', re.compile(r'(^|\.)duckduckgo\.com$')), ('Yahoo', re.compile(r'(^|\.)search\.yahoo\.[a-z]{2,3}(\.[a-z]{2})?$')),
           ('Other search', re.compile(r'^(www\.)?(yandex\.[a-z]{2,3}|ecosia\.org|baidu\.com|search\.brave\.com|startpage\.com|qwant\.com)$'))]
# Phase 87 pocket T: NeetLive's year-only pages count the same way (/neet-ug/pyq/2024/q7, /neet-ug/pyq/2024, /neet-ug/pyq)
KINDS = [('PYQ question', re.compile(r'^/jee-main/pyq/20\d\d-[a-z0-9-]+/q\d+$|^/neet-ug/pyq/(19|20)\d\d/q\d+$')),
         ('PYQ paper', re.compile(r'^/jee-main/pyq/20\d\d-[a-z0-9-]+$|^/neet-ug/pyq/(19|20)\d\d$')),
         ('PYQ list', re.compile(r'^/jee-main/pyq(/20\d\d)?$|^/neet-ug/pyq$')), ('PYQ chapter', re.compile(r'^/jee-main/pyq/(physics|chemistry|mathematics)(/[a-z0-9-]+)?$')),
         ('Guide', re.compile(r'^/guides(/|$)')), ('Home', re.compile(r'^/$'))]


def engine(host):
    return next((name for name, rx in ENGINES if host and rx.search(host.lower())), None)


def kind(path):
    path = path[:-1] if path and len(path) > 1 and path.endswith('/') else path
    return next((name for name, rx in KINDS if path and rx.match(path)), 'Other pages' if path else 'Unknown')


@router.get('/admin/seo/search-students')
async def search_students(days: int = Query(30, ge=1, le=365), u=Depends(owner)):
    start = start_of(day_of(now()) - timedelta(days=days - 1))
    match = {'id': {'$nin': (await left_out())['students']}, 'created_at': {'$gte': start}}
    total, engines, kinds, pages = 0, Counter(), Counter(), Counter()
    async for p in profiles.find(match, {'_id': 0, 'signup_source': 1}):
        total += 1
        s = p.get('signup_source') or {}
        e = engine(s.get('referrer'))
        if e:
            engines[e] += 1
            kinds[kind(s.get('landing'))] += 1
            if s.get('landing'):
                pages[s['landing']] += 1
    found = sum(engines.values())
    return {'days': days, 'signups': total, 'from_search': found, 'share': round(100 * found / total) if total else 0,
            'engines': [{'name': n, 'count': c} for n, c in engines.most_common()],
            'landings': [{'name': n, 'count': c} for n, c in kinds.most_common()],
            'top_pages': [{'path': n, 'count': c} for n, c in pages.most_common(5)]}
