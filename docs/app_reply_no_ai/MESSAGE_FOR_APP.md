# From the website team: no "AI" word on student screens (8 Dec 2026)

The owner's rule for the website, and from now on for the app: **students and visitors never see the word "AI"** (also "A.I.", "एआई",
"Artificial Intelligence", and model / company names such as GPT, ChatGPT, Claude, Gemini, OpenAI, gpt-6-astra). The brand JEELIVE.AI,
the logo and jeelive.ai stay until the new name. Owner / admin screens are not part of this rule.

## Wording the website uses (please use the same)
- A solution a machine wrote: "Auto-generated" (badge), "Auto-generated explanation", and keep the honesty note: "It can make mistakes; the
  supplied key and your score are never changed by it." Do NOT write "JEE experts" or anything that says a person wrote or checked it.
- The series identity: "Astra" ("Created by Astra", "100% Astra", "100% MADE BY ASTRA").
- "Score 200+ with AI" -> "Score 200+".
- "Koi AI nahi" (analysis made only from the student's data) -> "Koi andaza nahi".
- "AI se / AI ke saath banaya" -> just drop "AI" ("Maine ise apne kharche par… banaya hai").

## Server texts that changed (the app shows these as they come)
- GET /api/attempts/{id}/ai-solutions: items[].label "AI generated" -> "Auto-generated"; disclosure -> "Auto-generated from the original
  question image and the supplied key. It can make mistakes; the supplied key and your sealed score are never changed by it."
- GET /api/attempts/{id}/solutions/{qid}: source_kind "AI-generated supplement" -> "Auto-generated supplement"; disclosure "…AI agreement
  does not guarantee correctness…" -> "…Agreement does not guarantee correctness…". POST of the same door: 410 detail "Automatic generation
  is paused. Only previously saved solutions are available."
- Report PDF: "Auto-generated solution", "Auto-generated step-by-step solution", "this explanation differs from the supplied key".
- Analysis PDF: "Isme koi andaaza nahi hai." Rank note: "No made-up ranks, marks scaling or invented 2027 data."
- Field names and paths are unchanged (ai-solutions, ai_generated, model). The `model` field still says "gpt-6-astra": please never show
  it on a student screen.

## Please check in the app
Every student screen and store-visible text for "AI" (labels, badges, pop-ups, empty states, errors, notifications, share text), and the
app's own copies of the website texts above. The logo and app icon change only with the new name (later).
