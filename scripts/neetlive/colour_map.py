"""TEST-ONLY tooling (NeetLive Phase 14, REQ-152..156 / Q-32 / JRN-136..140): the red-meaning map.
Scans every colour literal (hex #rgb / #rrggbb / #rrggbbaa, rgb() / rgba() / hsl() / hsla() with numbers, named non-neutral colours, the PDF float
triples) in frontend/src/**/*.{css,js,jsx}, frontend/public/index.html and the backend picture / PDF makers, classes each by MEANING (rules, then
the manual review in memory/neetlive/colour_review.csv) and writes memory/neetlive/COLOUR_MAP.csv + COLOUR_WORKLISTS.md.
  python3 scripts/neetlive/colour_map.py          -> write the map (exit 1 if any row is unknown / has no target)
  python3 scripts/neetlive/colour_map.py check    -> re-scan and compare with the CSV on disk (Q-32 meter; exit 1 on any gap)
Comments are not scanned (a colour named in a comment is not a colour in use). Token definitions in the app-theme.css / index.css token blocks
are listed with phase "token" (they are the tokens). Bare shadcn HSL triplets (`--primary:225 72% 49%`) are token values only: TOKENS.md."""
import colorsys, csv, fnmatch, re, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path('/app'); SRC = ROOT / 'frontend/src'
OUT, REVIEW, WORK = ROOT / 'memory/neetlive/COLOUR_MAP.csv', ROOT / 'memory/neetlive/colour_review.csv', ROOT / 'memory/neetlive/COLOUR_WORKLISTS.md'
BACKEND = ['backend/tejas/analysis_pdf.py', 'backend/tejas/reports.py']
P16 = {'result-look.css', 'result-analysis.css', 'analysis2.css', 'misfire.css', 'mytests-look.css', 'choice.css', 'highchance.css', 'score200.css',
       'matched-student.css', 'testpass.css', 'learning-workspace.css', 'rapidfire.css', 'bitsat-look.css', 'bitsat-branches.css', 'attempt.css',
       'solution.css', 'questionTags.css', 'signinpop.css', 'profile-settings.css', 'contact.css'}
P17 = {'master.css', 'admin.css', 'matched.css', 'levels.css', 'final-check.css', 'book-publishing.css', 'cut-tool.css', 'replace-picture.css', 'guides-admin.css'}
NAMED = 'red|crimson|maroon|firebrick|darkred|tomato|orange|darkorange|gold|yellow|green|lime|limegreen|seagreen|teal|cyan|aqua|blue|navy|royalblue|dodgerblue|purple|violet|magenta|fuchsia|pink|hotpink|deeppink|indigo|orchid|salmon|coral'
LIT = re.compile(r'(?<![\w&])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})(?![\w-])|\b(?:rgba?|hsla?)\(\s*[0-9.]+(?:deg)?%?\s*[ ,]\s*[0-9.]+%?\s*[ ,]\s*[0-9.]+%?(?:\s*[,/]\s*[0-9.]+%?)?\s*\)')
NAMED_CSS = re.compile(r'(?<=[:\s,(])(' + NAMED + r')(?=\s*(?:;|!|\)|,|\s|$))', re.I)
NAMED_JS = re.compile(r'''(?<=['"])(''' + NAMED + r''')(?=['"])''', re.I)
TRIPLE = re.compile(r'\((\s*(?:0?\.\d+|[01](?:\.0+)?)\s*,\s*(?:0?\.\d+|[01](?:\.0+)?)\s*,\s*(?:0?\.\d+|[01](?:\.0+)?)\s*)\)')
WEB = {'red': (255, 0, 0), 'crimson': (220, 20, 60), 'maroon': (128, 0, 0), 'firebrick': (178, 34, 34), 'darkred': (139, 0, 0), 'tomato': (255, 99, 71),
       'orange': (255, 165, 0), 'darkorange': (255, 140, 0), 'gold': (255, 215, 0), 'yellow': (255, 255, 0), 'green': (0, 128, 0), 'lime': (0, 255, 0),
       'limegreen': (50, 205, 50), 'seagreen': (46, 139, 87), 'teal': (0, 128, 128), 'cyan': (0, 255, 255), 'aqua': (0, 255, 255), 'blue': (0, 0, 255),
       'navy': (0, 0, 128), 'royalblue': (65, 105, 225), 'dodgerblue': (30, 144, 255), 'purple': (128, 0, 128), 'violet': (238, 130, 238),
       'magenta': (255, 0, 255), 'fuchsia': (255, 0, 255), 'pink': (255, 192, 203), 'hotpink': (255, 105, 180), 'deeppink': (255, 20, 147),
       'indigo': (75, 0, 130), 'orchid': (218, 112, 214), 'salmon': (250, 128, 114), 'coral': (255, 127, 80)}
