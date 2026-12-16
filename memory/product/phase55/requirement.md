# Phase 55: Remove all photos from the Colleges feature (owner order)

Version: phase-55. Owner (16 Dec 2026): "You are not able to build it, so delete the images from the college feature from our servers… only the college feature." This order overrides the "never delete" rule for college pictures only, and the engineering freeze for photos only.

## Scope
- **In:** every college photo (engineering and medical, own photos and the representative image set), their stored files (object storage + the backend's re-encoded disk cache), their picture references in college data and the release bundle, and the photo steps of the batch workflow.
- **Out:** everything that is not a college picture: Home, Rapid Fire, Rank, Chapter Stories images, app icons, the Water Glass art. No college text, numbers, sources, cut-offs or sections other than the photo ones change.

## CTO decisions (binding)
- **The design without photos:** the existing no-photo look everywhere. That is the brand gradient hero + monogram + type chip + stat chips; photo tabs and the Campus story are hidden. Hostel life and Campus life keep their facts and fixed cards, without images.
- **Delete order (safe):**
  1. Write a new version of every college without picture references (rollback keeps the text history).
  2. Export a release with 0 picture keys.
  3. Delete the backend disk cache of re-encoded variants.
  4. Delete the stored objects under `witcards/colleges/` in object storage, only if the storage API supports delete. If it doesn't, the files stay unreferenced and are never fetched again, and the report says so plainly.
- **No more photo work:** the photo picker, Openverse, vision check and representative images are turned off in the batch workflow. AI cost for future colleges becomes $0.
- **Release loader:** a release with 0 picture keys must load cleanly. Older releases must not bring pictures back: the loader never re-adds picture refs that a newer version removed.

## Functional requirements
- REQ-1211 [always] No college screen shall request or show any college photo or representative image.
- REQ-1212 [always] Every college hero shall show the brand gradient, monogram, type chip and stat chips.
- REQ-1213 [always] The system shall hide photo tabs and the Campus story for every college.
- REQ-1214 [always] Hostel life and Campus life shall keep their facts and fixed cards without images.
- REQ-1215 [event] When the removal runs, the system shall delete the backend's re-encoded college image cache and, where the storage API supports it, every stored object under `witcards/colleges/`.
- REQ-1216 [always] The release bundle shall contain 0 college picture keys, and the loader shall not restore removed pictures.
- REQ-1217 [always] The batch workflow shall run no photo, Openverse, vision or representative-image step.
- REQ-1218 [always] All other college content and every non-college feature shall stay unchanged.

## Quality requirements
```
Q-529  Tag: Trust.NoPhotos     Scale: college image requests or picture refs   Meter: browser network log on 10 colleges + script over all college data + release   Must: 0   Plan: 0
Q-530  Tag: Data.NoLoss        Scale: college text / numbers / sources / cut-offs changed   Meter: API diff with picture fields excluded   Must: 0   Plan: 0
Q-531  Tag: Trust.Fit          Scale: failing tabs   Meter: qa.py on all live colleges, 4 variants   Must: 0   Plan: 0
Q-532  Tag: Speed.ColdOpen     Scale: ms tap → hero / first section   Meter: production export, 4× CPU + Fast 3G   Must: <= 1000   Plan: <= 600
Q-533  Tag: Ops.Storage        Scale: college objects left in storage / disk cache   Meter: storage listing (if available) + disk   Must: disk 0; storage 0 if delete is supported, else reported   Plan: 0
```
