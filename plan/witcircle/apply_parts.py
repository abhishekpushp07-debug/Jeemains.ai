"""Witcircle parts 3, 5, 6 and 8: every edit to an existing file, part by part, applied once no check is running.

    python3 plan/witcircle/apply_parts.py 3 --check     checks part 3 (each old text there exactly once)
    python3 plan/witcircle/apply_parts.py 3             applies part 3 (and copies its new files in)

Nothing is written unless every old text of the part is found exactly once."""
import shutil
import sys
from pathlib import Path

B, F, W = Path("/app/backend"), Path("/app/frontend"), Path("/app/plan/witcircle")


def imports(path, *lines):
    """Adds import lines after the file's last import (once)."""
    return ("IMPORT", path, lines)


PARTS = {
    3: {"new": [], "edits": [
        (F / "src/theme.ts", 'import { componentStyle } from "./websiteDesign";\n',
         'import { componentStyle } from "./websiteDesign";\nimport { PAINT } from "./witcircle/paint";\nimport { NEET_PAINT } from "./witcircle/neetPalette";\n'),
        (F / "src/theme.ts", '  gloss: "rgba(255,255,255,0.14)", soon: "rgba(0,0,0,0.38)", clear: "rgba(14,15,20,0)",\n',
         '  gloss: "rgba(255,255,255,0.14)", soon: "rgba(0,0,0,0.38)", clear: "rgba(14,15,20,0)",\n'
         '  // NEET\'s Biology is Botany and Zoology: two greens (light screens; glows for the dark Quiz world).\n'
         '  botany: "#15803D", zoology: "#4D7C0F", botanyGlow: "#4ADE80", zoologyGlow: "#A3E635",\n'),
        (F / "src/theme.ts", '  : s === "Logical Reasoning" ? rapidColors.custom_subjectReasoning : rapidColors.custom_subjectMaths;\n',
         '  : s === "Logical Reasoning" ? rapidColors.custom_subjectReasoning : s === "Biology" ? rapidColors.custom_subjectBiology\n'
         '  : s === "Botany" ? wc.botanyGlow : s === "Zoology" ? wc.zoologyGlow : rapidColors.custom_subjectMaths;\n'),
        (F / "src/theme.ts", 'export const subjectColor = (s?: string) =>\n  s === "Physics" ? light.custom_subjectPhysics :',
         'export const subjectColor = (s?: string) =>\n  s === "Botany" ? wc.botany : s === "Zoology" ? wc.zoology : s === "Physics" ? light.custom_subjectPhysics :'),
        (F / "src/theme.ts", None, '''
// Witcircle part 3: NEET Blue. When this run of the app is painted NEET (src/witcircle/paint.ts), each palette's brand
// reds are laid over with their sapphire (src/witcircle/neetPalette.ts, made from the palettes above by
// plan/witcircle/part3/tools/neet_palette.js) before any screen makes its styles. JEE is every palette exactly as above.
const PAINTABLE: Record<string, object> = { colors, rankColors, arena, tabEdges, seriesEdge, hcEdge, rapidColors, learningTones, pastel, toolEdges, formEdges, chipEdges, dotEdges, pastelEdges };
if (PAINT === "NEET") {
  for (const [name, changes] of Object.entries(NEET_PAINT)) {
    const target = PAINTABLE[name] as Record<string, any> | undefined;
    for (const [path, value] of Object.entries(changes)) {
      const keys = path.split(".");
      let at: Record<string, any> | undefined = target;
      for (const k of keys.slice(0, -1)) at = at?.[k];
      const last = keys[keys.length - 1];
      if (at && typeof at[last] === "string") at[last] = value;
    }
  }
}
'''),
        (F / "app/_layout.tsx", 'import { WitcircleKeeper } from "@/src/witcircle/Keeper";\n',
         'import { WitcircleKeeper } from "@/src/witcircle/Keeper";\nimport { Painter } from "@/src/witcircle/Painter";\n'),
        (F / "app/_layout.tsx", "            </Stack></SessionBoundary>\n",
         "            </Stack></SessionBoundary>\n            {/* Witcircle: the exam's colour washes over everything before the app restarts in it. */}\n            <Painter />\n"),
    ]},
    5: {"new": [(W / "part5/staging/backend/wc_rank.py", B / "wc_rank.py"), (W / "part5/staging/backend/test_wc_rank.py", B / "tests/test_wc_rank.py")], "edits": [
        (B / "server.py", "import wc_neet\n", "import wc_neet\nimport wc_rank\n"),
        (B / "server.py", "app.include_router(api)\n",
         "api.include_router(wc_rank.make_router(db))  # Witcircle part 5: NEET Rank's official tables (/api/rank/neet) and their checks\napp.include_router(api)\n"),
        (B / "server.py", "    await wc_neet.ensure_indexes(db)\n", "    await wc_neet.ensure_indexes(db)\n    await wc_rank.ensure(db)\n"),
        (F / "app/(tabs)/rank.tsx", "export default function RankTab() {",
         "// Witcircle part 5: NEET's Rank tab shows the official tables (src/witcircle/NeetRank.tsx); JEE's is as before.\n"
         "export default function RankTabFor() {\n  return WC_EXAM === \"NEET\" ? <NeetRank /> : <RankTab />;\n}\n\nfunction RankTab() {"),
        imports(F / "app/(tabs)/rank.tsx", 'import { WC_EXAM } from "@/src/witcircle/shown";', 'import { NeetRank } from "@/src/witcircle/NeetRank";'),
    ]},
    6: {"new": [], "edits": [
        (F / "app/(tabs)/index.tsx", "export default function Home() {",
         "// Witcircle part 6: NEET's Home (src/witcircle/HomeNeet.tsx); JEE's is as before.\n"
         "export default function HomeTab() {\n  return WC_EXAM === \"NEET\" ? <HomeNeet /> : <Home />;\n}\n\nfunction Home() {"),
        imports(F / "app/(tabs)/index.tsx", 'import { HomeNeet } from "@/src/witcircle/HomeNeet";'),
        (F / "app/(tabs)/tests.tsx", "export default function MyTests() {",
         "// Witcircle part 6: NEET's tests come with neetlive.ai; until then the tab says so (src/witcircle/NeetSoon.tsx).\n"
         "export default function TestsTab() {\n  return WC_EXAM === \"NEET\"\n"
         "    ? <NeetSoon testID=\"neet-tests-soon\" title=\"NEET tests\" line=\"PYQs, mock tests aur All India series neetlive.ai ke saath aayenge. Tab tak Quiz se roz practice karo.\" />\n"
         "    : <MyTests />;\n}\n\nfunction MyTests() {"),
        imports(F / "app/(tabs)/tests.tsx", 'import { WC_EXAM } from "@/src/witcircle/shown";', 'import { NeetSoon } from "@/src/witcircle/NeetSoon";'),
        (F / "src/stories/config.ts", '    return (good.length ? good : BUILT_IN).filter(s => s.state !== "hidden");\n',
         '    // Witcircle part 6: NEET students see the stories that are theirs too (Friends); the JEE tests\' stories stay JEE\'s.\n'
         '    return (good.length ? good : BUILT_IN).filter(s => s.state !== "hidden" && (WC_EXAM !== "NEET" || NEET_STORIES.has(s.id)));\n'),
        (F / "src/stories/config.ts", "const IDS = new Set<string>(BUILT_IN.map(s => s.id));\n",
         "const IDS = new Set<string>(BUILT_IN.map(s => s.id));\nconst NEET_STORIES = new Set<StoryId>([\"friends\"]);\n"),
        imports(F / "src/stories/config.ts", 'import { WC_EXAM } from "@/src/witcircle/shown";'),
    ]},
    7: {"new": [], "edits": [
        (B / "witcircle.py", 'DEFAULTS = {"safe": False, "neet": False, "choose": False, "confirm": False}\n',
         '# brand: the Witcircle name and placeholder mark in the app (part 7); JEELIVE\'s while off.\n'
         'DEFAULTS = {"safe": False, "neet": False, "choose": False, "confirm": False, "brand": False}\n'),
        (B / "tests/test_witcircle_base.py", '"public": {"safe": False, "neet": False, "choose": False, "confirm": False}}',
         '"public": {"safe": False, "neet": False, "choose": False, "confirm": False, "brand": False}}'),
        (B / "tests/test_witcircle_base.py", '.json()["switches"] == {"safe": False, "neet": True, "choose": False, "confirm": False}',
         '.json()["switches"] == {"safe": False, "neet": True, "choose": False, "confirm": False, "brand": False}'),
        (B / "tests/test_witcircle_base.py", 'p["public"] == {"safe": True, "neet": False, "choose": False, "confirm": False}',
         'p["public"] == {"safe": True, "neet": False, "choose": False, "confirm": False, "brand": False}'),
        (B / "tests/test_witcircle_base.py", 'set(got["witcircle"]) == {"safe", "neet", "choose", "confirm"}',
         'set(got["witcircle"]) == {"safe", "neet", "choose", "confirm", "brand"}'),
        (F / "src/witcircle/exam.ts", "export type WcSwitches = { safe: boolean; neet: boolean; choose: boolean; confirm: boolean };",
         "// brand: the Witcircle name and placeholder mark (./WitcircleMark.tsx).\n"
         "export type WcSwitches = { safe: boolean; neet: boolean; choose: boolean; confirm: boolean; brand: boolean };"),
        (F / "src/witcircle/exam.ts", "choose: !safe && w?.choose === true, confirm: !safe && w?.confirm === true };",
         "choose: !safe && w?.choose === true, confirm: !safe && w?.confirm === true, brand: !safe && w?.brand === true };"),
        (F / "src/components/BrandMark.tsx", "export function BrandMark({ testID = \"brand-mark\", height = 56 }: { testID?: string; height?: number }) {\n",
         "export function BrandMark({ testID = \"brand-mark\", height = 56 }: { testID?: string; height?: number }) {\n"
         "  // Witcircle part 7: the placeholder Witcircle mark while the owner has \"brand\" on.\n"
         "  if (useWcSwitches().brand) return <WitcircleMark testID={testID} height={height} />;\n"),
        imports(F / "src/components/BrandMark.tsx", 'import { useWcSwitches } from "@/src/witcircle/exam";', 'import { WitcircleMark } from "@/src/witcircle/WitcircleMark";'),
        (W / "part8/staging/backend/wc_control.py", 'confirm:["Existing students\' question","A student without a type is asked their class once on Home."]};',
         'confirm:["Existing students\' question","A student without a type is asked their class once on Home."],brand:["Witcircle name","The placeholder Witcircle mark in the app instead of JEELIVE\'s."]};'),
    ]},
    8: {"new": [(W / "part8/staging/backend/wc_control.py", B / "wc_control.py")], "edits": [
        (B / "server.py", "import wc_rank\n", "import wc_rank\nimport wc_control\n"),
        (B / "server.py", "app.include_router(api)\n",
         "api.include_router(wc_control.make_router())  # Witcircle part 8: the owner's control room (/api/owner/witcircle)\napp.include_router(api)\n"),
    ]},
}


