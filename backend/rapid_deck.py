"""Balanced decks: cache only selection metadata; fetch 30 authoritative cards."""
import hashlib
import random
import re
from fastapi import HTTPException
from metadata_cache import metadata_cache
from scope import CLASSIC_PICKS
import wc_neet

# Figures the app draws (frontend src/rapid/Diagram.tsx): physics pictures and NCERT biology pictures (Witcircle v6:
# the flower, heart and nephron cards, checked with their figure). A card with any other figure is never dealt.
KINDS = {'ydse', 'ellipse', 'charged_ring', 'plant_cell', 'animal_cell', 'neuron', 'human_heart', 'heart', 'flower', 'dna',
         'chloroplast', 'mitochondrion', 'nephron', 'leaf_section',
         'picture'}  # V8 card factory: a real source figure (src/components/CardPicture.tsx), fetched when the card is shown


def fingerprint(prompt):
    return hashlib.sha256(re.sub(r'\s+', ' ', prompt.strip().casefold()).encode()).hexdigest()


def card_keys(c):
    """What makes two cards the same question in one round: a round never deals two cards sharing a key. Usually the
    prompt. A picture card's prompt is shared by every picture ("Which of these is shown in the picture?"), so a photo
    card is the thing it shows (two photos of bromine are one question), and every card with a picture (a photo, a
    lettered figure, a question's context picture) also has its picture as a key: one card per picture per round, so
    a lettered figure's "marked A" and "which letter marks ..." never meet, and a question that names the photo's
    answer never comes beside that photo's card (iterations 226-227)."""
    d = c.get('diagram') or {}
    p = d.get('picture') if d.get('kind') == 'picture' else None
    if not p:
        return [fingerprint(c['prompt'])]
    keys = [fingerprint('picture|' + str(p.get('id')))]
    if d.get('context'):
        keys.append(fingerprint(c['prompt']))
    elif not p.get('marks'):
        opts, a = c.get('options') or [], c.get('answer')
        keys.append(fingerprint(c['prompt'] + '|' + str(opts[a] if isinstance(a, int) and 0 <= a < len(opts) else p.get('id'))))
    return keys


def row_key(c):
    """A pool row's keys, short and joined ("|"): 16 hex characters each."""
    return '|'.join(k[:16] for k in card_keys(c))


async def selection_pool(db, exam, subject):
    """One subject's playable cards, by chapter: {chapter: [[card id, short prompt fingerprint], ...]}.
    Kept small on purpose (a third of the size of one row per card with a full fingerprint) so every subject stays in memory."""
    real = wc_neet.real_subject(subject)  # Witcircle part 4: Botany and Zoology are Biology's cards

    async def load():
        groups = {}
        async for c in db.rf_cards.find({'exam': exam, 'subject': real, 'retired': {'$ne': True}},
                                        {'_id': 0, 'id': 1, 'chapter': 1, 'prompt': 1, 'diagram.kind': 1, 'diagram.context': 1,
                                         'diagram.picture.id': 1, 'diagram.picture.marks': 1, 'options': 1, 'answer': 1, 'batch': 1}).batch_size(2000):
            if not c.get('diagram') or c['diagram'].get('kind') in KINDS:
                # V8: a third item (1) marks a card from the card factory (real sources), dealt before the older cards
                groups.setdefault(c['chapter'], []).append([c['id'], row_key(c)] + ([1] if c.get('batch') else []))
        return groups
    pool = (await metadata_cache.get_or_load(f'{db.name}:pool:{exam}:{real}', load, ttl=120))[0]
    on = await wc_neet.open_chapters(db, exam, subject)  # None for JEE: every chapter, as always
    if on is None:
        return pool
    held = await wc_neet.held(db)
    return {ch: [r for r in rows if r[0] not in held] for ch, rows in pool.items() if ch in on}  # NEET: held cards stay out


async def seen_cards(db, uid, exam):
    """Cards this student met in their recent rounds (solo sprints and matches): dealt again only after the unseen ones."""
    ids = set()
    async for s in db.rf_sessions.find({'user_id': uid, 'exam': exam}, {'_id': 0, 'card_ids': 1}).sort('created_at', -1).limit(40):
        ids.update(s.get('card_ids') or [])
    async for e in db.rf_learning_events.find({'uid': uid, 'exam': exam, 'ref': {'$regex': '^duel:'}}, {'_id': 0, 'results.card_id': 1}).sort('completed_at', -1).limit(40):
        ids.update(r['card_id'] for r in e.get('results') or [])
    return ids


