"""iter183: read-only — question 71 (and 46) of the Wing Fire Mock 1 attempt as the website sends it (GET only)."""
import json, httpx
S = json.load(open('/tmp/sc_attempt_9000004281.json'))
a = httpx.get('http://localhost:8001/api/jl/attempts/' + S['attempt'], headers={'X-JL-Sid': S['sid']}, timeout=40).json()['data']
for q in a['questions']:
    if q['number'] in (71, 46, 1):
        print(q['number'], q.get('type'), q.get('render_mode'), 'acc:', (q.get('accessible_text') or '')[:300])
        print('   pieces:', [(p.get('part'), p.get('w'), p.get('h')) for p in (q.get('pieces') or [])], 'typed_options:', bool(q.get('typed_options')))
