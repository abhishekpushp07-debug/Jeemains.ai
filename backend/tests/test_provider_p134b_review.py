# P134b provider review: anthropic_model mapping + anthropic_text with_usage (mocked _anthropic, no network)
import asyncio
from types import SimpleNamespace

from features.llm import provider as llm


def test_haiku_id_passes_through():
    assert llm.anthropic_model("claude-haiku-4-5-20251001") == "claude-haiku-4-5-20251001"
    assert llm.anthropic_model("claude-sonnet-4-5-20250929") == "claude-sonnet-4-5-20250929"


def test_emergent_names_map_as_before():
    assert llm.anthropic_model("gemini-2.5-flash") == llm.HAIKU
    assert llm.anthropic_model("gemini-2.5-flash-lite") == llm.HAIKU
    assert llm.anthropic_model("gemini-3-flash-preview") == llm.HAIKU
    assert llm.anthropic_model("claude-haiku-5-5") == llm.HAIKU
    assert llm.anthropic_model("gemini-3.1-pro-preview") == llm.DEFAULT_MODEL
    assert llm.anthropic_model("gpt-5.5") == llm.DEFAULT_MODEL
    assert llm.anthropic_model("claude-sonnet-5-5") == llm.DEFAULT_MODEL
    assert llm.anthropic_model("unknown-model") == llm.DEFAULT_MODEL


def test_anthropic_text_usage_and_default(monkeypatch):
    seen = {}

    async def fake(model, system, messages, max_tokens, temperature=None):
        seen.update(model=model, temperature=temperature, max_tokens=max_tokens)
        return "OUT", SimpleNamespace(input_tokens=10, output_tokens=5, provider="anthropic")

    monkeypatch.setattr(llm, "_anthropic", fake)
    t, u = asyncio.run(llm.anthropic_text(llm.HAIKU, "s", [llm.user_message("x")], 100, with_usage=True, temperature=0.2))
    assert t == "OUT" and u.input_tokens == 10 and u.output_tokens == 5
    assert seen == {"model": llm.HAIKU, "temperature": 0.2, "max_tokens": 100}
    assert asyncio.run(llm.anthropic_text(llm.HAIKU, "s", [llm.user_message("x")])) == "OUT"


def test_anthropic_text_has_no_fallback(monkeypatch):
    async def boom(*a, **k):
        raise RuntimeError("fail")

    monkeypatch.setattr(llm, "_anthropic", boom)
    try:
        asyncio.run(llm.anthropic_text(llm.HAIKU, "s", [llm.user_message("x")]))
        raise AssertionError("should raise")
    except RuntimeError as e:
        assert str(e) == "fail"
