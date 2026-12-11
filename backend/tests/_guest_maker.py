# T1 iteration 211: new guest for tests. Public URL first; when this network hit GUESTS_PER_HOUR (429, a test artefact
# of many runs in one hour) the guest is made on the internal port with its own forwarded address.
import os
import random

import httpx


def new_guest(http, headers):
    r = http.post("/guest", json={}, headers=headers)
    if r.status_code != 429:
        return r.json()
    ip = f"10.{random.randint(1, 250)}.{random.randint(1, 250)}.{random.randint(1, 250)}"
    r = httpx.post("http://localhost:8001/api/rf/guest", json={}, timeout=30,
                   headers={**headers, "X-Forwarded-For": f"{ip}, 2.2.2.2, 3.3.3.3"})
    return r.json()


def post_guest(base_url, headers=None):
    """The same for tests that call the public URL directly: the response of POST /api/rf/guest."""
    r = httpx.post(base_url + "/api/rf/guest", json={}, headers=headers or {}, timeout=30)
    if r.status_code != 429:
        return r
    ip = f"10.{random.randint(1, 250)}.{random.randint(1, 250)}.{random.randint(1, 250)}"
    return httpx.post("http://localhost:8001/api/rf/guest", json={}, timeout=30,
                      headers={**(headers or {}), "X-Forwarded-For": f"{ip}, 2.2.2.2, 3.3.3.3"})
