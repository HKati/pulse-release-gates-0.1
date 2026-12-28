# PULSEmech — What an artifact 404 can tell us

*Accessibility ≠ existence · Relation Validity Error (RVE) case study v0 · 28 December 2026*

E01 accompanies the [six-case Link check study](PULSEMECH_RVE_LINK_CHECK_5291_v0.md).

**Can a link checker's HTTP status sequence determine whether GitHub will
list an artifact in a later query?** In this record, no. Lychee reported
`307 → 404` for 40 distinct GitHub Actions artifact IDs. The subsequent
run listings contained 24 of those IDs. A separate download recovered
one of the 24 archives, byte-for-byte consistent with its upload record.

The potential RVE is the inference from a failed request to an absent
object. The log establishes what the checker observed. It contains no
evidence that Lychee itself inferred object absence.

## Two observations with the same status sequence

The [Link check #5291 job](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/52276542604/job/161666099493)
ran Lychee v0.24.2 on [source 18b224b](https://github.com/HKati/pulse-release-gates-0.1/commit/18b224b0f635c9cf7956db45afea4834117c45ae).
Both URLs redirected from the run's artifact page to a GitHub suite URL
with the same artifact ID. Each destination returned HTTP 404 to Lychee.

| Recorded field | A · B2 audit survey | B · Q2 native worker |
| --- | --- | --- |
| Source run and attempt | [47545605275/1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47545605275) | [39057898256/1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/39057898256) |
| Artifact ID | `15943218446` | `12110163479` |
| Uncached log entry, 28 Dec 2026 UTC | 10:35:51.8945197 | 10:32:30.4819627 |
| HTTP statuses in order | `307 → 404` | `307 → 404` |
| Cached occurrence, same day UTC | 10:36:01.0359202 | 10:36:02.1591793 |
| ID in that run's later API listing | Yes, `expired=false` | No, `total_count=0` |
| Recorded expiry, UTC | 2027-01-04 17:04:01 | [2026-11-16 18:29:29](https://github.com/HKati/pulse-release-gates-0.1/blob/18b224b0f635c9cf7956db45afea4834117c45ae/docs/compute/PULSEMECH_COMPUTE_REFERENCE_READINESS_v0.md#161-exact-native-acquisition-and-original-bytes) |
| Independent byte check for this study | 659-byte ZIP recovered and verified | No archive checked |

For A, the [upload job](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47545605275/job/145753417024)
recorded the archive digest on 5 December at 17:04:01.6262901 UTC and
issued the exact URL later tested by Lychee. On 28 December the collector
requested the same ID through the GitHub artifact download interface at
14:10:18.175 UTC and verified the downloaded bytes by 14:10:19.355 UTC.
The original upload log, later listing and local ZIP have the same SHA-256.

```text
a5bcead7d27a24e73ad05441aa719167138b40ff5c67416b0cc30bdb6e5f3fc4
```

The archive holds one diagnostic file, `survey.json`. Its status is
`source_visibility_unestablished`. Matching the archive confirms its
recorded byte identity and leaves that diagnostic conclusion intact.

## The exact inference under test

Apply the repository's [RVE sufficiency criterion](../PULSEMECH_RELATION_VALIDITY_ERROR_TWO_PROJECTIONS_v0.md#a-test-for-one-form-of-rve)
to a finite set of joined records. Each record links one uncached HTTP
observation to the later listing for the same repository and run.

- **Domain** $X$ contains one record per distinct artifact ID among the
  Actions artifact 404 findings of this job.
- **Representation** $R(x)$ retains only the ordered pair of HTTP statuses.
  The join uses the URL, run and artifact ID before this projection.
- **Target** $q(x)$ is 1 if that ID occurs in the captured listing for its
  run and 0 if a complete listing omits it. A missing or partial listing
  leaves the question unanswered and stops the replay.

For the two records above,

```math
R(A)=R(B)=(307,404),\qquad q(A)=1,\quad q(B)=0.
```

Any deterministic rule given just this status pair must return the same
answer for A and B. It will therefore be wrong on at least one of them.
The two records suffice to disprove sufficiency for this target. The
remaining records show the extent of the ambiguity in this one job.

## All artifact 404 findings in the job

The report recorded 54 error locations in total. The 43 locations below
refer to Actions artifact downloads in this repository. Eleven other
locations fall outside this study. Each of three cached results adds
a source location without adding another independent HTTP observation.

| Later API observation | Distinct IDs | Cached repeats | Report locations |
| --- | ---: | ---: | ---: |
| Listed, all marked unexpired | 24 | 2 | 26 |
| Omitted from a complete listing | 16 | 1 | 17 |
| **Total** | **40** | **3** | **43** |

The 16 unlisted IDs belong to two runs. [PULSE CI #6066](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/29249887581)
accounts for 15 and the Q2 run accounts for one. The 17 source-run
listings contain 29 entries overall. Only 24 match IDs selected from the
report. The checker joins by run and artifact ID, so unrelated entries
cannot count as matches.

All 17 listing requests used a page size of 100. Each response contained
as many distinct artifact entries as its `total_count`. The collector
recorded the calls between 14:10:00.453 and 14:10:52.316 UTC on 28 December.
An additional listing identifies the Lychee report itself and lies outside
the 17 source runs. These are collector intervals around connector calls.
GitHub job timestamps come from the corresponding log lines.

## Evidence and replay

The packet contains the following files under
[`preservation/rve_artifact_accessibility_v0/`](../../preservation/rve_artifact_accessibility_v0/).

| Evidence | What it preserves |
| --- | --- |
| [Survey ZIP](../../preservation/rve_artifact_accessibility_v0/b2-runner-audit-source-survey-v0-47545605275-1.zip) | Original bytes of A, with no repacking |
| [Upload excerpt](../../preservation/rve_artifact_accessibility_v0/b2_upload_excerpt.txt) | Four timestamped lines recording digest, finalization, size and issued URL |
| [Link check excerpt](../../preservation/rve_artifact_accessibility_v0/lychee_job_excerpt.txt) | Lychee download line, 43 artifact results, exit status and report upload lines |
| [Report through the errors section](../../preservation/rve_artifact_accessibility_v0/lychee_report_errors.txt) | Exact 9,568-byte prefix of the Markdown report, including all 54 error locations |
| [GitHub capture](../../preservation/rve_artifact_accessibility_v0/github_capture.json) | Selected run and job fields, full artifact-list JSON values and collector intervals |
| [Derived verification record](../../preservation/rve_artifact_accessibility_v0/verification.json) | Per-ID statuses, source locations, listing membership, counts and witness |
| [SHA-256 inventory](../../preservation/rve_artifact_accessibility_v0/SHA256SUMS) | Digests of the six files above |

The original report ZIP, artifact `18041782771`, measured 3,747 bytes.
The collector verified its digest and extracted the prefix ending just
before the `## Redirects per input` heading. The omitted section contains
an unrelated signed download URL. The public packet retains the report
ZIP's recorded SHA-256 and excludes that signed URL.

```text
0d635d2dbb442a72f332a24661f9ee38e27d04d83cb9c6e5429bcc13a7a3216b
```

From the repository root or the unpacked case package, run the
[offline checker](../../tools/check_rve_artifact_accessibility_v0.py)
and its [regression tests](../../tests/test_check_rve_artifact_accessibility_v0.py)
with Python 3.11 or later. Both use the standard library.

```bash
python3 -I -S -B tools/check_rve_artifact_accessibility_v0.py
python3 -I -S -B tests/test_check_rve_artifact_accessibility_v0.py
```

The checker pins the inventory, verifies the files before decoding,
joins report positions to log lines, checks the listings and reconstructs
the verification record. It emits the byte-identical JSON on success and
exits with a failure if verification fails. To check the prefix against
an independently retained original report, append
`--report-zip /path/to/lychee-report.zip` to the first command. The default
replay checks the pinned prefix and reported archive identity. The optional
mode also reads and checks the full report ZIP.

## Limits

The observation concerns two access contexts at different times. It
does not identify the cause of the 404 responses, establish simultaneous
object states or demonstrate that GitHub deleted anything. The 24 listing
matches do not establish that all 24 archives could be downloaded. Only
A underwent a separate download check among the 40 IDs.

Replay relies on the trusted checker and the preserved collection record.
It verifies internal consistency and byte identity. It cannot authenticate
GitHub independently or query historical service state. The study selected
error locations, so it supplies no failure-rate estimate for all links.
The result is diagnostic only, with `authority_effect=none`. CI configuration,
link policy, Q5 qualification and release decisions are unchanged.
