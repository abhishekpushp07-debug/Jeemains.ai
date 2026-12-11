"""TEST-ONLY T1 iteration 400 (Phase 42 JRN-324): READ-ONLY check of the preview G4 fixtures in the preview DB (no writes)."""
import os, json
from pymongo import MongoClient
DB = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]
out = {}
sec = DB.tejas_catalog_sections.find_one({'id': 'neet-ug:chapters'}, {'_id': 0, 'id': 1, 'hidden': 1})
out['chapters_section'] = sec
for t in ['TEST NEET UG PYQ 2025 (fixture)', 'TEST_NEET_FIXTURE_MOCK_1']:
    out[t] = [{k: s.get(k) for k in ('id', 'title', 'state', 'status', 'live', 'published', 'archived', 'catalog_section_id', 'year')}
              for s in DB.tejas_sets.find({'title': {'$regex': '^' + t.replace('(', r'\(').replace(')', r'\)')}})]
out['draft_book'] = [{k: b.get(k) for k in ('id', 'title', 'state', 'status', 'archived', 'section_id')}
                     for b in DB.tejas_books.find({'title': 'TEST NEET G4 Draft mock (fixture)'})] if 'tejas_books' in DB.list_collection_names() else 'no tejas_books'
out['draft_sets'] = [{k: s.get(k) for k in ('id', 'title', 'state', 'status', 'live', 'published', 'archived', 'catalog_section_id')}
                     for s in DB.tejas_sets.find({'title': {'$regex': 'G4 Draft'}})]
print(json.dumps(out, default=str, indent=1))
