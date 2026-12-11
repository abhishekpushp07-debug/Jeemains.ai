# Cleanup helper: python tests/p43_cleanup_students.py <phone10>[:id] ...  (TEST students only: sign in -> delete with PIN -> owner purge)
import os, sys, requests
BASE = os.environ['REACT_APP_BACKEND_URL'].rstrip('/') + '/api'
PIN = os.environ.get('P43_PIN', '4821')
o = requests.Session()
assert o.post(f'{BASE}/auth/login', json={'email': os.environ['ADMIN_EMAIL'], 'password': os.environ['ADMIN_PASSWORD']}).status_code == 200
for arg in sys.argv[1:]:
    ph, _, uid = arg.partition(':')
    if ph:
        s = requests.Session()
        r = s.post(f'{BASE}/auth/phone', json={'phone': ph, 'pin': PIN})
        print('signin', ph, r.status_code)
        if r.status_code == 200:
            uid = s.get(f'{BASE}/auth/me').json()['data']['id']
            print('delete', s.post(f'{BASE}/me/account/delete', json={'pin': PIN}).status_code)
    r = o.post(f'{BASE}/admin/students/{uid}/purge')
    print('purge', uid, r.status_code, r.text[:100])
