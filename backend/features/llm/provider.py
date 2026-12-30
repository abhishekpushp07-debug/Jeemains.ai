"""LLM provider routing (owner tasks, 28 + 30 Dec 2026). Text calls run a fallback CHAIN: Anthropic -> OpenAI -> Emergent.
The first provider that answers wins; ANY failure (no credit, auth, 4xx/5xx, timeout, empty answer) moves on to the next one,
and a provider whose key is not set is skipped. Emergent is the call site's own LlmChat code, unchanged (`fallback`).
- Keys are read only via os.environ.get("ANTHROPIC_API_KEY") / ("OPENAI_API_KEY"); never logged, echoed or returned.
- Image GENERATION never comes here (it stays on Emergent). An image IN -> text OUT call passes the image as an Anthropic image block.
- complete(model, system, messages, max_tokens) -> str. Keyword-only extras:
    fallback:   async callable running the call site's EXACT current LlmChat code (used when Anthropic is unavailable or fails)
    with_usage: return (text, usage) - usage has input_tokens / output_tokens like LlmChat's, so cost logs keep working
    params:     the call site's LlmChat params; only max_tokens / temperature carry over to Anthropic
"""
import logging
import os
import re
from types import SimpleNamespace

log = logging.getLogger("llm.provider")
DEFAULT_MODEL = "claude-sonnet-4-5-20250929"
HAIKU = "claude-haiku-4-5-20251001"
# Every model name passed at the routed call sites today -> the Anthropic model id used for it
ANTHROPIC_MODEL_MAP = {
    "gemini-2.5-flash": HAIKU,            # colleges/research vision + medical_photos + site_facts, witcards engine health probe
    "gemini-2.5-flash-lite": HAIKU,       # witcards engine (cheap classification calls)
    "gemini-3-flash-preview": HAIKU,      # witcards engine (writer / checker flash calls)
    "gemini-3.1-pro-preview": DEFAULT_MODEL,  # witcards engine (pro calls)
    "gpt-5.5": DEFAULT_MODEL,             # witcards engine (OpenAI calls)
    "claude-haiku-5-5": HAIKU,            # witcards engine (Anthropic-named calls on the Emergent key)
    "claude-sonnet-5-5": DEFAULT_MODEL,
}
TIMEOUT_S = 60
# Our model names -> OpenAI ids: the Sonnet / Pro / gpt-5.5 class -> the best GPT-5.x, the Haiku / Flash class -> its mini.
# Resolved once per process from a FREE client.models.list() call (resolve_openai_models); these defaults are used if it fails.
OPENAI_DEFAULT = {"big": "gpt-5.5", "mini": "gpt-5-mini"}
_BIG_CLASS = {DEFAULT_MODEL, "gemini-3.1-pro-preview", "gpt-5.5", "claude-sonnet-5-5"}
_oa_ids: dict = {}
_MEDIA = (("/9j/", "image/jpeg"), ("iVBOR", "image/png"), ("UklGR", "image/webp"), ("R0lGOD", "image/gif"))


def anthropic_model(model: str) -> str:
    if model in (DEFAULT_MODEL, HAIKU):  # P134b: an Anthropic id passed directly is used as is (was: every unknown name -> Sonnet)
        return model
    return ANTHROPIC_MODEL_MAP.get(model, DEFAULT_MODEL)


def anthropic_available() -> bool:
    return bool((os.environ.get("ANTHROPIC_API_KEY") or "").strip())


def openai_available() -> bool:
    return bool((os.environ.get("OPENAI_API_KEY") or "").strip())


def _ver(i: str) -> tuple:
    """"gpt-5" -> (5, 0), "gpt-5.5" -> (5, 5), "gpt-5.10-mini" -> (5, 10)"""
    m = re.match(r"gpt-(\d+)(?:\.(\d+))?", i)
    return (int(m.group(1)), int(m.group(2) or 0)) if m else (0, 0)


