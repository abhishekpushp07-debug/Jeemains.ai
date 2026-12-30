"""GET /api/llm/provider-check (owner task): runs one one-line test prompt per configured provider, only when called (never on startup
or normal requests). Each provider is called DIRECTLY, so the answer is honest about each one; provider_used is what the chain
(OpenAI gpt-6.2-sol -> Anthropic -> Emergent) would use right now. Production: 404 (core/lockdown.py DEV_PATHS). Errors are sanitised."""
import os

from fastapi import APIRouter

from features.llm import provider as llm

router = APIRouter(prefix="/llm", tags=["llm"])
SYSTEM, MSG = "Reply with one word.", "Say OK."


@router.get("/provider-check")
async def provider_check():
    out = {"openai_available": llm.openai_available(), "anthropic_available": llm.anthropic_available(), "provider_used": None,
           "openai_model": llm.SOL, "openai_error": None, "anthropic_error": None}
    if out["openai_available"]:
        try:
            await llm.openai_text("gemini-2.5-flash", SYSTEM, [llm.user_message(MSG)], max_tokens=10)
            out["provider_used"] = "openai"
            out["openai_model_listed"] = (await llm.resolve_openai_models()).get("listed")
        except Exception as e:  # noqa: BLE001
            out["openai_error"] = llm.sanitize(f"{type(e).__name__}: {e}")
    if out["anthropic_available"]:
        try:
            await llm.anthropic_text("gemini-2.5-flash", SYSTEM, [llm.user_message(MSG)], max_tokens=10)
            out["provider_used"] = out["provider_used"] or "anthropic"
        except Exception as e:  # noqa: BLE001
            out["anthropic_error"] = llm.sanitize(f"{type(e).__name__}: {e}")
    if out["provider_used"] is None:
        try:
            from emergentintegrations.llm.chat import LlmChat, UserMessage
            chat = LlmChat(api_key=os.environ["EMERGENT_LLM_KEY"], session_id="provider-check", system_message=SYSTEM).with_model("gemini", "gemini-2.5-flash")
            await chat.send_message(UserMessage(text=MSG))
            out["provider_used"] = "emergent"
        except Exception as e:  # noqa: BLE001
            out["emergent_error"] = llm.sanitize(f"{type(e).__name__}: {e}")
    return out
