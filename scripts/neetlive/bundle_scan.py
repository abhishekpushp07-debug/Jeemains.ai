"""TEST-ONLY (NeetLive Phase 6, REQ-75): scan a frontend build folder for JeeLive hosts; prints counts and file names only."""
import re, sys
from pathlib import Path
HOST = re.compile(rb'jeelive\.ai|jeelive-mobile\.emergent\.host|tribeapp\.pro|jeelive-jeelive-ai|jeelivemobile', re.I)
BRAND = re.compile(rb'JEELIVE\.AI|Jeelive\.ai|made on jeelive\.ai|abhi jeelive\.ai se jud|chosen by jeelive\.ai|jeelive\.ai Bloodline')
root = Path(sys.argv[1])
hosts, brand, files = {}, {}, 0
for p in root.rglob('*'):
    if not p.is_file():
        continue
    files += 1
    b = p.read_bytes()
    n_all, n_brand = len(HOST.findall(b)), len(BRAND.findall(b))
    if n_all - n_brand > 0:
        hosts[str(p.relative_to(root))] = n_all - n_brand
    if n_brand:
        brand[str(p.relative_to(root))] = n_brand
print('files', files, 'host hits (lowercase, addresses)', sum(hosts.values()), dict(list(hosts.items())[:12]))
print('brand words JEELIVE.AI/Jeelive.ai (G2)', sum(brand.values()), 'in', len(brand), 'files')
