"""Lean context helpers (adapted from Anthropic's "Code execution with MCP", Nov 2025): code does the bulk work, the chat
sees only results. Use:  import sys; sys.path.insert(0, "/app/lean"); from ctx import *
Lives outside /app/backend and /app/frontend on purpose: nothing here reloads the app's servers."""
import json, re, statistics, time
from pathlib import Path

MAX = 2000
VAULT = Path("/app/lean/pii_vault.json")  # real values stay here, never printed


def cap(text, n=MAX):
    s = str(text)
    return s if len(s) <= n else s[:n] + f"\n...[cut {len(s) - n} chars]"


def peek(path, n=3):
    import pandas as pd
    p = Path(path)
    df = (pd.read_excel(p) if p.suffix in (".xlsx", ".xls") else
          pd.json_normalize(json.loads(p.read_text())) if p.suffix == ".json" else pd.read_csv(p))
    print(cap(f"{p.name}: {df.shape[0]} rows x {df.shape[1]} cols\ncols: {list(df.columns)}\n{df.head(n).to_string()}"))
    return df


def show(df, n=5, cols=None):
    v = df[cols] if cols else df
    print(cap(f"{len(df)} matching rows; first {min(n, len(df))}:\n{v.head(n).to_string()}"))


def shape(obj, depth=2):
    """The shape of a JSON value (keys, list lengths, types), never its contents."""
    if depth < 0:
        return type(obj).__name__
    if isinstance(obj, dict):
        return {k: shape(v, depth - 1) for k, v in list(obj.items())[:25]}
    if isinstance(obj, list):
        return [f"len={len(obj)}", shape(obj[0], depth - 1)] if obj else []
    return type(obj).__name__


_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
_PHONE = re.compile(r"(?:\+91[\s-]?)?\b[6-9]\d{9}\b")


def mask(text, vault=VAULT):
    vault = Path(vault)
    v = json.loads(vault.read_text()) if vault.exists() else {}
    rev = {r: t for t, r in v.items()}

    def sub(kind):
        def f(m):
            r = m.group(0)
            if r not in rev:
                t = f"[{kind}_{sum(k.startswith('[' + kind) for k in v) + 1}]"
                v[t], rev[r] = r, t
            return rev[r]
        return f
    out = _PHONE.sub(sub("PHONE"), _EMAIL.sub(sub("EMAIL"), str(text)))
    vault.write_text(json.dumps(v))
    return out


def unmask(text, vault=VAULT):
    for t, r in json.loads(Path(vault).read_text()).items():
        text = text.replace(t, r)
    return text


def poll(check, every=5, timeout=280):
    """Wait inside ONE tool call (the harness caps a call at ~290 s)."""
    end = time.time() + timeout
    while time.time() < end:
        r = check()
        if r:
            return r
        time.sleep(every)
    return None


def stats(ms):
    """p50 / p95 / max of a list of milliseconds, as one short line."""
    if not ms:
        return "no samples"
    s = sorted(ms)
    q = lambda f: s[min(len(s) - 1, int(f * len(s)))]
    return f"n={len(s)} p50={q(0.5):.0f}ms p95={q(0.95):.0f}ms max={s[-1]:.0f}ms mean={statistics.mean(s):.0f}ms"


def suites(log):
    """Only the SUITE lines (and failures) of a tests/regress_all.sh log."""
    lines = Path(log).read_text().splitlines()
    return "\n".join(l for l in lines if l.startswith("SUITE") or l.startswith("FAIL") or l == "ALL DONE")
