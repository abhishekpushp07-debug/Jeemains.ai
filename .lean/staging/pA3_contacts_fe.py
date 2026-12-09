# Contacts A3 (after gate D, never while tests/regress_all.sh runs). Run AFTER `cd /app/frontend && yarn expo install expo-contacts`.
# 1) src/contacts/* from staging, 2) "Dost dhundo" card on the Mission tab under the share buttons, 3) app.json: the
# expo-contacts plugin with the iPhone question, and WRITE_CONTACTS blocked on Android (we only read), 4) the UI test.
# Applies only if every old line is found exactly once; otherwise changes nothing.
import os, shutil, sys
F = "/app/frontend/"
S = "/app/.lean/staging/"
edits = {
    F + "app/(tabs)/mission.tsx": [
        ('''import { useMissionStats } from "@/src/mission/stats";''', '''import { useMissionStats } from "@/src/mission/stats";
import { FindFriendsCard } from "@/src/contacts/FindFriendsCard";'''),
        ('''      {note ? <T testID="mission-share-note" w="semibold" size={12.5} color={colors.custom_softText} style={{ textAlign: "center" }}>{note}</T> : null}
    </View>
''', '''      {note ? <T testID="mission-share-note" w="semibold" size={12.5} color={colors.custom_softText} style={{ textAlign: "center" }}>{note}</T> : null}
    </View>

    {/* Friends already on JEELIVE from the phone's contacts (Android and iPhone; hidden for guests, on the web and when the owner's switch is off). */}
    <FindFriendsCard />
'''),
    ],
    F + "app.json": [
        ('''        "android.permission.FOREGROUND_SERVICE_MICROPHONE"
      ],''', '''        "android.permission.FOREGROUND_SERVICE_MICROPHONE",
        "android.permission.WRITE_CONTACTS"
      ],'''),
        ('''      [
        "expo-build-properties",''', '''      [
        "expo-contacts",
        {
          "contactsPermission": "Find your friends already on JEELIVE"
        }
      ],
      [
        "expo-build-properties",'''),
    ],
}
if not os.path.isdir(F + "node_modules/expo-contacts"):
    print("NOT APPLIED: install expo-contacts first"); sys.exit(1)
if os.path.exists(F + "src/contacts"):
    print("NOT APPLIED: src/contacts already exists"); sys.exit(1)
texts = {p: open(p).read() for p in edits}
bad = [(p, o[:70]) for p, es in edits.items() for o, _ in es if texts[p].count(o) != 1]
if bad:
    print("NOT APPLIED, not found exactly once:", bad); sys.exit(1)
os.makedirs(F + "src/contacts")
for f in ("copy.ts", "device.ts", "device.web.ts", "contacts.ts", "FindFriendsCard.tsx"):
    shutil.copy(S + "fe/" + f, F + "src/contacts/" + f)
shutil.copy(S + "contacts_card_check.py", "/app/tests/contacts_card_check.py")
for p, es in edits.items():
    s = texts[p]
    for o, n in es:
        s = s.replace(o, n)
    open(p, "w").write(s)
print("applied: src/contacts (5 files), mission card, app.json, tests/contacts_card_check.py")
