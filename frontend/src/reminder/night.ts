// Phase 71 (REQ-7107): the night revision reminder - a LOCAL notification on this phone only (expo-notifications), opt-in from Me.
// Nothing is sent to the server. Permission follows the contract: checked first, asked only after the student turns it on,
// denied -> one more ask if the OS allows, else an "Open settings" button (never a dead end; the app works without it).
import * as Notifications from "expo-notifications";
import { Platform } from "react-native";

import { storage } from "@/src/utils/storage";

const KEY = "wc.reminder.night";
const ID = "wc-night-reminder";
export const TIMES = ["21:00", "21:30", "22:00", "22:30"] as const; // REQ-7107: default 9:30 pm, local
export type Time = (typeof TIMES)[number];
const TKEY = "wc.reminder.night.time";

export async function time(): Promise<Time> {
  const t = await storage.getItem<string>(TKEY, "21:30");
  return t && (TIMES as readonly string[]).includes(t) ? (t as Time) : "21:30";
}

export type Perm = "granted" | "denied" | "blocked" | "undetermined";

export async function permission(): Promise<Perm> {
  if (Platform.OS === "web") return "blocked";
  const p = await Notifications.getPermissionsAsync();
  if (p.granted) return "granted";
  if (p.status === "undetermined") return "undetermined";
  return p.canAskAgain ? "denied" : "blocked";
}

export async function ask(): Promise<Perm> {
  if (Platform.OS === "web") return "blocked";
  const p = await Notifications.requestPermissionsAsync();
  if (p.granted) return "granted";
  return p.canAskAgain ? "denied" : "blocked";
}

export async function isOn(): Promise<boolean> {
  return (await storage.getItem<string>(KEY, "off")) === "on";
}

export async function turnOn(at?: Time): Promise<void> {
  const t = at ?? (await time());
  const [hour, minute] = t.split(":").map(Number);
  await Notifications.cancelScheduledNotificationAsync(ID).catch(() => undefined);
  if (Platform.OS === "android") {
    await Notifications.setNotificationChannelAsync("reminders", { name: "Revision reminder", importance: Notifications.AndroidImportance.DEFAULT });
  }
  await Notifications.scheduleNotificationAsync({
    identifier: ID,
    content: { title: "Raat ka revision", body: "5 minute ke Wit Cards — aaj ke cards ek baar dekh lo." },
    trigger: { type: Notifications.SchedulableTriggerInputTypes.DAILY, hour, minute, ...(Platform.OS === "android" ? { channelId: "reminders" } : {}) },
  });
  await storage.setItem(KEY, "on");
  await storage.setItem(TKEY, t);
}

export async function turnOff(): Promise<void> {
  await Notifications.cancelScheduledNotificationAsync(ID).catch(() => undefined);
  await storage.setItem(KEY, "off");
}
