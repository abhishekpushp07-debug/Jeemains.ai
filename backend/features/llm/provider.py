"""LLM provider routing (owner task, 28 Dec 2026): text calls go to the Anthropic API when the project secret ANTHROPIC_API_KEY is
set; on ANY failure (or no key) the call site's own Emergent LlmChat code runs unchanged as the fallback.
- The key is read only via os.environ.get("ANTHROPIC_API_KEY"); it is never logged, echoed or returned.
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
_MEDIA = (("/9j/", "image/jpeg"), ("iVBOR", "image/png"), ("UklGR", "image/webp"), ("R0lGOD", "image/gif"))


def anthropic_model(model: str) -> str:
    if model in (DEFAULT_MODEL, HAIKU):  # P134b: an Anthropic id passed directly is used as is (was: every unknown name -> Sonnet)
        return model
    return ANTHROPIC_MODEL_MAP.get(model, DEFAULT_MODEL)


def anthropic_available() -> bool:
    return bool((os.environ.get("ANTHROPIC_API_KEY") or "").strip())


def image_block(b64: str) -> dict:
    """A base64 image (as the call sites pass to LlmChat's ImageContent) as an Anthropic image content block."""
    media = next((m for p, m in _MEDIA if b64.startswith(p)), "image/jpeg")
    return {"type": "image", "source": {"type": "base64", "media_type": media, "data": b64}}


def user_message(text: str, images: list[str] | None = None) -> dict:
    return {"role": "user", "content": [*(image_block(i) for i in images or []), {"type": "text", "text": text}]}


def sanitize(text: str) -> str:
    """Error text safe to show: the key (and anything key-shaped) is never included."""
    key = (os.environ.get("ANTHROPIC_API_KEY") or "").strip()
    t = str(text or "")
    if key:
        t = t.replace(key, "[redacted]")
    return re.sub(r"sk-ant-[A-Za-z0-9_\-]+", "[redacted]", t)[:500]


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


last = {"provider": None, "error": None}  # the last call's provider + sanitised Anthropic error (read by /api/llm/provider-check)


async def complete(model: str, system: str, messages: list[dict], max_tokens: int = 2048, *, fallback=None, with_usage: bool = False, params: dict | None = None):
    last.update(provider=None, error=None)
    if anthropic_available():
        p = params or {}
        try:
            text, usage = await _anthropic(model, system, messages, int(p.get("max_tokens") or max_tokens), p.get("temperature"))
            last["provider"] = "anthropic"
            return (text, usage) if with_usage else text
        except Exception as e:  # noqa: BLE001  ANY failure -> the Emergent path (one line, class name only)
            log.warning("anthropic call failed (%s); falling back to Emergent", type(e).__name__)
            last["error"] = sanitize(f"{type(e).__name__}: {e}")
    if fallback is None:
        raise RuntimeError("no Anthropic key / Anthropic failed and no Emergent fallback was given")
    out = await fallback()
    last["provider"] = "emergent"
    return out
