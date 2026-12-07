"""TEST-ONLY (T1, Dec 2026): checks a production-like build (copy) for the JEE Main PYQ Google pages.
Run: python tests/t1_seo_pyq_build_check.py /root/p2/rffe/build /app/frontend/public"""
import glob, html, json, os, re, sys

B, PUB = sys.argv[1], sys.argv[2]
ok = fail = 0


def check(name, cond, info=''):
    global ok, fail
    ok, fail = (ok + 1, fail) if cond else (ok, fail + 1)
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else f'  -> {str(info)[:300]}'))


def rd(p):
    return open(os.path.join(B, p), encoding='utf8').read()


P = 'jee-main/pyq/2025-jan-22-shift-1'
for f in ['jee-main/pyq/2025.html', 'jee-main/pyq/2025/index.html', P + '.html', P + '/index.html']:
    check('exists ' + f, os.path.isfile(os.path.join(B, f)))
qs = sorted(glob.glob(os.path.join(B, P, 'q*.html')))
check('question pages written (x.html)', len(qs) == 7, qs)
for q in qs:
    check('also x/index.html for ' + os.path.basename(q), os.path.isfile(q[:-5] + '/index.html'))
    check('x.html == x/index.html ' + os.path.basename(q), open(q).read() == open(q[:-5] + '/index.html').read())

sm = rd('sitemap.xml')
locs = re.findall(r'<loc>([^<]+)</loc>', sm)
check('sitemap: 26 urls (23 + the Maths subject and Chapter A pages of pocket 7 + /how-we-check of pocket 8)', len(locs) == 26, len(locs))
check('sitemap: unique urls', len(set(locs)) == len(locs))
check('sitemap: has year, paper, questions', 'https://jeelive.ai/jee-main/pyq/2025' in locs and f'https://jeelive.ai/{P}' in locs and f'https://jeelive.ai/{P}/q1' in locs)
orig = [l for l in locs if '/jee-main/pyq/' not in l]
check('sitemap: 15 original urls (14 + /how-we-check)', len(orig) == 15, orig)
check('sitemap: no private urls', not any(x in sm for x in ('login', 'super-admin', 'studio', 'signup')))

check('katex css copied', os.path.isfile(os.path.join(B, 'katex/katex.min.css')))
w = glob.glob(os.path.join(B, 'katex/fonts/*.woff2'))
check('katex woff2 fonts copied', len(w) >= 15, len(w))
css = rd('katex/katex.min.css')
missing = [f for f in set(re.findall(r'url\(fonts/([^)]+\.woff2)\)', css)) if not os.path.isfile(os.path.join(B, 'katex/fonts', f))]
check('every woff2 referenced by katex.min.css exists', not missing, missing)
check('assetlinks byte-identical', open(os.path.join(B, '.well-known/assetlinks.json'), 'rb').read() == open(os.path.join(PUB, '.well-known/assetlinks.json'), 'rb').read())
try:
    json.load(open(os.path.join(PUB, '.well-known/assetlinks.json')))
    check('assetlinks is valid JSON', True)
except Exception as e:
    check('assetlinks is valid JSON', False, e)

