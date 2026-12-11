# Phase 15 test-data check: test-4/5/6/1 are all friends and nobody is blocked (read-only).
import os, json, requests
from dotenv import load_dotenv
from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
load_dotenv('/app/frontend/.env')
B = os.environ['EXPO_PUBLIC_BACKEND_URL'].rstrip('/') + '/api'
ACC = {'test-4': (T.phone(4), T.pin(4)), 'test-5': (T.phone(5), T.pin(5)), 'test-6': (T.phone(6), T.pin(6)), 'test-1': (T.phone(1), T.pin(1))}
for k, (ph, pin) in ACC.items():
    r = requests.post(f'{B}/account/signin', json={'phone': ph, 'pin': pin})
    tok = r.json()['token']
    f = requests.get(f'{B}/rf/friends', headers={'Authorization': f'Bearer {tok}'})
    print(k, f.status_code, json.dumps(f.json())[:900])
