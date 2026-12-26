// Phase 106 part 2: phones use the material icon set directly (the web build lazy-loads it: mdi.web.tsx).
import MaterialDesignIcons from "@react-native-vector-icons/material-design-icons";

export const Mdi = MaterialDesignIcons;
export function loadMdi() { return Promise.resolve(); }