H = {  # meaning hints, read in this order on selector + property + file (+ the JS line)
    'third-party': r'whatsapp|google|gsi|telegram|youtube|instagram|facebook|twitter|linkedin|razorpay|stripe|posthog|katex|mathjax|prism|hljs|recaptcha|cloudflare',
    'review': r'review|marked|\bmark-|flag|bookmark|to-check|revisit',
    'medal': r'medal|gold|trophy|crown|podium|winner|rank-?1\b|first-place|top-?1|laurel|silver|bronze|\bbest\b|star-fill',
    'correct': r'correct|right|success|\bok\b|done|ho-?gaya|pass(?!word)|good|win\b|gain|positive|plus|tick|check(?!-?box)|answered|attempted|saved|complete',
    'danger-wrong': r'wrong|incorrect|error|danger|delete|destruct|fail|\bbad\b|remove|urgent|alert|invalid|negative|minus|cross|not-?answered|unanswered|\berr\b|refus|reject|missed|loss|drop(?!down|-?shadow)|penalt|warn-red|critical|blocked|trash|\bbin\b|is-down|\bdown\b|decline|worse|falling|clear-all|logout|sign-?out|leave|unsafe|exit',
    'live-now': r'live|today|streak|flame|(?<!mis)fire|\bnow\b|fresh|new\b|hot\b|warn|pending|due\b|timer|countdown|clock|soon|upcoming|ongoing|amber|sun\b|morning|spark(?!line)',
    'data-chart': r'chart|graph|axis|plot|sparkline|donut|pie|histogram|legend|series-line|bar-fill|\bbar\b|meter|gauge|trend|subject|physics|chemistry|maths?|botany|zoology|biology|heat|curve|dist|scatter|radar|band-',
    'brand-action': r'btn|button|primary|active|cta|link|\ba\b|\ba:|tab|toggle|switch|pill|selected|focus|brand|logo|accent|nav|hero|badge|chip|start|open|\bring\b|-ring|highlight|title|eyebrow|kicker|heading|\bh[1-6]\b|label|cta|submit|next|continue|\bgo\b|play|\benter\b|join|upload|save|lagao|pick|choose|current|\bon\b|is-on|checked|step|progress|dot|icon|arrow|chevron|underline|caret|cursor|selection|scrollbar|thumb|range|slider|input|field|outline|border-active|hover|pressed|press',
}
DECOR = re.compile(r'shadow|glow|filter|sheen|twinkle|::?before|::?after|gradient|radial|conic|border-image|background-image|mask|halo|blob|aurora|spark|shine|bg-art|art\b|orb|confetti|ribbon|noise', re.I)
NEON = {'B5F23D', '7CF2FF', '6EE7B7', 'A3E635', '22D3EE', '5EEAD4', '67E8F9', 'BEF264', '4ADE80', '2DD4BF', '38BDF8'}
THIRD_HEX = {'25D366', '128C7E', '075E54', '4285F4', '34A853', 'FBBC05', 'EA4335', '229ED9', '0088CC', 'FF0000', '1877F2', '1DA1F2', 'E4405F', '0A66C2'}


def files():
    out = [p for p in SRC.rglob('*') if p.suffix in ('.css', '.js', '.jsx') and 'node_modules' not in p.parts and not p.name.endswith('.test.js')]
    return sorted(out) + [ROOT / 'frontend/public/index.html'] + [ROOT / b for b in BACKEND]


def phase(path):
    n, rel = path.name, str(path.relative_to(ROOT))
    if rel.startswith('backend/') or path.suffix in ('.js', '.jsx'):
        return '18'
    if n in P17 or '/admin/' in rel:
        return '17'
    return '16' if n in P16 else '15'


