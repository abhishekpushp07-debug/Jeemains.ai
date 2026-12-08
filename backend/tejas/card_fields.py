"""Engine, pocket 2: one database card's fields from everything already known about its question. Pure: no database, no AI.
Each piece of evidence says what kind it is (the owner's edit, the owner's sheet, an AI reading, the website's own chapter label) and
where it came from. A field takes the first non-empty value in that order, so a reading only fills what is still empty and a sheet is
never overwritten by it. The level is the exam pack's formula on the scores; only where the inputs are not all there, a Difficulty or a
level that a source gives. Every field keeps where it came from."""
RANK = {'owner': 0, 'sheet': 1, 'ai': 2, 'site': 3}
NEEDED = ('path', 'tags', 'level')
PARTS = ('chapter', 'topic', 'subtopic')


def _t(v, n=200):
    return ' '.join(str(v or '').split())[:n]


def _norm(v):
    return _t(v).lower()


def level_key(pack, raw):
    """A level written by a source (its key or its name, any case) as the pack's key, else None."""
    t = _norm(raw).replace('_', ' ').replace('-', ' ')
    if not t:
        return None
    return next((k for k in pack.level_keys if t in (k.replace('_', ' '), _norm(pack.level_names.get(k)))), None)


def _tags(pack, raw):
    try:
        return pack.tags(raw) if isinstance(raw, dict) and raw else None
    except ValueError:
        return None


def _path(ev, chapter_key):
    """The first chapter; its topic and subtopic only from sources that name the same chapter (and, for the subtopic, the same topic)."""
    best, src, key = None, {}, None
    for e in ev:
        p = e.get('path') if isinstance(e.get('path'), dict) else {}
        ch = _t(p.get('chapter'))
        if not ch:
            continue
        if best is None:
            best, src, key = {'chapter': ch, 'topic': '', 'subtopic': ''}, {'chapter': e['from']}, chapter_key(ch)
        elif chapter_key(ch) != key:
            continue
        topic, sub = _t(p.get('topic')), _t(p.get('subtopic'), 300)
        if not best['topic'] and topic:
            best['topic'], src['topic'] = topic, e['from']
            if sub:
                best['subtopic'], src['subtopic'] = sub, e['from']
        elif best['topic'] and not best['subtopic'] and sub and _norm(topic) == _norm(best['topic']):
            best['subtopic'], src['subtopic'] = sub, e['from']
    return {'value': best, 'from': src} if best else None


def _level(pack, ev, scores, where):
    """The owner's level first; then rank by rank (owner, sheet, reading, website): the formula on the inputs known at that rank or
    above, else a Difficulty a source of that rank gives, else a level it writes. So a sheet's own Difficulty beats a reading's ratings."""
    own = next(((k, e['from']) for e in ev if e['kind'] == 'owner' and (k := level_key(pack, e.get('level')))), None)
    rank_of = {e['from']: RANK[e['kind']] for e in ev}
    diff, level = {'value': None, 'from': None, 'pending': list(pack.inputs)}, None
    for rank in sorted(set(RANK.values())):
        known = {f: v for f, v in scores.items() if rank_of.get(where.get(f), 9) <= rank}
        value, _, pending = pack.difficulty(known)
        here = [e for e in ev if RANK[e['kind']] == rank]
        if value is not None:
            diff, level = {'value': value, 'from': 'formula', 'pending': []}, {'value': pack.level(value), 'from': 'formula'}
            break
        diff['pending'] = pending
        direct = next(((v, e['from']) for e in here if (v := pack.score(e.get('difficulty'))) is not None), None)
        if direct:
            diff.update(value=direct[0], **{'from': direct[1]})
            level = {'value': pack.level(direct[0]), 'from': direct[1]}
            break
        got = next(((k, e['from']) for e in here if (k := level_key(pack, e.get('level')))), None)
        if got:
            level = {'value': got[0], 'from': got[1]}
            break
    return diff, ({'value': own[0], 'from': own[1]} if own else level)


def build(pack, evidence, chapter_key=_norm):
    """The card's fields: exam, path, tags, scores, Difficulty, level (each with its source), what is still missing and its state."""
    ev = sorted((e for e in evidence if e), key=lambda e: (RANK[e['kind']], e.get('order', 0), e['from']))
    tags = next(({'value': t, 'from': e['from']} for e in ev if (t := _tags(pack, e.get('tags')))), None)
    scores, where = {}, {}
    for f in pack.score_fields:
        for e in ev:
            v = pack.score((e.get('scores') or {}).get(f))
            if v is not None:
                scores[f], where[f] = v, e['from']
                break
    diff, level = _level(pack, ev, scores, where)
    path = _path(ev, chapter_key)
    out = {'exam': pack.id, 'pack': pack.version, 'path': path, 'tags': tags, 'scores': {'value': scores, 'from': where}, 'difficulty': diff,
           'level': level}
    full = {'path': bool(path) and all(path['value'][p] for p in PARTS), 'tags': bool(tags), 'level': bool(level)}
    out['missing'] = [k for k in NEEDED if not full[k]]
    out['state'] = 'needs_ai' if out['missing'] else 'full'
    return out