def _gpt5(ids: list) -> dict:
    """Best plain GPT-5.x id (highest version; dated / mini / nano / chat / codex / audio / realtime / search variants excluded) + its
    mini (the same version's mini if listed, else the newest mini)."""
    plain = [i for i in ids if re.fullmatch(r"gpt-5(\.\d+)?", i)]
    minis = [i for i in ids if re.fullmatch(r"gpt-5(\.\d+)?-mini", i)]
    big = max(plain, key=_ver) if plain else OPENAI_DEFAULT["big"]
    mini = big + "-mini" if big + "-mini" in minis else (max(minis, key=_ver) if minis else OPENAI_DEFAULT["mini"])
    return {"big": big, "mini": mini}


async def resolve_openai_models() -> dict:
    """One FREE models.list() per process; any failure -> OPENAI_DEFAULT."""
    if not _oa_ids:
        try:
            from openai import AsyncOpenAI
            async with AsyncOpenAI(api_key=os.environ.get("OPENAI_API_KEY"), timeout=20, max_retries=1) as client:
                _oa_ids.update(_gpt5([m.id async for m in client.models.list()]))
        except Exception as e:  # noqa: BLE001
            log.warning("openai models.list failed (%s); using default model ids", type(e).__name__)
            _oa_ids.update(OPENAI_DEFAULT)
    return dict(_oa_ids)


def openai_model(model: str) -> str:
    ids = _oa_ids or OPENAI_DEFAULT
    return ids["big"] if model in _BIG_CLASS or ANTHROPIC_MODEL_MAP.get(model) == DEFAULT_MODEL else ids["mini"]


def OPENAI_MODEL_MAP() -> dict:  # noqa: N802  (a function: the ids are only known after models.list)
    return {m: openai_model(m) for m in [*ANTHROPIC_MODEL_MAP, DEFAULT_MODEL, HAIKU]}


def openai_messages(system: str, messages: list[dict]) -> list[dict]:
    """Our Anthropic-shaped messages -> OpenAI chat messages; an image block becomes an image_url data-URL part."""
    out = [{"role": "system", "content": system}] if system else []
    for m in messages:
        c = m.get("content")
        if isinstance(c, str):
            out.append({"role": m["role"], "content": c})
            continue
        parts = []
        for b in c or []:
            if b.get("type") == "image":
                src = b["source"]
                parts.append({"type": "image_url", "image_url": {"url": f"data:{src['media_type']};base64,{src['data']}"}})
            elif b.get("type") == "text":
                parts.append({"type": "text", "text": b["text"]})
        out.append({"role": m["role"], "content": parts})
    return out


def image_block(b64: str) -> dict:
    """A base64 image (as the call sites pass to LlmChat's ImageContent) as an Anthropic image content block."""
    media = next((m for p, m in _MEDIA if b64.startswith(p)), "image/jpeg")
    return {"type": "image", "source": {"type": "base64", "media_type": media, "data": b64}}


def user_message(text: str, images: list[str] | None = None) -> dict:
    return {"role": "user", "content": [*(image_block(i) for i in images or []), {"type": "text", "text": text}]}


def sanitize(text: str) -> str:
    """Error text safe to show: the keys (and anything key-shaped, sk-...) are never included."""
    t = str(text or "")
    for name in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "EMERGENT_LLM_KEY"):
        key = (os.environ.get(name) or "").strip()
        if key:
            t = t.replace(key, "[redacted]")
    return re.sub(r"sk-[A-Za-z0-9_\-]{6,}", "[redacted]", t)[:500]


async def _anthropic(model: str, system: str, messages: list[dict], max_tokens: int, temperature=None):
    from anthropic import AsyncAnthropic
    client = AsyncAnthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"), timeout=TIMEOUT_S, max_retries=1)
    kw = {"model": anthropic_model(model), "max_tokens": max_tokens, "messages": messages}
    if system:
        kw["system"] = system
    if temperature is not None:
        kw["temperature"] = temperature
    r = await client.messages.create(**kw)
    text = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
    u = getattr(r, "usage", None)
    return text, SimpleNamespace(input_tokens=int(getattr(u, "input_tokens", 0) or 0), output_tokens=int(getattr(u, "output_tokens", 0) or 0),
                                 cache_read_input_tokens=int(getattr(u, "cache_read_input_tokens", 0) or 0), provider="anthropic")