def strip_comments(text, kind):
    keep = lambda m: re.sub(r'[^\n]', ' ', m.group(0))
    if kind == 'css':
        return re.sub(r'/\*.*?\*/', keep, text, flags=re.S)
    if kind == 'js':  # block comments, // line comments (not inside a string or a URL), JSX {/* */}
        text = re.sub(r'/\*.*?\*/', keep, text, flags=re.S)
        return re.sub(r'(?m)(?<![:"\'`\\/])//[^\n]*$', keep, text)
    if kind == 'py':
        return re.sub(r'(?m)#(?![0-9a-fA-F]{3,8}\b)[^\n]*$', keep, text)
    return re.sub(r'<!--.*?-->', keep, text, flags=re.S)


def css_contexts(text):  # for every '{' the selector; returns a function pos -> (selector chain, property)
    events, stack, last, i = [], [], 0, 0
    for i, ch in enumerate(text):
        if ch == '{':
            stack.append(re.sub(r'\s+', ' ', text[last:i]).strip()); last = i + 1; events.append((i, list(stack)))
        elif ch == '}':
            stack and stack.pop(); last = i + 1; events.append((i, list(stack)))
        elif ch == ';':
            last = i + 1
    def at(pos):
        lo, hi, cur = 0, len(events) - 1, []
        while lo <= hi:
            mid = (lo + hi) // 2
            if events[mid][0] < pos:
                cur = events[mid][1]; lo = mid + 1
            else:
                hi = mid - 1
        start = max(text.rfind(';', 0, pos), text.rfind('{', 0, pos), text.rfind('}', 0, pos)) + 1
        decl = text[start:pos]; prop = decl.split(':', 1)[0].strip() if ':' in decl else ''
        return ' › '.join(s for s in cur if not s.startswith('@media') and not s.startswith('@supports'))[-160:] or '(top)', prop[:40]
    return at


def js_context(text, pos):
    line_start = text.rfind('\n', 0, pos) + 1; line_end = text.find('\n', pos); line = text[line_start:line_end if line_end > 0 else None]
    before = text[max(0, pos - 4000):pos]
    fn = re.findall(r'(?:function\s+([A-Z]\w*)|const\s+([A-Z]\w*)\s*=)', before)
    comp = next((a or b for a, b in reversed(fn)), '') or '(module)'
    cls = re.findall(r'className=[{"\'`]+([^"\'`}]{1,60})', line)
    near = line[max(0, pos - line_start - 60):pos - line_start]
    prop = (re.findall(r'([A-Za-z][\w-]*)\s*[:=]\s*[{\'"`(\[]*[^,;:]*$', near) or [''])[-1]
    return f'{comp}' + (f' .{cls[0].split()[0]}' if cls else ''), prop[:40], line.strip()[:200]


def rgb_of(lit):
    s = lit.strip()
    if s.lower() in WEB:
        return WEB[s.lower()], 1.0
    if s.startswith('('):
        v = [float(x) for x in s.strip('()').split(',')]; return tuple(round(x * 255) for x in v), 1.0
    if s.startswith('#'):
        h = s[1:]
        if len(h) in (3, 4):
            h = ''.join(c * 2 for c in h)
        a = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)), a
    nums = [x for x in re.split(r'[\s,/()]+', s.split('(', 1)[1]) if x]
    if s.lower().startswith('hsl'):
        hh, ss, ll = float(nums[0].replace('deg', '')), float(nums[1].rstrip('%')) / 100, float(nums[2].rstrip('%')) / 100
        r, g, b = colorsys.hls_to_rgb(hh / 360, ll, ss); c = (round(r * 255), round(g * 255), round(b * 255))
    else:
        c = tuple(min(255, round(float(x.rstrip('%')) * (2.55 if x.endswith('%') else 1))) for x in nums[:3])
    a = float(nums[3].rstrip('%')) / (100 if nums[3].endswith('%') else 1) if len(nums) > 3 else 1.0
    return c, a


