"""Phase 33: where the sync reads the owner's App-branch files from. Every source is read-only and answers the same
three questions: which commit (or label) is this, which files sit under a prefix (path → git blob SHA), and the bytes
of one file. The diff, report and apply never know which source they read.

- GitHub (REQ-830): HTTPS GET only to api.github.com, a short-lived token from the connectors access-token endpoint
  kept in memory only (never logged, stored or printed), ≤ 1 request / 100 ms, blobs cached by SHA (resumable).
- dir / zip (root's decision, 12 Dec): a folder or ZIP holding backend/rapidfire/cards/**, neetlive/content/cards/**
  and backend/rank_data/** at any depth; the root is detected.
"""
import hashlib
import io
import os
import time
import zipfile
from datetime import datetime
from pathlib import Path

import httpx

REPO = "abhishekpushp07-debug/Jeemains.ai"
BRANCH = os.environ.get("JEELIVE_BRANCH", "Wit-circle")  # owner (Dec 2026): Witcircle is the source; "App" (identical cards) is the old branch
API = "https://api.github.com"
UA = "WitCards-Sync/1.0 (read-only; +https://github.com/" + REPO + ")"
PREFIXES = ("backend/rapidfire/cards", "neetlive/content/cards", "backend/rank_data")
HOLD = "backend/wc_neet_held.json"  # the source's hold list: {"cards": [{"id", ...}]} (cards it keeps out of play)
CACHE = Path(__file__).resolve().parents[2] / "data" / "sync" / "cache"


class SyncError(Exception):
    pass


