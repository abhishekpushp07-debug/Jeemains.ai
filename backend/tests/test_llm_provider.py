"""Owner task (28 Dec): Anthropic-first LLM routing with the call site's exact Emergent LlmChat code as the automatic fallback.
A fake ANTHROPIC_API_KEY is set in THIS test process only (monkeypatch), never in .env."""
import asyncio
import sys
import types

import httpx
import pytest

from features.llm import provider as llm


def test_empty_or_missing_key_means_not_available(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    assert llm.anthropic_available() is False
    monkeypatch.setenv("ANTHROPIC_API_KEY", "   ")
    assert llm.anthropic_available() is False


def _fake_sdk(monkeypatch, create):
    mod = types.ModuleType("anthropic")

    class AsyncAnthropic:  # noqa: D401
        def __init__(self, **kw):
            assert kw["timeout"] <= 60 and kw["max_retries"] <= 1
            self.messages = types.SimpleNamespace(create=create)
    mod.AsyncAnthropic = AsyncAnthropic
    monkeypatch.setitem(sys.modules, "anthropic", mod)


def test_failing_anthropic_falls_back_to_emergent(monkeypatch, caplog):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test-FAKE-not-a-key")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)  # no OpenAI key: the chain starts at Anthropic -> Emergent

    async def boom(**kw):
        raise PermissionError("credit balance too low for sk-ant-test-FAKE-not-a-key")
    _fake_sdk(monkeypatch, boom)
    called = []

    async def emergent():
        called.append(1)
        return "from emergent", types.SimpleNamespace(input_tokens=3, output_tokens=2)
    out = asyncio.run(llm.complete("gemini-2.5-flash", "sys", [llm.user_message("hi")], fallback=emergent, with_usage=True))
    assert out[0] == "from emergent" and called == [1] and llm.last["provider"] == "emergent"
    assert "sk-ant-test-FAKE" not in (llm.last["error"] or "") and "[redacted]" in llm.last["error"]
    assert "sk-ant" not in caplog.text and "PermissionError" in caplog.text  # one line, class name only
    assert "anthropic call failed (PermissionError); falling back to Emergent" in caplog.text


def test_anthropic_success_never_calls_emergent(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test-FAKE-not-a-key")
    seen = {}

    async def ok(**kw):
        seen.update(kw)
        return types.SimpleNamespace(content=[types.SimpleNamespace(type="text", text="Hello "), types.SimpleNamespace(type="text", text="world")],
                                     usage=types.SimpleNamespace(input_tokens=11, output_tokens=2))
    _fake_sdk(monkeypatch, ok)

    async def emergent():
        raise AssertionError("Emergent must not be called")
    img = "iVBORw0KGgoAAAANSUhEUg"
    text, usage = asyncio.run(llm.complete("gemini-3.1-pro-preview", "be brief", [llm.user_message("look", [img])], fallback=emergent, with_usage=True,
                                           params={"max_tokens": 77}))
    assert text == "Hello world" and usage.input_tokens == 11 and llm.last["provider"] == "anthropic"
    assert seen["model"] == "claude-sonnet-4-5-20250929" and seen["max_tokens"] == 77 and seen["system"] == "be brief"
    blk = seen["messages"][0]["content"][0]
    assert blk == {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": img}}
    assert asyncio.run(llm.anthropic_text("x-unknown", "", [llm.user_message("hi")])) == "Hello world"
    assert llm.anthropic_model("unknown-model") == "claude-sonnet-4-5-20250929"


@pytest.mark.parametrize("path", ["/api/llm/provider-check"])
def test_provider_check_is_locked_in_production(monkeypatch, path):
    from server import app
    import core.lockdown as lk
    monkeypatch.setattr(lk, "production", lambda: True, raising=False)
    from features.colleges import mode
    monkeypatch.setattr(mode, "production", lambda: True)

    async def go():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t") as c:
            return await c.get(path)
    assert asyncio.run(go()).status_code == 404
    assert path in lk.DEV_PATHS
