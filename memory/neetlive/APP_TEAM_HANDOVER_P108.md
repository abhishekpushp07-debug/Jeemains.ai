# For the Witcircle app team: shared chapter words + the Rank API relay (Phase 108)

*You can forward this message as it is. It contains no key or address.*

**1. Chapters.**
- NeetLive keeps the official NMC chapter names.
- Next to each one, our answers now also carry your names:
  - `app_chapter`: one string, your key, e.g. `"Physics|Kinematics"`;
  - `app_chapters`: the list, for chapters you split, e.g. `["Physics|Kinematics", "Physics|Circular Motion"]`.
- How the 82 official chapters map to your 84:
  - 53 have the same name (all of Botany and Zoology, as `Biology|<name>`);
  - 22 are renamed;
  - 6 are split, with topic-level mapping;
  - 1 is unmapped (Physics "Experimental Skills").
- All 84 of your chapters are reached.
- The mapping file is `chapter_crosswalk_v1.json` (version 1). We can send it to you.

**2. Rank.**
- NeetLive's Rank page and `/api/rank/neet`, `/api/rank/x/neet/*` now relay to your app server, using your paths.
- What we send with each request:
  - `X-WC-Build: 1`;
  - `X-WC-Type: neet.12`, or `neet.11` for a class 11 student;
  - `X-JL-Relay` with the shared key.
- We show AIR, state rank and UT rank exactly as you send them, with your credits.
- How we handle your answers:
  - a 423 SOON is passed on as it is;
  - a 5xx is retried once;
  - a key problem (401 / 403) shows students a calm "try again". Nobody is signed out.
- Details are in NEETLIVE_APP_API_V1.md, in the Phase 108 sections.

**Three questions for you:**
1. **Matching:** should your app match our records on `app_chapter` (one key), or on any of `app_chapters`?
2. **Experimental Skills:** where should Physics "Experimental Skills" go? A chapter of yours, or a new one?
3. **Caching:** NeetLive holds your two GET tables (`/api/rank/neet`, `/api/rank/x/neet/meta`) in memory for up to 5 minutes. Is that acceptable, or should table changes reach students faster?

**Not tested yet:** our relay was proven against a stand-in server with your paths and headers. It has not reached your real server yet. The address (`WITCIRCLE_APP_API`) and the key (`APP_SERVER_KEY`) were not set in our preview when Phase 108 finished.
