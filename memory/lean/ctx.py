import json, re, time
from pathlib import Path
MAX = 2000
def cap(text, n=MAX):
    s = str(text); return s if len(s) <= n else s[:n] + f"\n...[cut {len(s)-n} chars]"
def peek(path, n=3):
    import pandas as pd; p = Path(path)
    df = (pd.read_excel(p) if p.suffix in (".xlsx", ".xls") else
          pd.json_normalize(json.loads(p.read_text())) if p.suffix == ".json" else pd.read_csv(p))
    print(cap(f"{p.name}: {df.shape[0]} rows x {df.shape[1]} cols\ncols: {list(df.columns)}\n{df.head(n).to_string()}"))
    return df
def show(df, n=5, cols=None):
    v = df[cols] if cols else df
    print(cap(f"{len(df)} matching rows; first {min(n, len(df))}:\n{v.head(n).to_string()}"))
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
_PHONE = re.compile(r"(?:\+91[\s-]?)?\b[6-9]\d{9}\b")
def mask(text, vault="/root/lean/pii_vault.json"):
    Path(vault).parent.mkdir(parents=True, exist_ok=True)
    v = json.loads(Path(vault).read_text()) if Path(vault).exists() else {}
    rev = {r: t for t, r in v.items()}
    def sub(kind):
        def f(m):
            r = m.group(0)
            if r not in rev:
                t = f"[{kind}_{sum(k.startswith('['+kind) for k in v)+1}]"; v[t], rev[r] = r, t
            return rev[r]
        return f
    out = _PHONE.sub(sub("PHONE"), _EMAIL.sub(sub("EMAIL"), text))
    Path(vault).write_text(json.dumps(v)); return out
def unmask(text, vault="/root/lean/pii_vault.json"):
    for t, r in json.loads(Path(vault).read_text()).items(): text = text.replace(t, r)
    return text
def poll(check, every=5, timeout=280):
    end = time.time() + timeout
    while time.time() < end:
        r = check()
        if r: return r
        time.sleep(every)
    return None