def family(c):
    h, l, s = colorsys.rgb_to_hls(*(x / 255 for x in c)); h *= 360
    if s < 0.14 or (s < 0.25 and 0.25 < l < 0.85) or l < 0.045 or l > 0.975:  # slate / mauve greys (#94A3B8, #A9B1C9, #5B3A46) are neutral
        return 'grey' if 0.12 < l < 0.93 else ('black' if l <= 0.12 else 'white')
    if l < 0.16 and s < 0.6 or l < 0.11:
        return 'dark'
    if (h >= 335 or h < 13) and l < 0.36:
        return 'maroon'
    if (h >= 335 or h < 13) and l > 0.82:
        return 'pink-soft'
    if h >= 335 or h < 13:
        return 'red'
    if h < 52:
        return 'amber' if l < 0.85 else 'cream'
    if h < 70:
        return 'yellow' if l < 0.88 else 'cream'
    if h < 170:
        return 'green'
    if h < 200:
        return 'cyan'
    if h < 255:
        return 'blue' if l > 0.18 else 'dark'
    if h < 300:
        return 'violet'
    return 'pink' if l > 0.6 else 'magenta'


def hint(ctx, kinds):
    for k in kinds:
        m = re.search(H[k], ctx, re.I)
        if m:
            return k, m.group(0)
    return None, None


TEXTPROP = re.compile(r'^(color|fill|stroke|-webkit-text-fill-color|caret-color|textcolor|fontcolor|ink)$', re.I)


SUBJ = r'physics|chemistry|maths?\b|botany|zoology|biology|subject|chart|graph|legend|heat|histogram|donut|axis|plot|\.bar\b|rung-track'
STRONG = r'btn|button|cta|primary|\blink|\btab\b|tabs?-|toggle|switch|\bactive|is-active|selected|focus|\bnav'


TOKNAME = [(r'^--(pink-ink|chip-library)', 'warmth-grouping', 'var(--pink-ink) / var(--chip-library*)'), (r'^--subj-', 'data-chart', 'var(--subj-*)'), (r'^--(medal|on-medal)', 'medal', 'var(--medal-gold*)'),
           (r'^--(chip-live|state-answered|result-correct)', 'correct', 'var(--chip-live) / var(--state-answered) / var(--result-correct)'), (r'^--(chip-draft|chip-off)', 'neutral', 'var(--chip-draft) / var(--chip-off)'),
           (r'^--(chip-scheduled|toggle-on|state-current)', 'brand-action', 'var(--chip-scheduled) / var(--toggle-on) / var(--state-current)'), (r'^--(state-not-answered|result-incorrect)', 'danger-wrong', 'var(--state-not-answered) / var(--result-incorrect)'),
           (r'^--state-review', 'review', 'var(--state-review)'), (r'^--result-skipped', 'live-now', 'var(--result-skipped*)'),
           (r'^--(ui|learn|lvl|jh|a)-(red|bad)|^--(danger|destructive|wrong|incorrect)', 'danger-wrong', 'var(--danger)'), (r'^--(ui|learn)-(green)|^--(success|a-good|good)', 'correct', 'var(--success)'),
           (r'^--(ui|learn)-amber|^--(warning|a-warn)', 'live-now', 'var(--warning) / var(--ui-amber)'), (r'^--review', 'review', 'var(--review)'),
           (r'^--(blue|brand|ui-blue|ui-cyan|learn-blue|learn-maroon|primary|focus|ring|on-brand|a-brand|a-fill|a-info)', 'brand-action', 'var(--blue) family'),
           (r'^--(hero-dark|page|surface-page|background)$', 'dark-stage', 'var(--page) / var(--hero-dark)')]


