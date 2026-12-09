// The words of the "Dost dhundo" sheet (Mission tab). A student says yes to exactly these words: a change here needs a
// new VERSION, here and in backend/contacts.py (the server then asks every student again).
import type { IconName } from "@/src/components/ui";

export const VERSION = "c1";

export const SHEET: { icon: IconName; title: string; body: string }[] = [
  { icon: "account-box-outline", title: "Kya padha jaata hai",
    body: "Aapke phone ke contacts ke naam aur mobile number. Sirf Bharat ke mobile number (10 ank) bheje jaate hain; baaki sab phone par hi rehta hai." },
  { icon: "lock-outline", title: "Kahan jaata hai",
    body: "JEELIVE ke apne server par, band taale (encryption) mein. Aapke contacts kabhi kisi doosre student ko nahi dikhte, aur na kisi ko beche ya diye jaate hain." },
  { icon: "eye-outline", title: "Kaun dekhta hai",
    body: "Aap: aapke kaunse dost pehle se JEELIVE par hain. JEELIVE ki team: bheje gaye number (naam ke bina) aur kitne students ke paas wahi number hai." },
  { icon: "refresh", title: "Kab bheje jaate hain",
    body: "Abhi ek baar, phir hafte mein zyada se zyada ek baar: sirf naye ya badle hue contacts." },
  { icon: "close-circle-outline", title: "Kaise band karein",
    body: "Isi card par “Contacts band karo” dabao. Bhejna ruk jaata hai aur aapke bheje number aur naam mita diye jaate hain. Account delete karne par bhi yahi hota hai." },
];

export const INVITE = "JEELIVE.AI par JEE ki free taiyari: PYQs, mocks aur Rapid Fire. Aao saath mein khelte hain!\nhttps://jeelive.ai";
