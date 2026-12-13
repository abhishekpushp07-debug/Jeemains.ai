"""Phase 99 E (REQ-564): the Witcircle sandbox. A request signed with WITCIRCLE_SANDBOX_KEY and marked `X-Feed-Sandbox: 1` reads only
the frozen TEST data set in assets/witcircle/sandbox_v1.json (made by tests/witcircle_sandbox_make99.py from a disposable TEST DB with the real
feed builder, so its shapes are the real v1 shapes). This module never reads the database, so a sandbox key can never see real content.
Unset key (preview) → the sandbox doors are off like the feed. Its cursor is the position in the frozen list."""
import json
from pathlib import Path

from fastapi.responses import JSONResponse

FILE = Path(__file__).resolve().parent.parent / 'assets' / 'witcircle' / 'sandbox_v1.json'
NO_STORE = {'Cache-Control': 'no-store'}
_data = {}


def asked(request):
    return request.headers.get('x-feed-sandbox') == '1'


def data():
    if 'v' not in _data:
        _data['v'] = json.loads(FILE.read_text())
    return _data['v']


def index():
    d = data()
    return {'version': d['version'], 'exam': d['exam'], 'feeds': list(d['feeds']), 'sandbox': True, 'pictures': None}


def page(feed, cursor, limit, version):
    d = data()
    if feed not in d['feeds']:
        return JSONResponse({'error': 'no_such_feed', 'feeds': list(d['feeds']), 'sandbox': True}, status_code=404, headers=NO_STORE)
    rows = d['feeds'][feed]
    items = rows[cursor:cursor + limit]
    nxt = cursor + len(items)
    return JSONResponse({'version': version, 'exam': d['exam'], 'feed': feed, 'cursor_in': str(cursor), 'cursor': str(nxt), 'more': nxt < len(rows),
                         'count': len(items), 'items': items, 'sandbox': True}, headers=NO_STORE)
