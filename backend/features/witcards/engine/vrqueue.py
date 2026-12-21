"""Root (20 Dec): kit-first visual passes as a supervised lane that survives a container restart.
Queue: /app/memory/product/phase74/vrepass_queue.json {"queue": [chapter, ...], "done": {chapter: result}}.
A chapter is recorded once done and never re-paid; a chapter a fill lane is working on is skipped until it is free.
Run under the watchdog:  python -m features.witcards.engine.watchdog vrepass -- python -m features.witcards.engine.vrqueue"""
import json
import os
import sys
import time

from . import vrepass as V
from .core import CapReached
from .watchdog import held_exit

QUEUE = "/app/memory/product/phase74/vrepass_queue.json"
CAP = 1.0  # root: at most $1 a chapter; "caps" in the queue file sets a lower one (Biology rerun: $0.30)
T0 = time.time()


def _code_changed() -> bool:
    import glob
    return any(os.path.getmtime(f) > T0 for f in glob.glob("/app/backend/features/witcards/engine/*.py"))


def _load() -> dict:
    q = json.load(open(QUEUE)) if os.path.exists(QUEUE) else {}
    q.setdefault("queue", [])
    q.setdefault("done", {})
    return q


def _save(q: dict):
    tmp = QUEUE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(q, f, indent=1)
    os.replace(tmp, QUEUE)


def main():
    while True:
        held_exit()  # checkpoint: the last chapter is saved
        if _code_changed():  # new kit families / gates: a fresh process (watchdog exit 75), nothing re-paid
            print("VRQUEUE-RELOAD code changed since start", flush=True)
            sys.exit(75)
        q = _load()
        todo = [c for c in q["queue"] if c not in q["done"]]
        if not todo:
            print("VRQUEUE-END", flush=True)
            return
        free = [c for c in todo if c.split("@")[0] not in V.busy()]  # "chapter@tag": a second pass of a chapter (e.g. @bio7)
        if not free:
            time.sleep(300)  # every queued chapter is being filled: wait for one to finish
            continue
        item = free[0]
        ch = item.split("@")[0]
        try:
            o = V.chapter(ch, float(q.get("caps", {}).get(item, CAP)), tag=("-" + item.split("@")[1]) if "@" in item else "")
        except (ConnectionError, OSError, TimeoutError) as e:  # a transient object-store / network error: same chapter again, nothing re-paid past its cap
            print("VRQUEUE-RETRY", item, type(e).__name__, str(e)[:120], flush=True)
            time.sleep(60)
            continue
        except CapReached as e:
            print("VREPASS-CAP", ch, str(e)[:160], flush=True)
            if " bucket" in str(e) or "global" in str(e):
                return
            o = {"chapter": ch, "stopped": str(e)[:160]}
        q = _load()
        q["done"][item] = o
        _save(q)
        print("VREPASS", json.dumps(o), flush=True)


if __name__ == "__main__":
    from .supervised import require_preview
    require_preview("visual repass")
    main()
    sys.exit(0)
