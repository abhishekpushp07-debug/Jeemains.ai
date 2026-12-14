"""TEST-ONLY iteration 314 browser bridge (App-first): the real app on 127.0.0.1:8814 bound to a disposable isolated DB (left in place, never
dropped); storage/AI mocked. Seeds Choice chapters, one public PYQ paper, one restricted PYQ paper, one 2027 paper; turns the owner's switch On.
Writes /tmp/uibridge314/bridge.json (owner + student cookies, 0600). Stop with SIGINT.
Run: cd /app/backend && python tests/af_bridge314.py 900 &
"""
import asyncio
import json
import os
import sys
import time
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import uvicorn  # noqa: E402
from choice_iso229 import H, T, seed, staff, student  # noqa: E402
from attempt_iso264 import paper  # noqa: E402

OUT, PORT = '/tmp/uibridge314', 8814


async def main():
    assert not H.leftover_real_handles()
    await H.tdbmod.indexes(); await seed()
    phone = '9' + str(uuid.uuid4().int)[:9]
    await T.tejas_sets.insert_many([paper('TEST_PYQ_A', '2024-01-27', 1, 'nta', catalog_section_id='jee-main:pyq', pyq_year=2024),
                                    paper('TEST_PYQ_R', '2024-01-29', 2, 'nta', catalog_section_id='jee-main:pyq', pyq_year=2024,
                                          audience='restricted', allowed_phones=['91' + phone]),
                                    paper('TEST_ATT_1', '2027-01-22', 1, 'memory')])
    own = await staff('owner'); kid = await student(phone)
    r = await own.put('/api/admin/app-first', json={'on': True})
    assert r.status_code == 200, r.text
    os.makedirs(OUT, exist_ok=True)
    path = OUT + '/bridge.json'
    with open(path, 'w') as f:
        json.dump({'owner': dict(own.cookies), 'student': dict(kid.cookies), 'f': {'phone': phone, 'at': time.time()}}, f)
    os.chmod(path, 0o600)
    print('READY', H.TEST_DB, flush=True)
    server = uvicorn.Server(uvicorn.Config(H.app, host='127.0.0.1', port=PORT, log_level='warning', lifespan='off'))
    try:
        await asyncio.wait_for(server.serve(), int(sys.argv[1]) if len(sys.argv) > 1 else 900)
    except TimeoutError:
        pass
    finally:
        Path(path).unlink(missing_ok=True)
        print('left in place (not dropped):', H.TEST_DB, flush=True)

asyncio.run(main())
