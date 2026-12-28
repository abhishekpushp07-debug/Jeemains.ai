# Phase 128: R4 Tamil Nadu + Karnataka state quota

Version: phase-128 (28 Dec 2026). Plan: [plan_v2_rank_first.md](../plan_v2_rank_first.md) P128. Rules: overview.md F-66, F-71, Phase 111 REQ-11101…11108, P126 REQ-12604/12606/12612/12618/12619/12620 and P127 REQ-12703/12705/12713/12714 apply unchanged. **Root rule from iteration_132:** before any flip, a full-row comparison of every served value by a second reader that reads the column order from each PDF's own header, with 0 mismatches. 20/20 stays as an extra sample.

## Goal
Tamil Nadu turns ON with its official 2025 Government Quota rounds, with ranks shown as TN prints them. Karnataka is found through every official route and turned ON only if its originals can be stored and fully checked; otherwise it stays "Not published yet" with the exact missing documents.

## Inputs
- **TN (Selection Committee, tnmedicalselection.net):** P125 stored originals: rank lists `25072025064121.pdf` (102 p) and `25072025065324.pdf` (997 p); allotments `18082025015708.pdf` (R1), `24092025031752/032122/032550.pdf` (R2 set), `03112025085045.pdf` and `17112025002649.pdf` (R3 / stray). Classify each one first (MBBS/BDS, Govt quota vs Management, 7.5 % govt-school, round) from its own text.
- **KA (KEA, cetonline.karnataka.gov.in):** nothing stored. Every file timed out from the pod, and crawl gives text only. Try: other official KEA hosts/paths (kea.kar.nic.in, cetonline.karnataka.gov.in/kea/ links), Wayback captures of the exact official URLs, and a retry with longer timeouts from the pod at off-peak hours. Crawl text alone is not a source (no original bytes to hash).

## Functional requirements
- REQ-12801 [always] The system shall classify each TN file by course, quota, round and the rank type printed, from the file's own text.
- REQ-12802 [always] The system shall derive TN closing ranks from the official allotment lists as the last rank allotted per college, course, quota and category, showing the rank type exactly as printed ("TN merit rank (state)" or AIR).
- REQ-12803 [always] The system shall show TN categories as printed (OC, BC, BCM, MBC, SC, SCA, ST).
- REQ-12804 [always] The system shall show the TN 7.5 % government-school reservation as separate rows labelled "7.5 % Govt school reservation" (never mixed into the general rows).
- REQ-12805 [optional] Where the TN rank list prints NEET AIR (or NEET marks) next to the TN rank on every row, the system shall offer the exact lookup "Official TN list: AIR <a> → TN rank <k>" from printed rows only, storing integer pairs only.
- REQ-12806 [event] When a TN student types their TN merit rank, the system shall use it instead of the lookup and remember it.
- REQ-12807 [unwanted] If neither a lookup row nor a typed TN rank exists, then the system shall show "Apna TN merit rank daalo" with an input.
- REQ-12808 [always] The system shall run every discovered KA official URL through the 3-way fetch and record each outcome in `register.json`.
- REQ-12809 [optional] Where KA originals are stored, the system shall map the Kannada headers through a reviewed table (LLM help ≤ $3, logged) and label the rank as printed.
- REQ-12810 [unwanted] If KA originals cannot be stored, then the system shall keep Karnataka "Not published yet" with the official link and the exact titles in `register.md`.
- REQ-12811 [always] The system shall copy the TN and KA domicile notes from official text with the source, or show only the official link.
- REQ-12812 [always] The system shall pass the full-row header-driven comparison with 0 mismatches on every served round before its flag goes ON.
- REQ-12813 [always] The system shall store no names, roll numbers or application numbers from the candidate-wise TN lists.

## Quality requirements
```
Q-12801  Tag: Data.FullRow (breaks: trust)
         Scale: served values that differ from the official PDF (column order read from each PDF's header)
         Meter: second-reader script over every served row
         Must: 0
         Plan: 0
Q-12802  Tag: Data.Privacy (breaks: exposure)
         Scale: names / roll / application numbers in derivatives or API
         Meter: scan + test
         Must: 0
         Plan: 0
Q-12803  Tag: Regression.Rank
         Scale: diffs in MH / BR / KL / WB / MCC / JEE Rank API vs before the phase
         Meter: snapshot diff
         Must: 0
         Plan: 0
Q-12804  Tag: Speed.StateView
         Scale: ms state pick → rows painted, 4× CPU, production export
         Meter: browser harness, median of 3
         Must: ≤ 600 ms
         Plan: ≤ 300 ms
Q-12805  Tag: Ops.Memory
         Scale: pod restarts while parsing the 997-page / 672-page TN PDFs
         Meter: supervisor log
         Must: 0
         Plan: 0
```
AI budget: $0 for TN; ≤ $3 for Kannada header help only if KA files are stored.
