#!/usr/bin/env python3
"""Phase 1, pocket W: the app's size today, measured the same way as memory/APP_WEIGHT_REPORT.md (24 Nov 2026).

    cd /app/plan/witcircle/phase1 && python3 tools/app_size.py

Makes the Android release JS bundle with `expo export` into /tmp (the project is not changed) and sums the bundle and
every file packed with it. The store's own download and installed sizes need a native build, which this machine cannot
make: the owner's next Android build shows them in Play Console (Phase 2 writes them down)."""
import subprocess
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
OUT = Path("/tmp/witcircle_w_export")


def main():
    t = time.time()
    run = subprocess.run(["npx", "expo", "export", "--platform", "android", "--output-dir", str(OUT), "--no-bytecode"], cwd="/app/frontend",
                         capture_output=True, text=True, timeout=900)
    if run.returncode:
        print(run.stdout[-2000:], run.stderr[-2000:])
        raise SystemExit("expo export failed")
    js = sorted(OUT.rglob("*.js")) + sorted(OUT.rglob("*.hbc"))
    assets = [p for p in OUT.rglob("*") if p.is_file() and p not in js and p.suffix not in (".map", ".json")]
    kinds = Counter()
    for p in assets:
        kinds[p.suffix.lower() or "(none)"] += p.stat().st_size
    code = sum(p.stat().st_size for p in js)
    files = sum(p.stat().st_size for p in assets)
    lines = [f"# W. The app's size today ({time.strftime('%d %b %Y')})", "", (__doc__ or "").split("\n\n", 2)[2].strip(), "",
             "| Part | Size |", "| --- | ---: |", f"| Code (Android JS bundle, bytecode off) | {code / 1024:,.0f} KB |",
             f"| Files packed with it ({len(assets)}) | {files / 1024:,.0f} KB |", f"| **Together** | **{(code + files) / 1024:,.0f} KB** |", "",
             "Files by kind:", ""] + [f"- `{k}`: {v / 1024:,.0f} KB" for k, v in kinds.most_common()]
    lines += ["", f"For comparison, 24 Nov 2026: code 5,058 KB, files 3,604 KB (memory/APP_WEIGHT_REPORT.md). Measured in {time.time() - t:.0f} s."]
    (HERE / "W_app_size.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[6:9]))


if __name__ == "__main__":
    main()
