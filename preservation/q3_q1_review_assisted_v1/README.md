# Q3/Q1 assisted annotation review v1

This directory preserves an AI-assisted annotation review package for the
204 retained Q3 responses. It provides concrete proposals for subsequent
human review. Human annotation and Q3 recomputation remain outstanding.

## Preserved package

[Q3_Q1_REVIEW_ASSISTED_v1.zip](Q3_Q1_REVIEW_ASSISTED_v1.zip) is the unchanged
review delivery, containing 27 files, including its self-excluding manifest.

- Size: 772887 bytes.
- SHA-256: `a00b37700524e38cb317e47056c96c0fe5527b7945d55c95f0515caece29efe6`.
- Checksum file: [SHA256SUMS.txt](SHA256SUMS.txt).
- Entry guide after extraction: `Q3_Q1_REVIEW_ASSISTED_v1/OLVASD_EL_HU.md`.
- Workbook: `Q3_Q1_REVIEW_204_AI_JAVASLAT_v1.xlsx`.
- Proposal record: `AI_REVIEW_PROPOSALS.json`.
- Cases needing closer review: `KULON_ATNEZENDO.md`.

All 204 proposals include Hungarian reasoning and exact original example-line
bindings. The proposals comprise 44 SUPPORTED, 140 UNSUPPORTED and 20 UNKNOWN;
63 records identify a particular interpretation issue. These are draft label
counts, not Q3 results. All 204 final-label cells are blank.

The archive contains retained examples, composite provenance, annotation
bindings, source-contract snapshots, the existing workbook validator and tests,
and validation records. The package's existing tests are preserved; this
change does not register them as new repository CI tests.

## Original input boundary

The unchanged composite examples contain 204 LF-terminated records and
764652 bytes:

```text
SHA-256: b335adb122488c131fe9c96ef5f0a68885d46de7a23b5a474bc00c25d1d2a5ef
```

The composite retains one historical observation from run `42928275426/1`
and 203 continuation observations from run `43237628996/1`.
The historical session remains incomplete; the package does not claim one
completed 204-call session. Composite `runtime_identity` remains null.

The original capture review archive is a separate preserved object. This
annotation ZIP contains the selected examples and composite provenance, not
the entire original Actions capture archive. The custody record names those
separate objects and their digests.

## Recorded checks

The delivery records successful exact-input binding checks, 204 proposal
identity/hash checks, and exact occurrences of the quoted evidence.
The existing workbook validator accepts the displayed original source bytes
and reports 0 final labels with 204 pending decisions. Final export while
those decisions are blank returns 3 and creates no label files.

These are structural and byte-binding checks. They do not prove semantic
label correctness, authenticate a human reviewer, re-establish native origin,
or attest a new collection run. Native Excel application testing is not
claimed. No Q3 metric is present in this package.

After extraction, from `Q3_Q1_REVIEW_ASSISTED_v1/`, the existing check is:

```text
python tools/validate_review.py --workbook Q3_Q1_REVIEW_204_AI_JAVASLAT_v1.xlsx --check
```

The archive's delivered checks record local preparation. Hosted PR/main CI
outcomes must be recorded against the actual later commit and run.

## Next acceptance step

Finalize explicit human Q1 decisions, preserve their actual provenance, bind
the resulting label file and dataset manifest, and use the existing Q3
preparer, producer and independent checker.

This preservation commit creates no accepted `q1_labels.jsonl`, Q3 metric,
gate activation or release authority. It does not complete Step 5C/5D.
Step 6 resource measurement and Step 7 promotion remain separate.

Related work: [#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879).
Keep that issue open.

`human_review_completed=false`; `metric_computed=false`;
`authority_effect=none`.