titles = {}
for q in qs:
    h = open(q, encoding='utf8').read()
    n = os.path.basename(q)[:-5]
    t = re.search(r'<title>([^<]*)</title>', h).group(1)
    titles[t] = titles.get(t, 0) + 1
    check(f'{n}: canonical', f'<link rel="canonical" href="https://jeelive.ai/{P}/{n}"/>' in h)
    check(f'{n}: one canonical', h.count('rel="canonical"') == 1)
    check(f'{n}: no noindex', 'noindex' not in h.split('<body')[0] or 'noindex' not in re.sub(r'<script>\(function\(\).*?</script>', '', h))
    check(f'{n}: one H1', len(re.findall(r'<h1[ >]', h)) == 1)
    check(f'{n}: katex html+mathml', 'class="katex"' in h and '<math' in h)
    check(f'{n}: katex css link', '/katex/katex.min.css' in h)
    check(f'{n}: details folded', '<details class="pyq-reveal">' in h and '<details class="pyq-reveal" open' not in h)
    lds = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', h, re.S)]
    types = [x.get('@type') for x in lds]
    check(f'{n}: BreadcrumbList + Quiz', 'BreadcrumbList' in types and 'Quiz' in types, types)
    quiz = next(x for x in lds if x.get('@type') == 'Quiz')
    qq = quiz['hasPart'][0]
    mcq = 'data-type="mcq"' in h
    if mcq:
        check(f'{n}: MCQ eduQuestionType', qq['eduQuestionType'] == 'Multiple choice')
        acc = qq['acceptedAnswer']
        check(f'{n}: acceptedAnswer with explanation', isinstance(acc, dict) and acc.get('answerExplanation', {}).get('text'), acc)
        check(f'{n}: 3 suggestedAnswer', len(qq.get('suggestedAnswer', [])) == 3, qq.get('suggestedAnswer'))
        check(f'{n}: positions 1..4 cover', sorted([acc['position']] + [s['position'] for s in qq['suggestedAnswer']]) == [1, 2, 3, 4])
        key = re.search(r'data-answer="([^"]*)"', h).group(1)
        check(f'{n}: accepted position == official key', 'ABCD'[acc['position'] - 1] == key, (acc['position'], key))
    else:
        check(f'{n}: numerical Flashcard', qq['eduQuestionType'] == 'Flashcard' and 'suggestedAnswer' not in qq, qq)
        check(f'{n}: numerical has acceptedAnswer text', bool(qq['acceptedAnswer'].get('text')), qq['acceptedAnswer'])
    bc = next(x for x in lds if x.get('@type') == 'BreadcrumbList')
    check(f'{n}: breadcrumb absolute items', all(i['item'].startswith('https://jeelive.ai/') for i in bc['itemListElement']))
    check(f'{n}: text non-empty, no $ or backslash', qq['text'] and '$' not in qq['text'] and '\\' not in qq['text'], qq['text'])
    check(f'{n}: no internal ids', not re.search(r'_qid|_set|q_refs|s_refs|"held"', h))
    check(f'{n}: seo-shell present', 'id="seo-shell"' in h and f'data-seo-static="/{P}/{n}"' in h)
    check(f'{n}: description meta', re.search(r'<meta name="description" content="[^"]{30,}"', h) is not None)
    if n == 'q3':
        raw = h
        check('q3: no live <script>alert', '<script>alert(1)' not in raw)
        check('q3: escaped in body', '&lt;script&gt;alert(1)&lt;/script&gt;' in raw)
        ldraw = ''.join(re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', raw, re.S))
        check('q3: JSON-LD has no raw <', '<' not in ldraw)
        check('q3: title/desc escaped', '<script' not in re.search(r'<title>[^<]*</title>', raw).group(0) and '&lt;script' in re.search(r'<meta name="description"[^>]*>', raw).group(0))
        check('q3: og/twitter escaped', '<script>alert' not in ''.join(re.findall(r'<meta [^>]*>', raw)))
check('unique titles', all(v == 1 for v in titles.values()) and len(titles) == len(qs), titles)

pp = rd(P + '.html')
check('paper: answer key table', 'class="pyq-keys"' in pp and pp.count('<tr>') == 8)
check('paper: canonical', f'href="https://jeelive.ai/{P}"' in pp)
yp = rd('jee-main/pyq/2025.html')
check('year: links paper', f'href="/{P}"' in yp)
hub = rd('jee-main/pyq.html')
check('hub: paper becomes a link', f'href="/{P}"' in hub, '')
check('hub: only 1 pyq paper link', len(re.findall(r'href="/jee-main/pyq/20', hub)) == 1, re.findall(r'href="/jee-main/pyq/20[^"]*"', hub))
idx = rd('index.html')
check('index guard includes PYQ regex', 'jee-main' in re.search(r'<script>\(function\(\)\{var k=.*?</script>', idx).group(0))
print(f'TOTAL {ok} PASS {ok} FAIL {fail}'.replace(f'PASS {ok} ', f'PASS {ok} ') if False else f'TOTAL {ok + fail} PASS {ok} FAIL {fail}')
