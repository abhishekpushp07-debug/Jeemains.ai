"""T1 iteration 209: wc_cards.apply_fixes recovers after a crash between 'version kept' and 'card changed', and one bad
entry never stops the others. Uses its own throwaway database only ({DB_NAME}_t_t1_fix).
    cd /app/backend && python3 -m pytest -n 0 tests/test_t1_wc_fix_recovery.py -v
"""
import asyncio
import json
import sys

import pytest
from dotenv import dotenv_values
from pymongo import MongoClient

sys.path.insert(0, '/app/backend')
ENV = dotenv_values('/app/backend/.env')
NAME = f"{ENV['DB_NAME']}_t_t1_fix"
assert NAME.endswith('_t_t1_fix') and NAME != ENV['DB_NAME']
sync = MongoClient(ENV['MONGO_URL'])[NAME]


def card(cid):
    return {'id': cid, 'exam': 'NEET', 'subject': 'Biology', 'chapter': 'Plant Kingdom', 'prompt': f'TEST_ prompt {cid}',
            'options': ['A1', 'B1', 'C1', 'D1'], 'answer': 2, 'explain': 'old explain'}


@pytest.fixture(scope='module', autouse=True)
def fresh_db():
    MongoClient(ENV['MONGO_URL']).drop_database(NAME)  # its own test database only
    yield
    MongoClient(ENV['MONGO_URL']).drop_database(NAME)


def run(path):
    import wc_cards
    from motor.motor_asyncio import AsyncIOMotorClient
    return asyncio.run(wc_cards.apply_fixes(AsyncIOMotorClient(ENV['MONGO_URL'])[NAME], path))


def test_crash_after_version_is_applied_next_start(tmp_path):
    import wc_cards
    a, b = card('t1-fix-a'), card('t1-fix-b')
    sync.rf_cards.insert_many([dict(a), dict(b)])
    # a crash in between: the version was kept, the card never changed
    sync.wc_card_versions.insert_one({'_id': f"{a['id']}:ref1", 'card': a['id'], 'version': 1, 'was': dict(a), 'why': 'x', 'by': 'x'})
    data = {'ref': 'ref1', 'editor': 'e', 'checkers': ['c1', 'c2'], 'cards': [
        {'id': 'bad-entry-without-was', 'action': 'fixed'},  # a bad entry: must not stop the others
        {'id': a['id'], 'was': wc_cards.fingerprint(a), 'action': 'fixed', 'set': {'answer': 1}, 'why': 'key on C'},
        {'id': b['id'], 'was': wc_cards.fingerprint(b), 'action': 'fixed', 'set': {'answer': 0}, 'why': 'key on C'}]}
    p = tmp_path / 'f.json'
    p.write_text(json.dumps(data))
    assert run(p) == 2
    assert sync.rf_cards.find_one({'id': a['id']})['answer'] == 1 and sync.rf_cards.find_one({'id': b['id']})['answer'] == 0
    assert sync.wc_card_versions.count_documents({'card': a['id']}) == 1
    assert sync.wc_card_holds.find_one({'_id': a['id']})['held'] is False
    assert run(p) == 0


def test_bad_file_raises_but_server_wraps_it(tmp_path):
    p = tmp_path / 'broken.json'
    p.write_text('{not json')
    with pytest.raises(Exception):
        run(p)
    src = open('/app/backend/server.py').read()
    i = src.index('await wc_cards.apply_fixes(db, fixes)')
    assert 'try:' in src[i - 200:i] and 'except Exception' in src[i:i + 200]
