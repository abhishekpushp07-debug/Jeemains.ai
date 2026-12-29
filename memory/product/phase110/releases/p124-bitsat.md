# Content release p124-bitsat

Built 2026-12-28T23:47:24Z. Revert in one command: `cd /app/backend && python3 -m content_build.bitsat124 revert p124-bitsat` (the quality revert + a newer sync mark so production follows)

## What students will see change

- Quarantined (hidden, never deleted): **0 Wit Cards**, **50 Rapid Fire questions**.
- Held back (kept serving, chapter would fall below its minimum, flagged for P114/P115): **0**.
- Marked verified (checker pass, `verified` 0 → 1, `review_status` p124-bitsat_checked): **3044** - no visible wording change. BITSAT now: 5,372 served, 5,372 verified, 0 pending.
- Revert + re-apply run once (JRN-12405): 3,044 verified / 50 quarantined → 0 / 0 → 3,044 / 50.

| Content | Chapter | Items hidden |
|---|---|---|
| Rapid Fire | `bitsat-eng-grammar` | 15 |
| Rapid Fire | `bitsat-eng-vocabulary` | 6 |
| Rapid Fire | `bitsat-lr-non-verbal-reasoning` | 2 |
| Rapid Fire | `bitsat-lr-verbal-reasoning` | 27 |

## Bundle diff against the previous deploy bundle (every id a student could notice)

- **witcards**: 0 added, 0 changed, 0 removed
- **content_cards**: 0 added, 3094 changed, 0 removed (changed: 0015b6bf-58bb-4038-95cf-06e2952dce7e, 00282f9e-b11a-4156-9a97-c8d25620f9e5, 0038952d-2fb2-435b-8f93-160fd4592eca, 0056d58d-3998-441f-81e8-f384b2830e7f, 005df0f5-48b4-47cf-97c9-ebe19ed1e386, 006d5f0f-5c55-449a-a9c0-9aada857b489, 0072708d-a2ad-4949-bf4f-d8a9a6fa45f9, 00744106-1d1c-4586-84ec-51243ab880ee, 00782acc-a175-40e5-a057-38d3af30d1de, 008936f0-297d-4127-b62a-01ed1bf16252, 008eee6a-fc54-41f0-8a52-b56f15b92f7a, 0091bd4f-dadf-4735-a869-24eb8ac36a84, 009230f1-0374-48d1-913d-6da516e6ba3c, 00a2de57-cda8-49e6-a0f5-dd303ac23ea8, 00ba3c7c-dd04-4337-8666-7807b5e295ad, 00de227c-86f4-4f15-a17c-0e7c043f49b2, 00f30373-13d7-440a-91ee-c746d8322790, 00f83cf0-f4cd-46d1-9bf2-0fa13614efd1, 00fd9079-c199-46f8-abac-7f31df40cf4f, 010344f3-8e90-4e6c-a07b-b789fffa9eeb, 01047794-34a4-4df2-8d26-2c2f59336a86, 0104a152-2f36-4932-be65-0121ed68ab5f, 01109dd7-4f8a-442e-85e9-5a5e971ce8c7, 0117df3a-3d5f-4c51-858c-ac11d5a6284b, 01227402-b01f-4073-8832-fed30223ccc7 …)

## Items

