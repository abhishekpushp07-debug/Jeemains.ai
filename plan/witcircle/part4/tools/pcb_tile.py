"""Witcircle part 4: NEET's middle Quiz tile, made from the owner's PCM picture (frontend/assets/images/pcm-tile.webp,
1 Dec 2026) by editing only its maths part: the pi symbol and its little graph become Biology (a DNA double helix and a
leaf), everything else stays as the owner made it. The result is cut to the original's size and its own rounded corners.

    python3 plan/witcircle/part4/tools/pcb_tile.py          # writes plan/witcircle/part4/pcb-tile-candidate.png
    python3 plan/witcircle/part4/tools/pcb_tile.py --app    # and frontend/assets/images/pcb-tile.webp

Runs once, by hand (the Emergent Universal Key, Gemini image editing); the app never calls a model for this."""
import asyncio
import base64
import io
import os
import sys
import uuid
from pathlib import Path

from PIL import Image
from emergentintegrations.llm.chat import ImageContent, LlmChat, UserMessage

SRC = Path("/app/frontend/assets/images/pcm-tile.webp")
OUT = Path("/app/plan/witcircle/part4/pcb-tile-candidate.png")
APP = Path("/app/frontend/assets/images/pcb-tile.webp")
PROMPT = (
    "Edit this app icon. Change ONLY the left red section: remove the golden pi symbol and the small graph above it, and "
    "draw instead a glowing golden DNA double helix with a small fresh green leaf beside it, in exactly the same glossy "
    "3D gold style, size and lighting as the other symbols. Keep the left section's colour, the gold frame, the rounded "
    "square shape, the blue section with the atom, the green section with the flask and molecule, the open book at the "
    "bottom, the glow and every other detail exactly as they are. No text, no letters, no numbers. Same square framing."
)


async def main():
    src = Image.open(SRC).convert("RGBA")
    flat = Image.new("RGB", src.size, (12, 14, 30))
    flat.paste(src, mask=src.getchannel("A"))
    big = flat.resize((src.width * 3, src.height * 3), Image.LANCZOS)
    buf = io.BytesIO()
    big.save(buf, "PNG")
    chat = (LlmChat(api_key=os.environ["EMERGENT_LLM_KEY"], session_id=str(uuid.uuid4()), system_message="You edit app icons precisely.")
            .with_model("gemini", "gemini-3.1-flash-image-preview").with_params(modalities=["image", "text"]))
    text, images = await chat.send_message_multimodal_response(
        UserMessage(text=PROMPT, file_contents=[ImageContent(image_base64=base64.b64encode(buf.getvalue()).decode())]))
    if not images:
        sys.exit(f"no image: {(text or '')[:200]}")
    got = Image.open(io.BytesIO(base64.b64decode(images[0]["data"]))).convert("RGB")
    print("model gave", got.size)
    # The original's own size and its own cut corners (its alpha), so it sits exactly where the PCM picture sits.
    out = got.resize(src.size, Image.LANCZOS).convert("RGBA")
    out.putalpha(src.getchannel("A"))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.save(OUT)
    print("wrote", OUT)
    if "--app" in sys.argv:
        out.save(APP, "WEBP", quality=92, method=6)
        print("wrote", APP)


asyncio.run(main())
