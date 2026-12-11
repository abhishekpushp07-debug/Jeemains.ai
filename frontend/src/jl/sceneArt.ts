// Phase 23: the big arena scenes (backdrops, the trophy, the silhouettes) are not in the app install. They load once
// from Wit Cards' own server (/api/rf/art/arena/<name>.webp, cached for a year) the first time a card shows them.
import { BACKEND } from "./api/client";

export const scene = (name: string) => ({ uri: `${BACKEND}/api/rf/art/arena/${name}.webp` });
