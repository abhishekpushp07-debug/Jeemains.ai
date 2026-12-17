"""Root: lower Gemini 3 Flash thinking cost through the proxy, measured on the FIRST rollout chapter (do not run before go).
Each candidate param set re-runs the verify pass on the three wrong cards root named (phase61/sensitivity_cards.json); a
candidate the proxy refuses is skipped. The cheapest one that still flags all three is written to verify.THINKING_FILE.
    cd /app/backend && python -m features.witcards.engine.calibrate_thinking --bucket physics"""
import argparse
import json

from . import verify as V
from .core import Run

CARDS = "/app/memory/product/phase61/sensitivity_cards.json"
CANDIDATES = [
    {},  # today's default (high thinking)
    {"reasoning_effort": "low"},
    {"thinking_level": "low"},
    {"thinking": {"type": "enabled", "budget_tokens": 1024}},
    {"extra_body": {"thinking_config": {"thinking_level": "low"}}},
    {"extra_body": {"generationConfig": {"thinkingConfig": {"thinkingBudget": 1024}}}},
]


def main(bucket: str):
    cards = json.load(open(CARDS))
    run = Run("rollout-thinking-calibration", cap=0.25, bucket=bucket)
    res = []
    for cand in CANDIDATES:
        run.tag = "rollout-thinking-calibration"
        before = run.spent()
        json.dump({"params": cand}, open(V.THINKING_FILE, "w"))
        try:
            out = V.verify(run, cards)
        except Exception as e:  # noqa: BLE001 -- the proxy refuses an unsupported param: skip it
            res.append({"params": cand, "error": str(e)[:160]})
            continue
        res.append({"params": cand, "usd": round(run.spent() - before, 5), "all_flagged": all(v.get("agree") is False for v in out),
                    "issues": [v.get("issues") for v in out]})
    ok = sorted((r for r in res if r.get("all_flagged")), key=lambda r: r["usd"])
    json.dump({"params": ok[0]["params"] if ok else {}, "trials": res}, open(V.THINKING_FILE, "w"), indent=1, ensure_ascii=False)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--bucket", default="physics")
    main(ap.parse_args().bucket)
