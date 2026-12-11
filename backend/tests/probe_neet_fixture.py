import os, json, requests
BASE = open('/app/frontend/.env').read().split('REACT_APP_BACKEND_URL=')[1].split()[0].rstrip('/')
s = requests.Session()
r = s.post(f"{BASE}/api/auth/phone", json={"phone": "6000000933", "pin": "4821"})
print(r.status_code, json.dumps(r.json())[:600])
r = s.get(f"{BASE}/api/exam-navigation/neet-ug/catalogue", params={"kind": "mocks"})
print(r.status_code, json.dumps(r.json())[:2500])
r = s.get(f"{BASE}/api/attempts")
items=r.json()['data']['items']; print([ (i['id'],i['set_id'],i['status']) for i in items[:5]])
a = s.get(f"{BASE}/api/attempts/{items[0]['id']}").json()['data']
print([q['id'] for q in a['questions'][:3]], a['questions'][0]['options'], a['questions'][0]['number'], a['questions'][0]['section'])
