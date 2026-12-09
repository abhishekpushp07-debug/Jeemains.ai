# Contacts A4: the privacy words for "Dost dhundo" in frontend/src/legal/content.json (the app's privacy page and the
# public /api/legal/privacy page read the same file). Edits the text in place (the file's own layout stays: one line per
# section). Run once from /app: python3 .lean/staging/a4_privacy.py
import json
from pathlib import Path

P = Path("/app/frontend/src/legal/content.json")
raw = P.read_text()
assert '"version": "2026-11-30"' in raw and '{"id":"contacts"' not in raw, "already applied"


def swap(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


raw = swap(raw, '"version": "2026-11-30"', '"version": "2026-12-08"')
raw = swap(raw, "It does not offer microphone recording or require broad access to your photos, external storage or screen overlays.",
           "It does not offer microphone recording or require broad access to your photos, external storage or screen overlays. "
           "On Android and iPhone it asks for the Contacts permission only for “Dost dhundo” on the Mission tab, after you agree to it (see Contacts below).")
raw = swap(raw, "Rapid Fire records and the mobile number kept by the app's server are erased at once,",
           "Rapid Fire records, the mobile number kept by the app's server and the contacts you shared through “Dost dhundo” are erased at once,")
raw = swap(raw, "dream colleges and the mobile number this app's server keeps are erased straight away,",
           "dream colleges, the mobile number this app's server keeps and the contacts you shared through “Dost dhundo” are erased straight away,")
raw = swap(raw, "All India plays, dream colleges and your mobile number are erased from our server straight away.",
           "All India plays, dream colleges, your mobile number and the contacts you shared are erased from our server straight away.")

contacts = {"id": "contacts", "title": "Contacts (Dost dhundo)", "body": (
    "On Android and iPhone, the Mission tab offers “Dost dhundo” (find friends). Nothing is read until you tap “Haan, contacts do” "
    "on a screen that explains it, and your phone then asks for its own Contacts permission. With your yes, the app reads your "
    "address book and sends only Indian mobile numbers (10 digits), each with the name you saved for it, to the JEELIVE app server "
    "over HTTPS, in parts of up to 500 (at most 5,000 a day); other numbers and contact details stay on your phone. Numbers and names "
    "are kept encrypted. They are used to show you which of your contacts already use JEELIVE, so you can add them as Rapid Fire "
    "friends or challenge them, and the JEELIVE team can see the numbers you shared (without the names you saved), how many students "
    "have each number and whether it already belongs to a JEELIVE student. Your contacts are never shown to other students, sold or "
    "shared with advertisers. New or changed contacts are sent again at most once a week while the app is open. Tap “Contacts band "
    "karo” on the same card at any time: sending stops and the numbers and names you shared are erased; deleting your account does "
    "the same. You can also take back the permission in your phone's Settings.")}
lines = raw.split("\n")
at = next(i for i, l in enumerate(lines) if l.startswith('    {"id":"permissions"'))
lines.insert(at + 1, "    " + json.dumps(contacts, ensure_ascii=False, separators=(",", ":")) + ",")
raw = "\n".join(lines)
c = json.loads(raw)  # still valid JSON
P.write_text(raw)
print("applied", c["version"], [s["id"] for s in c["sections"]])
