# T1 iteration 202: scan the two handed-out ZIPs for student data, keys and secrets (read-only).
import io
import re
import sys
import zipfile
from dotenv import dotenv_values

ZIPS = ["/app/handoff/JEELIVE_Rank_RapidFire_Stories_Build_Guide.zip", "/app/backend/partner_out/JEELIVE_Partner_Package.zip"]
ENV = {k: v for k, v in dotenv_values("/app/backend/.env").items() if v and len(v) >= 12}
PATTERNS = {
    "phone": re.compile(rb"(?<![0-9A-Za-z.])[6-9]\d{9}(?![0-9])"),
    "partner_key": re.compile(rb"jl[ps]_[A-Za-z0-9_-]{20,}"),
    "emergent_key": re.compile(rb"sk-emergent-[A-Za-z0-9]+|ek_[A-Za-z0-9]{12,}"),
    "openai_like": re.compile(rb"sk-[A-Za-z0-9]{20,}"),
    "jwt": re.compile(rb"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
    "bcrypt": re.compile(rb"\$2[aby]\$\d\d\$[./A-Za-z0-9]{50,}"),
    "mongo": re.compile(rb"mongodb(\+srv)?://"),
    "email": re.compile(rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.(com|in|ai|org|net)\b"),
    "pem": re.compile(rb"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "student_fields": re.compile(rb"\"(pin_hash|password|phone_hash|session_token|user_id|uid)\"\s*:"),
}
TEXT = (".json", ".md", ".txt", ".csv", ".ts", ".tsx", ".py", ".html", ".svg", "SUMS", ".js")
bad = 0
for zp in ZIPS:
    z = zipfile.ZipFile(zp)
    names = z.namelist()
    print(f"\n== {zp}: {len(names)} files")
    hits = {}
    for n in names:
        raw = z.read(n)
        if n.endswith(".gz"):
            import gzip
            try:
                raw = gzip.decompress(raw)
            except OSError:
                pass
        elif not n.endswith(TEXT):
            continue
        for k, p in PATTERNS.items():
            for m in p.finditer(raw):
                hits.setdefault(k, []).append((n, m.group(0)[:60]))
        for k, v in ENV.items():
            if v.encode() in raw:
                hits.setdefault("env:" + k, []).append((n, b"<value>"))
    for k, v in hits.items():
        uniq = sorted(set(x[1] for x in v))
        print(f"  {k}: {len(v)} hits, {len(uniq)} unique; e.g. {[(a, b) for a, b in v[:4]]} uniq={uniq[:8]}")
print("done")
