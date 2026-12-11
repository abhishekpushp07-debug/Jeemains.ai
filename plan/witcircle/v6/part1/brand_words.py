"""Witcircle Part 1, pocket 1.7: the app's name in share texts and share cards follows the name switch (src/witcircle/brand.ts).
Every edit is applied only when its exact old text is found the expected number of times; nothing else is touched."""
import re
import sys
from pathlib import Path

ROOT = Path("/app/frontend")
IMPORT = {
    "appName": 'import { appName } from "@/src/witcircle/brand";',
    "brandOn": 'import { brandOn } from "@/src/witcircle/brand";',
    "branded": 'import { branded } from "@/src/witcircle/brand";',
    "brandedShare": 'import { branded, brandedFile } from "@/src/witcircle/brand";',
    "appName+brandOn": 'import { appName, brandOn } from "@/src/witcircle/brand";',
}
EDITS = [
    ("src/rapid/social.ts", "branded", [
        ("export async function sendWhatsApp(text: string) {\n", "export async function sendWhatsApp(text: string) {\n  text = branded(text); // the app's name as it is now (Witcircle while the name switch is on)\n", 1)]),
    ("src/shareCard.ts", "brandedShare", [
        ("export async function shareCard(card: CardRef, o: CardShare): Promise<ShareOutcome> {\n",
         "export async function shareCard(card: CardRef, given: CardShare): Promise<ShareOutcome> {\n"
         "  // The app's name as it is now, in the caption and the file name (src/witcircle/brand.ts).\n"
         "  const o: CardShare = { ...given, caption: branded(given.caption), fallback: given.fallback === undefined ? undefined : branded(given.fallback), filename: brandedFile(given.filename) };\n", 1),
        ('.replace(/^JEELIVE-/i, "")', '.replace(/^(JEELIVE|Witcircle)-/i, "")', 1)]),
    ("src/shareApp.ts", "branded", [
        ("return sendWhatsApp(APP_SHARE_TEXT); };", "return sendWhatsApp(APP_SHARE_TEXT); }; // sendWhatsApp says the name as it is now", 1),
        ("Share.share({ message: APP_SHARE_TEXT })", "Share.share({ message: branded(APP_SHARE_TEXT) })", 1)]),
    ("src/contacts/FindFriendsCard.tsx", "branded", [
        ("Share.share({ message: INVITE })", "Share.share({ message: branded(INVITE) })", 1)]),
    ("src/analysis/report.ts", "appName+brandOn", [
        ("return `JEELIVE_${title}_${day}`;", 'return `${brandOn() ? "Witcircle" : "JEELIVE"}_${title}_${day}`;', 1),
        ("const text = `Mera Score ${o.score}/${o.maximum} · JEELIVE.AI`;", "const text = `Mera Score ${o.score}/${o.maximum} · ${appName()}`;", 1)]),
    ("src/rapid/CrownShare.tsx", "appName", [
        ("style={styles.spaced}>JEELIVE.AI · RAPID FIRE</T>", "style={styles.spaced}>{appName().toUpperCase()} · RAPID FIRE</T>", 1)]),
    ("src/rapid/DailyShare.tsx", "appName", [
        ("{ top: 12 * u }]}>JEELIVE.AI · ALL INDIA RAPID FIRE</T>", "{ top: 12 * u }]}>{appName().toUpperCase()} · ALL INDIA RAPID FIRE</T>", 1)]),
    ("src/components/series/StreakShare.tsx", "appName", [
        ("style={{ letterSpacing: 2.2 * u }}>JEELIVE.AI</C>", "style={{ letterSpacing: 2.2 * u }}>{appName().toUpperCase()}</C>", 1)]),
    ("src/components/series/RankShare.tsx", "appName", [
        ("style={{ letterSpacing: 2.2 * u }}>JEELIVE.AI</C>", "style={{ letterSpacing: 2.2 * u }}>{appName().toUpperCase()}</C>", 1)]),
    ("src/components/home/ShareCard.tsx", "appName", [
        ('accessibilityLabel="Share JEELIVE.AI with friends on WhatsApp"', "accessibilityLabel={`Share ${appName()} with friends on WhatsApp`}", 1)]),
    ("src/stories/slides.ts", "brandOn", [
        ('kind: "hero", eyebrow: "JEELIVE", title: story.name', 'kind: "hero", eyebrow: brandOn() ? "WITCIRCLE" : "JEELIVE", title: story.name', 1),
        ('kind: "spot", eyebrow: "JEELIVE SE"', 'kind: "spot", eyebrow: brandOn() ? "WITCIRCLE SE" : "JEELIVE SE"', 1)]),
]


def add_import(text: str, line: str) -> str:
    if line in text:
        return text
    last = None
    for m in re.finditer(r"^import [^\n]*;\n", text, re.M):
        last = m
    if last is None:
        raise SystemExit("no import block")
    return text[:last.end()] + line + "\n" + text[last.end():]


def main(apply: bool):
    out = {}
    for rel, imp, pairs in EDITS:
        p = ROOT / rel
        t = p.read_text()
        for old, new, n in pairs:
            got = t.count(old)
            if got != n:
                raise SystemExit(f"{rel}: expected {n} of {old[:60]!r}, found {got}")
            t = t.replace(old, new)
        out[p] = add_import(t, IMPORT[imp])
    for p, t in out.items():
        if apply:
            p.write_text(t)
        print(("applied " if apply else "ok ") + str(p.relative_to(ROOT)))


if __name__ == "__main__":
    main("--apply" in sys.argv)
