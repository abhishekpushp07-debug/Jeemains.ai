"""root 30 Dec: size caps for lane / watchdog / browser-timing logs (watchdog.log_cap_guard)."""
import os

from features.witcards.engine.watchdog import LOG_CAPS, log_cap_guard


def test_log_cap_rotates_and_trims(tmp_path):
    a, b = tmp_path / "w.log", tmp_path / "t.jsonl"
    a.write_bytes(b"x" * (2 << 20))
    b.write_bytes(b"".join(b'{"i": %d}\n' % i for i in range(300000)))  # ~3 MB of lines
    size_b = b.stat().st_size
    cut = log_cap_guard(caps=[(str(a), 1, 0), (str(b), 1, 1)])
    assert {f for f, _ in cut} == {str(a), str(b)}
    assert not a.exists() and (tmp_path / "w.log.1").stat().st_size == 2 << 20  # rotated, one old copy
    tail = b.read_bytes()
    assert len(tail) <= 1 << 20 and tail.startswith(b'{"i": ') and tail.endswith(b"}\n") and len(tail) < size_b  # whole lines kept
    assert log_cap_guard(caps=[(str(b), 1, 1)]) == []  # under the cap: untouched


def test_caps_cover_the_three_logs():
    pats = [p for p, _, _ in LOG_CAPS]
    assert "/app/backend/data/witcards_watchdog.log" in pats and any("browser_check_timings" in p for p in pats)
    assert any(p.endswith(".runlogs/*.log") for p in pats) and all(cap <= 20 for _, cap, _ in LOG_CAPS)
    assert os.path.exists("/app/backend/features/witcards/engine/watchdog.py")