- content_cards `0d8f728e-0fcd-4d1d-8bc5-0abed4b91605`: other: Grammar error in prompt: 'The a book'.
- content_cards `2087bc7a-53c5-4004-8f6b-7e46de0f57ba`: two_right: Both 'besides' and 'except for' are grammatically correct synonyms here.
- content_cards `7a453c36-9649-4d84-9fdf-4ee67b3a8830`: two_right: Option 0 correctly identifies the error segment, while option 3 is a correction; both are valid.
- content_cards `61e2bcf9-7a53-420d-b0ac-cebd14641bc9`: two_right: A square is also a rectangle, rhombus, and parallelogram, making all options correct.
- content_cards `a883dd02-9af1-4379-a3e9-3d081fbc2d66`: notation: The replacement character is missing in the prompt and explanation.
- content_cards `90bc6224-1165-4258-844a-9700dfcb7352`: other: Sentence 'tells never lies' is ungrammatical; 'never' must precede the verb 'tells'.
- content_cards `ca5fe6fc-41a4-4985-b1c5-41e3563d34c7`: two_right: Both 'Some+No' and 'All+Some not' are valid either-or complementary pairs.
- content_cards `0f14fcc1-c0c5-44cb-8cfd-f6e980f500b0`: wrong_value: The explanation wrongly states 'Elder' takes 'than'; in standard English, 'older' takes 'than'.
- content_cards `15a51d94-3c79-4577-b299-d02ca636e448`: two_right: Both 'a' and 'the' are grammatically correct in this sentence context.
- content_cards `f7ab97f7-2286-463f-8fc0-c07cf37fa156`: ambiguous: Prompt combines 'spot the error' with a separate grammar question; first sentence is not an error.
- content_cards `24077238-f792-4d04-aefc-89c99b92477f`: wrong_value: In 'leisure', 'ei' follows 'l', not 's'; the explanation is factually incorrect.
- content_cards `95c69153-e92b-4992-8b55-7f859241227e`: wrong_value: The prompt definition 'secret or hidden knowledge' does not describe 'occurrence'.
- content_cards `c578db0e-219f-40b5-9974-10cf993e99e3`: two_right: Both 'make' and 'give' are standard collocations for a speech.
- content_cards `0b8e5f70-79b5-49ef-b066-0ea483142e22`: explain_mismatch: Formula and topic suggest U (position), but answer/explanation suggest J (consonant).
- content_cards `0dcc06f9-95b0-45fd-8fce-b8d90dfe8b24`: ambiguous: In EJOTY, Y precedes E in the cycle, but Z precedes it in the +5 rule.
- content_cards `5eb9026e-cc60-4cd8-8beb-36ba18e70844`: ambiguous: The statement to which conclusions apply is missing, making the item unanswerable.
- content_cards `94d37125-761d-4f01-9d4e-b53977a35dfc`: ambiguous: Both +4 gap (MN) and vowel sequence (OP) patterns are valid logic.
- content_cards `9c3d0d6a-a45e-418b-a05f-e8d1777ecb82`: two_right: In a row of 15, 8th from right and 8th from left are identical.
- content_cards `a72cdf04-d6ab-41b2-932f-1c4605b8c42b`: wrong_key: Opposite of G (7) is T (20), but index 1 (U) is marked. Explanation contains math errors.
- content_cards `a7ac4ac8-0d39-4c98-8cdd-12b522bfdada`: wrong_value: ABCDE contains two vowels (A, E), not one. This invalidates the stated classification logic.
- content_cards `e987ff46-17e2-4326-ad01-fc03507922c0`: wrong_value: Explanation wrongly identifies 'aabb' as the second unit of the 'abbaabba' pattern.
- content_cards `d87feb29-b238-4673-b2c7-77515f55f047`: two_right: Both 'the unkindest cut' and 'the most unkind cut' are grammatically correct superlatives.
- content_cards `f4eca885-171c-4f29-8281-473ef456c335`: two_right: Option 1 ('either to Delhi or to Mumbai') and Option 2 are both perfectly parallel.
- content_cards `3895c747-27db-4256-98b8-540664a72702`: wrong_value: The definition provided does not match the word embarrassment.
- content_cards `65d7e3e2-152e-4a97-8c08-8edf87648bc5`: wrong_value: The definition provided (surprise attack) is completely incorrect for the word 'embarrassment'.
- content_cards `3ee7f42e-7acd-452c-b8fc-4c6cc512f89d`: notation: Symbol for R is a space but is missing in prompt mapping.
- content_cards `75b86103-8157-400d-8fb4-a8f75bff0042`: two_right: Both 'Some B are not C' and 'Some C are not A' definitely follow.
- content_cards `78300c5f-3ab4-4924-9a7e-f59c6ba109ad`: wrong_key: In the morning, a shadow falling on the right means facing South, not North.
- content_cards `a57ff7b5-5801-472f-ae7a-1fb2ab1c4772`: two_right: 49 is a perfect square, while 24 is the only even number.
- content_cards `a88925c5-058c-4241-acb5-33ae59e77983`: wrong_value: Explanation incorrectly states that 752 contains the digit 6.
- content_cards `a9e236ad-1639-4dcb-9456-cc36cce64ac9`: two_right: 17 is the only odd number, while 28 breaks the arithmetic pattern.
- content_cards `aabbd132-8746-43e3-aa93-4d69d744d7f3`: other: The series 1, 2, 4... violates the rule that each term sums the previous two.
- content_cards `b71cf5db-b73f-42be-b575-6ab7e01a28c3`: two_right: 29 is also a valid odd one out as the only odd/prime number.
- content_cards `edaccb9c-161e-4983-b079-7b942ca75e22`: ambiguous: Pro probe: Cotton is a fiber crop while others are cereals, making it ambiguous.
- content_cards `0a4c7a09-6d35-4668-a84d-02671a858feb`: wrong_key: The verb must agree with 'sister' as it is the nearer subject in this question format.
- content_cards `9044a197-8caf-449b-b895-2c7affc2e6fb`: two_right: Both 'can't' (1) and 'couldn't' (3) correctly express past logical impossibility in this sentence.
- content_cards `a8d75665-42de-44dd-ac29-ccedf0e491ce`: two_right: Both 'aren't I' and 'am I not' are correct tags.
- content_cards `a96960d3-1f30-4e66-ae27-2e0742da1489`: explain_mismatch: Explanation mentions 'before the main verb', but 'is' is the main verb.
- content_cards `b208fa4f-2d29-4375-9cbb-1fb2386b0226`: two_right: Options 0 and 1 are both correct; 0 is more concise.
- content_cards `bfa842a9-d63c-4bb8-a791-d5741417a8b7`: two_right: Both options 0 and 3 are grammatically correct sentences.
- content_cards `00fd9079-c199-46f8-abac-7f31df40cf4f`: two_right: Both 'took' and 'made' are standard collocations for 'decision'.
- content_cards `32b9f0f1-b7b8-4f76-951e-87b7253c9718`: wrong_key: Explanation calculates 13, but answer key index 2 points to 14.
- content_cards `191ad7e6-8855-4321-b239-0fae915726d2`: ambiguous: NPQ is non-consecutive, and UVW contains a vowel; both are valid odd-one-out justifications.
- content_cards `2ce0d428-68dd-4923-bf49-8f1cf4c405ef`: notation: The replacement character is missing in the prompt, making the rule unclear.
- content_cards `332a8250-3133-4ace-a9d2-37d0d899d043`: wrong_value: Some and Some-not are subcontraries and can both be true; they aren't a valid either-or complementary pair.
- content_cards `6a63b7c4-2bc6-4976-b3f1-da9a24e449fa`: two_right: 33 is the only odd number, while 42 is the only sphenic number.
- content_cards `75c1f606-0f6c-4ed5-a149-7d32eda85fe0`: wrong_value: Explanation intermediate steps (45°, 90°) are incorrect.
- content_cards `a1576201-d789-459c-9ed0-42f5bf1ac464`: wrong_key: Sorceress is the feminine of sorcerer; witch is specifically the feminine of wizard.
- content_cards `a406ea49-465e-43a7-b3b7-8b27b16e10af`: wrong_key: Minimum is 8 (A at 8, B at 1). Explanation incorrectly claims N=8 makes them identical.
- content_cards `c4340093-1188-4f8d-a62f-88106896e264`: two_right: Both 0 and 1 are technically neither prime nor composite, making both options correct.