def main():
    part, check = int(sys.argv[1]), "--check" in sys.argv
    spec, texts, bad = PARTS[part], {}, []
    for e in spec["edits"]:
        if e[0] == "IMPORT":
            _, path, lines = e
            texts.setdefault(path, path.read_text())
            rows = texts[path].splitlines(keepends=True)
            last = max(i for i, line in enumerate(rows) if line.startswith("import ") or line.startswith("} from "))
            add = [line + "\n" for line in lines if line not in texts[path]]
            texts[path] = "".join(rows[: last + 1] + add + rows[last + 1:])
            continue
        path, old, new = e
        texts.setdefault(path, path.read_text())
        if old is None:
            if new.strip() in texts[path]:
                bad.append(f"{path.name}: already has the appended block")
            texts[path] += new
            continue
        n = texts[path].count(old)
        if n != 1:
            bad.append(f"{path.relative_to('/app')}: found {n}x: {old[:70]!r}")
        else:
            texts[path] = texts[path].replace(old, new)
    for src, dst in spec["new"]:
        if not src.exists():
            bad.append(f"missing {src}")
        if dst.exists():
            bad.append(f"{dst} exists already")
    if bad:
        print("NOT APPLIED:\n  " + "\n  ".join(bad))
        sys.exit(1)
    print(f"part {part}: {len(spec['edits'])} edits, {len(spec['new'])} new files ready")
    if check:
        return
    for path, text in texts.items():
        path.write_text(text)
    for src, dst in spec["new"]:
        shutil.copyfile(src, dst)
    print("APPLIED")


if __name__ == "__main__":
    main()
