"""TEST-ONLY seed for tests/institute_bridge.py (BRIDGE_EXTRA=parents_bridge_seed, BRIDGE_PHONES=4): Super Admin's "Parent access" On."""
from tejas.institute import inst_store as S


async def seed(F, H):
    await S.flags.update_one({'_id': S.FLAG}, {'$set': {'parts.parents': True}}, upsert=True)
