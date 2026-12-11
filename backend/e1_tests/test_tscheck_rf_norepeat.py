import httpx
from rf_helpers import guest, sprint, finish


def test_three_sprints_no_repeats_recent_last():
    h = guest()
    with httpx.Client(timeout=30) as c:
        seen = set()
        for i in range(3):
            s = sprint(c, h)
            ids = [x["id"] for x in s["cards"]]
            prompts = [x.get("prompt") or x.get("q") or x["id"] for x in s["cards"]]
            assert len(set(ids)) == 30 and len(set(prompts)) == 30, f"repeat within sprint {i}"
            # LoM has 283 cards, so 3x30 must all be unseen
            assert not (set(ids) & seen), f"sprint {i} reused recent cards while unseen ones exist"
            seen |= set(ids)
            finish(c, h, s)
