// Phase 34d: the hidden Design Lab (no link from any screen). See src/designlab/DesignLab.tsx.
// Phase 71 (REQ-7108): never in a production build (__DEV__ is false there); in the preview only with EXPO_PUBLIC_DEV_ROUTES=1.
import { Redirect } from "expo-router";

import { DesignLab } from "@/src/designlab/DesignLab";

import { DEV_ROUTES } from "@/src/devRoutes";

export { DEV_ROUTES }; // __DEV__ + EXPO_PUBLIC_DEV_ROUTES=1 + a preview/local backend

export default function DesignLabScreen() {
  if (!DEV_ROUTES) return <Redirect href="/" />;
  return <DesignLab />;
}
