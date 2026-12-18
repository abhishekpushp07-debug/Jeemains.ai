# Index review, Phase 100 F (REQ-579)

Source: MongoDB profiler (level 2) on a disposable NEET database while 60 TEST students ran the whole hot path (sign-up, catalogue, live status, start + pack, 60 batch saves + 1 single save, status, submit, grading, result, analysis, board, my tests) plus signed Witcircle feed pulls. `planSummary` is the winning plan MongoDB used (the explain answer); keys / docs are totals across calls.
Re-run: `cd /app/backend && bash /root/p2/solo.sh python -u tests/index_review_iso100.py` (rewrites this file).

Query shapes: 200 · calls profiled: 4302 · COLLSCAN on a hot path: **0** · COLLSCAN on an empty filter (whole small collection, e.g. a settings list): 2

| collection | op | filter shape | calls | plan | keys / docs / returned |
|---|---|---|---|---|---|
| tejas_attempts | query | `{id, user_id}` | 360 | IXSCAN { id: 1 } · IXSCAN { user_id: 1, exam: 1, started_at: -1, id: -1 } | 360 / 300 / 360 |
| tejas_ledgers | query | `{id}` | 300 | IXSCAN { id: 1 } | 240 / 240 / 240 |
| tejas_attempts | command | `{$and}` | 240 | IXSCAN { user_id: 1, mode: 1, set_id: 1, started_at: -1, id: -1 } · IXSCAN { user_id: 1, status: 1, submitted_at: -1 } | 175 / 60 / 60 |
| tejas_attempts | command | `{$and, mode: {$ne}, test_pass: {$ne}, user_id}` | 240 | IXSCAN { user_id: 1, status: 1, submitted_at: -1 } | 0 / 0 / 0 |
| tejas_attempts | command | `{id, user_id}` | 240 | IXSCAN { id: 1 } | 240 / 240 / 240 |
| tejas_attempts | query | `{id}` | 180 | IXSCAN { id: 1 } | 120 / 120 / 120 |
| tejas_jobs | query | `{$expr: {$gt}, id, lease, status}` | 180 | IXSCAN { status: 1, lease_until: 1 } | 180 / 180 / 180 |
| tejas_score_versions | query | `{attempt_id, user_id} sort {created_at, key_version}` | 180 | IXSCAN { attempt_id: 1, user_id: 1, created_at: -1 } | 0 / 0 / 0 |
| tejas_phone_profiles | query | `{id}` | 120 | IXSCAN { id: 1 } | 120 / 120 / 120 |
| tejas_saved_tests | command | `{user_id}` | 120 | COUNT_SCAN { user_id: 1, set_id: 1 } | 120 / 0 / 0 |
| tejas_attempts | query | `{$and, mode: {$ne}, test_pass: {$ne}, user_id} sort {id, started_at}` | 120 | IXSCAN { user_id: 1, status: 1, submitted_at: -1 } | 0 / 0 / 0 |
| tejas_sets | query | `{id}` | 120 | IXSCAN { id: 1 } | 120 / 120 / 120 |
| tejas_attempts | query | `{$or}` | 120 | IXSCAN { user_id: 1, start_key: 1 }, IXSCAN { user_id: 1, start_request_keys: 1 }, IXSCAN  | 60 / 60 / 60 |
| tejas_sets | command | `{id}` | 120 | IXSCAN { id: 1 } | 120 / 120 / 120 |
| tejas_attempt_timeline | query | `{_id}` | 120 | IDHACK | 0 / 0 / 0 |
| tejas_sessions | query | `{expires_at: {$gt}, id, revoked_at, user_id}` | 61 | IXSCAN { id: 1 } | 61 / 61 / 61 |
| tejas_phone_limits | command | `{_id}` | 60 | IDHACK | 0 / 0 / 0 |
| tejas_phone_profiles | query | `{phone}` | 60 | IXSCAN { phone: 1 } | 0 / 0 / 0 |
| tejas_phone_profiles | update | `{id}` | 60 | IXSCAN { id: 1 } | 60 / 60 / 60 |
| tejas_catalog_exams | query | `{$and} sort {created_at, order}` | 60 | COLLSCAN | 0 / 60 / 60 |
| tejas_preflight | update | `{set_id, user_id}` | 60 | IXSCAN { user_id: 1, set_id: 1 } | 0 / 0 / 0 |
| tejas_attempts | command | `{}` | 60 | IXSCAN { id: 1 } | 60 / 60 / 60 |
| tejas_attempts | command | `{id, status}` | 60 | IXSCAN { id: 1 } | 60 / 60 / 60 |
| tejas_jobs | query | `{id}` | 60 | IXSCAN { id: 1 } | 60 / 60 / 60 |
| tejas_jobs | command | `{$and, id}` | 60 | IXSCAN { id: 1 } | 60 / 60 / 60 |
| tejas_attempts | command | `{id}` | 60 | IXSCAN { id: 1 } | 60 / 60 / 60 |
| tejas_ledgers | update | `{}` | 60 | IXSCAN { id: 1 } | 0 / 0 / 0 |
| tejas_attempts | update | `{id, status}` | 60 | IXSCAN { id: 1 } | 60 / 60 / 60 |
| tejas_jobs | update | `{$expr: {$gt}, id, lease, status}` | 60 | IXSCAN { id: 1 } | 60 / 60 / 60 |
| tejas_jobs | query | `{$and, kind, status} sort {created_at}` | 60 | IXSCAN { kind: 1, status: 1, created_at: 1 } | 0 / 0 / 0 |
| tejas_score_versions | query | `{attempt_id, user_id} sort {created_at}` | 60 | IXSCAN { attempt_id: 1, user_id: 1, created_at: -1 } | 0 / 0 / 0 |
| tejas_reviews | query | `{attempt_id, score_version, user_id}` | 60 | IXSCAN { user_id: 1, attempt_id: 1, score_version: 1 } | 0 / 0 / 0 |
| tejas_analysis | query | `{_id, mark, user_id}` | 60 | IXSCAN { _id: 1 } | 0 / 0 / 0 |
| tejas_analysis | update | `{_id}` | 60 | IDHACK | 0 / 0 / 0 |
| tejas_learnings | query | `{_id, user_id}` | 60 | IXSCAN { _id: 1 } | 0 / 0 / 0 |
| tejas_learnings | query | `{items.0: {$exists}, submitted_at: {$lt}, user_id} sort {submitted_at}` | 60 | IXSCAN { user_id: 1, submitted_at: -1 } | 0 / 0 / 0 |
| tejas_feed_meta | query | `{_id}` | 28 | IDHACK | 27 / 27 / 27 |
| tejas_feed_meta | update | `{_id}` | 20 | IDHACK | 18 / 18 / 18 |
| tejas_feed_rate | command | `{_id}` | 15 | IDHACK | 14 / 14 / 14 |
| tejas_feed_items | query | `{feed}` | 15 | IXSCAN { feed: 1, seq: 1 } | 0 / 0 / 0 |
| tejas_feed_items | query | `{feed, seq: {$gt}} sort {seq}` | 14 | IXSCAN { feed: 1, seq: 1 } | 4 / 4 / 4 |
| tejas_catalog_exams | query | `{shown}` | 5 | COLLSCAN | 0 / 5 / 3 |
| tejas_feed_meta | command | `{_id}` | 5 | IDHACK | 3 / 3 / 3 |
| tejas_operations | query | `{_id}` | 4 | EOF | 0 / 0 / 0 |
| tejas_site_flags | query | `{_id}` | 4 | IDHACK | 1 / 1 / 1 |
| tejas_feed_items | update | `{_id}` | 4 | IDHACK | 0 / 0 / 0 |
| tejas_live_day | query | `{_id}` | 3 | EOF | 0 / 0 / 0 |
| tejas_catalog_sections | command | `{hidden, kind}` | 3 | COLLSCAN | 0 / 15 / 0 |
| tejas_series | query | `{shown} sort {created_at}` | 3 | COLLSCAN | 0 / 3 / 0 |
| tejas_catalog_sections | command | `{_id: {$in}, hidden}` | 2 | IXSCAN { _id: 1 } | 2 / 2 / 0 |
| tejas_catalog_exams | query | `{}` | 2 | COLLSCAN | 0 / 2 / 2 |
| tejas_catalog_sections | query | `{}` | 2 | COLLSCAN | 0 / 10 / 10 |
| tejas_catalog_sections | query | `{_id: {$in}, hidden: {$ne}}` | 2 | IXSCAN { _id: 1 } | 6 / 2 / 2 |
| tejas_sets | query | `{archived: {$ne}, catalog_section_id: {$in}, is_deleted: {$ne}, qa_only: {$ne}, status}` | 2 | IXSCAN { status: 1, exam: 1 } | 2 / 2 / 0 |
| tejas_sets | command | `{$and, archived: {$ne}, high_chance_upload: {$exists}, owner_unlive: {$ne}, qa_only: {$ne}, series_id: {$exist` | 2 | IXSCAN { status: 1, audience: 1, exam: 1, created_at: -1 } · IXSCAN { test_kind: 1, status: 1, pyq_date: -1, pyq_shift: 1 }, IXSCAN { catalog_section_i | 1 / 1 / 0 |
| tejas_hc_settings | query | `{_id}` | 2 | EOF | 0 / 0 / 0 |
| tejas_sets | query | `{id, revision}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_profiles | update | `{_id}` | 1 | IDHACK | 0 / 0 / 0 |
| tejas_packs | update | `{_id}` | 1 | IDHACK | 0 / 0 / 0 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.808996742bd7556a8754f1c0302ff780f5ff7c86cdaff3f8701ce47662aa53ef: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_student_packs | update | `{_id}` | 1 | IDHACK | 0 / 0 / 0 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.ad49e910891c00299b678a1d470b3696781359150c4e7818afb14f722f286c27: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.7c61f58424f2fbf78d7e4c35a9fa480714e29008292a807b5b2fc7a97f7b3338: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.d28d3f75bfe6aef819309cf0d1ce67c4ca3380f155d6a1aa515c7d92ce0d980e: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.af19e5f9cd08d2748731c2ffef17614eb8252e0c0704668b485aa257fcb69489: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.cca83b3a067e99b38e79b4981aecace6d44514657306a0b4454ca21e530d0510: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.d454761cbd5152dc39f38a4766aca6a945c4a38766fa30b099360c214e0942cf: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.2a41b4d4d2f6e6c8c83c813ddb51e4b55e1427698559fc6f335e0b8974285c76: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.9667576a4a5284a3fa0d804fbced1dbcf953fe9348af11e7901ff83dcab7b474: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.8e5199ff02559353fc31143347f2272d7530966ce02913b3ca64369af2c0d694: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.26994d33ed07ec0443efe085eb5d6694ca1da721ddf2c3170de109cbac9cdf57: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.7da76f17753a851d4b80ebac6c11b1b5b89282fe6b5453f60e2cfed5c7f4046d: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.f9a60f62204c0676c944127cedc031f294332dfb0e03cea5fef7ed5608d8df96: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.a64fc7ba98ed4d176e34038d3576a4faaaddb5d2f6f65e007050bdebfd61c4bf: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.3358571a734a7c4fd67121540193b2322e9d80db016464e1b498c5a624931f9b: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.7678d382533e7200ae74d035bf078c449d5ca37130bb5dc535d0352d220d7858: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.3fe181e05a733b62aa8c618ddbfce95cef7245ec2cffbeb5e408f98402ffc7b0: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.38939a023ce49b1af9b5c5894dae3d006122cbe60d9f4b605f3920b54993e8b1: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.0a735f3dc6a414007b0d9f702edc84762c82c5019a8bf9464681aa5331874924: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.43be3aac8fc4028f44d92055cdd41c9ce1fa54d82575e98b039a312a2e308573: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.3e86625d6ff7185ae7888112a77ecaebcdf5f529e70630dedd8115a4e4d45517: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.8970fe0a19b15db3e6e006153e4690079dea3eeb51fffe9fb82e48cb2abcabe2: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.85b8eaec279bb5cabe83eab85cd221f44789f737333bc69c17da2e4167a2d8c9: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.69e67a844f79294b064ae1926220d186f367ec1603c7c8a77d9a8c18bb32aafb: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.30c4a80d74a55a5bbb32ee8fa9ef514fb9ab6f327b21898913bfee9b9ab3303f: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.7708eca5cb4b2cc177f617593eea31d22d8b3be6ef3beab62f22bf27f7f1beb9: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.f70e697807500873fb563c7586b2a17b38b02234d2d70c0676fea68bc9fdc756: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.562075410311888ef0a55af7beacbf5c5e11bf6d0ddc31fea8c79f0f36a24fa7: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.a93fffc12cfe85a4171315472685a2f8db752bf0c8cfd3e3b4847da2e1e757c0: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.a6146110e4b54096215571db38405dcc68e3fb6f8899b7b457f690671768c5be: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.fe0b3adad5d789d0173275e14090d97700f4c8893dffd647e130af3fb8daa4f6: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.7c79a878b9d1e1a41ddb8cd5a3596dd12aacd8af0aba5b89ad28b025055831df: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.d89fa5fd62932eef18e0bda7a093a913f51cc1e76c6a15e18518a221f809e460: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.c3fe8a0f0e86eaffefa422d84561bb48333ae4b4bc242d8c74d20705746b98bd: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.442eb6eda17d54945a1ab2d5d2618d0312e801ff04771caeb14564cb48364be0: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.14b6c9caafb2908c26b5e46b02964c0e645791df792d9a355b2232d3f2b9d840: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.01f6a43e123113687c7523361c4c42c06e51796b49234b8a5ffe132bbe1e7584: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.bca299361c0100171864d4e29cd1338b7aa21287a42cd3c962b5dd3c596e6981: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.90b92a18686b37c6f41acabe1655faad4fef6be63189de73e84a70650ae2a595: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.1eb641f976b0ce8727b6ed34fc55be5e021c60ed162eb651141b2d782d39870d: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.d2950002bc865c8dedebdf5e0dc645a91ee2bdeb3ca25051604da482954ed2b7: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.5075e3f8158ed41696ec274b4d154e6afa78e0b7d2d534fba3588ab26a442f43: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.c89f679891d91d3f6afa8e512e7b454683b6f580c9d5859f26c5ea6f234076f2: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.68f99acb5bd52b6392289bc92b74c078fcc26d7d58da1621c192f9dec436ca50: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.00e6a6dfb8c5b83aaeee87b31f5caa1642454e75e1109bfa76e3c32bc2a748dd: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.460839289331fec467974be6c56b22a76c11781ac8816256c215cfac5892b378: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.f9680fc8c78ffbdc4b1b5de559aa33e24c5f01497363c7efb8da40d50c6b075f: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.ea36f7a0b728fad9c3d49e315d4bd246678f35b0f8c16d3c28eff1e4c6cdbfc5: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.bd8cbef8736185524834df1774ff6c5c6e998a8faaed78e8a2ce5fa84b9cddf0: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.e3a3ee9cba1f6db45eeafebb08c6eff52728b7ef042c5e7cb2ee228409b1613a: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.093110ae51de945553174e28c7573cbee98a86dd10f1986aafe40c8e34dcd634: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.bf0fec71220dfe885742aa4c3dac4348fe497fbdd8f6f113c5954daabbe4c120: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.0471bb9471c41c6d2fa45548d7e6bf0591a573da27c6def7b6d3618b753230d7: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.d7aeb195170b8cad22cd7a1c3f3beb7b7634debaa11f71d8d3590270ff9eb69c: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.2bf3916f8b3dc1f782a7a3b1cad94af40f231af1fc8c66ec785a1fe8a0ba35d8: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.aac12137e750257dd81832a14e1290426ea3a92dabbe6a512025381b90979af7: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.bc2df5e6f77148e71233fdec820d4f0e97d19b93fb5bd32b47624e547afeeaca: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.a02d1d099fce6d805b9e174a3f955388727febacbc501a6a52eb0efca3423be9: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.7c9436b9897c55e2c2991b2000873d64391360636bc6cd2b94504ebe38f74d09: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.1b0c059b0a219e746c56695cfb472035e9c412888fb5825f88fa930bc6d61e06: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.40466fec62d15d4c1fb1ce02418a99f90fe293d1411fd5962d4b29d6c7c65b71: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.49de01ef0b8cac8579a00de1092befbf435ac5133643549f6acaf8d9c07522bd: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.5a37e4aaff8ac07dcb4431ecc1b3879faa7a55923ce1142e1f465858b71fe0d5: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.3617299da23668450c2d78fa85b2a7aa2c9103bc6ed30848982e7e632abce050: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.4c0e6ebbf94b8eafea735437f9c3610649bb1cf17e27b1cd68edc5e7ca38b643: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.502b6f1d358edf46220f6a8c3341d610fa36e740555784b31b370901e5dd4c57: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.871e168dc2dca0c639f4ecee5d3ccd2a21b69e53efd2cbcdaed9d4c20d41981d: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.e72d844fe3423bf925e18fa77e9732c971960564de668e932dd0986c1c9b3a42: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.fbf7beb35dbcb7d7ddc4cf52813083438431570ce91b454ae616ccbc58584324: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.b8ef29efdaa0608466397a906813779b01110acdffcc1f53cadf7ec5469b0a2f: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.7c259810f435ee871bd72ba01db8c351459f796844fb599ebc687a0fb546d4a0: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.42448f9dc43dda4582bf169bf03cec0338ac81f8e815562af05c59aea5fb778e: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.453785f70639c69d2e414999d70b2863c9582e88f53ceac729c4314b0a87d4f7: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.6c9789cfe39342e715cd6c71f2bd5ee0f7a029080efb77a5e2910b1f6e0ede36: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.ae0ce479180725a302ca8041fe410cb5dc931571741b083daa0bbe928d7e3538: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.8f19c339aff2105125e7ce667510a5ff70e8885697e059ef35e6c5c485ee93b0: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.da8fe2c424aaf326c4972f534f917d38cfae13a84f1efc128cc10cb6b521aaff: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.8444f98528bdff4344f9023e1a75af120bc1dcb1f6262e9b16e96d93ceda33b1: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.5e718278c37d6cb1e2e033219ac9f69b7a7c176c9cd6c83b9a8b86a581c026c3: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.1ab92959b4bee6c82e9445e45150c3700ef9ef7a022e5e05403b8f15a243d68a: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.040fd59ee70d7aff0a0c3fbb46ee2c5d270e88a109090ed0e1fdd7913ec375df: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.cfd56395631bc629951a040eb86fc49008d8fa190676dfae4979958e107b878f: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.647fc7876cc24995e6b4c4b25581d34aa5395e57ae45e8d83982af286de6a8d8: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.e1fed7d9d01cf7a3c7dcc26ed74e891201f5068449978c0eb956c56acac23408: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.32c6eb31fc12b30a7809c899d0ae9ac052e5e0fa647eeae3beb5f6e2f9ae0052: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.27460f1bf70ac0646cd5c59b3d805ac32a4f82e3c8563d38422950a5ca0ae067: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.c7eaf46641af103874745aae84ed39999ed78346916054c4373883f3d8e9d8f2: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.2fab73b9d9d36612c794409cf6fc97ade92e8e97216a56f49632f63bd39d9a03: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.3113102fcca879355e01210ff0ba1a7df45e56c34aedcae22162e5150a045f9d: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.4b33ff2536d28e7e0f122875a62088949feda69f1197cee5c93fbec03743282b: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_live_minutes | update | `{_id}` | 1 | IDHACK | 0 / 0 / 0 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.0d708923741f4571017b518364c60a38c928530c4d9a7f77633ad4508931dc0a: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.bfcc179c23575a61a33c46b3a4a163a4b7832cd3e9eef2f9108e6ac29f7982d2: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.b70f91e7e2d52aca3a67e6ee409e4c5a0dfcaff9966e4891e84079364c85d960: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.2dd2b2e708aa4048aa7fcc2f898077a932eb75db59dc7b6a821a18c9eb4c6ce5: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.909bf72cb5a2b8718263d8c7448bf6eec6290bce2a788adce869ac7c8a14665b: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.b11b78994a74d51118f5e4b775db64cb1de96d7ec7962d2f69e7718163188ab8: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.657b500b263beee77d5190bcef2c1a02102a2308bace31bbf39cead7b0e1eef4: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.ab4124136fdbb9947c103cab65c0e0c9debf5f1759d30c53be061f5b77094365: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.8f2fe4c922aa0c37feb78ff0db2b4d59c56a7a26fc48b98567715ee563074a8d: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.c366febbc82f9b07265f6f2dca154abaca270d945314e87473ebcdd2678e7aac: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.c8ae6929963b207ba08d3988fb39b4d835cb4994a35fd8e968008882daeacc56: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.261c3186e37ded6bce9034c8e1926f7ef3435c1e71139454549c35dc1eaf8316: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.2df4c61c3789e03a4b930ee110914d6954e762fc364f0852b80f2221cad3b29b: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.0ac680f2609c3ffda2b3145f99fcd018a915bb5d66d67be092b704383e2e0d86: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.56d41cdb34c07062ee3ff0dd380e94b98827d0cd63382328e8f703098841e20f: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.b5fddfa00fb6cb86e69ac818fb59d73452e18b3c082be9db2af00df19256b21d: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.b3cc331eb7fa6b13fec62953683bfef2cedfd3c1a3c3aec6d4c3ba7ac5766a15: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.a3cdf080696e1e335ab9c390d39b4911367db769356ea60fe6cb76c715accca7: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.9f1b95dfbf751fc38484467e16b1c2ae5a57965f597ce6cffa521cda40616056: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.b80714646dac03847ff6be6fa9dd2d56ff5ff674d8fbf1f4c2893660cbf06e70: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.b4d6560e5afee07eb282f359fba461e945aa956d3b3e7e32bfc296d474e2f589: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.1cacae26e758930fb0cce648a86a321f860bf9df2fc2444307d4d72c6451a383: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.37d6f4f32d778de21384ad3f7ea0afbe9c7d9872b57c0b22e092c7a6cc76fedd: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.cd08870cc1968853e907e2b19e2997d509b8ee3aad2349d67012eb2297699dc7: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.56cf0839a780f7eaca09dc445631866e715070f106f59cec1cd77bf1db3c61a1: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.8869ba5d637d6ea54ddf752cc23314caa4cc186e735c2fe6e33c43d8bbc4e348: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.4deb9451cc776463c04e137531301f1f68965cbf0dd1c20dfe047345239b36b9: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.03f20f4baa703324b5d9c914c1b10186d2a5edac08353799c86061085efb7c68: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | update | `{$expr: {$lt}, id, start_receipts.a00436abe03a472308293609d5203bec34bbec1f611595d0d3772aab022e5330: {$exists}}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_attempts | command | `{$and, $expr: {$and}, $or, command_receipts.85f14b874d9d98ec27c656310126d1866a410ef7c3f04703f6f3687e8405df4e: ` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_series | query | `{_id}` | 1 | IDHACK | 1 / 1 / 1 |
| tejas_level_settings | query | `{_id}` | 1 | EOF | 0 / 0 / 0 |
| tejas_choice_settings | query | `{_id}` | 1 | EOF | 0 / 0 / 0 |
| tejas_users | query | `{id}` | 1 | IXSCAN { id: 1 } | 1 / 1 / 1 |
| tejas_site_flags | update | `{_id}` | 1 | IDHACK | 0 / 0 / 0 |
| tejas_feed_meta | command | `{_id, until: {$lt}}` | 1 | IXSCAN { _id: 1 } | 0 / 0 / 0 |
| tejas_sets | query | `{$and, archived: {$ne}, exam: {$in}, high_chance_upload: {$exists}, owner_unlive: {$ne}, series_id: {$exists},` | 1 | IXSCAN { status: 1, audience: 1, exam: 1, created_at: -1 } | 1 / 1 / 0 |
| tejas_sets | query | `{archived: {$ne}, audience, exam: {$in}, owner_unlive: {$ne}, series_id: {$in}, status}` | 1 | IXSCAN { status: 1, audience: 1, exam: 1, created_at: -1 } | 1 / 1 / 0 |
| tejas_catalog_exams | query | `{_id}` | 1 | IDHACK | 1 / 1 / 1 |
| tejas_catalog_sections | query | `{exam_slug, hidden} sort {created_at, order}` | 1 | IXSCAN { exam_slug: 1, slug: 1 } | 5 / 5 / 4 |
| tejas_choice_papers | query | `{open, test_kind, user_id}` | 1 | IXSCAN { user_id: 1, created_at: -1 } | 0 / 0 / 0 |
| tejas_hc_items | query | `{removed: {$ne}, subject: {$in}}` | 1 | IXSCAN { subject: 1, removed: 1, position: 1 } | 0 / 0 / 0 |
| tejas_attempts | query | `{mode: {$ne}, set_id: {$in}, status, summary: {$exists}}` | 1 | IXSCAN { set_id: 1, status: 1, version: 1 } | 0 / 0 / 0 |
| tejas_phone_profiles | command | `{test_account}` | 1 | IXSCAN { test_account: 1 } | 0 / 0 / 0 |
| tejas_phone_profiles | command | `{deleted_at, id: {$in}}` | 1 | IXSCAN { id: 1 } | 0 / 0 / 0 |
| tejas_matched_shifts | query | `{published} sort {_id}` | 1 | EOF | 0 / 0 / 0 |
| tejas_matched_mocks | query | `{published} sort {number}` | 1 | EOF | 0 / 0 / 0 |
| tejas_matched_students | query | `{_id}` | 1 | EOF | 0 / 0 / 0 |
| tejas_yaad_cards | query | `{exam, gone: {$ne}}` | 1 | EOF | 0 / 0 / 0 |

## COLLSCAN rows

- tejas_catalog_exams query `{$and} sort {created_at, order}` x60: bounded config list: exams list (owner adds), 1 docs a call (cap 50); kept, no index (row order must stay identical)
- tejas_catalog_exams query `{shown}` x5: bounded config list: exams list (owner adds), 1 docs a call (cap 50); kept, no index (row order must stay identical)
- tejas_catalog_sections command `{hidden, kind}` x3: bounded config list: sections (owner adds), 5 docs a call (cap 50); kept, no index (row order must stay identical)
- tejas_series query `{shown} sort {created_at}` x3: bounded config list: series (owner adds), 1 docs a call (cap 50); kept, no index (row order must stay identical)
