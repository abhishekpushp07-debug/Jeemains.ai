"""Phase 113b (REQ-11353): subset MaterialDesignIcons.ttf to the icons the app uses (src/jl/components/mdiGlyphs.ts).
Keeps the original hmtx (lsb) and bounds - the font sets head.flags bit 1, so a recomputed lsb would move every glyph.
Check: 0 of 201 glyphs differ under FreeType; web pixel compare 0 px. Run from /app/frontend after adding a name to mdiGlyphs."""
import json
from fontTools import subset
from fontTools.ttLib import TTFont
SRC = "node_modules/@react-native-vector-icons/material-design-icons/fonts/MaterialDesignIcons.ttf"
G = json.load(open("node_modules/@react-native-vector-icons/material-design-icons/glyphmaps/MaterialDesignIcons.json"))
names = list(json.loads(open("src/jl/components/mdiGlyphs.ts").read().split("= ")[1].rstrip(";\n")).keys())
orig = TTFont(SRC)
o = subset.Options(); o.layout_features = ["*"]; o.name_IDs = ["*"]; o.name_languages = ["*"]; o.notdef_outline = True; o.glyph_names = True
o.legacy_kern = True; o.prune_unicode_ranges = False; o.hinting = True; o.drop_tables = []; o.recalc_bounds = False
f = TTFont(SRC); f.recalcBBoxes = False
s = subset.Subsetter(o); s.populate(unicodes=sorted({G[n] for n in names})); s.subset(f)
for g in f["hmtx"].metrics:
    f["hmtx"].metrics[g] = orig["hmtx"].metrics[g]
f.save("assets/fonts/mdi/MaterialDesignIcons.ttf")
w = TTFont("assets/fonts/mdi/MaterialDesignIcons.ttf"); w.recalcBBoxes = False; w.flavor = "woff2"; w.save("assets/fonts/mdi/MaterialDesignIcons.woff2")
