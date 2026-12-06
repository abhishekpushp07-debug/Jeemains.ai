# JEELIVE.AI Stories Component Blueprint

## 1. Overview & Placement
An Instagram-style Stories rail positioned at the **absolute top of the Home screen**, right under the brand header (below the top nav bar). This placement establishes the rail as the primary daily update surface and provides immediate shortcuts to the 9 core features. 

**Component Structure:**
- `StoryRail`: Horizontal scrolling list of rings (Home screen).
- `StoryViewer`: Full-screen modal with Reanimated 3 gestures and 3D cube transitions.
- `StorySlide`: The individual feature card constructed from live data (no static images).

---

## 2. Story Rail (Home Screen)
**Dimensions & Layout:**
- **Container Height:** Fixed at `104px` (16px top padding + 64px ring + 8px gap + 16px label) to guarantee the Home layout does not jump during data loading.
- **Spacing:** `md` (12px) horizontal gap between items, `lg` (16px) left/right screen padding.
- **Touch Target:** Minimum `48x48px`. The avatar container handles presses.

**Visual States:**
- **Unseen State:** 
  - `expo-linear-gradient` border ring (2px width).
  - Gradient colors match the Feature Accent mapped below (e.g., `brandText` to `brandPrimary`).
- **Seen State:** 
  - Solid 2px border using `borderStrong` (#454557).
- **Coming Soon State:** 
  - 2px dashed border using `muted` (#B0B0BF).
  - Displays a "Jaldi aa raha" badge (`surfaceTertiary` background, `onSurfaceTertiary` text, `sm` 12px, absolute positioned at bottom-center of the ring).
- **Loading State:** 
  - Shimmer skeletons: 60px circles and 40x12px text blocks.

**Typography:**
- **Label:** `sm` (12px), 400 weight (using `T` component). Color: `onSurface` for unseen, `muted` for seen. Truncated to 1 line (`numberOfLines={1}`).

---

## 3. Data & Feature Mapping
The order and names of stories must be driven by a remote dashboard array (`{ id, feature, title, isComingSoon }`), defaulting to the 9 features below.

| Order | Feature | Icon (`MaterialCommunity`) | Feature Accent (Theme Key) | Action Button |
|---|---|---|---|---|
| 1 | **Friends** | `account-group` | `info` (#FF6974) | "View Friends" |
| 2 | **JEE-PYQS** | `file-document-outline` | `custom_examJee` (#D91222) | "Solve PYQs" |
| 3 | **BITSAT** | `rocket-launch` | `custom_btBright` (#22D3EE) | "Open BITSAT Mocks" |
| 4 | **Bloodline** | `sword` | `custom_blBright` (#E3132F) | "Enter Bloodline" |
| 5 | **Wingfire** | `fire` | `custom_wfBright` (#FF7A1A) | "Enter Wingfire" |
| 6 | **Chapter-wise** | `book-open-variant` | `custom_subjectPhysics` (#FF6974) | "Chapter Practice" |
| 7 | **Comedk Mocks** | `clock-outline` | `muted` (#B0B0BF) | *None (Coming Soon)* |
| 8 | **WB Mocks** | `clock-outline` | `muted` (#B0B0BF) | *None (Coming Soon)* |
| 9 | **JEE Advance** | `clock-outline` | `muted` (#B0B0BF) | *None (Coming Soon)* |

---

## 4. Full-Screen Story Viewer
### 4.1. Layout & Chrome
- **Backdrop:** Solid `surface` (#08080A).
- **Progress Bars (Top):**
  - Position: Safe Area Top + 8px.
  - Height: `2px`, Gap: `4px`.
  - Unfilled track: `muted` at 30% opacity. Filled track: `onSurface`.
- **Header:**
  - Row layout beneath progress bars.
  - **Ring/Avatar:** `32x32px`.
  - **Title:** 14px (`base`), 500 weight, `onSurface`.
  - **Time/Subtitle:** 12px (`sm`), 400 weight, `muted`.
  - **Close Button:** `MaterialCommunity` close icon (24px, `muted`), `hitSlop={{top:16, bottom:16, left:16, right:16}}`, top-right alignment.

### 4.2. Gestures & Interactions
- **Tap Right (X > width * 0.7):** Next slide (or Next Story if last slide).
- **Tap Left (X < width * 0.3):** Prev slide (or Prev Story if first slide).
- **Long Press:** Pauses progress animation. Header and footer chrome fade out to 0 opacity over 150ms.
- **Swipe Down to Dismiss (PanGestureHandler):**
  - Tracks finger `translateY`.
  - Scale shrinks from `1` to `0.85`.
  - Opacity formula: `Math.max(1 - (translateY / 300), 0)`.
  - Snap threshold: Dismisses on `translateY > 100` or high velocity. Restores if threshold is not met.

### 4.3. Motion & Animation Specs
Powered entirely by React Native Reanimated 3 to guarantee 60fps on low-end Androids.
- **Ring Press (Home):** Scale to `0.95` on press-in, spring back on release. Haptic: `Light`.
- **Open Modal:** `250ms` `Easing.out(Easing.poly(4))` ring-to-fullscreen expand.
- **Auto-Advance:** `5000ms` linear fill per slide (3000ms for 'Coming Soon' slides).
- **3D Cube Transition:**
  - Horizontal swipe or Tap.
  - Rotation driven by `scrollOffset`.
  - Math: `rotateY` maps from `90deg` (next) -> `0deg` (active) -> `-90deg` (prev).
  - Perspective: `1000`, applying `transformOrigin` at the center of the viewport width.
  - Duration: `350ms`, Spring config: `damping: 20, stiffness: 180, mass: 0.8`.
- **Haptics:** Fire a `Selection` haptic on manual slide change (tap left/right), and a `Light` haptic on modal open/close.

---

## 5. Slide Card Anatomy (Live Data)
Slides are dynamic UI components rendering the user's real stats, eliminating the need for heavy static image fetching.

**Structure (Top to Bottom):**
1. **Hero Visual Area (`flex: 1`, centered):**
   - A large 120x120px geometric container (`surfaceSecondary` with `50%` borderRadius or diamond rotation).
   - Contains a massive `MaterialCommunity` glyph (80px) colored with the **Feature Accent**.
   - Optional: A subtle `expo-linear-gradient` glow behind the container.
2. **Title Block:**
   - Title: `24px` (`xxl`), 500 weight, `onSurface`, text-aligned center.
   - Subtitle: `16px` (`lg`), 400 weight, `mutedSecondary`, text-aligned center. Margin top `xs` (4px).
3. **Live Stats Block:**
   - Wrapper: `DCard` with background `surfaceAlt`. Padding `lg` (16px), margin horizontal `lg` (16px).
   - Rows: Up to 3 live metrics (e.g., *Completed Papers*, *Current Streak*, *Highest Score*). Use `SectionLabel` and `T` components in a flex row (`justifyContent: 'space-between'`).
4. **Primary Action (Bottom Sticky):**
   - Position: `SafeArea` bottom + 16px.
   - Use `Press` component. Width `100%`, Height `56px`.
   - Fill: **Feature Accent** color (e.g., `custom_examJee`, `custom_btBright`).
   - Text: `16px`, 500 weight, color `onBrand` or `onSurface` depending on contrast.
   - Action: Opens the respective sub-feature via standard navigation.

### 5.1. "Jaldi aa raha" (Coming Soon) Slides
For WB Mocks, Comedk, and JEE Advance Mock:
- **Visual:** A glowing `clock-outline` icon wrapped in dashed circles.
- **Title:** "Jaldi aa raha hai!"
- **Subtitle:** "We are cooking something special. Stay tuned."
- **Stats Block:** None.
- **Primary Action:** None. Slide automatically advances rapidly (3000ms).

## 6. Accessibility
- All interactive areas must carry `accessible={true}` and appropriate `accessibilityLabel` (e.g., `"Story from Friends, 3 new updates"`).
- Action buttons must use `accessibilityRole="button"`.
- Close button labeled `"Close story viewer"`.
