# JEELIVE.AI - Component Design Spec

## 1. Analysis "Report download" Card (`src/analysis/ReportCard.tsx`)
**Location:** Top of Analysis section on a WHITE screen (light palette).
**Theme:** Royal (Ruby & Gold) folder shape. No picture files.
**Base Container:**
- `minHeight`: 146 pt
- `width`: 100% (max 358 pt on 390 pt screen; scales down to ~300 pt on 340 pt width).
- `borderRadius`: 22 pt (folder body).

**Shape & Appearance:**
- **Folder Structure:** Needs a folder tab at the top-left corner. Drawn via SVG or complex View masking (e.g., fixed-width rect with a slanted `borderRight`).
- **Card Face:** Deep ruby gradient (e.g., `#A50E1B` to `#4A000C`).
- **Borders:** 
  - Outer Hairline: Gold (`#FFC857`), `borderWidth: 1`.
  - Inner Rule: Faint gold inset rule (e.g., 4 pt inset, `borderWidth: 1`, `borderColor: rgba(255, 200, 87, 0.4)`).
- **India Gate Outline (SVG Background):**
  - Drawn purely in code (`react-native-svg`). 
  - Faint gold outline: `stroke="rgba(255, 200, 87, 0.15)"`, `strokeWidth="1.5"`, `fill="none"`.
  - Geometry (Line-drawing): 3 horizontal step lines at base, 2 vertical piers, central arch (`Path`), stacked rectangles for cornice/attic, half-circle bowl on top.
  - Position: Anchored behind the text and button, filling the right 50% of the card.
- **Glint / Motion:** Keep the existing moving glass glint and 3 twinkling stars. Motion must pause on `reduce-motion`.

**Internal Content Row (Unchanged Words & Tap Behavior):**
- **Left Badge:** 60x60 pt, `borderRadius: 16`. Gold tinted background (`rgba(255, 200, 87, 0.2)`). Icon: `file-pdf-box` in Gold (`#FFC857`).
- **Title:** "Report download". `fontSize: 22` (19 if narrow `<360`), heavy/black weight. White (`#FFFFFF`). Contrast ≥ 4.5:1.
- **Subline:** "Poora analysis ek PDF mein". `fontSize: 13.5`, semibold. Light Gold (`#FFF4D4`).
- **Right Button:** 46x46 pt round. Dark translucent background (`rgba(0,0,0,0.4)` + 1pt gold border) mimicking gold foil. Icon: `tray-arrow-down` (spinner while `busy`). Faded if `disabled`.

---

## 2. Misfire "Naya mock banao" Button
**Location:** Misfire "Mock" and "Offline Misfire" tabs. Sits inside a dark-red hero card (gradient `#A50E1B` → `#0E0E10`).
**Role:** Primary CTA. Extremely appealing, tactile, and highly clickable. Must stand clear of the dark-red hero background.

**Dimensions & Layout:**
- `height`: ≥100 pt (doubled from original 50 pt).
- `width`: 100%.
- `borderRadius`: 32 pt (squircle / pill hybrid).
- `paddingHorizontal`: 16 pt.
- Internal Layout: `flexDirection: "row"`, `alignItems: "center"`, `justifyContent: "space-between"`.

**Colors & Effects:**
- **Face:** Glossy blood red base (`#C1121F` to `#8A0B15`).
- **Glass Glint:** Diagonal corner-to-corner linear gradient overlay (`rgba(255,255,255,0.58)` to `transparent`), creating a 3D bevel/gloss.
- **Running Edge (5-colour border):** `ruby #FF2D4A`, `gold #FFC857`, `white #FFFFFF`, `rose #FF7A93`, `flame #FF8A3D`. Implemented via `expo-linear-gradient` behind the button face, forming a 2-3 pt colorful rim.
- **Shadow:** Deep black drop shadow to decouple it from the dark-red hero (`rgba(0,0,0,0.6)`, offset: 0x8, blur: 16).
- **Press State:** Tactile scale down (0.95) with spring physics and haptic feedback.

**Internal Content (Left to Right):**
- **Left Icon:** 56x56 pt circle, glass effect (`rgba(255,255,255,0.26)`). White fire icon (`size: 28`).
- **Middle Text (Flex: 1, paddingLeft: 12):**
  - **Label:** "Naya mock banao". `fontSize: 24`, Heavy, White (`#FFFFFF`). Drop shadow for crisp contrast.
  - **Subline:** "Subject, chapter aur ginti chuno". `fontSize: 13.5`, Medium, Soft pink/red (`#FFD3D6`).
- **Right Arrow:** 40x40 pt circle, dark red/black background (`rgba(0,0,0,0.3)`). White arrow-right icon.

**Accessibility & Responsive:**
- `accessibilityRole="button"`, `accessibilityLabel="Naya mock banao"`.
- Tap target encompasses the entire ≥100pt height.
- At `<360` (e.g., 340 pt width), shrink label to `fontSize: 21` and left icon to 48x48.