def choose(pools, picks, count, avoid=frozenset()):
    """Every pick (a whole subject or one chapter) gets an even share; inside a whole subject every chapter does. No prompt twice.
    Inside each chapter the cards in `avoid` (already seen by this student) come last.
    Only the chapters a round really draws from are touched: a 30-card round never shuffles a 5,000-card subject."""
    seen, lanes = set(), []
    for p in picks:
        groups = pools[p['subject']]
        keys = [k for k in ([p['chapter']] if p['chapter'] else groups) if groups.get(k)]
        random.shuffle(keys)
        lanes.append({'groups': groups, 'keys': keys, 'turn': 0, 'left': {}})
    if len(lanes) > CLASSIC_PICKS:  # many chapters ticked one by one: which of them get a card must not follow the alphabet
        random.shuffle(lanes)

    def draw(lane, key):
        """One more card of this chapter, in random order, unseen cards first (and among them the factory's sourced cards
        first). None once the chapter is used up."""
        left = lane['left'].get(key)
        if left is None:  # first card wanted from this chapter: split it once (the shared pool itself is never changed)
            rows = lane['groups'][key]
            left = lane['left'][key] = tuple([r for r in rows if (r[0] in avoid) == seen_part and (len(r) > 2) == sourced]
                                             for seen_part in (False, True) for sourced in (True, False))
        for rows in left:
            if rows:
                i = random.randrange(len(rows))
                rows[i], rows[-1] = rows[-1], rows[i]
                return rows.pop()
        return None

    def take(lane):
        while lane['keys']:
            key = lane['keys'][lane['turn'] % len(lane['keys'])]
            row = draw(lane, key)
            if row is None:
                lane['keys'].remove(key)
                continue
            lane['turn'] += 1
            keys = row[1].split('|')
            if not any(k in seen for k in keys):
                seen.update(keys)
                return row[0]
        return None

    picked = []
    while len(picked) < count and any(lane['keys'] for lane in lanes):
        for lane in lanes:
            card_id = take(lane) if len(picked) < count else None
            if card_id:
                picked.append(card_id)
    if len(picked) < count:
        raise HTTPException(400, f'This selection has {len(picked)} unique quick-recall cards. Add another chapter or choose fewer cards for a {count}-card round.')
    return picked


async def fresh_deck(db, exam, subject, chapter=None, count=30, picks=None, uid=None):
    """`picks` (whole subjects or chapters) wins over the single subject and chapter. With `uid`, unseen cards come first."""
    picks = picks or [{'subject': subject, 'chapter': chapter}]
    subjects = list(dict.fromkeys(p['subject'] for p in picks))
    avoid = await seen_cards(db, uid, exam) if uid else frozenset()

    async def forget():
        for s in subjects:
            await metadata_cache.invalidate_prefix(f'{db.name}:pool:{exam}:{wc_neet.real_subject(s)}')

    for attempt in range(2):
        try:
            ids = choose({s: await selection_pool(db, exam, s) for s in subjects}, picks, count, avoid)
        except HTTPException:
            if attempt:
                raise
            # A chapter may have gained cards since the metadata snapshot.
            await forget()
            continue
        docs = await db.rf_cards.find({'id': {'$in': ids}, 'exam': exam, 'subject': {'$in': list(dict.fromkeys(wc_neet.real_subject(s) for s in subjects))},
                                      'retired': {'$ne': True}}, {'_id': 0}).to_list(count)
        by_id = {c['id']: c for c in docs if not c.get('diagram') or c['diagram'].get('kind') in KINDS}
        keys = [k for c in by_id.values() for k in card_keys(c)]
        if len(by_id) == count and len(set(keys)) == len(keys):
            return [by_id[cid] for cid in ids]
        # Retired/deleted/changed cards are NEVER resurrected by a stale cache.
        await forget()
    raise HTTPException(409, 'The question bank changed. Please start this round again.')