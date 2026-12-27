// Phase 113b (REQ-11353): the Material Design icon font, subset to only the icons the app uses (fontTools: same outlines,
// metrics, family name), so it renders exactly as before: 29 KB TTF on phones, 13 KB woff2 on the web, instead of 1.3 MB.
import { createIconSet } from "@react-native-vector-icons/common";

import { MDI_FONT } from "@/src/fonts/mdi";
import { MDI_GLYPHS } from "./mdiGlyphs";

export const MdiFont = createIconSet(MDI_GLYPHS, { postScriptName: "MaterialDesignIcons", fontFileName: "MaterialDesignIcons.ttf", fontSource: MDI_FONT });
