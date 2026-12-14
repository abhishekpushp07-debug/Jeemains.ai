# G1 closed — NeetLive no longer depends on JeeLive (9 Dec 2026)

1. NeetLive now runs on its own: its own settings, its own address, its own file storage folder, its own cache space and its own scheduled jobs.
2. We searched every code file, the settings and the built website. No JeeLive web address is left anywhere it could be used.
3. We clicked through 53 screens (students on a phone-sized screen; Super Admin and all 12 Matched tabs on a laptop) while recording every request. 0 requests went to JeeLive.
4. The server itself, during that walk and one run of each scheduled job, contacted nothing outside except its own database.
5. A test picture was saved and read back from NeetLive's own storage, unchanged.
6. The old JeeLive passwords and keys no longer work. They were tested one last time, then the copies were deleted for good.
7. Things NeetLive does not have yet (app server, Rapid Fire, CEO dashboard, event collector) show a calm "not available". Every switch that would show something new to students is Off.
8. The JeeLive name and logo are still on the screens. Changing them is the next step (G2, brand).
9. Waiting for you before going live: enter NeetLive's own secret values in the live Secrets screen, choose the NeetLive domain, and after the first deploy we check two old JeeLive file addresses answer "not found".
10. Speed: pages load as fast as before. Server answers are within 3 % on a typical request; the slowest few requests vary a little between runs.
11. Nothing was deployed and nothing reached real students.
12. Please use "Save to GitHub" (branch neetlive) so this state is kept.
