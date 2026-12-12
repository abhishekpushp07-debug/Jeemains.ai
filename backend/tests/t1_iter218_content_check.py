# T1 iteration 218: release JSON content checks: singular/plural twins on lettered cards, glued labels, RTL/Hebrew credits, M ath K night, wm-df15bb32a2583e author.
import json, re
d = json.load(open('/app/backend/wc_cards_sourced.json'))
RTL = re.compile(r'[\u0590-\u05FF\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]')
LAT = re.compile(r'[A-Za-z]')
def plural_twin(opts):
    low = [o.strip().lower() for o in opts]; out = []
    for a in low:
        for b in low:
            if a == b: continue
            if b in (a + 's', a + 'es') or (a.endswith('um') and b == a[:-2] + 'a') or (a.endswith('on') and b == a[:-2] + 'a') or (a.endswith('us') and b == a[:-2] + 'i') or (a.endswith('y') and b == a[:-1] + 'ies') or (a.endswith('is') and b == a[:-2] + 'es'):
                out.append((a, b))
    return out
att = {a['card']: a for a in d['attach']}
lettered = [c for c in d['cards'] if c['id'] in att or c.get('diagram')]
twins = [(c['id'], plural_twin(c['options'])) for c in d['cards'] if plural_twin(c['options'])]
twins_att = [t for t in twins if t[0] in att]
print('cards', len(d['cards']), 'attached', len(att))
print('plural twins (all cards):', len(twins), twins[:10])
print('plural twins on picture cards:', len(twins_att), twins_att[:10])
for bad in ('Xylem phloem', 'Cuticle upper epidermis', 'Free fern', 'Archegonia', 'Archegonium'):
    hits = [c['id'] for c in d['cards'] if any(o.strip().lower() == bad.lower() for o in c['options'])]
    print(f'option {bad!r}:', len(hits), hits[:5])
raw = json.dumps(d, ensure_ascii=False)
print("raw 'M ath K night':", raw.count('M ath K night'), "| 'MathKnight':", raw.count('MathKnight'))
creds = [(p['id'], p.get('credit', '')) for p in d['pictures']] + [(a['diagram']['picture']['id'], a['diagram'].get('credit', '')) for a in d['attach']]
mixed = sorted({(i, c) for i, c in creds if RTL.search(c) and LAT.search(c.split('·')[0])})
rtl = sorted({(i, c) for i, c in creds if RTL.search(c)})
print('credits with RTL script:', len(rtl), rtl[:6])
print('credits with RTL beside Latin in author:', len(mixed), mixed[:6])
print('wm-df15bb32a2583e credits:', sorted({c for i, c in creds if i == 'wm-df15bb32a2583e'}))
# glued two-part labels on picture cards (two known part words in one option)
PARTS = {'xylem','phloem','cuticle','epidermis','cortex','pith','stoma','mesophyll','endodermis','pericycle','cambium','sepal','petal','stamen','carpel','anther','ovary','ovule'}
glued = sorted({(c['id'], o) for c in d['cards'] if c['id'] in att for o in c['options'] if len([w for w in o.lower().split() if w in PARTS]) >= 2 and ' and ' not in o.lower()})
print('possible glued labels on picture cards:', len(glued), glued[:12])
