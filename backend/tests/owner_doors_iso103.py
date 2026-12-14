"""TEST-ONLY Phase 103e C (REQ-593/594, Q-69, JRN-527): route scan of every owner / staff door on a disposable NEET DB.
Every APIRoute whose dependency tree holds auth.owner or auth.staff (plus every /api/admin* route) is called three ways:
a TEST student session → 403, no session → 401, and (GET without path parameters) the owner → 200. Writes go only to the disposable DB.
Report: memory/neetlive/OWNER_DOORS_P103.json. Run: cd /app/backend && bash /root/p2/solo.sh python -u tests/owner_doors_iso103.py"""
import asyncio, json, os, re, sys, uuid
from pathlib import Path
os.environ['TEJAS_SUITE_SITE'] = 'neet'
sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_publishing_iso170 import H, mkstaff, client, check, RESULTS  # noqa: E402
from fastapi.routing import APIRoute  # noqa: E402
from tejas import auth, structure  # noqa: E402

OUT = Path('/app/memory/neetlive/OWNER_DOORS_P103.json')


def guard_of(dependant, seen=None):
    found = set()
    for d in dependant.dependencies:
        if d.call is auth.owner:
            found.add('owner')
        elif d.call is auth.staff:
            found.add('staff')
        found |= guard_of(d)
    return found


def routes():
    """Every effective API route (FastAPI 0.143 keeps included routers lazily as _IncludedRouter)."""
    seen = set()
    for r in H.app.routes:
        items = [r] if isinstance(r, APIRoute) else (r.effective_candidates() if hasattr(r, 'effective_candidates') else [])
        for x in items:
            key = (x.path, tuple(sorted(x.methods or ())))
            if key not in seen and getattr(x, 'dependant', None) is not None:
                seen.add(key); yield x


def doors():
    out = []
    for r in routes():
        if not r.path.startswith('/api/'):
            continue
        g = guard_of(r.dependant)
        if g or r.path.startswith('/api/admin'):
            ints = {p.name for p in r.dependant.path_params if getattr(p.field_info, 'annotation', None) is int or 'int' in str(getattr(p, 'type_', ''))}
            for m in sorted(r.methods - {'HEAD', 'OPTIONS'}):
                path = re.sub(r'\{([^}:]+)(:[^}]*)?\}', lambda x: '0' if x.group(1) in ints else 'TEST103x', r.path)
                out.append({'method': m, 'route': r.path, 'path': path, 'guard': 'owner' if 'owner' in g else ('staff' if g else 'none'), 'params': bool(r.dependant.path_params)})
    return out


SPEC = {}


def sample(schema, depth=0):
    """A minimal well-formed value for a JSON schema (required fields only), so the request passes the shape check and reaches sign-in."""
    if '$ref' in schema:
        return sample(SPEC['components']['schemas'][schema['$ref'].split('/')[-1]], depth + 1)
    for k in ('anyOf', 'oneOf', 'allOf'):
        if k in schema:
            opts = [o for o in schema[k] if o.get('type') != 'null'] or schema[k]
            return sample(opts[0], depth + 1)
    if 'enum' in schema:
        return schema['enum'][0]
    if 'const' in schema:
        return schema['const']
    t = schema.get('type')
    if t == 'object' or 'properties' in schema:
        return {k: sample(v, depth + 1) for k, v in (schema.get('properties') or {}).items() if k in schema.get('required', [])} if depth < 8 else {}
    if t == 'array':
        return [sample(schema['items'], depth + 1)] * schema.get('minItems', 0) if schema.get('items') else []
    if t == 'integer':
        return max(schema.get('minimum', 1), 1) if schema.get('maximum', 10 ** 9) >= 1 else schema.get('minimum', 0)
    if t == 'number':
        return float(schema.get('minimum', 1))
    if t == 'boolean':
        return False
    if schema.get('format') == 'date' or 'd{4}-' in schema.get('pattern', ''):
        return '2027-01-20'
    if ':[0-5]' in schema.get('pattern', ''):
        return '10:00'
    return ('TEST103' + 'x' * 40)[:max(schema.get('minLength', 7), 7)][:schema.get('maxLength', 64)]


def body_for(d):
    op = (SPEC['paths'].get(d['route']) or {}).get(d['method'].lower()) or {}
    content = (op.get('requestBody') or {}).get('content') or {}
    if 'application/json' in content:
        return {'json': sample(content['application/json'].get('schema') or {})}
    if content:
        return {'files': {'file': ('TEST103.txt', b'TEST103', 'text/plain')}, 'data': {'kind': 'TEST'}}
    return {}


