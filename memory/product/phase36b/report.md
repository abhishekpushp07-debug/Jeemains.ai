# Phase 36b — One ring language everywhere

`src/objects/StoryRing.tsx` is the single ring: `StoryRing` (round) and `RingFrame` (the same band framing a rounded
shape). Same rules everywhere: JEELIVE band turning 4 s, travelling shine (row-wise slots), seen = calm grey + still,
CSS on web (plain View), UI thread on native, still under Reduce Motion / Smooth Mode, off when the app is away.

Where it is now:
- Home story rings + the Dream ring (36a follow-up).
- Chapter story rails (34f): each topic ring is StoryRing around its thumb; shine moves along the rail.
- Streak flame pill frame: RingFrame — band turning while today is lit; calm grey and still while not.
- Colleges' Dream card: RingFrame around the photo card (shine passes now and then).
- Stories viewer: has no ring row of its own (its rings are the Home row), so nothing to change there.

Removed duplicate ring code: `GlassRing` + `StoryBoundary` (GlassObjects), the rail's LinearGradient/border ring,
`water.ring` / `water.ringSeen`, `storySubject`, the 36a pill frame colours.

Measured on web (prod build): chapter rail bands `running` (pill `none` while unlit); Colleges Dream band `running`.
Shots: `shots/chapter_{light,dark}.jpg`, `shots/colleges_{light,dark}.jpg`.
Size (36a+fix+36b vs base): JS +5.8 KB; images +30.4 KB (diamond). Nothing committed.
