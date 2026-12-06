import { Unmatched } from "expo-router";

/** expo-router's own page, now inside the root layout: in the browser arena the gate never draws it and the guard sends the
 * student to the Rapid Fire lobby (signed out: to sign-in); the app shows the same page as before. */
export default function NotFound() {
  return <Unmatched />;
}
