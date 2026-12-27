import { Platform } from "react-native";
// Line icon set (pocket f): one family only. Geometry from Lucide (ISC licence, v1.89), vendored so only
// the few icons we use are shipped. Drawn at 24-grid with a thin 1.5 stroke, round caps and joins.
import Svg, { Circle, G, Line, Path, Rect } from "react-native-svg";

import { WARRIOR_D } from "@/src/objects/tracedArt";

import { useTheme } from "@/src/theme";

const shapes = {
  // Phase 56: facility segment icons (Lucide book-open, utensils, wifi, bus, dumbbell, landmark, users)
  book: <><Path d="M12 7v14" /><Path d="M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z" /></>,
  food: <><Path d="M3 2v7c0 1.1.9 2 2 2h4a2 2 0 0 0 2-2V2" /><Path d="M7 2v20" /><Path d="M21 15V2a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3Zm0 0v7" /></>,
  wifi: <><Path d="M12 20h.01" /><Path d="M2 8.82a15 15 0 0 1 20 0" /><Path d="M5 12.859a10 10 0 0 1 14 0" /><Path d="M8.5 16.429a5 5 0 0 1 7 0" /></>,
  bus: <><Path d="M8 6v6" /><Path d="M15 6v6" /><Path d="M2 12h19.6" /><Path d="M18 18h3s.5-1.7.8-2.8c.1-.4.2-.8.2-1.2 0-.4-.1-.8-.2-1.2l-1.4-5C20.1 6.8 19.1 6 18 6H4a2 2 0 0 0-2 2v10h3" /><Circle cx="7" cy="18" r="2" /><Path d="M9 18h5" /><Circle cx="16" cy="18" r="2" /></>,
  dumbbell: <><Path d="M14.4 14.4 9.6 9.6" /><Path d="M18.657 21.485a2 2 0 1 1-2.829-2.828l-1.767 1.768a2 2 0 1 1-2.829-2.829l6.364-6.364a2 2 0 1 1 2.829 2.829l-1.768 1.767a2 2 0 1 1 2.828 2.829z" /><Path d="m21.5 21.5-1.4-1.4" /><Path d="M3.9 3.9 2.5 2.5" /><Path d="M6.404 12.768a2 2 0 1 1-2.829-2.829l1.768-1.767a2 2 0 1 1-2.828-2.829l2.828-2.828a2 2 0 1 1 2.829 2.828l1.767-1.768a2 2 0 1 1 2.829 2.829z" /></>,
  bank: <><Path d="M10 18v-7" /><Path d="M14 18v-7" /><Path d="M18 18v-7" /><Path d="M6 18v-7" /><Path d="M3 22h18" /><Path d="M11.106 2.553a2 2 0 0 1 1.788 0l7.659 3.83A1 1 0 0 1 20.106 8H3.894a1 1 0 0 1-.447-1.618z" /></>,
  users: <><Path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2" /><Circle cx="9" cy="7" r="4" /><Path d="M22 21v-2a4 4 0 0 0-3-3.87" /><Path d="M16 3.13a4 4 0 0 1 0 7.75" /></>,
  home: <><Path d="M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8" /><Path d="M3 10a2 2 0 0 1 .709-1.528l7-6a2 2 0 0 1 2.582 0l7 6A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z" /></>,
  rank: <><Path d="m12 14 4-4" /><Path d="M3.34 19a10 10 0 1 1 17.32 0" /></>,
  quiz: <><Line x1="10" x2="14" y1="2" y2="2" /><Line x1="12" x2="15" y1="14" y2="11" /><Circle cx="12" cy="14" r="8" /></>,
  me: <><Circle cx="12" cy="8" r="5" /><Path d="M20 21a8 8 0 0 0-16 0" /></>,
  chevronRight: <Path d="m9 18 6-6-6-6" />,
  arrowUpRight: <><Path d="M7 7h10v10" /><Path d="M7 17 17 7" /></>,
  arrowRight: <><Path d="M5 12h14" /><Path d="m13 6 6 6-6 6" /></>,
  sun: <><Circle cx="12" cy="12" r="4" /><Path d="M12 2v2" /><Path d="M12 20v2" /><Path d="m4.93 4.93 1.41 1.41" /><Path d="m17.66 17.66 1.41 1.41" /><Path d="M2 12h2" /><Path d="M20 12h2" /><Path d="m6.34 17.66-1.41 1.41" /><Path d="m19.07 4.93-1.41 1.41" /></>,
  moon: <Path d="M20.985 12.486a9 9 0 1 1-9.473-9.472c.405-.022.617.46.402.803a6 6 0 0 0 8.268 8.268c.344-.215.825-.004.803.401" />,
  system: <><Rect x="6" y="2" width="12" height="20" rx="2" ry="2" /><Path d="M12 18h.01" /></>,
  formula: <Path d="M18 7V5a1 1 0 0 0-1-1H6.5a.5.5 0 0 0-.4.8l4.5 6a2 2 0 0 1 0 2.4l-4.5 6a.5.5 0 0 0 .4.8H17a1 1 0 0 0 1-1v-2" />,
  concept: <><Path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5" /><Path d="M9 18h6" /><Path d="M10 22h4" /></>,
  check: <Path d="M20 6 9 17l-5-5" />,
  info: <><Circle cx="12" cy="12" r="10" /><Path d="M12 16v-4" /><Path d="M12 8h.01" /></>,
  chevronLeft: <Path d="m15 18-6-6 6-6" />,
  atom: <><Circle cx="12" cy="12" r="1" /><Path d="M20.2 20.2c2.04-2.03.02-7.36-4.5-11.9-4.54-4.52-9.87-6.54-11.9-4.5-2.04 2.03-.02 7.36 4.5 11.9 4.54 4.52 9.87 6.54 11.9 4.5" /><Path d="M15.7 15.7c4.52-4.54 6.54-9.87 4.5-11.9-2.03-2.04-7.36-.02-11.9 4.5-4.52 4.54-6.54 9.87-4.5 11.9 2.03 2.04 7.36.02 11.9-4.5" /></>,
  flask: <><Path d="M14 2v6a2 2 0 0 0 .245.96l5.51 10.08A2 2 0 0 1 18 22H6a2 2 0 0 1-1.755-2.96l5.51-10.08A2 2 0 0 0 10 8V2" /><Path d="M6.453 15h11.094" /><Path d="M8.5 2h7" /></>,
  pi: <><Line x1="9" x2="9" y1="4" y2="20" /><Path d="M4 7c0-1.7 1.3-3 3-3h13" /><Path d="M18 20c-1.7 0-3-1.3-3-3V4" /></>,
  dna: <><Path d="m10 16 1.5 1.5" /><Path d="m14 8-1.5-1.5" /><Path d="M15 2c-1.798 1.998-2.518 3.995-2.807 5.993" /><Path d="m16.5 10.5 1 1" /><Path d="m17 6-2.891-2.891" /><Path d="M2 15c6.667-6 13.333 0 20-6" /><Path d="m20 9 .891.891" /><Path d="M3.109 14.109 4 15" /><Path d="m6.5 12.5 1 1" /><Path d="m7 18 2.891 2.891" /><Path d="M9 22c1.798-1.998 2.518-3.995 2.807-5.993" /></>,
  college: <><Path d="M10 18v-7" /><Path d="M11.119 2.205a2 2 0 0 1 1.762 0l7.84 3.846A.5.5 0 0 1 20.5 7h-17a.5.5 0 0 1-.22-.949z" /><Path d="M14 18v-7" /><Path d="M18 18v-7" /><Path d="M3 22h18" /><Path d="M6 18v-7" /></>,
  // Revision 3: a warrior with a sword on a rearing horse, traced from the owner's reference (filled thin outline).
  battles: <G transform="scale(0.24)"><Path d={WARRIOR_D} fill="currentColor" stroke="none" fillRule="evenodd" /></G>,
  share: <><Circle cx="18" cy="5" r="3" /><Circle cx="6" cy="12" r="3" /><Circle cx="18" cy="19" r="3" /><Line x1="8.59" x2="15.42" y1="13.51" y2="17.49" /><Line x1="15.41" x2="8.59" y1="6.51" y2="10.49" /></>,
  mission: <><Circle cx="12" cy="12" r="10" /><Path d="m16.24 7.76-1.804 5.411a2 2 0 0 1-1.265 1.265L7.76 16.24l1.804-5.411a2 2 0 0 1 1.265-1.265z" /></>,
  // Phase 3 account screens (Lucide copy, lock, key, log-out, trash, shield)
  copy: <><Rect width="14" height="14" x="8" y="8" rx="2" ry="2" /><Path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2" /></>,
  lock: <><Rect width="18" height="11" x="3" y="11" rx="2" ry="2" /><Path d="M7 11V7a5 5 0 0 1 10 0v4" /></>,
  key: <><Path d="M2.586 17.414A2 2 0 0 0 2 18.828V21a1 1 0 0 0 1 1h3a1 1 0 0 0 1-1v-1a1 1 0 0 1 1-1h1a1 1 0 0 0 1-1v-1a1 1 0 0 1 1-1h.172a2 2 0 0 0 1.414-.586l.814-.814a6.5 6.5 0 1 0-4-4z" /><Circle cx="16.5" cy="7.5" r="0.8" /></>,
  logout: <><Path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" /><Path d="m16 17 5-5-5-5" /><Path d="M21 12H9" /></>,
  trash: <><Path d="M3 6h18" /><Path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6" /><Path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2" /></>,
  shield: <Path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z" />,
  // Phase 2 story rings: Botany and Zoology (Lucide leaf, paw-print)
  leaf: <><Path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z" /><Path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12" /></>,
  paw: <><Circle cx="11" cy="4" r="2" /><Circle cx="18" cy="8" r="2" /><Circle cx="20" cy="16" r="2" /><Path d="M9 10a5 5 0 0 1 5 5v3.5a3.5 3.5 0 0 1-6.84 1.045Q6.52 17.48 4.46 16.84A3.5 3.5 0 0 1 5.5 10Z" /></>,
  flame: <><Path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z" /></>,
  gem: <><Path d="M6 3h12l4 6-10 13L2 9Z" /><Path d="M11 3 8 9l4 13 4-13-3-6" /><Path d="M2 9h20" /></>,
  rocket: <><Path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z" /><Path d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z" /></>,
  refresh: <><Path d="M3 12a9 9 0 0 1 15-6.7L21 8" /><Path d="M21 3v5h-5" /><Path d="M21 12a9 9 0 0 1-15 6.7L3 16" /><Path d="M3 21v-5h5" /></>,
  snowflake: <><Path d="M12 2v20M2 12h20M4.9 4.9l14.2 14.2M19.1 4.9 4.9 19.1" /><Path d="m9 4 3 3 3-3M9 20l3-3 3 3M4 9l3 3-3 3M20 9l-3 3 3 3" /></>,
  medal: <><Path d="M7.21 15 2.66 7.14a2 2 0 0 1 .13-2.2L4.4 2.8A2 2 0 0 1 6 2h12a2 2 0 0 1 1.6.8l1.6 2.14a2 2 0 0 1 .14 2.2L16.79 15" /><Path d="M11 12 5.12 2.2M13 12l5.88-9.8M8 7h8" /><Circle cx="12" cy="17" r="5" /></>,
  plus: <><Path d="M12 5v14M5 12h14" /></>,
  crown: <><Path d="M11.562 3.266a.5.5 0 0 1 .876 0L15.39 8.87a1 1 0 0 0 1.516.294L21.183 5.5a.5.5 0 0 1 .798.519l-2.834 10.246a1 1 0 0 1-.956.734H5.81a1 1 0 0 1-.957-.734L2.02 6.02a.5.5 0 0 1 .798-.519l4.276 3.664a1 1 0 0 0 1.516-.294z" /><Path d="M5 21h14" /></>,
  trophy: <><Path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0z" /><Path d="M17 5h3v2a3 3 0 0 1-3 3M7 5H4v2a3 3 0 0 0 3 3" /></>,
  gang: <><Circle cx="9" cy="8" r="3.5" /><Path d="M2.5 20a6.5 6.5 0 0 1 13 0" /><Path d="M16 4.6a3.5 3.5 0 0 1 0 6.8M18 14.2a6.5 6.5 0 0 1 3.5 5.8" /></>,
  store: <><Path d="M4 9l1.5-5h13L20 9" /><Path d="M4 9h16v2a3 3 0 0 1-5.33 1.9A3 3 0 0 1 12 14a3 3 0 0 1-2.67-1.1A3 3 0 0 1 4 11z" /><Path d="M5 13.5V20h14v-6.5" /></>,
  bolt: <Path d="M13 2L4.5 13.5H12L11 22l8.5-11.5H12z" />,
  close: <Path d="M6 6l12 12M18 6L6 18" />,
  repeat: <><Path d="M17 2l4 4-4 4" /><Path d="M3 11V9a3 3 0 0 1 3-3h15" /><Path d="M7 22l-4-4 4-4" /><Path d="M21 13v2a3 3 0 0 1-3 3H3" /></>,
  eye: <><Path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z" /><Circle cx="12" cy="12" r="3" /></>,
  skip: <><Path d="M5 5l9 7-9 7z" /><Path d="M19 5v14" /></>,
  wrong: <><Circle cx="12" cy="12" r="10" /><Path d="M15 9l-6 6M9 9l6 6" /></>,
  right: <><Circle cx="12" cy="12" r="10" /><Path d="M8 12.5l2.7 2.7L16.5 9.5" /></>,
  star: <Path d="M12 2.8l2.84 5.76 6.36.92-4.6 4.49 1.08 6.33L12 17.31l-5.68 2.99 1.08-6.33-4.6-4.49 6.36-.92z" />,
  target: <><Circle cx="12" cy="12" r="10" /><Circle cx="12" cy="12" r="6" /><Circle cx="12" cy="12" r="2" /></>,
  // Phase 39b: the College Story viewer's Contact / Updates / News rows (Lucide phone, mail, globe, map-pin, bell, newspaper)
  phone: <Path d="M13.832 16.568a1 1 0 0 0 1.213-.303l.355-.465A2 2 0 0 1 17 15h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2A18 18 0 0 1 2 4a2 2 0 0 1 2-2h3a2 2 0 0 1 2 2v3a2 2 0 0 1-.8 1.6l-.468.351a1 1 0 0 0-.292 1.233 14 14 0 0 0 6.392 6.384" />,
  mail: <><Path d="m22 7-8.991 5.727a2 2 0 0 1-2.009 0L2 7" /><Rect x="2" y="4" width="20" height="16" rx="2" /></>,
  globe: <><Circle cx="12" cy="12" r="10" /><Path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20" /><Path d="M2 12h20" /></>,
  pin: <><Path d="M20 10c0 4.993-5.539 10.193-7.399 11.799a1 1 0 0 1-1.202 0C9.539 20.193 4 14.993 4 10a8 8 0 0 1 16 0" /><Circle cx="12" cy="10" r="3" /></>,
  // Phase 120b: Lucide settings (gear) for the tabs' top-right Settings button
  settings: <><Path d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z" /><Circle cx="12" cy="12" r="3" /></>,
  bell: <><Path d="M10.268 21a2 2 0 0 0 3.464 0" /><Path d="M3.262 15.326A1 1 0 0 0 4 17h16a1 1 0 0 0 .74-1.673C19.41 13.956 18 12.499 18 8A6 6 0 0 0 6 8c0 4.499-1.411 5.956-2.738 7.326" /></>,
  news: <><Path d="M15 18h-5" /><Path d="M18 14h-8" /><Path d="M4 22h16a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2H8a2 2 0 0 0-2 2v16a2 2 0 0 1-4 0v-9a2 2 0 0 1 2-2h2" /><Rect width="8" height="4" x="10" y="6" rx="1" /></>,
  sparkle: <Path d="M11.017 2.814a1 1 0 0 1 1.966 0l1.051 5.558a2 2 0 0 0 1.594 1.594l5.558 1.051a1 1 0 0 1 0 1.966l-5.558 1.051a2 2 0 0 0-1.594 1.594l-1.051 5.558a1 1 0 0 1-1.966 0l-1.051-5.558a2 2 0 0 0-1.594-1.594l-5.558-1.051a1 1 0 0 1 0-1.966l5.558-1.051a2 2 0 0 0 1.594-1.594z" />,
};

export type IconName = keyof typeof shapes;

// On web a bare <svg> would paint under a glass card's blur layer and look smudged; positioned, it paints above it.
const ABOVE_GLASS = Platform.OS === "web" ? ({ position: "relative" } as const) : undefined;

export function Icon({ name, size = 22, color, strokeWidth = 1.5, testID, filled }: { name: IconName; size?: number; color?: string; strokeWidth?: number; testID?: string; filled?: boolean }) {
  const { colors } = useTheme();
  return (
    <Svg testID={testID} style={ABOVE_GLASS} width={size} height={size} viewBox="0 0 24 24" fill={filled ? (color ?? colors.onSurface) : "none"} color={color ?? colors.onSurface} stroke={color ?? colors.onSurface} strokeWidth={strokeWidth} strokeLinecap="round" strokeLinejoin="round">
      {shapes[name]}
    </Svg>
  );
}
