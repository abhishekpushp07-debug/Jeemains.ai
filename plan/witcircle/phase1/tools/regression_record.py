#!/usr/bin/env python3
"""Phase 1, pocket J: the full regression run written down as the starting point.

    cd /app && bash tests/regress_all.sh > /tmp/regress_w1.log 2>&1      (every earlier check, 390 + 340, one after another)
    cd /app/plan/witcircle/phase1 && python3 tools/regression_record.py /tmp/regress_w1.log [rerun.log ...]

A group that failed and passed when run again on its own is written with both results and the reason found."""
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
NOTES = {  # group -> what was found when it failed and was run again (filled in by the main agent after looking)
    "stories owner page cards 390+340 (Stories Phase 2)":
        "The owner's Stories page did not finish loading within the check's 30 s (15:36:48 to 15:37:19). Right after: the page answers in 0.12 s "
        "through the preview's address and its three pictures in 0.13 s; the server did not restart and wrote no error. A slow moment of the "
        "preview's network, not the page. Passed twice when run again on its own (19/19, 19/19).",
    "t1_solution_edge 390":
        "Its bonus part opened a made-up paper (`fx-t1e-bonus`) and the screen never asked for it (the check's request list is empty): the page "
        "did not load in 60 s, the same slow moment as above, not the bonus rule. Passed twice when run again on its own (67/67, 67/67: the bonus "
        "part's six checks ran too).",
}
PARTIAL = re.compile(r"(\d+)/(\d+) passed")


def failed(code, line):
    """A group fails on a non-zero exit, or when its own result line says fewer passed than ran (exit 0, 60/61)."""
    m = PARTIAL.search(line)
    return code != 0 or bool(m and m.group(1) != m.group(2)) or bool(re.search(r"failed: \[.+\]", line))


def read(path):
    rows = []
    for line in Path(path).read_text(errors="replace").splitlines():
        m = re.match(r"SUITE (.+?) exit=(\d+) :: ?(.*)$", line)
        if m:
            rows.append((m.group(1), int(m.group(2)), m.group(3).strip()))
    return rows


def main():
    first = read(sys.argv[1])
    again = {}
    for extra in sys.argv[2:]:
        for name, code, line in read(extra):
            again[name] = (code, line)
    ok = [r for r in first if not failed(r[1], r[2])]
    bad = [r for r in first if failed(r[1], r[2])]
    fixed = [r for r in bad if r[0] in again and not failed(*again[r[0]])]
    lines = [f"# J. The full regression run, the starting point ({time.strftime('%d %b %Y')})", "",
             "`tests/regress_all.sh`: every earlier check, one after another (browser checks never side by side), at 390 x 844 and 340 x 720. "
             "Nothing real is written: each browser check answers the website inside the browser.", "",
             f"**{len(first)} groups: {len(ok)} passed at once, {len(fixed)} passed when run again on their own, "
             f"{len(bad) - len(fixed)} still failing.**", ""]
    if bad:
        lines += ["## Groups that failed in the full run", "", "| Group | Full run | Run again | Reason found |", "| --- | --- | --- | --- |"]
        for name, code, line in bad:
            ac, al = again.get(name, (None, "not run again"))
            lines.append(f"| {name} | exit {code} {line} | {'exit ' + str(ac) + ' ' + al if ac is not None else al} | {NOTES.get(name, '')} |")
        lines.append("")
    lines += ["## Every group", "", "| # | Group | Exit | Result line |", "| ---: | --- | :-: | --- |"]
    lines += [f"| {i} | {n} | {c} | {ln.replace('|', '/')[:160]} |" for i, (n, c, ln) in enumerate(first, 1)]
    (HERE / "J_regression.md").write_text("\n".join(lines) + "\n")
    print(lines[5])


if __name__ == "__main__":
    main()