def classify(fam, hexv, alpha, ctx, prop, path, sel_ctx=''):
    for rx, c, t in TOKNAME:  # a token slot is classed by its name (a JeeLive layer can hold red in a "green" slot: the slot's meaning wins)
        if prop and re.match(rx, prop) and (fam not in ('white', 'grey') or rx.startswith('^--(chip-draft')) and not (c == 'dark-stage' and fam not in ('black', 'dark', 'blue', 'maroon')):
            return c, t, f'token slot {prop} (its name gives the meaning; the value is the JeeLive one in this layer)'
    isText = bool(TEXTPROP.match(prop or '')) or prop.lower() in ('color', 'fill')
    decor = bool(DECOR.search(ctx + ' ' + prop))
    k, w = hint(ctx, ['third-party'])
    if k or hexv in THIRD_HEX and re.search(H['third-party'], ctx, re.I):
        return 'third-party', 'leave', f'third-party mark ({w or hexv})'
    if fam in ('white',):
        return 'neutral', 'keep (#FFFFFF / var(--on-brand))', 'white'
    if fam == 'black':
        return ('neutral', 'var(--ink)', 'near-black text → ink #111827') if isText else ('dark-stage', 'var(--hero-dark) / navy family', 'near-black ground → navy')
    if fam == 'grey':
        return 'neutral', 'var(--text-muted) / var(--line) (existing neutral)', 'grey'
    if fam == 'dark':
        return ('neutral', 'var(--ink)', 'dark text → ink') if isText else ('dark-stage', 'var(--hero-dark) / var(--surface-card) (navy family)', 'dark ground → navy family (06 §5 #141414 / #14141C)')
    if fam == 'cream':
        k, w = hint(ctx, ['medal', 'danger-wrong'])
        if k == 'medal':
            return 'medal', 'var(--medal-gold) soft', f'gold ground ({w})'
        return 'live-now', 'var(--warning-soft)', 'cream / amber-soft ground → orange-soft (now)'
    if fam == 'violet':
        k, w = hint(ctx, ['review', 'data-chart'])
        if k == 'data-chart':
            return 'data-chart', 'chart token (--subj-* / existing)', f'violet in a chart ({w})'
        return 'review', 'var(--review) (keep violet)', f'violet = review state (06 §3: keep){" ("+w+")" if w else ""}'
    if fam in ('amber', 'yellow'):
        k, w = hint(ctx, ['medal', 'danger-wrong', 'data-chart'])
        if k == 'medal':
            return 'medal', 'var(--medal-gold)', f'gold medal / rank ({w}) — keep gold'
        if k == 'data-chart':
            return 'data-chart', 'var(--subj-chemistry) / chart token', f'amber in a chart ({w})'
        return 'live-now', 'var(--ui-amber) fill + navy text / var(--warning) text', 'amber / orange = now, live, today (06 §2)' + (f' ({w})' if w else '')
    if fam == 'green':
        if hexv in NEON:
            k, w = hint(ctx, ['data-chart', 'correct'])
            if k:
                return ('data-chart' if k == 'data-chart' else 'correct'), ('chart token' if k == 'data-chart' else 'var(--success)'), f'neon green used as data ({w})'
            return 'warmth-grouping', 'Baby Pink 200 #F8C8DC (decoration)', 'neon accent as decoration → Baby Pink 200 (06 §5)'
        k, w = hint(ctx, ['data-chart'])
        if k and not re.search(H['correct'], ctx, re.I):
            return 'data-chart', 'var(--subj-botany) / chart token', f'green in a chart ({w})'
        return 'correct', 'var(--success) (keep green)', 'green = right (06 §2)'
    if fam == 'cyan' or (fam == 'blue' and hexv in NEON):
        k, w = hint(ctx, ['data-chart'])
        if hexv in NEON and not k:
            return 'warmth-grouping', 'Baby Pink 200 #F8C8DC (decoration)', 'neon accent as decoration → Baby Pink 200 (06 §5)'
        if k:
            return 'data-chart', 'var(--subj-physics) / chart token', f'cyan in a chart ({w})'
        return 'brand-action', 'var(--blue)', 'cyan / sky accent → royal blue (06 §5 other blues)'
    if fam == 'blue':
        k, w = hint(ctx, ['data-chart', 'correct', 'danger-wrong'])
        if k == 'data-chart':
            return 'data-chart', 'var(--subj-physics) / chart token', f'blue in a chart ({w})'
        return 'brand-action', 'var(--brand-text)' if isText else 'var(--blue)', 'blue = action / link / selected (06 §2; other blues → #2350D9)'
    if fam in ('pink', 'magenta'):
        k, w = hint(ctx, ['danger-wrong', 'data-chart'])
        if k == 'danger-wrong':
            return 'danger-wrong', 'var(--danger)' if isText else 'var(--danger-soft)', f'pink-red on a wrong / danger element ({w})'
        if k == 'data-chart':
            return 'data-chart', 'var(--subj-zoology) / chart token', f'pink in a chart ({w})'
        return 'warmth-grouping', 'var(--pink-ink)' if isText else 'var(--brand-soft) / Baby Pink 200', 'pink = warmth / grouping (06 §2)'
    # the reds: JeeLive red, its soft grounds and the maroons (the wrong / danger hint is read on the selector and usage, not on the file name)
    k, w = hint(sel_ctx, ['danger-wrong'])
    if fam == 'pink-soft':
        if k:
            return 'danger-wrong', 'var(--danger-soft) / var(--danger-line)', f'soft red ground on a wrong / danger element ({w})'
        return 'warmth-grouping', 'var(--brand-soft) / var(--brand-line)', 'soft red-pink ground used as brand softness → Baby Pink 100 (warmth)'
    if fam == 'maroon':
        if k:
            return 'danger-wrong', 'var(--danger)', f'maroon on a wrong / danger element ({w}) → Royal Red 900 family'
        if isText:
            return 'brand-action', 'var(--brand-active) #16318C / var(--brand-text) #1C3FB7', 'maroon text / heading (06 §5 #5C0025 / #8A1538 → royal blue 800 / 700)'
        return 'dark-stage', 'var(--hero-dark) navy', 'maroon ground / dark card (06 §5 #5C0025 grounds → navy)'
    if k:
        return 'danger-wrong', 'var(--danger)' if isText or alpha >= .6 else 'var(--danger-soft)', f'red on a wrong / danger element: "{w}" in the selector / usage'
    m = re.search(r'pink|rose|blush|jewel', sel_ctx, re.I)
    if m:
        return 'warmth-grouping', 'var(--pink-ink)' if isText else 'Baby Pink 200 / var(--brand-soft)', f'red-pink named "{m.group(0)}" in the selector: a pink / decorative tone → baby pink warmth'
    m = re.search(SUBJ, sel_ctx, re.I)
    if m:
        sub = m.group(0).lower(); tok = next((f'var(--subj-{n})' for n in ('physics', 'chemistry', 'botany', 'zoology') if n in sub), 'var(--subj-physics) / chart token')
        return 'data-chart', tok, f'red as a subject / chart colour ("{m.group(0)}") → subject / chart token (06 §4 charts)'
    m = re.search(STRONG, sel_ctx, re.I)
    if m:
        return 'brand-action', 'var(--brand-text)' if isText else 'var(--blue)', f'red on an action element: "{m.group(0)}" in the selector / usage → royal blue'
    k2, w2 = hint(ctx, ['live-now'])
    if k2 and re.search(r'live|streak|flame|fire|today|timer|countdown|urgent', w2, re.I) and not re.search(r'misfire', sel_ctx, re.I):
        return 'live-now', 'var(--ui-amber) + navy text', f'red marking live / now ("{w2}") → orange (06 §2: orange = now)'
    k3, w3 = hint(ctx, ['brand-action'])
    if k3:
        return 'brand-action', 'var(--brand-text)' if isText else 'var(--blue)', f'red on an action / brand element: "{w3}" in the selector / usage → royal blue'
    if decor:
        return 'brand-action', 'royal blue glow (rgb(35 80 217 / a)) / var(--blue)', 'red decoration (glow / gradient / shadow) was the JeeLive brand; red is never decoration (06 §2) → royal blue'
    return 'unknown', '', ''


