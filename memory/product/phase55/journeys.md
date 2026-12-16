# Phase 55: Journeys

- id: JRN-684
  steps: Open 5 engineering and 5 medical colleges (in place and story mode), with the browser network log on.
  expected: No college image is requested or shown. Every hero shows the gradient, monogram, type chip and stat chips. No photo tab and no Campus story. Every tab fits one screen.

- id: JRN-685
  steps: Open Hostel life and Campus life on a medical college.
  expected: Facts and the "Hostel: questions to ask" / "What to pack" cards are shown without images. No "Representative image" badge appears anywhere.

- id: JRN-686
  steps: Read the API diff (picture fields excluded), the release manifest and the storage / disk report.
  expected: 0 text, number, source or cut-off changes. 0 picture keys in the release. The disk cache is empty. Storage objects are deleted, or the report says the API can't delete and the files are unreferenced.

- id: JRN-687
  steps: Load the new release twice into a scratch database, then load an older release on top.
  expected: The second load changes nothing. The older release does not bring back any picture.

- id: JRN-688
  steps: Re-run the regression: Home, Rapid Fire, Rank (JEE + NEET Cut off / College world), Chapter Stories, Dream, Compare, search.
  expected: All as before, with 0 page errors. Chapter Stories and other non-college images still show.
