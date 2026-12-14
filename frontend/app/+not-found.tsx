import { Redirect } from "expo-router";

// Unknown links lead back to the start (chooser or Home).
export default function NotFound() {
  return <Redirect href="/" />;
}
