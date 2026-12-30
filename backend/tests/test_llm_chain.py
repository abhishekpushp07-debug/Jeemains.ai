"""Owner order (30 Dec): the text chain OpenAI (gpt-6.2-sol, every class) -> Anthropic -> Emergent. Mocked SDKs only (no paid call); fake keys live in this
test process only (monkeypatch), never in .env."""
import asyncio
import sys
import types

import pytest

from features.llm import provider as llm

A_KEY, O_KEY = "sk-ant-test-FAKE-not-a-key", "sk-proj-test-FAKE-not-a-key"


def _anthropic(monkeypatch, create):
    mod = types.ModuleType("anthropic")

    class AsyncAnthropic:
        def __init__(self, **kw):
            self.messages = types.SimpleNamespace(create=create)
    mod.AsyncAnthropic = AsyncAnthropic
    monkeypatch.setitem(sys.modules, "anthropic", mod)


def _openai(monkeypatch, create, ids=("gpt-5", "gpt-5.5", "gpt-5.5-mini", "gpt-5-mini", "gpt-4o")):
    mod = types.ModuleType("openai")
    made = []

    class _Models:
        async def _gen(self):
            for i in ids:
                yield types.SimpleNamespace(id=i)

        def list(self):
            return self._gen()

    class AsyncOpenAI:
        def __init__(self, **kw):
            made.append(kw)
            self.chat = types.SimpleNamespace(completions=types.SimpleNamespace(create=create))
            self.models = _Models()

        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return False
    mod.AsyncOpenAI = AsyncOpenAI
    monkeypatch.setitem(sys.modules, "openai", mod)
    monkeypatch.setattr(llm, "_oa_ids", {})
    return made


def _oa_reply(text="from openai"):
    return types.SimpleNamespace(choices=[types.SimpleNamespace(message=types.SimpleNamespace(content=text))],
                                 usage=types.SimpleNamespace(prompt_tokens=9, completion_tokens=4, prompt_tokens_details=types.SimpleNamespace(cached_tokens=2)))


async def _boom_a(**kw):
    raise PermissionError(f"Your credit balance is too low ({A_KEY})")


def _keys(monkeypatch, a=A_KEY, o=O_KEY):
    for k, v in (("ANTHROPIC_API_KEY", a), ("OPENAI_API_KEY", o)):
        if v is None:
            monkeypatch.delenv(k, raising=False)
        else:
            monkeypatch.setenv(k, v)


def test_openai_first_answers_anthropic_and_emergent_not_called(monkeypatch, caplog):
    _keys(monkeypatch)

    async def never(**kw):
        raise AssertionError("Anthropic must not be called when OpenAI answers")
    _anthropic(monkeypatch, never)
    seen = {}

    async def ok(**kw):
        seen.update(kw)
        return _oa_reply()
    made = _openai(monkeypatch, ok)

    async def emergent():
        raise AssertionError("Emergent must not be called")
    text, usage = asyncio.run(llm.complete("gemini-3.1-pro-preview", "be brief", [llm.user_message("hi")], fallback=emergent, with_usage=True))
    assert text == "from openai" and llm.last["provider"] == "openai" and usage.provider == "openai"
    assert (usage.input_tokens, usage.output_tokens, usage.cache_read_input_tokens) == (9, 4, 2)
    assert seen["model"] == "gpt-6.2-sol" and seen["messages"][0] == {"role": "system", "content": "be brief"} and "temperature" not in seen
    assert seen["reasoning_effort"] == "low" and all(m["timeout"] <= 60 and m["max_retries"] <= 1 for m in made)
    assert "call failed" not in caplog.text


def test_openai_fails_anthropic_answers(monkeypatch, caplog):
    _keys(monkeypatch)

    class APIStatusError(Exception):
        pass

    async def bad(**kw):
        raise APIStatusError(f"500 upstream ({O_KEY})")
    _openai(monkeypatch, bad)

    async def ok(**kw):
        return types.SimpleNamespace(content=[types.SimpleNamespace(type="text", text="from anthropic")], usage=types.SimpleNamespace(input_tokens=1, output_tokens=1))
    _anthropic(monkeypatch, ok)

    async def emergent():
        raise AssertionError("Emergent must not be called")
    assert asyncio.run(llm.complete("gemini-2.5-flash", "", [llm.user_message("hi")], fallback=emergent)) == "from anthropic"
    assert llm.last["provider"] == "anthropic" and "openai call failed (APIStatusError); trying Anthropic" in caplog.text
    assert O_KEY not in caplog.text and O_KEY not in llm.last["openai_error"]


