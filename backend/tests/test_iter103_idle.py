"""Root (iteration 103): postgate alerts when a lane is idle > 10 min while it still has queued work."""
import json, os, time
from datetime import datetime, timezone
from features.witcards.engine import postgate as P


def _hb(tmp, name, state, age_s, out_age_s):
    now = time.time()
    iso = lambda t: datetime.fromtimestamp(t, timezone.utc).isoformat(timespec="seconds")
    json.dump({"name": name, "state": state, "at": iso(now - age_s), "last_output_at": iso(now - out_age_s), "reason": "exit 42"},
              open(os.path.join(tmp, f"{name}.json"), "w"))


def test_idle_alerts(tmp_path, monkeypatch):
    import glob as G
    real = G.glob
    monkeypatch.setattr(G, "glob", lambda pat: real(str(tmp_path / "*.json")) if "lane_heartbeat" in pat else real(pat))
    monkeypatch.setattr(P, "queued", lambda n: "" if n == "idlefree" else "work")
    P._alerted.clear()
    _hb(tmp_path, "silent", "running", 20, 11 * 60)      # running, no output 11 min -> alert
    _hb(tmp_path, "fresh", "running", 20, 60)            # running and talking -> no alert
    _hb(tmp_path, "dead", "running", 400, 400)           # heartbeat stale (watchdog gone) -> alert
    _hb(tmp_path, "stopped", "stopped", 12 * 60, 12 * 60)  # stopped 12 min with work -> alert
    _hb(tmp_path, "idlefree", "stopped", 12 * 60, 12 * 60)  # stopped but nothing queued -> no alert
    _hb(tmp_path, "finished", "done", 60 * 60, 60 * 60)  # done -> no alert
    names = {a.split()[1].rstrip(":") for a in P.idle_check()}
    assert names == {"silent", "dead", "stopped"}, names
    assert P.idle_check() == []  # once per lane per 10 min
