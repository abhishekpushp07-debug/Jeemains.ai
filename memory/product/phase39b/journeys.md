# Phase 39b — Journeys

The test data is the v1 samples, which now come out as v2 stories (IIT Bombay, NIT Trichy), plus test-marked v2 fixtures (one engineering, one medical) imported by the builder and removed after.

superseded: earlier journeys that asserted the College page section list / section reader layout (Phase 32) are replaced by JRN-519–523 and JRN-530.

- id: JRN-519
  steps: In JEE, open Colleges and tap IIT Bombay.
  expected: The cover shows the hero photo with credit, name, city, type, quick facts, a row of story rings and the Dream / Compare / Cut off / Rank actions.

- id: JRN-520
  steps: Tap the first ring (Campus).
  expected: The College Story viewer opens. Photo cards fill the screen with a caption and credit and advance after about 6 s. The segment bars move.

- id: JRN-521
  steps: Move through to an info story (Rankings, then Fees); scroll a long card; hold to pause; tap pause.
  expected: Info cards are glass on a dim backdrop and scroll. They don't advance before 60 s, and scrolling resets the timer. Hold and pause stop it. Rankings shows each type with rank and year, and Fees shows ₹ with the year.

- id: JRN-522
  steps: Swipe to the next story, then on the last story reach the end card.
  expected: A cube turn between stories. The end card offers Dream, Compare and the next college. Seen rings on the cover are grey.

- id: JRN-523
  steps: Open the Updates story and tap an item; open Contact and tap phone, email, website and map.
  expected: The update opens its official link. Phone, mail, browser and maps open with the right values.

- id: JRN-524
  steps: Open a college whose Hostel Life story is absent or held.
  expected: That ring is not shown, and the others are in order.

- id: JRN-525
  steps: Switch the exam to NEET and open Colleges (with the medical fixture imported).
  expected: Only medical colleges are listed, the filters show medical types and the Top rail uses NIRF Medical. The medical cover shows MBBS seats / beds quick facts.

- id: JRN-526
  steps: In NEET with no medical colleges imported.
  expected: The empty-state art with "Medical colleges jald aa rahe hain".

- id: JRN-527
  steps: Open the medical fixture's Fees and Clinical stories.
  expected: Fees by quota (govt / management / NRI), bond (years + penalty) and stipend per month. Clinical shows beds, daily OPD and specialities.

- id: JRN-528
  steps: Set the medical fixture as Dream; open Compare with two colleges of the same stream; try adding a college of the other stream.
  expected: The Dream ring on Home shows it. Compare works for the same stream, and the other stream can't be added.

- id: JRN-529
  steps: Use Cut off and Rank from an engineering cover.
  expected: They open the existing Rank screens with the college preselected, as before.

- id: JRN-530
  steps: Open an old section reader link (e.g. IIT Bombay → placements).
  expected: The viewer opens at the matching story.

- id: JRN-531
  steps: Go offline and open a college; come back online and tap Retry.
  expected: The glass error with Retry, then the content loads.

- id: JRN-532
  steps: Check the cover and viewer at 340x720 and 390x844, light and navy, JEE and NEET; open Home, Rapid Fire and Rank.
  expected: 0 cut text, 0 contrast failures and 0 page errors. Other screens are unchanged.