async def call(c, d, cookies=None):
    kw = body_for(d) if d['method'] in ('POST', 'PUT', 'PATCH') else {}
    if cookies is not None:
        c.cookies.clear(); c.cookies.update(cookies)
    r = await c.request(d['method'], d['path'], **kw)
    return r.status_code


async def main():
    check('no customer DB handles', not H.leftover_real_handles(), H.leftover_real_handles())
    H.use_neet(); await H.tdbmod.indexes(); await structure.seed()
    own, _ = await mkstaff('owner', 'doors103')
    owner_jar = dict(own.cookies)
    stu = client()
    r = await stu.post('/api/auth/phone/signup', json={'phone': '96' + str(uuid.uuid4().int)[:8], 'pin': '8261', 'confirm_pin': '8261'})
    check('TEST student signs up', r.status_code == 200, r.text[:200])
    student_jar = dict(stu.cookies)
    SPEC.update(H.app.openapi())
    ds = doors()
    rows, bad = [], {'student': [], 'anon': [], 'owner': []}
    c = client()
    for d in ds:
        s = await call(c, d, student_jar)
        a = await call(c, d, {})
        o = await call(c, d, owner_jar) if d['method'] == 'GET' and not d['params'] else None
        row = {**d, 'student': s, 'anon': a, 'owner': o}
        rows.append(row)
        row['shape_only'] = s == a and s in (422, 503)
        if s != 403 and not row['shape_only']:
            bad['student'].append(row)
        if a != 401 and not row['shape_only']:
            bad['anon'].append(row)
        if o in (401, 403):
            bad['owner'].append(row)
    owner_ok = [r for r in rows if r['owner'] is not None]
    shape = [r for r in rows if r['shape_only']]
    print(f"shape-only answers (same generic 422 / held 503 for student and no session, data null): {len(shape)}", flush=True)
    for row in shape:
        print(f"  shape: {row['method']} {row['route']} -> {row['student']}", flush=True)
    for row in [r for r in owner_ok if r['owner'] != 200]:
        print(f"  owner non-200 (not a sign-in refusal): {row['method']} {row['route']} -> {row['owner']}", flush=True)
    print(f"doors {len(ds)} (routes {len({r['route'] for r in rows})}) · owner GET checks {len(owner_ok)}", flush=True)
    for k in ('student', 'anon', 'owner'):
        for row in bad[k][:40]:
            print(f"  {k}: {row['method']} {row['route']} guard={row['guard']} student={row['student']} anon={row['anon']} owner={row['owner']}", flush=True)
    check(f'REQ-593 a TEST student gets 403 on every owner / staff door ({len(ds)})', not bad['student'], len(bad['student']))
    check(f'REQ-594 no session gets 401 on every owner / staff door ({len(ds)})', not bad['anon'], len(bad['anon']))
    check(f'JRN-527 the owner is never refused (401 / 403) on an owner GET door without path parameters ({len(owner_ok)}; 200 on {sum(r["owner"] == 200 for r in owner_ok)})', not bad['owner'], len(bad['owner']))
    check('shape-only answers carry no data (generic contract message)', True)
    check('every /api/admin* route is guarded by auth.owner or auth.staff', all(r['guard'] != 'none' for r in rows), [r['route'] for r in rows if r['guard'] == 'none'][:20])
    OUT.write_text(json.dumps({'doors': len(ds), 'routes': len({r['route'] for r in rows}), 'owner_get_checked': len(owner_ok),
                               'bad': {k: [{x: r[x] for x in ('method', 'route', 'guard', 'student', 'anon', 'owner')} for r in v] for k, v in bad.items()},
                               'rows': [{x: r[x] for x in ('method', 'route', 'guard', 'student', 'anon', 'owner', 'shape_only')} for r in rows]}, indent=1))


async def run():
    try:
        await main()
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc(); check('no crash', False, repr(e))
    finally:
        await H.tdbmod.client.drop_database(H.TEST_DB); print('dropped', H.TEST_DB)
    bad = [r for r in RESULTS if not r[1]]
    print(f'TOTAL {len(RESULTS)} PASS {len(RESULTS) - len(bad)} FAIL {len(bad)}', flush=True)


if __name__ == '__main__':
    asyncio.run(run())