def blob_sha(data: bytes) -> str:
    """git's blob id, so local files and GitHub listings compare directly."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


class GitHub:
    """Read-only by construction: the only HTTP verb this class has is GET (plus the token POST to Emergent)."""
    kind = "github"

    def __init__(self, cache: Path = CACHE):
        self._token, self._exp, self._last = None, 0.0, 0.0
        self.calls = {"listing": 0, "file": 0, "cached": 0}
        self.cache = cache
        self._commit = None
        self.http = httpx.Client(timeout=60)

    def _get_token(self, fresh=False) -> str:
        if self._token and not fresh and time.time() < self._exp - 60:
            return self._token
        base = (os.environ.get("INTEGRATION_PROXY_URL") or "").strip() or "https://integrations.emergentagent.com"
        r = httpx.post(base.rstrip("/") + "/connectors/v2/access-token", timeout=30,
                       headers={"Authorization": f"Bearer {os.environ['EMERGENT_LLM_KEY']}"},
                       json={"connection_id": os.environ["GITHUB_CONNECTION_ID"]})
        body = r.json() if "json" in r.headers.get("content-type", "") else {}
        if r.status_code != 200:  # the message never contains the key or a token
            raise SyncError(f"GitHub access-token refused: HTTP {r.status_code} {body.get('code')}: {body.get('message')}")
        self._token = body["access_token"]
        try:
            self._exp = datetime.fromisoformat(body["expires_at"].replace("Z", "+00:00")).timestamp()
        except (KeyError, AttributeError, ValueError):
            self._exp = time.time() + 300
        return self._token

    def _get(self, path: str, kind: str, raw=False) -> httpx.Response:
        fresh = False
        for attempt in range(6):
            pause = 0.1 - (time.monotonic() - self._last)  # polite: ≤ 1 request / 100 ms
            if pause > 0:
                time.sleep(pause)
            self._last = time.monotonic()
            r = self.http.get(API + path, headers={
                "Authorization": f"Bearer {self._get_token(fresh)}",
                "Accept": "application/vnd.github.raw" if raw else "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28", "User-Agent": UA})
            self.calls[kind] += 1
            fresh = r.status_code == 401 and attempt == 0  # one fresh token, then give up on 401
            if fresh:
                continue
            if r.status_code in (403, 429) and r.headers.get("x-ratelimit-remaining") == "0":
                time.sleep(min(60, max(1, int(r.headers.get("x-ratelimit-reset", "0")) - int(time.time()))))
                continue
            if r.status_code >= 500:
                time.sleep(2 ** attempt)
                continue
            return r
        raise SyncError(f"GitHub GET {path} kept failing (HTTP {r.status_code})")

    def commit(self) -> dict:
        if not self._commit:
            r = self._get(f"/repos/{REPO}/branches/{BRANCH}", "listing")
            if r.status_code != 200:
                raise SyncError(f"branch {BRANCH}: HTTP {r.status_code}")
            c = r.json()["commit"]
            self._commit = {"sha": c["sha"], "date": c["commit"]["committer"]["date"], "label": f"{REPO}@{BRANCH}"}
        return self._commit

    def listing(self, prefix: str) -> dict:
        if prefix == HOLD:  # one file: its blob SHA from the contents API (no download)
            r = self._get(f"/repos/{REPO}/contents/{HOLD}?ref={self.commit()['sha']}", "listing")
            return {HOLD: r.json()["sha"]} if r.status_code == 200 else {}
        r = self._get(f"/repos/{REPO}/git/trees/{self.commit()['sha']}:{prefix}?recursive=1", "listing")
        if r.status_code == 404:
            return {}
        if r.status_code != 200:
            raise SyncError(f"listing {prefix}: HTTP {r.status_code}")
        j = r.json()
        if j.get("truncated"):
            raise SyncError(f"listing {prefix} came back truncated; refusing to guess")
        return {f"{prefix}/{e['path']}": e["sha"] for e in j["tree"] if e["type"] == "blob"}

    def read(self, path: str, sha: str) -> bytes:
        hit = self.cache / sha
        if hit.exists() and blob_sha(hit.read_bytes()) == sha:  # resumable: a re-run never downloads a file twice
            self.calls["cached"] += 1
            return hit.read_bytes()
        r = self._get(f"/repos/{REPO}/git/blobs/{sha}", "file", raw=True)  # raw: works past the 1 MB contents limit
        if r.status_code != 200 or blob_sha(r.content) != sha:
            raise SyncError(f"{path}: download failed or SHA mismatch")
        self.cache.mkdir(parents=True, exist_ok=True)
        hit.write_bytes(r.content)
        return r.content


def find_root(paths) -> list:
    """Every folder (as "a/b/" or "") under which a known prefix starts, shortest first."""
    roots = set()
    for n in paths:
        for p in PREFIXES:
            i = n.find(p + "/")
            if i == 0 or (i > 0 and n[i - 1] == "/"):
                roots.add(n[:i])
    return sorted(roots, key=len)


class Local:
    """A folder or a ZIP with the App branch's files at any depth (the root is detected)."""
    def __init__(self, path: str, kind: str):
        self.kind, self.path = kind, Path(path)
        self.calls = {"listing": 0, "file": 0, "cached": 0}
        if kind == "zip":
            self.zip = zipfile.ZipFile(self.path)
            self.files = [n for n in self.zip.namelist() if not n.endswith("/")]
            roots = find_root(self.files)
        elif not self.path.is_dir():
            raise SyncError(f"{path} is not a folder")
        elif any((self.path / p).is_dir() for p in PREFIXES):
            roots = [""]
        else:
            roots = find_root(str(Path(d).relative_to(self.path)).replace("\\", "/") + "/" for d, _, _ in os.walk(self.path))
        if not roots:
            raise SyncError(f"no {' / '.join(PREFIXES)} inside {path}")
        self.root = roots[0]

    def commit(self) -> dict:
        return {"sha": None, "date": None, "label": f"{self.kind}:{self.path}" + (f" (root {self.root!r})" if self.root else "")}

    def _bytes(self, rel: str) -> bytes:
        return self.zip.read(self.root + rel) if self.kind == "zip" else (self.path / self.root / rel).read_bytes()

    def listing(self, prefix: str) -> dict:
        self.calls["listing"] += 1
        if self.kind == "zip":
            rels = [n[len(self.root):] for n in self.files if n.startswith(self.root) and (n[len(self.root):] == prefix or n.startswith(self.root + prefix + "/"))]
        else:
            base = self.path / self.root / prefix
            rels = [prefix] if base.is_file() else [str(f.relative_to(self.path / self.root)).replace("\\", "/") for f in sorted(base.rglob("*")) if f.is_file()] if base.is_dir() else []
        return {r: blob_sha(self._bytes(r)) for r in sorted(rels)}

    def read(self, path: str, sha: str) -> bytes:
        self.calls["file"] += 1
        data = self._bytes(path)
        if blob_sha(data) != sha:
            raise SyncError(f"{path} changed while reading")
        return data


def open_source(kind: str, path: str | None = None):
    if kind == "github":
        return GitHub()
    if kind in ("dir", "zip"):
        if not path:
            raise SyncError(f"--source {kind} needs a PATH")
        return Local(path, kind)
    raise SyncError(f"unknown source {kind!r} (github | zip PATH | dir PATH)")


def zip_of(files: dict, root: str = "") -> bytes:
    """Test helper: an in-memory ZIP of {relative path: bytes} under an optional root folder."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for rel, data in files.items():
            z.writestr(root + rel, data)
    return buf.getvalue()