def review_rules():
    if not REVIEW.exists():
        return []
    return [r for r in csv.DictReader(open(REVIEW)) if r.get('file_glob')]


def scan():
    rules, rows = review_rules(), []
    for p in files():
        rel = str(p.relative_to(ROOT)); raw = p.read_text(errors='ignore')
        kind = 'css' if p.suffix == '.css' else 'py' if p.suffix == '.py' else 'html' if p.suffix == '.html' else 'js'
        text = strip_comments(raw, kind)
        at = css_contexts(text) if kind == 'css' else None
        hits = [(m.start(), m.group(0)) for m in LIT.finditer(text)]
        hits += [(m.start(), m.group(1)) for m in (NAMED_CSS if kind == 'css' else NAMED_JS).finditer(text)] if kind != 'py' else []
        if kind == 'py':
            hits += [(m.start(), '(' + m.group(1) + ')') for m in TRIPLE.finditer(text)]
        for pos, lit in sorted(hits):
            line = text.count('\n', 0, pos) + 1
            if kind == 'css':
                sel, prop = at(pos); ltxt = ''
                if prop.lower() in ('font', 'font-family', 'content', 'grid-template-areas', 'src', 'url', 'unicode-range', 'animation', 'animation-name', 'transition', 'counter-reset', 'quotes') and not lit.startswith(('#', 'rgb', 'hsl')):
                    continue
            else:
                sel, prop, ltxt = js_context(text, pos)
                if not lit.startswith(('#', 'rgb', 'hsl', '(')) and not re.search(r'(colou?r|fill|stroke|background|bg|border|tone|tint|shade)\w*\s*[:=]', ltxt, re.I):
                    continue  # a word like 'green' in JS only counts when it is a colour value
            try:
                c, a = rgb_of(lit)
            except Exception:  # noqa: BLE001
                continue
            hexv = '%02X%02X%02X' % c; fam = family(c)
            ctx = f'{rel} {sel} {prop} {ltxt}'
            token_src = (rel == 'frontend/src/app-theme.css' and re.match(r'^:root(\.light|\.dark:not\(\.exam-light\))?$', sel.split(' › ')[-1] if sel else '') and prop.startswith('--')) or (rel == 'frontend/src/index.css' and prop.startswith('--'))
            cls, target, reason = classify(fam, hexv, a, ctx, prop, p, f'{sel} {prop} {ltxt}')
            how = 'rule'
            for r in rules:  # the review settles what the rules left unknown; a review row with a hex or a line (or force = yes, reds only) may also overrule a rule result
                if (cls == 'unknown' or r['hex'] or r.get('line') or (r.get('force') == 'yes' and fam in ('red', 'maroon', 'pink-soft'))) and fnmatch.fnmatch(rel, r['file_glob']) and re.search(r['selector_regex'], sel or '', re.I) and (not r['hex'] or hexv in r['hex'].upper().split('|')) and (not r.get('line') or str(line) in r['line'].split('|')):
                    cls, target, reason, how = r['class'], r['target'], r['reason'], 'review'
                    break
            ph = 'token' if token_src else phase(p)
            rows.append({'pos': pos, 'file': rel, 'line': line, 'selector_or_component': sel, 'property': prop, 'literal': lit.strip(), 'hex': '#' + hexv,
                         'alpha': round(a, 2), 'family': fam, 'class': cls, 'target': target, 'phase': ph, 'how': how, 'reason': reason,
                         'jeelive_red': 'yes' if fam in ('red', 'maroon') and not token_src else ''})
    return rows


