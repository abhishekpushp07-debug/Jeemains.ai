# TEST-ONLY Phase 15: compare non-colour CSS declarations orig (/root/p2/p15_orig) vs current sheets
import os, re, sys, collections
ORIG = '/root/p2/p15_orig'
CUR = '/app/frontend/src'
COLOUR_PROPS = re.compile(r'^(--.*|color|background(-color|-image)?|border(-top|-bottom|-left|-right)?(-color)?|outline(-color)?|box-shadow|text-shadow|fill|stroke|caret-color|accent-color|scrollbar-color|text-decoration-color|filter|backdrop-filter|-webkit-text-fill-color|column-rule-color|color-scheme)$')

def strip_comments(s):
    return re.sub(r'/\*.*?\*/', '', s, flags=re.S)

def parse(text):
    out = collections.Counter()
    text = strip_comments(text)
    stack = []
    buf = ''
    for ch in text:
        if ch == '{':
            stack.append(' '.join(buf.split())); buf = ''
        elif ch == '}':
            decl_block(stack, buf, out); buf = ''
            if stack: stack.pop()
        elif ch == ';' and stack:
            decl_block(stack, buf, out); buf = ''
        else:
            buf += ch
    return out

def decl_block(stack, buf, out):
    b = buf.strip()
    if ':' not in b or not stack:
        return
    p, v = b.split(':', 1)
    p = p.strip().lower(); v = ' '.join(v.split())
    if COLOUR_PROPS.match(p):
        out[(' > '.join(stack), p, 'COLOUR')] += 1  # presence only
        return
    out[(' > '.join(stack), p, v)] += 1

files = sorted(f for f in os.listdir(ORIG) if f.endswith('.css'))
total = 0
for f in files:
    a = parse(open(os.path.join(ORIG, f)).read())
    b = parse(open(os.path.join(CUR, f)).read())
    rem = a - b; add = b - a
    nc_rem = {k: v for k, v in rem.items() if k[2] != 'COLOUR'}
    nc_add = {k: v for k, v in add.items() if k[2] != 'COLOUR'}
    c_rem = {k: v for k, v in rem.items() if k[2] == 'COLOUR'}
    c_add = {k: v for k, v in add.items() if k[2] == 'COLOUR'}
    if nc_rem or nc_add or c_rem or c_add:
        print(f'== {f}: noncolour -{len(nc_rem)} +{len(nc_add)} | colour-decl presence -{len(c_rem)} +{len(c_add)}')
        for k in list(nc_rem)[:8]: print('   -', k[0][:90], '|', k[1], ':', k[2][:80])
        for k in list(nc_add)[:8]: print('   +', k[0][:90], '|', k[1], ':', k[2][:80])
        if '-v' in sys.argv:
            for k in list(c_rem)[:10]: print('   c-', k[0][:90], '|', k[1])
            for k in list(c_add)[:10]: print('   c+', k[0][:90], '|', k[1])
        total += len(nc_rem) + len(nc_add)
print('TOTAL noncolour changes', total)
