"""TEST-ONLY tooling (NeetLive Phase 17, REQ-176 / JRN-157): rendered text of every Super Admin tab and Matched tab, before vs after.
python3 scripts/neetlive/p17_text.py <before.json> <after.json>  -> per view: same / differs (with the first differing lines). Exit 1 on any difference.
Numbers that tick (clock times, "x min ago", counters of live machine data) are masked the same way on both sides before comparing."""
import difflib, json, re, sys

MASK = [(re.compile(r'\b\d{1,2}:\d{2}(:\d{2})?\s*(AM|PM|am|pm)?'), '<time>'), (re.compile(r'\b\d+(\.\d+)?\s*(s|sec|min|mins|minutes|hours?|hrs?|days?|ms)\b( ago)?'), '<age>'),
        (re.compile(r'\b\d{1,2} (Dec|Jan|Nov)[a-z]* \d{4}\b'), '<date>'), (re.compile(r'tejas_isolated_\w+'), '<db>'),
        (re.compile(r'\+91\d{10}'), '<test phone>'), (re.compile(r'\b(ruka|chal raha)\b'), '<worker state>')]


def clean(t):
    for rx, rep in MASK:
        t = rx.sub(rep, t)
    return [l.strip() for l in t.splitlines() if l.strip()]


def main():
    a = json.load(open(sys.argv[1]))['boxes']; b = json.load(open(sys.argv[2]))['boxes']
    for extra in sys.argv[3:]:  # re-captures of single tabs replace their first capture
        b.update(json.load(open(extra))['boxes'])
    diff, subs = {}, []
    for k in sorted(a):
        if k not in b:
            diff[k] = ['missing after']; continue
        ta = a[k].get('text') or ''
        if 'security verification' in ta:  # a bot-check page was captured, not the tab: the other theme's capture of the same tab stands in (theme never changes text)
            other = k.replace('__dark__', '__light__') if '__dark__' in k else k.replace('__light__', '__dark__')
            ta = a[other].get('text') or ''; subs.append(k)
        x, y = clean(ta), clean(b[k].get('text') or '')
        if x != y:
            diff[k] = [l for l in difflib.unified_diff(x, y, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')][:6]
    print('views', len(a), 'text identical', len(a) - len(diff), 'differ', len(diff), 'bot-check stand-ins', len(subs))
    for k, d in list(diff.items())[:12]:
        print(' ', k, d)
    return 1 if diff else 0


sys.exit(main())