FIELDS = ['file', 'line', 'selector_or_component', 'property', 'literal', 'hex', 'alpha', 'family', 'class', 'target', 'phase', 'how', 'jeelive_red', 'reason']


def worklists(rows):
    lines = ['# Colour work lists (Phase 14 → Phases 15–18)', '', 'Generated by `scripts/neetlive/colour_map.py` from COLOUR_MAP.csv. "keep" rows (white, greys, correct green, review violet, third-party) are counted but need no change.', '']
    for ph, title in (('15', 'Phase 15 · student shell sheets'), ('16', 'Phase 16 · paper and practice sheets'), ('17', 'Phase 17 · Super Admin sheets'), ('18', 'Phase 18 · JS inline, SVG, charts, backend PDF / share')):
        sub = [r for r in rows if r['phase'] == ph]
        change = [r for r in sub if r['class'] not in ('neutral', 'correct', 'review', 'third-party') or r['family'] in ('black', 'dark')]
        lines += [f'## {title}: {len(sub)} rows ({len(change)} to change)', '', '| File | Rows | To change | brand-action | danger-wrong | live-now | warmth | dark-stage | medal | data-chart | keep |', '|---|---|---|---|---|---|---|---|---|---|---|']
        byf = defaultdict(list)
        for r in sub:
            byf[r['file']].append(r)
        for f, rs in sorted(byf.items(), key=lambda kv: -len(kv[1])):
            cc = Counter(r['class'] for r in rs); ch = sum(1 for r in rs if r in change)
            lines.append(f"| {f} | {len(rs)} | {ch} | {cc['brand-action']} | {cc['danger-wrong']} | {cc['live-now']} | {cc['warmth-grouping']} | {cc['dark-stage']} | {cc['medal']} | {cc['data-chart']} | {cc['neutral'] + cc['correct'] + cc['review'] + cc['third-party']} |")
        if ph == '18':
            svg = [r for r in sub if re.search(r'^(fill|stroke|stop-?color|stopColor|floodColor)$', r['property'] or '', re.I) or 'svg' in r['selector_or_component'].lower()]
            lines += ['', f'SVG fill / stroke rows (U): {len(svg)} in {len({r["file"] for r in svg})} files. Backend PDF rows (V): {sum(1 for r in sub if r["file"].endswith(("analysis_pdf.py", "reports.py")) and r["literal"].startswith("("))} float triples + {sum(1 for r in sub if r["file"].endswith("reports.py"))} report hex. Share-image rows (W): {sum(1 for r in sub if r["file"].endswith("analysis_pdf.py") and r["literal"].startswith("#"))}.']
        lines.append('')
    tok = [r for r in rows if r['phase'] == 'token']
    lines += [f'Token definitions (phase "token", the tokens themselves): {len(tok)} rows.', '', f'Total rows: {len(rows)} = ' + ' + '.join(f"{ph} {sum(1 for r in rows if r['phase'] == ph)}" for ph in ('15', '16', '17', '18', 'token'))]
    cov, miss = coverage(rows)
    WORK.write_text('\n'.join(lines + [''] + cov + ['', f'06 §5 hexes without a row: {miss}']) + '\n')


