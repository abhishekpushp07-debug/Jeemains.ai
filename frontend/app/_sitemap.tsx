import { Sitemap } from "expo-router";

/** expo-router's own route list, now inside the root layout: the browser arena never draws it (the guard sends the student to
 * the lobby or sign-in); the app shows the same list as before. */
export default function SitemapScreen() {
  return <Sitemap />;
}
