"""Phase 91 (REQ-9102..9104): rules v1.0.0 session config, compact move log and exact replay (port of src/match/engine/v1.ts)."""
from .core import DIRS, LIVES, move, new_game

RULES_VERSION = "1.0.1"  # default for new sessions; every version in RULES_TUNING still replays exactly
RULES_TUNING = {"1.0.0": 4, "1.0.1": 5}
L2D = {"U": "up", "D": "down", "L": "left", "R": "right"}
D2L = {v: k for k, v in L2D.items()}


class MatchError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def merge_content(packs: list, excluded=()) -> list:
    """A (multi-)chapter session's content: pack sets concatenated in sorted chapter order, minus the excluded ids (mergeContent in v1.ts)."""
    out = set(excluded)
    return [x for p in sorted(packs, key=lambda p: p["chapter"]) for x in p["sets"] if x["set_id"] not in out]


def make_config(seed: int, level: int, chapter_id: str, rows: int = 5, cols: int = 5, content_hash: str | None = None, rules_version: str = RULES_VERSION,
                chapter_ids: list | None = None, excluded_set_ids: list | None = None) -> dict:
    if rules_version not in RULES_TUNING:
        raise MatchError("rules_version_mismatch", f"unknown rules {rules_version}")
    c = {"rules_version": rules_version, "tuning": RULES_TUNING[rules_version], "rows": rows, "cols": cols, "lives": LIVES,
         "seed": seed & 0xFFFFFFFF, "level": level, "chapter_id": chapter_id}
    if content_hash:
        c["content_hash"] = content_hash
    if chapter_ids and len(chapter_ids) > 1:  # multi-chapter session (W5b): sorted ids, chapter_id = the first
        c["chapter_ids"], c["excluded_set_ids"] = sorted(chapter_ids), sorted(excluded_set_ids or [])
    return c


def check_config(c: dict) -> None:
    if c.get("rules_version") not in RULES_TUNING:
        raise MatchError("rules_version_mismatch", f"log rules {c.get('rules_version')}, engine knows {sorted(RULES_TUNING)}")
    if c.get("tuning") != RULES_TUNING[c["rules_version"]]:
        raise MatchError("bad_config", f"rules {c['rules_version']} is tuning {RULES_TUNING[c['rules_version']]}")
    ok = all(isinstance(c.get(k), int) and not isinstance(c.get(k), bool) for k in ("rows", "cols", "lives", "seed", "level"))
    if not ok or not (3 <= c["rows"] <= 8 and 3 <= c["cols"] <= 8 and 1 <= c["lives"] <= 9 and 1 <= c["level"] <= 100):
        raise MatchError("bad_config", "config out of range")


def decode_moves(s: str) -> list:
    out = []
    for ch in s:
        if ch not in L2D:
            raise MatchError("bad_moves", f"bad move letter {ch!r}")
        out.append(L2D[ch])
    return out


def encode_moves(dirs) -> str:
    return "".join(D2L[d] for d in dirs)


def start(config: dict, content: list):
    check_config(config)
    return new_game(content, config["level"], config["seed"], rows=config["rows"], cols=config["cols"], tuning=RULES_TUNING[config["rules_version"]], lives=config["lives"])


def replay(log: dict, content: list, keep_events: bool = True):
    """Exact replay of a move log (no-ops included). A different rules version is refused (rules_version_mismatch)."""
    if log.get("rules_version") not in RULES_TUNING or (log.get("config") or {}).get("rules_version") != log.get("rules_version"):
        raise MatchError("rules_version_mismatch", f"log rules {log.get('rules_version')}, engine knows {sorted(RULES_TUNING)}")
    moves = log.get("moves")
    if not isinstance(moves, str) or log.get("n") != len(moves):
        raise MatchError("bad_moves", "n does not match the moves")
    s, ev = start(log["config"], content)
    by_id = {x["set_id"]: x for x in content}
    events = [ev] if keep_events else None
    for d in decode_moves(moves):
        s, e = move(s, d, content, by_id)
        if keep_events:
            events.append(e)
    return s, events


__all__ = ["RULES_VERSION", "MatchError", "make_config", "merge_content", "check_config", "decode_moves", "encode_moves", "start", "replay", "DIRS"]