def coverage(rows):  # REQ-155: every hex of the 06 §5 table has rows in the map, with the classes they got
    g = (ROOT / 'docs/neetlive/06_BRAND.md').read_text(); sec = g[g.index('## 5. The hard-coded colours'):g.index('**The method:**')]
    out, missing = [], 0
    for cells in re.findall(r'^\|(.+)\|\s*$', sec, re.M):
        c = [x.strip() for x in cells.split('|')]
        hexes = re.findall(r'`(#[0-9A-Fa-f]{6})`', c[0])
        if not hexes:
            continue
        for h in hexes:
            rs = [r for r in rows if r['hex'].upper() == h.upper()]; missing += not rs
            out.append(f"| `{h}` | {c[1]} | {c[2][:70]} | {len(rs)} | {', '.join(f'{k} {v}' for k, v in Counter(r['class'] for r in rs).most_common())} |")
    return ['## 06 §5 coverage (REQ-155)', '', '| Hex | Guide: what it is | Guide: NeetLive | Rows | Classes given |', '|---|---|---|---|---|'] + out, missing


def main():
    rows = scan()
    if sys.argv[1:] == ['check']:
        disk = list(csv.DictReader(open(OUT)))
        key = lambda r: (r['file'], str(r['line']), r['literal'])
        have = {key(r) for r in disk}; now = {key(r) for r in rows}
        missing, extra = now - have, have - now
        bad = [r for r in disk if r['class'] in ('', 'unknown') or not r['target']]
        reasonless = [r for r in disk if r['jeelive_red'] == 'yes' and r['class'] in ('brand-action', 'danger-wrong') and not r['reason']]
        print('rows on disk', len(disk), 'rescan', len(rows), 'missing', len(missing), 'stale', len(extra), 'unknown/no target', len(bad), 'red split without reason', len(reasonless))
        print(sorted(missing)[:10])
        cov, miss = coverage(disk); print('06 §5 hexes without a row', miss)
        wide = 0  # an independent wide count per file (any #hex in the comment-free text) vs the rows of that file
        for p in files():
            kind = 'css' if p.suffix == '.css' else 'py' if p.suffix == '.py' else 'html' if p.suffix == '.html' else 'js'
            n = len(re.findall(r'(?<![\w&])#[0-9a-fA-F]{3,8}(?![\w-])', strip_comments(p.read_text(errors='ignore'), kind)))
            m = sum(1 for r in disk if r['file'] == str(p.relative_to(ROOT)) and r['literal'].startswith('#'))
            if n != m:
                wide += 1; print('wide count differs', p.relative_to(ROOT), n, m)
        miss += wide
        return 1 if missing or extra or bad or reasonless or miss else 0
    with open(OUT, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction='ignore'); w.writeheader(); w.writerows(rows)
    worklists(rows)
    cc = Counter(r['class'] for r in rows); unk = [r for r in rows if r['class'] == 'unknown']
    print('rows', len(rows), dict(cc)); print('by phase', dict(Counter(r['phase'] for r in rows)))
    print('unknown', len(unk)); print('unknown by file', Counter(r['file'] for r in unk).most_common(15))
    return 1 if unk or any(not r['target'] for r in rows) else 0


if __name__ == '__main__':
    sys.exit(main())
