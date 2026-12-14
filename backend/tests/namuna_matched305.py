"""TEST-ONLY iteration 305: a raw sample of one published Matched shift for the app sync pack, made by the website's own code: it runs
matched_students_iso290 as it is (isolated test DB, storage in memory, no AI) and keeps the first answer of GET /api/matched/TEST_N1.
Writes /root/p2/namuna305/raw/matched_shift.json. Run: cd /app/backend && bash tests/runners/solo.sh python -u tests/namuna_matched305.py
"""
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matched_students_iso290 as M

RAW = Path('/root/p2/namuna305/raw')
_j = M.j


async def j(c, method, path, **kw):
    out = await _j(c, method, path, **kw)
    if method == 'get' and path == '/api/matched/' + M.SID and not (RAW / 'matched_shift.json').exists() and out[0] == 200:
        (RAW / 'matched_shift.json').write_text(json.dumps(out[1], indent=2, ensure_ascii=False, default=str))
    return out

M.j = j

if __name__ == '__main__':
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / 'matched_shift.json').unlink(missing_ok=True)
    asyncio.run(M.run())
