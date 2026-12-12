"""TEST-ONLY stand-in Witcircle server for the inbound relays (Phase 84), as an httpx transport inside the test process.
It checks every request's signature with its own HMAC (contract text in WITCIRCLE_INBOUND_V1.md), captures it, and answers from
TEST data in a chosen mode: ok, leaky (a phone, another student's name, a JEE row), hang, 5xx, garbage, badsig (401)."""
import asyncio
import hashlib
import hmac
import json
from urllib.parse import urlencode

import httpx

TOPPER = {'student_name': 'Riya Verma (TEST other student)', 'phone': '9876543210', 'score': 701}
REPLIES = {
    'rank/meta': {'exam': 'neet-ug', 'year': 2027, 'max': 720, 'categories': ['General', 'OBC', 'SC', 'ST', 'EWS'], 'states': ['Bihar', 'Delhi', 'Maharashtra']},
    'rank/predict': {'exam': 'neet-ug', 'rank': {'low': 4100, 'expected': 4800, 'high': 5600}, 'note': 'TEST rank band',
                     'colleges': [{'name': 'AIIMS Patna (TEST)', 'state': 'Bihar', 'quota': 'AIQ', 'course': 'MBBS', 'closing_rank': 5200, 'chance': 'good'},
                                  {'name': 'Maulana Azad Medical College (TEST)', 'state': 'Delhi', 'quota': 'AIQ', 'course': 'MBBS', 'closing_rank': 120, 'chance': 'low'}]},
    'dream': {'exam': 'neet-ug', 'meter': {'score': 612, 'max': 720, 'mocks': 3}, 'dreams': [{'college': 'AIIMS Patna (TEST)', 'needed': 640}]},
    'mission': {'exam': 'neet-ug', 'counts': {'shared': 4, 'joined': 2, 'playing': 1}},
    'rapid-fire': {'exam': 'neet-ug', 'title': 'Rapid Fire', 'play_url': 'https://witcircle.test/play/neet?code=TEST', 'live_players': 12},
}
LEAKS = {'rank/predict': {'topper': TOPPER, 'nearby': {'name': 'Riya Verma (TEST other student)', 'state': 'Bihar'}, 'contact': 9876543210, 'colleges+': [{'exam': 'jee-main', 'name': 'IIT Bombay (JEE row)', 'state': 'Maharashtra', 'quota': 'JoSAA', 'closing_rank': 66}]},
         'dream': {'friends': [TOPPER], 'contact': 'call 9876543210', 'meter+': {'phone_no': 9876543210, 'student_name': 'Riya Verma (TEST other student)'}}, 'mission': {'leaderboard': [TOPPER]}}


class StandIn:
    def __init__(self, key):
        self.key, self.mode, self.seen, self.bad_sig = key, 'ok', [], 0

    def check(self, req):
        h = req.headers
        q = urlencode(sorted(httpx.QueryParams(req.url.query).multi_items()))
        text = f"{h.get('x-feed-timestamp')}\n{h.get('x-feed-nonce')}\n{req.method}\n{req.url.path}\n{q}"
        if req.method != 'GET':
            text += '\n' + hashlib.sha256(req.content).hexdigest()
        return hmac.compare_digest(hmac.new(self.key.encode(), text.encode(), hashlib.sha256).hexdigest(), h.get('x-feed-signature', ''))

    async def handle(self, req):
        door = req.url.path.split('/neet-ug/', 1)[-1]
        self.seen.append({'method': req.method, 'path': req.url.path, 'query': str(req.url.query, 'ascii') if isinstance(req.url.query, bytes) else str(req.url.query),
                          'headers': dict(req.headers), 'body': req.content.decode(errors='replace')})
        if not self.check(req):
            self.bad_sig += 1
            return httpx.Response(401, json={'error': 'bad signature'})
        if self.mode == 'hang':
            await asyncio.sleep(10)
        if self.mode == '5xx':
            return httpx.Response(502, text='upstream down')
        if self.mode == 'garbage':
            return httpx.Response(200, content=b'{"rank": [oops', headers={'content-type': 'application/json'})
        if self.mode == 'badsig':
            return httpx.Response(401, json={'error': 'signature rejected'})
        body = json.loads(json.dumps(REPLIES[door]))
        if self.mode == 'leaky' and door in LEAKS:
            for k, v in LEAKS[door].items():
                if k.endswith('+') and isinstance(v, dict):
                    body[k[:-1]].update(v)
                elif k.endswith('+'):
                    body[k[:-1]] = body[k[:-1]] + v
                else:
                    body[k] = v
        return httpx.Response(200, json=body)

    def transport(self):
        return httpx.MockTransport(self.handle)
