# Content release p115-rf-neet

Built 2026-12-27T02:26:23Z. Revert in one command: `cd /app/backend && python3 -m content_build.quality revert p115-rf-neet`

## What students will see change

- Quarantined (hidden, never deleted): **0 Wit Cards**, **253 Rapid Fire questions**.
- Held back (kept serving, chapter would fall below its minimum, flagged for P114/P115): **15**.
- Safe text fixes (spaces, invisible characters, doubled LaTeX escapes): **2939** - no visible wording change.

| Content | Chapter | Items hidden |
|---|---|---|
| Rapid Fire | `neet-bio-11-anatomy-of-flowering-plants` | 3 |
| Rapid Fire | `neet-bio-11-animal-kingdom` | 16 |
| Rapid Fire | `neet-bio-11-biological-classification` | 8 |
| Rapid Fire | `neet-bio-11-biomolecules` | 1 |
| Rapid Fire | `neet-bio-11-body-fluids-and-circulation` | 27 |
| Rapid Fire | `neet-bio-11-breathing-and-exchange-of-gases` | 3 |
| Rapid Fire | `neet-bio-11-cell-cycle-and-cell-division` | 7 |
| Rapid Fire | `neet-bio-11-cell-the-unit-of-life` | 18 |
| Rapid Fire | `neet-bio-11-chemical-coordination-and-integration` | 5 |
| Rapid Fire | `neet-bio-11-excretory-products-and-their-elimination` | 12 |
| Rapid Fire | `neet-bio-11-locomotion-and-movement` | 5 |
| Rapid Fire | `neet-bio-11-morphology-of-flowering-plants` | 15 |
| Rapid Fire | `neet-bio-11-photosynthesis-in-higher-plants` | 10 |
| Rapid Fire | `neet-bio-11-plant-kingdom` | 22 |
| Rapid Fire | `neet-bio-11-respiration-in-plants` | 9 |
| Rapid Fire | `neet-bio-11-structural-organisation-in-animals` | 7 |
| Rapid Fire | `neet-bio-12-biotechnology-and-its-applications` | 2 |
| Rapid Fire | `neet-bio-12-biotechnology-principles-and-processes` | 1 |
| Rapid Fire | `neet-bio-12-ecosystem` | 10 |
| Rapid Fire | `neet-bio-12-evolution` | 2 |
| Rapid Fire | `neet-bio-12-human-health-and-disease` | 1 |
| Rapid Fire | `neet-bio-12-human-reproduction` | 21 |
| Rapid Fire | `neet-bio-12-microbes-in-human-welfare` | 4 |
| Rapid Fire | `neet-bio-12-molecular-basis-of-inheritance` | 13 |
| Rapid Fire | `neet-bio-12-organisms-and-populations` | 5 |
| Rapid Fire | `neet-bio-12-principles-of-inheritance-and-variation` | 15 |
| Rapid Fire | `neet-bio-12-reproductive-health` | 1 |
| Rapid Fire | `neet-bio-12-sexual-reproduction-in-flowering-plants` | 6 |
| Rapid Fire | `neet-chem-11-chemical-bonding-and-molecular-structure` | 3 |
| Rapid Fire | `neet-chem-11-equilibrium` | 1 |

## Bundle diff against the previous deploy bundle (every id a student could notice)

- **witcards**: 0 added, 0 changed, 0 removed
- **content_cards**: 0 added, 3192 changed, 0 removed (changed: neet-01ff1d55-b9d9-4f5c-87f9-bbae89241a5a, neet-0de0dcc0-0887-4dfa-9823-eb24607d9c69, neet-11bd21df-3bee-4aed-b31f-3f5e16d24c3c, neet-15eb1ac4-d403-4f54-99ed-2794a1754b3a, neet-1d8b99cb-547e-4af0-9480-71bde868720a, neet-1e793147-623a-45cd-b8a4-459d4d6fe029, neet-278b1c8b-8166-4b0d-a00b-f0721923cec1, neet-36927989-437d-4a15-93e5-8c916713c6c7, neet-36b0cb7d-c1a3-4af2-9cb0-e3de85018f78, neet-3d790fc7-fccc-4ebc-95f3-6741b1693f71, neet-45c62610-cb14-4745-bf2c-0cf8acbbcc2c, neet-495edf96-8f99-4aa2-8e34-41eff990fda8, neet-49a66621-7d1f-45cf-b15c-35750e70f026, neet-4e77d8cd-8506-4677-b1e4-7ab9a255346f, neet-5221296a-a191-4e05-8e2a-ca39b871ab21, neet-58c0fd4f-9d74-41f5-a18d-c52d2a9fd1d3, neet-70d5d9da-9d55-4601-8959-8b3301e576e2, neet-710c4b3b-ebd6-4ac8-bd2c-7363e81d208b, neet-782a2a41-8e2b-458b-9f3f-7d376386f7ec, neet-7a3c47be-a997-4ea3-9647-6378298cbef6, neet-7baad64c-fbe9-4b05-a04f-8fb0e6feaf87, neet-7dc28bc2-e91d-4baf-ba8d-d0a906dc0cc0, neet-8277231f-b2ff-4f0e-9c58-3e4d032e7de7, neet-86a3b410-2195-4532-a0bf-3e81054a8eb7, neet-92f2cd0e-f103-4211-a5ea-3b21bec6f9fc …)

## Items