async def anthropic_text(model: str, system: str, messages: list[dict], max_tokens: int = 2048, *, with_usage: bool = False, temperature=None):
    """Anthropic only, no fallback (P134b's owner-funded writer). with_usage -> (text, usage) for the caller's own ledger."""
    text, usage = await _anthropic(model, system, messages, max_tokens, temperature)
    return (text, usage) if with_usage else text


async def _openai(model: str, system: str, messages: list[dict], max_tokens: int, model_id: str | None = None):
    from openai import AsyncOpenAI
    await resolve_openai_models()
    # GPT-5.x reasons first: low effort + headroom so the answer itself still fits; no temperature (GPT-5 takes the default only).
    # `async with` closes the HTTP client inside this event loop (a CLI's asyncio.run would otherwise log "Event loop is closed").
    async with AsyncOpenAI(api_key=os.environ.get("OPENAI_API_KEY"), timeout=TIMEOUT_S, max_retries=1) as client:
        r = await client.chat.completions.create(model=model_id or openai_model(model), messages=openai_messages(system, messages),
                                                 max_completion_tokens=max_tokens + 512, reasoning_effort="low")
    text = (r.choices[0].message.content or "") if r.choices else ""
    if not text.strip():
        raise RuntimeError("openai returned an empty answer")
    u = getattr(r, "usage", None)
    cached = getattr(getattr(u, "prompt_tokens_details", None), "cached_tokens", 0) or 0
    return text, SimpleNamespace(input_tokens=int(getattr(u, "prompt_tokens", 0) or 0), output_tokens=int(getattr(u, "completion_tokens", 0) or 0),
                                 cache_read_input_tokens=int(cached), provider="openai")


async def openai_text(model: str, system: str, messages: list[dict], max_tokens: int = 2048, *, with_usage: bool = False, model_id: str | None = None):
    """OpenAI only, no fallback (provider-check, the P134b round-2 writer). model_id pins an exact OpenAI id. with_usage -> (text, usage)."""
    text, usage = await _openai(model, system, messages, max_tokens, model_id)
    return (text, usage) if with_usage else text


last = {"provider": None, "error": None, "openai_error": None}  # the last call's provider + sanitised errors (/api/llm/provider-check)


async def complete(model: str, system: str, messages: list[dict], max_tokens: int = 2048, *, fallback=None, with_usage: bool = False, params: dict | None = None):
    last.update(provider=None, error=None, openai_error=None)
    p = params or {}
    mt = int(p.get("max_tokens") or max_tokens)
    oa = openai_available()
    if anthropic_available():
        try:
            text, usage = await _anthropic(model, system, messages, mt, p.get("temperature"))
            last["provider"] = "anthropic"
            return (text, usage) if with_usage else text
        except Exception as e:  # noqa: BLE001  ANY failure -> the next provider (one line, class name only)
            log.warning("anthropic call failed (%s); %s", type(e).__name__, "trying OpenAI" if oa else "falling back to Emergent")
            last["error"] = sanitize(f"{type(e).__name__}: {e}")
    if oa:
        try:
            text, usage = await _openai(model, system, messages, mt)
            last["provider"] = "openai"
            return (text, usage) if with_usage else text
        except Exception as e:  # noqa: BLE001
            log.warning("openai call failed (%s); falling back to Emergent", type(e).__name__)
            last["openai_error"] = sanitize(f"{type(e).__name__}: {e}")
    if fallback is None:
        raise RuntimeError("no provider key / every provider failed and no Emergent fallback was given")
    out = await fallback()
    last["provider"] = "emergent"
    if with_usage and isinstance(out, tuple) and len(out) == 2:
        try:
            setattr(out[1], "provider", "emergent")
        except Exception:  # noqa: BLE001  a usage object that refuses attributes still books its tokens
            pass
    return out