def test_both_fail_then_emergent(monkeypatch, caplog):
    _keys(monkeypatch)
    _anthropic(monkeypatch, _boom_a)

    class AuthenticationError(Exception):
        pass

    async def bad(**kw):
        raise AuthenticationError(f"Incorrect API key provided: {O_KEY}")
    _openai(monkeypatch, bad)

    async def emergent():
        return "from emergent", types.SimpleNamespace(input_tokens=3, output_tokens=2)
    text, usage = asyncio.run(llm.complete("gemini-2.5-flash", "s", [llm.user_message("hi")], fallback=emergent, with_usage=True))
    assert text == "from emergent" and llm.last["provider"] == "emergent" and usage.provider == "emergent"
    assert "openai call failed (AuthenticationError); trying Anthropic" in caplog.text
    assert "anthropic call failed (PermissionError); falling back to Emergent" in caplog.text
    assert O_KEY not in caplog.text and "sk-" not in caplog.text
    assert O_KEY not in llm.last["openai_error"] and "[redacted]" in llm.last["openai_error"]


@pytest.mark.parametrize("a,o", [("  ", "  "), (None, None), ("", None)])
def test_empty_keys_are_skipped(monkeypatch, a, o):
    _keys(monkeypatch, a, o)

    async def never(**kw):
        raise AssertionError("no SDK call without a key")
    _anthropic(monkeypatch, never)
    _openai(monkeypatch, never)
    assert not llm.anthropic_available() and not llm.openai_available()

    async def emergent():
        return "e"
    assert asyncio.run(llm.complete("gemini-2.5-flash", "", [llm.user_message("hi")], fallback=emergent)) == "e"


def test_openai_only_when_anthropic_key_missing(monkeypatch, caplog):
    _keys(monkeypatch, a=None)

    async def ok(**kw):
        return _oa_reply("o")
    _openai(monkeypatch, ok)
    assert asyncio.run(llm.complete("gemini-2.5-flash", "", [llm.user_message("hi")], fallback=None)) == "o"
    assert "anthropic" not in caplog.text


def test_empty_openai_answer_moves_on(monkeypatch, caplog):
    _keys(monkeypatch, a=None)

    async def empty(**kw):
        return _oa_reply("")
    _openai(monkeypatch, empty)

    async def emergent():
        return "e"
    assert asyncio.run(llm.complete("gemini-2.5-flash", "", [llm.user_message("hi")], fallback=emergent)) == "e"
    assert "openai call failed (RuntimeError); falling back to Emergent" in caplog.text


def test_image_parts_map_to_data_urls():
    png = "iVBORw0KGgoAAAANSUhEUg"
    msgs = llm.openai_messages("sys", [llm.user_message("look", [png, "/9j/4AAQSkZJRg"]), {"role": "assistant", "content": "ok"}])
    assert msgs[0] == {"role": "system", "content": "sys"}
    assert msgs[1]["content"] == [{"type": "image_url", "image_url": {"url": f"data:image/png;base64,{png}"}},
                                  {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64,/9j/4AAQSkZJRg"}},
                                  {"type": "text", "text": "look"}]
    assert msgs[2] == {"role": "assistant", "content": "ok"}


def test_every_class_maps_to_sol_even_when_listing_fails(monkeypatch):
    _keys(monkeypatch)

    class _Bad:
        def list(self):
            raise RuntimeError("down")
    mod = types.ModuleType("openai")

    class AsyncOpenAI:
        def __init__(self, **kw):
            self.models = _Bad()

        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return False
    mod.AsyncOpenAI = AsyncOpenAI
    monkeypatch.setitem(sys.modules, "openai", mod)
    monkeypatch.setattr(llm, "_oa_ids", {})
    assert asyncio.run(llm.resolve_openai_models()) == {"big": "gpt-6.2-sol", "mini": "gpt-6.2-sol", "listed": None}
    m = llm.OPENAI_MODEL_MAP()
    assert set(m.values()) == {"gpt-6.2-sol"} and {"claude-sonnet-5-5", "gemini-2.5-flash", "gemini-3.1-pro-preview"} <= set(m) | {"claude-sonnet-5-5"}


def test_p134b_writer_is_not_in_the_chain():
    """round 1 called Emergent directly; round 2 (Change 2) calls provider.openai_text directly - never the fallback chain"""
    src = open("features/match/neet134b.py").read()
    assert "provider.complete(" not in src and "llm.complete(" not in src and "provider.openai_text(" in src
