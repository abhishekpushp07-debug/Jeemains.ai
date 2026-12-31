"""JRN-109 via the real ingress (preview URL). Afterwards run seed_test to clear per-IP limits."""
import httpx, random, subprocess
# iteration_151: the preview host changed; read the app's own public backend URL instead of an old hard-coded host (which 404s)
PUB = next(l.split("=", 1)[1].strip() for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")) + "/api"


def test_forged_xff_does_not_bypass_ip_limit():
    codes = []
    with httpx.Client(timeout=30) as cl:
        for i in range(40):
            ph = f"60000004{i:02d}"
            r = cl.post(f"{PUB}/account/signin", json={"phone": ph, "pin": "0000"},
                        headers={"X-Forwarded-For": f"{random.randint(1,223)}.{random.randint(0,255)}.{random.randint(0,255)}.{i+1}"})
            codes.append(r.status_code)
    subprocess.run(["python3", "-m", "features.accounts.seed_test"], cwd="/app/backend", capture_output=True, timeout=120)
    print(codes)
    assert 429 in codes, codes
    first = codes.index(429)
    assert first <= 30, codes
