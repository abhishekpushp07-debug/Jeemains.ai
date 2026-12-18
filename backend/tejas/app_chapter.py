"""Phase 108 D (NeetLive flag `app_chapters`): the Witcircle app's chapter words beside NeetLive's official NMC chapter names.
Additive only: wherever a student answer names an official chapter, `app_chapter` ('Physics|Kinematics') and `app_chapters` (the list)
are added next to it. The official name itself is never changed. Source: assets/exams/chapter_crosswalk_v1.json."""
import json
import re
from pathlib import Path

from .chapter_name import plain

FILE = Path(__file__).resolve().parent.parent / 'assets' / 'exams' / 'chapter_crosswalk_v1.json'
KEYS = ('chapter', 'topic', 'chapter_title', 'name', 'title')
PATHS = re.compile(r'^/api/(attempts/[^/]+(/results|/solution(/[^/]+)?|/solutions/[^/]+|/analysis(/questions)?)?|sets/[^/]+/start|my/chapters|(my/)?chapter-exams)$')
_index = None


def index():
    global _index
    if _index is None:
        rows = json.loads(FILE.read_text())['chapters']
        _index = {plain(r['chapter']).casefold(): r for r in rows if r.get('app_chapter') or r.get('rules')}
    return _index


def on():
    from .exam_site import SITE
    return bool(SITE.get('app_chapters'))


def _row(value):
    return index().get(plain(value).casefold()) if isinstance(value, str) and value else None


def _by_rule(row, obj, sub):
    """Phase 109 (REQ-711): Experimental Skills per question (app team table): subject Chemistry, a lone topic rule (Measuring instruments) or a keyword; else null."""
    rules = row['rules']
    lone = {t for t in (r.get('topic') for r in rules) if t and sum(x.get('topic') == t for x in rules) == 1}
    hay = ' '.join(str(obj.get(k) or '') for k in ('subtopic', 'concept', 'text', 'accessible_text')).casefold()
    for r in rules:
        if (r.get('subject') and obj.get('subject') == r['subject']) or (isinstance(sub, str) and r.get('topic') in lone and sub.casefold() == r['topic'].casefold()) \
                or any(re.search(r'\b' + re.escape(k), hay) for k in r['keywords']):
            return r['app_chapter'], [r['app_chapter']]
    return None, []


def add(obj):
    """Adds the two fields in place wherever a dict names an official chapter; True if anything was added."""
    added = False
    if isinstance(obj, list):
        for x in obj:
            added = add(x) or added
    elif isinstance(obj, dict):
        for v in list(obj.values()):
            if isinstance(v, (dict, list)):
                added = add(v) or added
        if 'app_chapter' not in obj:
            for k in KEYS:
                row = _row(obj.get(k))
                if row:
                    sub = obj.get('topic') if k == 'chapter' else obj.get('subtopic') if k == 'topic' else None
                    if row.get('rules'):
                        obj['app_chapter'], obj['app_chapters'] = _by_rule(row, obj, sub)
                    else:
                        obj['app_chapter'] = row['topics'].get(sub, row['app_chapter']) if isinstance(sub, str) else row['app_chapter']
                        obj['app_chapters'] = list(row['app_chapters'])
                    added = True
                    break
    return added


class AppChapterFields:
    """Pure ASGI: on the named student answers only, JSON 200s get the two fields; every other byte stays as served."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http' or scope['method'] not in ('GET', 'POST') or not PATHS.match(scope['path']) or not on():
            return await self.app(scope, receive, send)
        start, parts = None, []

        async def hold(message):
            nonlocal start
            if message['type'] == 'http.response.start':
                start = message
                return
            parts.append(message.get('body', b''))
            if message.get('more_body'):
                return
            body = b''.join(parts)
            headers = dict((k.lower(), v) for k, v in start.get('headers', []))
            if start['status'] == 200 and headers.get(b'content-type', b'').startswith(b'application/json') and b'content-encoding' not in headers:
                try:
                    data = json.loads(body)
                    if add(data):
                        body = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(',', ':')).encode()
                except ValueError:
                    pass
            start['headers'] = [(k, str(len(body)).encode() if k.lower() == b'content-length' else v) for k, v in start.get('headers', [])]
            await send(start)
            await send({'type': 'http.response.body', 'body': body})

        await self.app(scope, receive, hold)
