"""GET /api/llm/provider-check (owner task): runs ONE one-line test prompt only when called, never on startup or normal requests.
Production: 404 (core/lockdown.py DEV_PATHS). The Anthropic error text is sanitised (the key can never appear)."""
import os

from fastapi import APIRouter

from features.llm import provider as llm

router = APIRouter(prefix="/llm", tags=["llm"])


@router.get("/provider-check")
async def provider_check():
    async def emergent():
        from emergentintegrations.llm.chat import LlmChat, UserMessage
        chat = LlmChat(api_key=os.environ["EMERGENT_LLM_KEY"], session_id="provider-check", system_message="Reply with one word.").with_model("gemini", "gemini-2.5-flash")
        return await chat.send_message(UserMessage(text="Say OK."))
    try:
        await llm.complete("gemini-2.5-flash", "Reply with one word.", [llm.user_message("Say OK.")], max_tokens=10, fallback=emergent)
        failed = None
    except Exception as e:  # noqa: BLE001
        failed = llm.sanitize(f"{type(e).__name__}: {e}")
    return {"anthropic_available": llm.anthropic_available(), "provider_used": llm.last["provider"], "anthropic_error": llm.last["error"],
            **({"emergent_error": failed} if failed else {})}
