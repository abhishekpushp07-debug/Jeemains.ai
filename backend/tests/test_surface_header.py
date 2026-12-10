# CEO data pipeline: the surface label (jl_proxy.surface_header) goes to the website only on sign-up, test start and
# submit, only as android / ios / web, and only on POST.
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from jl_proxy import surface_header  # noqa: E402


def test_only_three_calls_and_three_values():
    assert surface_header("POST", "auth/phone/signup", "android") == {"X-JL-Surface": "android"}
    assert surface_header("POST", "sets/abc-1/start", "iOS") == {"X-JL-Surface": "ios"}
    assert surface_header("POST", "attempts/9f/submit", "web") == {"X-JL-Surface": "web"}
    assert surface_header("POST", "auth/phone", "android") == {}           # sign-in is not a sign-up
    assert surface_header("GET", "sets/abc/start", "android") == {}
    assert surface_header("POST", "attempts/9f/answers", "android") == {}
    assert surface_header("POST", "sets/a/b/start", "android") == {}
    assert surface_header("POST", "auth/phone/signup", "desktop") == {}
    assert surface_header("POST", "auth/phone/signup", "") == {}
