"""Q-113: p95 ms of GET /rf/daily/board and GET /rf/daily while 500 test-board players start and finish within 60 s
(QA day 2020-03-02, "t19…" guests only: the real board is never touched). The QA clock is switched off at the end."""
import concurrent.futures as cf
import statistics
import subprocess
import threading
import time
import uuid

import requests

B = "http://localhost:8001/api"
PLAYERS, WINDOW, POLLERS = 500, 60, 30
lat: dict = {"board": [], "status": []}
stop = threading.Event()


def finisher(k):
    time.sleep(WINDOW * k / PLAYERS)
    h = {"X-Guest-Id": "t19load" + uuid.uuid4().hex[:10]}
    s = requests.Session()
    s.post(f"{B}/rf/daily/start", headers=h, json={"exam": "JEE"})
    s.post(f"{B}/rf/daily/finish", headers=h, json={"exam": "JEE"})


def poller(k):
    s, h = requests.Session(), {"X-Guest-Id": f"t19poll{k:03d}"}
    while not stop.is_set():
        for name, url in (("board", f"{B}/rf/daily/board?exam=JEE"), ("status", f"{B}/rf/daily?exam=JEE")):
            t = time.perf_counter()
            s.get(url, headers=h)
            lat[name].append((time.perf_counter() - t) * 1000)
        time.sleep(0.5)


def p95(xs):
    return round(statistics.quantiles(xs, n=20)[18], 1)


if __name__ == "__main__":
    subprocess.run(["python", "-m", "features.daily.qa_clock", "2020-03-02T12:00:00"], cwd="/app/backend", check=True)
    time.sleep(1.5)
    try:
        polls = [threading.Thread(target=poller, args=(k,), daemon=True) for k in range(POLLERS)]
        [p.start() for p in polls]
        with cf.ThreadPoolExecutor(PLAYERS) as ex:  # one thread per player: each waits for its own moment in the 60 s
            list(ex.map(finisher, range(PLAYERS)))
        stop.set()
        [p.join() for p in polls]
        b = requests.get(f"{B}/rf/daily/board?exam=JEE", headers={"X-Guest-Id": "t19poll000"}).json()
        print(f"Q-113 players on the test board: {b['players']} | board p95 {p95(lat['board'])} ms (n={len(lat['board'])}) | status p95 {p95(lat['status'])} ms (n={len(lat['status'])})")
    finally:
        subprocess.run(["python", "-m", "features.daily.qa_clock", "off"], cwd="/app/backend", check=True)