- content_cards `wcf-54651159a901c081`: wrong_key: E labels the entire phospholipid bilayer box, not just the nonpolar tails.
- content_cards `wcf-a0aac03a5228258f`: wrong_value: Guard cells are epidermal tissue, not ground tissue/mesophyll.
- content_cards `wcf-8012bf7f239bd053`: wrong_key: The image shows Amoeba, but the marked answer (index 3) is Paramoecium.
- content_cards `wcf-44ed5c4aebc57311`: two_right: Both Erythrocytes and Lymphocytes are clearly visible; prompt doesn't specify which one to identify.
- content_cards `wcf-b9ed8406065b6e99`: notation: Explanation contains garbled textbook metadata and describes semilunar valves instead of identifying the artery.
- content_cards `wcf-def0262e3c8606d2`: explain_mismatch: Explanation describes melatonin's general function instead of the temperature shift in the menstrual cycle.
- content_cards `wcf-32063a1888840d47`: other: Term 'acromian' is a misspelling of 'acromion'.
- content_cards `neet-bio-diagram-flower-f`: ambiguous: Missing figure makes the question unanswerable.
- content_cards `wcf-0e83d53370f6ff71`: explain_mismatch: Explanation defines unisexual flowers, which is irrelevant to identifying stamens in this bisexual flower diagram.
- content_cards `wcf-1849cf04e57efee5`: explain_mismatch: Explanation about unisexual flowers is unrelated to identifying labeled flower parts.
- content_cards `wcf-713851cb0645fbed`: ambiguous: Maize silk consists of both style and stigma; both are separate options.
- content_cards `wcf-ad0626c13bc61029`: two_right: Options 2 and 3 are both incorrect; explanation wrongly classifies rhizome as sub-aerial.
- content_cards `wcf-06e3e4c4be906858`: other: Figure incorrectly labels a Pinus structure as a 'Carpel'.
- content_cards `wcf-42182d2c27120306`: explain_mismatch: Explanation mentions 'protonema', a moss stage, while the figure depicts a fern (prothallus) life cycle.
- content_cards `wcf-b040a9cafc4a5950`: wrong_value: Mosses lack zoospores; the spores shown are sexual (meiotic) products, not asexual.
- content_cards `wcf-f8bd0b895315797f`: wrong_value: Explanation wrongly mentions ovules and seeds, which are absent in bryophytes like Marchantia.
- content_cards `wcf-50de4b4b510719dc`: wrong_value: If total ATP is 38, then 34 ATP are formed from coenzymes.
- content_cards `wcf-f240c617e9595ff6`: explain_mismatch: Explanation describes frog sense organs for a human reflex arc diagram.
- content_cards `wcf-9e54734010534cdf`: wrong_value: Zooplankton is a primary consumer (herbivore), not a primary carnivore.
- content_cards `wcf-24f98bee079567e3`: wrong_value: Explanation wrongly refers to Figure 2.2 and seminiferous tubules instead of the female system.
- content_cards `wcf-ce8017fa123f9848`: explain_mismatch: The explanation describes the vas deferens, but the answer correctly identifies the urethra.
- content_cards `wcf-f52575915df24485`: ambiguous: 5 minutes is insufficient for E. coli replication (20 mins), making the outcome unclear.
- content_cards `wcf-df766d83165c8eef`: explain_mismatch: Explanation discusses competition from Chapter 13 instead of the biomagnification shown in the image.
- content_cards `wcf-0876d4b969a33eea`: explain_mismatch: Explanation discusses seed color, whereas the image shows chromosomal segregation during meiosis.
- content_cards `wcf-3699677165095d8c`: ambiguous: Non-standard figure with unclear labeling and upward-pointing arrows, making the identification of 'parents' ambiguous.
- content_cards `wcf-f9e2657220e98d44`: other: The attached monohybrid cross image is unrelated to the matching genetics terms in the list provided.
- content_cards `neet-15eb1ac4-d403-4f54-99ed-2794a1754b3a`: explain_mismatch: Explanation contains incorrect logic and contradicts the answer.
- content_cards `wcf-208d31757e2412bf`: wrong_value: E is the plasma membrane; 'Plasma' is an incorrect term and explanation describes prokaryotic cell envelope.
- content_cards `wcf-301975f2466d6a44`: explain_mismatch: Explanation contradicts bacterial answer by claiming cell walls are a unique character of plant cells.
- content_cards `wcf-68a36b1ea762aede`: explain_mismatch: Explanation describes a prokaryotic envelope (glycocalyx), while the diagram depicts a plant cell wall.
- content_cards `wcf-e3aeb08db8d7658b`: wrong_value: Explanation incorrectly includes the 'Phylum Annelida' header for Ascaris, which belongs to Aschelminthes.
- content_cards `wcf-14e8257a89e6a38c`: ambiguous: E marks both Anti-A and Anti-B; F specifically marks Anti-B but is not an option.
- content_cards `wcf-b9f248fedda0e796`: other: Explanation is garbled with textbook metadata and contains broken sentences.
- content_cards `wcf-d7dc7ef0eda59824`: explain_mismatch: Explanation describes atherosclerosis instead of identifying the marked anatomical part.
- content_cards `wcf-0c7932dc8911291e`: explain_mismatch: Explanation describes mitosis prophase, while the image shows meiosis crossing over.
- content_cards `wcf-be9b7e14e138d64f`: explain_mismatch: Explanation describes mitotic prophase (centrosome movement) but figure shows meiotic crossing over (pachytene).
- content_cards `neet-bio-diagram-nephron-a`: ambiguous: The diagram required to identify part A is missing.
- content_cards `wcf-086a859066dac12c`: wrong_key: Label G is Angiotensin I; marked answer H (index 3) is Angiotensin II.
- content_cards `wcf-522eae9050a13e14`: wrong_key: Reason is the consequence of Assertion, not the correct explanation.
- content_cards `wcf-4811cc247baa10fc`: wrong_key: Label A identifies the flower, not the berry fruit.
- content_cards `wcf-68dc6726a38ffb20`: wrong_value: Statement (iv) is factually incorrect; stroma lamellae lack NADP reductase, not NADP.
- content_cards `wcf-15bf0f3ebf03ce30`: wrong_value: Explanation incorrectly identifies the plant as a bryophyte instead of a fern.
- content_cards `wcf-1ba993b2be800602`: wrong_value: Explanation incorrectly mentions zoospores for ferns; fern spores are non-motile and are meiotic.
- content_cards `wcf-4dde7420adc3fbcd`: explain_mismatch: Explanation wrongly refers to land plant meiospores as 'zoospores'.
- content_cards `wcf-578de0c50ea25cd1`: explain_mismatch: Explanation describes Bt cotton but the answer and image are tobacco.
- content_cards `wcf-7af3725e4679d16e`: other: Image 1 shows a terrestrial food web, contradicting the deep-sea vent context.
- content_cards `wcf-a59c2f3cc58f9881`: explain_mismatch: Explanation describes the vas deferens, not the urethra.
- content_cards `wcf-87f54d8ce67cebdd`: wrong_key: Image 3 shows fungal hyphae (Trichoderma) as per NCERT Fig 10.1c, not Nostoc.
- content_cards `wcf-86b7b39c0b970813`: two_right: Labels B, C, and D all correctly identify tRNA molecules in the provided translation diagram.
- content_cards `wcf-dbad232ed2cda52b`: explain_mismatch: The explanation regarding protein charge is irrelevant to identifying amino acid labels in a translation diagram.
- content_cards `wcf-e70fc74356e4108a`: two_right: Both B and F are homozygous females, and the explanation is unrelated garbage text.
- content_cards `wcf-deb6bc353cd679f8`: other: Image 8 shows a diaphragm (barrier), but the question is about Lippe's loop (IUD).
- content_cards `wcf-fadb07f4c7561745`: two_right: Both F and E mark integuments in the provided figure.
- content_cards `wcf-8ce8e0e3a07bd2fb`: explain_mismatch: Explanation describes the plasma membrane, but the diagram shows the nuclear membrane.
- content_cards `wcf-ba7807b67659e006`: wrong_key: H marks centrioles, while F marks the cytoplasm.
- content_cards `wcf-dea33ee4badd1bb8`: other: Image 2 incorrectly labels a cell with eukaryotic organelles (mitochondria, ER, etc.) as a prokaryote.
- content_cards `wcf-7fc5a15c79f404c1`: explain_mismatch: Explanation discusses Platyhelminthes digestive system, which is irrelevant to the snail diagram.
- content_cards `wcf-d621750e0dfdbf8c`: explain_mismatch: Explanation discusses Platyhelminthes, but the figure shows a snail (Mollusca).
- content_cards `wcf-f63779365a55d6e8`: explain_mismatch: Explanation describes Aschelminthes pharynx, but question is about fish breathing.
- content_cards `wcf-fc9ef60a94fa8b58`: explain_mismatch: Explanation states operculum is absent, contradicting the marked answer.
- content_cards `wcf-385402e69c56beb6`: wrong_value: Explanation uses incorrect terms 'Vibrium' and 'vibrio' instead of NCERT's 'Vibrio' and 'vibrios'.
- content_cards `wcf-ba2b70c63312a0da`: two_right: Both eosinophils and erythrocytes are clearly visible in the image.
- content_cards `wcf-cf200760b530d3c8`: explain_mismatch: Explanation contains irrelevant junk text about a standard ECG.
- content_cards `wcf-36ab3eea51c39863`: wrong_key: Letter A marks pachytene (full synapsis); B marks diplotene (desynapsis).
- content_cards `wcf-6bb56d008aa86076`: ambiguous: Options 2 and 3 both correctly describe the stage marked E (Prophase).
- content_cards `neet-bio-diagram-nephron-b`: ambiguous: The required diagram is missing.
- content_cards `wcf-773f7ae96a4b2791`: wrong_value: Label F marks 'Filtration' in the formula, not 'urinary excretion'.
- content_cards `wcf-abbabf55d36216ec`: explain_mismatch: The figure shows the RAAS pathway, but the question and explanation concern tubular transport mechanisms.
- content_cards `wcf-39f138541280881f`: explain_mismatch: Explanation defines H-zone (F), but the marked answer identifies the thick filament (C).
- content_cards `wcf-223c7f91064c50ee`: wrong_value: Syconus is a composite (multiple) fruit, not an aggregate fruit.
- content_cards `wcf-5052329394c7d1ce`: other: Attached image shows Berberidaceae/Papaveraceae, not Solanaceae family.
- content_cards `wcf-8200beb0ac7292b3`: wrong_key: In C4 plants, CO2 fixation in the chloroplast occurs in bundle sheath cells.
- content_cards `wcf-ad4ca4651141bd6f`: notation: Explanation contains junk text and refers to CF0 while label C is CF1.
- content_cards `wcf-c84a7ebf2b0c8ebe`: wrong_value: Label D points to a proton (H+), not the oxygen-evolving complex.
- content_cards `wcf-db66b122c4f5190c`: wrong_value: Net productivity of 204 kg/m² is physically impossible and incorrect.
- content_cards `wcf-8f3687a8f8c41d5a`: wrong_value: Explanation describes brown algae morphology (holdfast, stipe) for a fern diagram.
- content_cards `wcf-e23bdda838eb4389`: wrong_key: The image shows Porphyra, but the answer key identifies it as Sargassum.
- content_cards `wcf-6bcf4d8d7dbf1d88`: wrong_key: D points to the intermembrane space, which is not the electron transport chain.
- content_cards `wcf-ac26e483929cd745`: wrong_value: Explanation incorrectly identifies FMN and Zn2+ as cofactors for lactate dehydrogenase.
- content_cards `wcf-7185d7aaa08a264b`: explain_mismatch: Explanation describes digestion, which is unrelated to the reflex arc question.
- content_cards `wcf-bbddc7f01b0d3b87`: explain_mismatch: Explanation is a list of study topics, not an explanation of the diagram.
- content_cards `wcf-c80dd158a09764b5`: other: Image shows Aedes mosquito; Plasmodium is transmitted by Anopheles.
- content_cards `wcf-28709ce25b2d118c`: wrong_key: Letter H marks the ovulation event; C marks the corpus luteum.
- content_cards `wcf-451fd8870724d51c`: explain_mismatch: Explanation describes male anatomy for a female reproductive system question.
- content_cards `wcf-8352df02dea4951e`: wrong_value: Explanation describes male reproductive organs for a female anatomy question.
- content_cards `wcf-c799aee26cca142d`: wrong_value: Letter G marks the bulbourethral gland, not the bulb of penis.
- content_cards `wcf-eccdbbf0169716ab`: wrong_value: Explanation incorrectly refers to male organs for a female anatomy diagram.
- content_cards `wcf-f8061b6ddf213707`: explain_mismatch: Explanation describes the vas deferens, not the urethra.
- content_cards `wcf-8f047bed3ac67a9c`: explain_mismatch: Explanation discusses protein charge instead of the ribosome diagram.
- content_cards `wcf-ca862a18320e7bc4`: explain_mismatch: Explanation discusses Meselson-Stahl (15N), which is unrelated to the transcription factor diagram.
- content_cards `wcf-e6077d4e9c65c699`: wrong_value: mRNA has no subunits; it is the small ribosomal subunit.
- content_cards `wcf-06f36816a36d2480`: other: figure shows atropous ovule, contradicting amphitropous description in prompt
- content_cards `wcf-8d128a9138141224`: explain_mismatch: Explanation discusses onion cells, but Image 7 shows animal and bacterial cell diagrams.
- content_cards `wcf-98505b568d7249c2`: explain_mismatch: Explanation refers to the plasma membrane instead of the nuclear membrane.
- content_cards `wcf-d474deb2d8c75627`: other: Image 1 shows a eukaryotic animal cell, but the question is about a prokaryotic bacterial genophore.
- content_cards `wcf-fbd246e2a764395f`: other: Diagram incorrectly labels nucleolus in prokaryote; options for synthesis sites are incomplete and ambiguous.
- content_cards `wcf-2e8cda0529ef20ff`: wrong_value: Explanation incorrectly identifies Pleurobrachia as a Platyhelminth, which contradicts NCERT facts.
- content_cards `wcf-add2ba9d1917a663`: wrong_value: Explanation wrongly identifies Pleurobrachia (Ctenophora) as a member of Phylum Platyhelminthes.
- content_cards `wcf-2826f47822b1daf1`: wrong_value: Explanation uses incorrect term 'Vibrium' and wrong plural 'vibrio'.
- content_cards `wcf-3a869aada22032ee`: ambiguous: Image shows corn smut, but marked answer is loose smut.
- content_cards `wcf-dc908dfce65de209`: wrong_value: Mucor mycelium is aseptate; the explanation incorrectly states it is septate, contradicting NCERT.
- content_cards `neet-bio-diagram-heart-a`: ambiguous: Question is unanswerable without the referenced diagram.
- content_cards `wcf-8a3591223c930c59`: wrong_key: Label F marks the pulmonary artery, not the right atrium.
- content_cards `wcf-9741cc1253bb3092`: other: Explanation contains junk text and an incorrect future year (2026-27).
- content_cards `wcf-d08b12602a9dc8b8`: explain_mismatch: Explanation contains irrelevant text referencing an ECG figure.
- content_cards `wcf-e272e9a43ac80128`: wrong_key: E points to the Anti-A antibody (purple shape), not Anti-B.
- content_cards `wcf-f167d7e9f9bd3269`: explain_mismatch: Explanation describes fish anatomy for a human heart diagram.
- content_cards `wcf-9a22495a56b67a8f`: other: The attached image of an alveolus is irrelevant to oxygen reserve in blood.
- content_cards `wcf-be2aa109384406fa`: wrong_value: Explanation mentions Diabetes Insipidus, which is unrelated to the pineal gland.
- content_cards `neet-bio-diagram-nephron-c`: ambiguous: Missing image to identify the part marked C.
- content_cards `wcf-c9d6c9986b0f400f`: other: Image 6 (RAAS) does not contain a label for passive transport; prompt mismatch.
- content_cards `wcf-168a9713c4efe2a4`: wrong_value: H-zone contains only thick filaments, not both.
- content_cards `neet-bio-diagram-flower-a`: ambiguous: Missing diagram makes identifying part 'A' impossible.
- content_cards `wcf-6576d11b54fce2b4`: other: The attached image shows unrelated plants (Barberry, Poppy) instead of the ones listed in the prompt.
- content_cards `wcf-9fbd8cab44ead196`: other: The attached image is an unrelated collage that does not depict the items to be matched.
- content_cards `wcf-6ce902c3770459f5`: notation: Typo 'Lon channel' for 'Ion channel' in options and explanation.
- content_cards `wcf-9b79d9e9f58311ee`: explain_mismatch: Explanation wrongly describes mitochondria and respiration for a chloroplast diagram.
- content_cards `wcf-0c8fa29d99d75963`: wrong_value: Explanation mentions seeds and ovules, which are absent in bryophytes like Marchantia.
- content_cards `wcf-2a485cda7daf9695`: explain_mismatch: Explanation describes bryophytes, but the question and image depict a fern (Pteridophyte).
- content_cards `wcf-c3e2f0225ce6d53b`: wrong_value: Ferns produce non-motile spores, not zoospores.
- content_cards `wcf-0404ae9adc5c43bf`: notation: FAD is the correct term for the oxidized form, not FAD+.
- content_cards `wcf-84913b4435476f4a`: explain_mismatch: Explanation describes intestinal villi while the question asks about a finger in a reflex arc diagram.
- content_cards `wcf-6ba689e7df9fcf02`: wrong_value: The explanation misspells the nematode taxon Meloidogyne incognita as Meloidegyne incognitia.
- content_cards `wcf-6acb7d7a88f58157`: wrong_value: Continental drift theory was proposed by Wegener, not Wagner.
- content_cards `wcf-3dc41f53839ca3ef`: wrong_key: E marks the morula stage; the inner cell mass is label B in the blastocyst.
- content_cards `wcf-bbc26aeb6f5c62dd`: explain_mismatch: Explanation describes the vas deferens, not the urethra.
- content_cards `wcf-dd0850b768a49ebc`: explain_mismatch: Explanation discusses bacterial 23S rRNA instead of mitochondrial 16S rRNA.
- content_cards `wcf-b22367b3de543515`: explain_mismatch: Explanation describes parasitism (lice/ticks), while the question is about a biomagnification diagram.
- content_cards `wcf-658c450e8023890a`: explain_mismatch: Explanation calls codominance 'intermediate' (incomplete dominance); attached figure also depicts incomplete dominance.
- content_cards `wcf-be067a0702da15d1`: other: Image 4 shows a monohybrid 3:1 ratio, but the prompt asks for a 1:1 test cross ratio.
- content_cards `wcf-8d76a62df14c8d97`: other: Prokaryote diagram incorrectly labels nucleolus, contradicting NCERT facts.
- content_cards `wcf-fe2fe9028e3384d8`: explain_mismatch: Explanation mentions an onion cell, but image shows animal cell membrane with cholesterol.
- content_cards `wcf-2b3b2b1c6d07314a`: explain_mismatch: Explanation describes Platyhelminthes examples instead of identifying organs in the provided circulatory system diagram.
- content_cards `wcf-5e864c3bde5e8fd0`: explain_mismatch: Explanation quotes NCERT Aschelminthes diagnostic text for a fish diagram.
- content_cards `wcf-c58878b5bfc589f6`: explain_mismatch: Explanation describes fish without an operculum, contradicting the diagram and question.
- content_cards `wcf-5d456eeb76a63fcf`: explain_mismatch: Explanation describes root hairs, but the image and question are about leaf stomata.
- content_cards `wcf-9973116f23434790`: explain_mismatch: Explanation describes slime mould aggregation, which contradicts the microscopic Plasmodium parasite shown.
- content_cards `neet-bio-diagram-heart-b`: ambiguous: Question refers to a missing diagram.
- content_cards `wcf-3e0091f7956164ca`: explain_mismatch: Diagram shows mammalian double circulation; explanation describes a fish heart.
- content_cards `wcf-a36f978c328c027a`: wrong_key: B marks the aortic valve opening, not atrial systole.
- content_cards `wcf-a887cc6cf5ac485d`: explain_mismatch: Explanation identifies the semilunar valves and contains OCR textbook metadata, not the vessel.
- content_cards `wcf-645deccd79f28c7a`: wrong_value: Explanation mentions Diabetes Insipidus, which is unrelated to the pineal gland.
- content_cards `wcf-c0da37fcbd8ecea6`: explain_mismatch: Explanation refers to an unspecified function irrelevant to identifying the label H.
- content_cards `neet-bio-diagram-nephron-d`: ambiguous: The nephron diagram is missing.
- content_cards `wcf-3595b4c3a82c202b`: explain_mismatch: Explanation describes urea retention in kidney matrix, which is unrelated to the RAAS figure provided.
- content_cards `neet-bio-diagram-flower-b`: ambiguous: Missing diagram makes identification impossible.
- content_cards `wcf-30497e2be48008f3`: explain_mismatch: Explanation describes photophosphorylation instead of the Hatch-Slack pathway step shown.
- content_cards `wcf-03d8b6d29e75b715`: explain_mismatch: Explanation defines the megaspore mother cell instead of the megaspore.
- content_cards `wcf-508d26312450e876`: wrong_value: Explanation mentions a 'protonema stage', which is characteristic of mosses, not ferns.
- content_cards `wcf-a1dca87a9565f93e`: wrong_value: Term 'nature seed' is a typo for 'mature seed'; image 1 shows a conifer.
- content_cards `wcf-ea535bf85c83196e`: explain_mismatch: The explanation is unrelated boilerplate text from NCERT exercises.
- content_cards `wcf-5521cc25e0989aa9`: two_right: Options 0 and 2 are both factually incorrect statements according to NCERT.
- content_cards `wcf-5f4380cf8abd84fc`: wrong_key: A marks proteins; fats are located at the top-left pathway in NCERT diagrams.
- content_cards `wcf-b5525b727dfe3b13`: explain_mismatch: Explanation incorrectly refers to glycolysis instead of the electron transport system shown in the figure.
- content_cards `wcf-964d78bb0eef4cdb`: explain_mismatch: Explanation describes digestion, not the reflex arc; marked answer is wrong as D is the flame.
- content_cards `wcf-2c8b330b33c49090`: other: Explanation mentions pond-specific terms like phytoplankton and algae, while the image shows forest plants.
- content_cards `wcf-3dc4b8620d8d316c`: two_right: Both 'Plants' and 'Autotrophs' are technically correct identifications for the producer level marked E.
- content_cards `wcf-93143442b3659858`: explain_mismatch: Explanation mentions seminiferous tubule for a female anatomy diagram.
- content_cards `wcf-2583610351daf5ba`: explain_mismatch: Explanation describes Meselson-Stahl density gradient experiments instead of identifying diagram labels for transcription factors.
- content_cards `wcf-b3d2e720519fc208`: other: Option 1 and explanation contain nonsensical, non-biological terms.
- content_cards `wcf-2ae691900efbc93a`: two_right: Both 'Garden pea' and 'Green pod' are correct descriptions for the image.
- content_cards `wcf-4d18fea93909061e`: notation: Explanation contains garbled symbols; the diagram is ambiguous for identifying eggs versus pollen without markers.
- content_cards `wcf-d278843b719934e3`: wrong_value: Explanation incorrectly lists castor as an example of perisperm; castor is endospermic.
- content_cards `wcf-d114f2b5dd7acb6a`: two_right: Both XeF4 (square planar) and XeOF2 (T-shaped) molecules have planar molecular structures.
- content_cards `wcf-aff592fc2a94f030`: other: Image 8 incorrectly labels a eukaryotic cell as prokaryotic and shows prokaryotic nucleoli.
- content_cards `wcf-18c331496df18781`: explain_mismatch: Explanation discusses Platyhelminthes examples instead of the circulatory system diagram.
- content_cards `wcf-6804ceb546e6aa79`: wrong_value: Taxon name Crocodylus is misspelled as Crocodilus in marked answer and explanation.
- content_cards `wcf-ce2ecc2e2a4fcc04`: explain_mismatch: Explanation describes arthropod respiratory organs instead of vertebrate lungs.
- content_cards `wcf-f9521c0059e5f311`: wrong_value: Limulus is an arthropod, not a mollusc.
- content_cards `wcf-7b45f328d2dfa67d`: wrong_value: Explanation uses wrong term 'Vibrium' and incorrect plural 'vibrio' instead of 'Vibrio' and 'vibrios'.
- content_cards `wcf-826e0e0298cddf9d`: wrong_value: Explanation contains incorrect figure number reference and broken text metadata.
- content_cards `wcf-e67decd808208289`: explain_mismatch: Explanation discusses amphibian/reptile hearts, which is irrelevant to the human heart diagram provided.
- content_cards `wcf-4d2f2786ffca5ae3`: wrong_value: Figure number 14.4 in explanation is incorrect for this chapter.
- content_cards `neet-bio-diagram-nephron-e`: ambiguous: Missing diagram makes identification of labeled part impossible.
- content_cards `wcf-bebe88d927cdd732`: explain_mismatch: Explanation is garbled and incorrectly suggests the A band contains cardiac muscles.
- content_cards `wcf-90398cd762c14ccc`: explain_mismatch: Explanation discusses mitochondrial respiration instead of chloroplast photosynthesis.
- content_cards `wcf-a306b6a5e736f991`: wrong_value: C labels the mature leafy gametophyte; the protonema is the young gametophyte stage.
- content_cards `wcf-d7b8df26f5d1b9d2`: wrong_value: NCERT specifies a net gain of 36 ATP, not 38, for glucose oxidation.
- content_cards `wcf-3e6db35c09315c17`: other: Explanation mentions a pond and water, but the image shows a terrestrial ecosystem.
- content_cards `wcf-6c467c12ff3eb92a`: two_right: Both E and F correctly mark the autotrophs in the diagram.
- content_cards `wcf-c13b9d20a75ae6a5`: wrong_key: In NCERT Fig 12.7, D is Detritus and B is Soil solution; marked answer D is incorrect.
- content_cards `wcf-fea6845df52de1af`: explain_mismatch: Explanation is an irrelevant copy-paste of the book's table of contents.
- content_cards `wcf-49b2279bf868b644`: explain_mismatch: Explanation describes ovaries while the question and marked answer refer to the uterus.
- content_cards `wcf-6baeff824f077d99`: explain_mismatch: Explanation describes male anatomy for a female reproductive system diagram.
- content_cards `wcf-def287b7a57ea2d4`: wrong_value: NCERT states centrioles are in the neck, not middle piece.
- content_cards `wcf-14f022df47cf3396`: explain_mismatch: Explanation discusses bacterial 23S rRNA ribozymes, not the 12S rRNA identified in the diagram.
- content_cards `wcf-abce749583628901`: ambiguous: Prompt uses unscientific, nonsensical language 'what’s with that' which is not defined in the figure.
- content_cards `wcf-cd90821ffba68dba`: explain_mismatch: Explanation describes bacterial ribozymes instead of mitochondrial DNA labels.
- content_cards `wcf-fe63ea7d78dba510`: explain_mismatch: Explanation discusses lichens instead of explaining the biomagnification diagram provided.
- content_cards `wcf-2112c4b83be2f8a2`: explain_mismatch: Explanation mentions symbols not in figure; labeled part C is gametes, not specifically eggs.
- content_cards `wcf-4d6425a7f450ac31`: explain_mismatch: Explanation discusses sex determination, but the image shows Mendelian independent assortment of chromosomes.
- content_cards `wcf-a37baf72805e0a6d`: other: The attached figure shows a 1:2:1 phenotypic ratio, which contradicts the 3:1 ratio in the answer.
- content_cards `wcf-e145a83536b4042e`: other: The attached monohybrid cross image is completely irrelevant to the ABO blood grouping system described.
- content_cards `wcf-0f398d34c0507c0a`: explain_mismatch: Explanation discusses monocotyledons for a Fabaceae (dicot) seed item.
- content_cards `wcf-1a5e55a6d361fac5`: explain_mismatch: Explanation says Option 3 leaves out peripheral proteins, but the option actually includes extrinsic (peripheral) proteins.
- content_cards `wcf-877132340ee60567`: explain_mismatch: Explanation describes root hairs but image shows a stoma.
- content_cards `wcf-e066ab9a44be3ddc`: wrong_value: Explanation misspells taxon 'Vibrio' as 'Vibrium' and its plural as 'vibrio' (NCERT uses vibrios).
- content_cards `neet-bio-diagram-heart-d`: ambiguous: No picture provided for heart diagram.
- content_cards `wcf-0e7ae8bd0f8861c6`: ambiguous: Multiple cells have antigens; 'B' is a row label, not a specific cell.
- content_cards `wcf-28f345e62bb016bd`: explain_mismatch: Explanation discusses heart valves instead of the conduction system/left ventricle.
- content_cards `wcf-7b5072af3809b5d6`: explain_mismatch: Explanation mentions fish heart but image shows 4-chambered human-like heart.
- content_cards `wcf-0df19c87c01a3a59`: wrong_value: Explanation identifies the image as Figure 14.4; in NCERT Chapter 14, this is Figure 14.3.
- content_cards `wcf-2e08d2d98669ba76`: two_right: Both D and G mark the anaphase stage in the diagram.
- content_cards `wcf-a8cdadc22a43769c`: wrong_key: Crossing over occurs in pachytene (B); C marks chiasmata formation seen in diplotene.
- content_cards `wcf-0b2f48a52b38b448`: explain_mismatch: Explanation incorrectly describes melatonin function instead of identifying the body temperature graph label.
- content_cards `neet-bio-diagram-nephron-f`: ambiguous: No figure provided to identify part F.
- content_cards `neet-bio-diagram-flower-d`: ambiguous: The required diagram is missing, making it impossible to identify part D.
- content_cards `wcf-bcd5fceecd30cce2`: other: The attached image is an unrelated collage not depicting Solanum or inflorescences.
- content_cards `wcf-188379d4f4e8a117`: wrong_value: Taxon name Cycas is misspelled as Cycus in the marked answer option.
- content_cards `wcf-835c7944e5cbb750`: wrong_value: Explanation describes brown algae (holdfast) for a Pteridophyte (fern) diagram.
- content_cards `wcf-a2631fd8af2c4ff4`: wrong_value: Explanation yields 36 ATP, whereas NCERT states 38 ATP; logic for amphibolic term is also flawed.
- content_cards `wcf-badbf3b6f9a6e177`: explain_mismatch: Explanation discusses frog sense organs instead of the human reflex arc shown in the figure.
- content_cards `wcf-095a14765ba2eebe`: wrong_key: The skull shown is Australopithecine (Option 0), not Neanderthal (Option 1); the cranium is too small.
- content_cards `wcf-4a47d3d1cd6fd0e6`: wrong_key: B marks the inner cell mass, not E; B is not in options.
- content_cards `wcf-597f37c68933a982`: ambiguous: Question is ambiguous; 'A' is just a header, and explanation is unrelated.
- content_cards `wcf-8ced8c6ee39d0ad8`: wrong_value: Explanation mislabels female diagram as seminiferous tubule.
- content_cards `wcf-96203e67bd80882c`: explain_mismatch: Explanation describes the vas deferens, not the urethra.
- content_cards `wcf-d63412cbf5c1c566`: wrong_value: Explanation mislabels female diagram as seminiferous tubule.
- content_cards `wcf-9d2239e274a6000c`: ambiguous: Micrograph of generic rods is ambiguous as both Lactobacillus and Propionibacterium are rod-shaped bacteria.
- content_cards `wcf-77dea0b39d013ba9`: explain_mismatch: Explanation refers to NCERT figure 5.9, not image 5 labels.
- content_cards `wcf-ef2b88a0762d174a`: explain_mismatch: Explanation discusses ectoparasites while the question and figure are about biomagnification.
- content_cards `wcf-2da94d4261ec7afb`: wrong_value: Haemophilia is X-linked, contradicting the autosomal topic and chart symbols (heterozygous males).
- content_cards `wcf-69bcb0d088f89474`: other: Image 1 shows a monohybrid cross, contradicting the trihybrid text; also 64 zygotes are combinations, not distinct types.
- content_cards `wcf-f59ea4996b6766e6`: explain_mismatch: Explanation is an unrelated NCERT question and does not explain the diagram markers.
- content_cards `wcf-023801b6a89124e6`: wrong_value: Explanation wrongly references monocot taxon and figure for a dicot (Oxytropis) seed.
- content_cards `wcf-7e47dc3e2cc961d6`: wrong_value: Total anti-bonding electrons in O2 2- is 8 (including σ*1s), but 6 was marked.
- content_cards `wcf-8be30df1d1215710`: ambiguous: Phrasing 'angle between the overlapping' is scientifically nonsensical.
- content_cards `wcf-0debdb5f3a1c0015`: explain_mismatch: Explanation mentions Amoeba, but the diagram shows a Paramecium.
- content_cards `wcf-7dec7a8bf576df9c`: explain_mismatch: Explanation incorrectly refers to food vacuoles instead of mitochondria.
- content_cards `wcf-d191a56a049fc02f`: explain_mismatch: Explanation identifies the cells as onion cells, which the figure is not.
- content_cards `wcf-46d46e0adfd4e87f`: explain_mismatch: Explanation discusses Platyhelminthes, which is irrelevant and incorrect for the snail (Mollusca) shown.
- content_cards `wcf-f22235444cbb0223`: explain_mismatch: Explanation discusses Platyhelminthes; organism shown is a Mollusc.
- content_cards `wcf-2159ec91bda2de60`: notation: The phrase 'building nucleic acids' is broken; A is a title header, not a chemical entity.
- content_cards `neet-bio-diagram-heart-e`: ambiguous: Heart diagram for label E is missing.
- content_cards `wcf-331753061e9325d1`: explain_mismatch: Explanation describes a fish heart, whereas the diagram shows a four-chambered mammalian heart.
- content_cards `wcf-b8ec9b5dc6cc35b0`: wrong_key: A marks the vena cava; pulmonary veins are marked by D.
- content_cards `wcf-f49ebfbb63f23f1e`: wrong_key: Point B marks the start of ventricular systole/mitral closure, not atrial systole.
- content_cards `wcf-3f11be44eb368123`: wrong_value: Anaphase cell has double chromosomes and same chromatids as metaphase cell; option 3 is mathematically incorrect.
- content_cards `wcf-aa5f2c065514714e`: wrong_value: Explanation incorrectly states H-zone contains both thick and thin filaments.
- content_cards `neet-bio-diagram-flower-e`: ambiguous: The question refers to a diagram that is missing.
- content_cards `wcf-108ab27596a0304a`: notation: Typo 'lon' for 'ion' in prompt; diagram is non-NCERT and ambiguous for NEET level.
- content_cards `wcf-74d64ea121edeec5`: other: Marchantia (liverwort) lacks a protonema stage; explanation incorrectly describes moss development.
- content_cards `wcf-afeee5a9de57338f`: other: Marchantia is a liverwort; NCERT states only mosses have a protonema stage.
- content_cards `wcf-bf747ea092947f6c`: wrong_value: Explanation wrongly identifies moss spores as zoospores and moss spore production as asexual reproduction.
- content_cards `wcf-324b63ef3a3d9386`: wrong_value: Statement A is false (frogs breathe with mouth closed) but marked True; explanation is irrelevant.
- content_cards `wcf-cb6cd4de4767f153`: explain_mismatch: The explanation describes stomach digestion instead of the reflex arc diagram.
- content_cards `wcf-274897e2f510da23`: explain_mismatch: Explanation mentions 'origin of replication' which is not an option; 'Replication' is a process, not a part.
- content_cards `wcf-89238ea8a3236ed9`: notation: Explanation contains garbled text; question is ambiguous as multiple letters represent biomass components.
- content_cards `wcf-6fcd42d371233f73`: explain_mismatch: Explanation describes the ejaculatory duct instead of the marked urethra.
- content_cards `wcf-0de1d6ff8f66babf`: explain_mismatch: Explanation incorrectly describes statin action instead of sewage treatment.
- content_cards `wcf-bfa54ad9cb0b9b2a`: explain_mismatch: Explanation incorrectly describes statin action instead of sewage treatment.
- content_cards `wcf-c8d5f0af407b47ac`: explain_mismatch: Explanation discusses lichens, which is totally unrelated to the biomagnification process shown in the figure.
- content_cards `wcf-2cd5ed4d03263541`: explain_mismatch: The explanation discusses Panchanan Maheshwari's biography instead of explaining the diagram's labels.
- held content_cards `neet-7e3cdc62-a8d7-4cc0-8176-90ba0605842b`: two_right: Both Nb-Ta and Zr-Hf are correct pairs due to lanthanoid contraction. (chapters ['neet-chem-12-the-d-and-f-block-elements'])
- held content_cards `neet-f6628c3e-9034-40aa-a3c6-31d076ac3dd3`: explain_mismatch: Explanation algebra is incorrect and wrongly states W = -ΔU for external work. (chapters ['neet-phy-12-magnetism-and-matter'])
- held content_cards `neet-6de3c964-4f5b-4445-b248-8a2385c4c287`: wrong_key: M and V in the %N formula refer to the acid, not NaOH. (chapters ['neet-chem-11-organic-chemistry-some-basic-principles-and-techniques'])
- held content_cards `neet-0097a295-5072-48d0-b814-adf1494898dc`: wrong_key: For same KE, ratio is 1:1. 1:√2 is for same accelerating potential, not KE. (chapters ['neet-phy-12-moving-charges-and-magnetism'])
- held content_cards `neet-693f1cf8-d2ba-43f3-b2ee-421a4b2ff805`: wrong_key: Cr oxidation state in K2[Cr(CN)6] is +4, not +2. (chapters ['neet-chem-12-coordination-compounds'])
- held content_cards `neet-91bc5365-4b6a-45c2-aac3-019bacc37d98`: notation: θ/φ symbol mismatch and incorrect force component explanation. (chapters ['neet-phy-11-motion-in-a-plane'])
- held content_cards `neet-4e2fcb25-1c11-4040-88f3-b5e7b4f46e59`: wrong_key: Answer marks D (A and B) as correct, but A is incorrect; B and C are correct. (chapters ['neet-chem-12-electrochemistry'])
- held content_cards `neet-73a37e6c-a075-4c37-9e88-2e095b387b24`: ambiguous: Prompt incorrectly provides Ksp=108s⁴ for Ag₃PO₄, contradicting the actual formula 27s⁴. (chapters ['neet-chem-11-equilibrium'])
- held content_cards `neet-6d4af8eb-2048-47e3-aa1e-ec8c409b567c`: ambiguous: Alkyl group is not specified; both methyl and ethyl amine basicity orders are in options. (chapters ['neet-chem-12-amines'])
- held content_cards `neet-c416c6df-32b9-4df4-a525-38b3e5e9e75f`: wrong_key: Aniline coupling occurs at acidic pH (4-5); phenol coupling occurs at alkaline pH (9-10). (chapters ['neet-chem-12-amines'])
- held content_cards `neet-82d229cb-5339-44a0-8377-8930c66b5bbb`: ambiguous: All provided options obey the EAN rule (EAN = 36). (chapters ['neet-chem-12-coordination-compounds'])
- held content_cards `neet-3d2d1114-a167-4748-8d41-8d8e95979879`: wrong_key: Copper has a lower melting point (1085°C) than Manganese (1246°C). (chapters ['neet-chem-12-the-d-and-f-block-elements'])
- held content_cards `neet-df230f52-e1c3-4fc4-ad4f-cb5c2404a655`: wrong_key: Both 2° and 3° amines fail the test; option 3 is more complete. (chapters ['neet-chem-12-amines'])
- held content_cards `neet-617a0979-c87b-42ad-9ac0-408a35303094`: wrong_key: Zinc has the highest first ionization enthalpy (906 kJ/mol) in 3d series. (chapters ['neet-chem-12-the-d-and-f-block-elements'])
- held content_cards `neet-5e2d3d03-8785-4db8-b364-921847668edc`: wrong_key: The net magnetic field at a neutral point is zero, not equal to $B_h$. (chapters ['neet-phy-12-magnetism-and-matter'])
