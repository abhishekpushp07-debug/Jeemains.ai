# Phase 15 probe: can a player who already finished all cards still forfeit (via the X on "Waiting for … to finish")?
import os, time, uuid, requests
from dotenv import load_dotenv
from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
load_dotenv('/app/frontend/.env')
B = os.environ['EXPO_PUBLIC_BACKEND_URL'].rstrip('/') + '/api'
PICKS = [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}]


def tok(ph, pin):
    return {'Authorization': 'Bearer ' + requests.post(f'{B}/account/signin', json={'phone': ph, 'pin': pin}).json()['token']}


h5, h6 = tok(T.phone(5), T.pin(5)), tok(T.phone(6), T.pin(6))
body = lambda: {"exam": "JEE", "picks": PICKS, "mode": "random", "count": 30, "request_id": str(uuid.uuid4())}
a = requests.post(f'{B}/rf/duels', json=body(), headers=h5).json()
b = requests.post(f'{B}/rf/duels', json=body(), headers=h6).json()
print('paired', a['id'] == b['id'], a['id'], b.get('status'))
did = b['id']
d = requests.get(f'{B}/rf/duels/{did}', headers=h5).json()
time.sleep(max(0, d['start_at'] - time.time()) + 0.8 if d.get('start_at') else 6)
for i in range(30):
    r = requests.post(f'{B}/rf/duels/{did}/answer', json={"index": i, "choice": 0, "outcome": "answer"}, headers=h5)
    print('t5 answer', i, r.status_code, r.json().get('outcome'))
print('forfeit after done', requests.post(f'{B}/rf/duels/{did}/forfeit', json={}, headers=h5).status_code)
for i in range(30):
    requests.post(f'{B}/rf/duels/{did}/answer', json={"index": i, "outcome": "skipped"}, headers=h6)
time.sleep(1)
d = requests.get(f'{B}/rf/duels/{did}', headers=h5).json()
print('status', d['status'], 'winner', d.get('winner'), 'you_won', d.get('you_won'), [(p['name'], p['score'], p.get('forfeit')) for p in d['players']])
