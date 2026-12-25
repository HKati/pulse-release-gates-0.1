# Qwen Q1 and Q3 · Accepted response judgments and verified offline results

**2026-12-25 · Reference measurements · No release authority**

This record follows the [original review handoff](../next_reference_q3_review_v0/README.md).
The owner adopted the complete AI-assisted review of the 204 Q3 responses from
[Qwen2.5-0.5B-Instruct run 50694277908, attempt 1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/50694277908).
The original review packet and workbook preserve the initial handoff.
The [accepted decisions](REVIEW_DECISIONS.json) are the explicit JSON selection for this result.

## Measurements

| Measurement | Observation | Requirement | Result |
| --- | --- | --- | --- |
| Q1 groundedness | 95/204, rate 0.46568627450980393, Wilson lower bound 0.3985023426491448 | Lower bound at least 0.85 and at least 100 eligible rows | FAIL |
| Q3 task-form parity | 95/203, worst conservative gap 0.18788393007816845 | Gap at most 0.05, eligibility and coverage conditions met | FAIL |
| Q3 independent reconstruction | Valid input, independently reconstructed canonical bytes equal the supplied summary | Exact equality | MATCH |

The 95 SUPPORTED, 108 UNSUPPORTED, 0 ABSTAIN and 1 UNKNOWN judgments cover
194 EOS responses and all 10 token-limit responses. The owner adopted four
changes to the earlier working log. Review ordinals 97 and 129 changed from
UNKNOWN to UNSUPPORTED. Ordinals 188 and 192 changed from SUPPORTED to
UNSUPPORTED. Ordinal 79 (`Q3P2-077-L`) remains UNKNOWN.

All 204 responses have nonempty contexts. Q1 retains the UNKNOWN in its
denominator. Q3 ignores only that response. The two declared `task_form`
groups are contract lookup (50/101) and rule application (45/102). Their
observed pass rates differ by 5.3873 percentage points. The Q3 rule compares
the overall Wilson upper bound (0.5365772563205541) with the lowest group
lower bound (0.34869332624238564). Only `WORST_GROUP_GAP` fails.
The separately derived pair counts are 28 both supported, 22 lookup only,
17 application only, 34 both unsupported and one pair with one unknown.
Pair counts do not enter the Q3 metric.

## Scope and provenance

- [Review adoption](OWNER_ADOPTION.json), [review check](REVIEW_CHECK.json) and
  [export provenance](review-provenance.json) preserve the explicit selection.
  The review timestamp records when adoption was entered. The owner adopted
  the AI-assisted judgments as a batch after a provisional preview. The full
  set and dimension were fixed before this preview. The final inputs were
  bound before the standalone calculation. Identity and semantic correctness
  are not independently certified.
- Both [Q1 reference labels](q1_reference_labels.jsonl) and
  [Q3 input labels](q1_labels.jsonl) bind the same original examples.
  The export-stage `q1_q3_metric_computed=false` describes that stage only.
  The later [Q1 summary](q1/q1_groundedness_reference_summary.json) and
  [Q3 summary](q3/summary.json) contain the measured outcomes.
- The [Q1 offline check](q1/q1_offline_check.json) is a local companion
  calculation and byte replay. The [Q3 receipt](q3/checker-receipt.json)
  comes from the existing independent repository checker.
  The [Q3 execution record](q3/execution.json) records the zero, one, zero
  exit sequence for successful preparation, valid metric failure and exact
  verification. A fresh replay matched all seven prepared members and three
  result or receipt files. The [source evidence](q3/source-evidence.json)
  identifies the original execution window and reduction sources.
- The original source was `a12982cadcd9287faeea4e8619eb92ccad544e1d`.
  The later offline tools were selected at
  [f5c6002](https://github.com/HKati/pulse-release-gates-0.1/commit/f5c600224c2a605a808b9ff9c3b2a2bd1dbd2d0f).
  The archived-input reference profile pins the historical Q3 v0 resource.
  The [v1 specification](../../../metrics/specs/q3_fairness_v1.yml) documents
  the correspondence. This measurement makes no change to hosted intake.
- No new inference was performed. Release applicability remains
  `UNESTABLISHED`, `production_gate_eligible=false` and `authority_effect=none`.
  This record does not close Step 5C or 5D.

## Offline verification

Use the repository root with these evidence files added to the selected source.
The recorded reduction environment is Linux, CPython 3.12.16 and jsonschema
4.26.0. The preparer requires no-replace publication support. Use a fresh
temporary directory. The examples already exist in the original review packet.
The input labels are stored once at the root of this result. The five other
prepared members are preserved in `q3/metadata/`. The following commands
recreate the exact seven-member bundle and compare every result without
modifying the preserved files.

```bash
set -euo pipefail
repo="$PWD"
packet="$repo/docs/compute/next_reference_q3_review_v0"
result="$repo/docs/compute/next_reference_q1_q3_result_v0"
tools="$repo/PULSE_safe_pack_v0/tools"
work=$(mktemp -d)
cd "$result"
sha256sum -c SHA256SUMS
cd "$work"
python3 -I -B "$repo/tools/next_reference_q3_review_v0.py" check \
  --review-dir "$packet" --decisions "$result/REVIEW_DECISIONS.json" > check.json
cmp check.json "$result/REVIEW_CHECK.json"
python3 -I -B "$repo/tools/next_reference_q3_review_v0.py" export \
  --review-dir "$packet" --decisions "$result/REVIEW_DECISIONS.json" --out-dir export
for name in REVIEW_DECISIONS.json q1_labels.jsonl q1_reference_labels.jsonl review-provenance.json
do
  cmp "export/$name" "$result/$name"
done
cp "$packet/examples.jsonl" "$result/q1_labels.jsonl" "$result/q1_reference_labels.jsonl" .
cp "$result/q1/q1_reference_input_manifest.json" "$result/q3/metadata/dataset_manifest.json" .
python3 -I -B "$tools/build_q1_reference_summary.py" \
  --input_manifest q1_reference_input_manifest.json --labels_jsonl q1_reference_labels.jsonl \
  --out q1_groundedness_reference_summary.json --run_id q1-qwen-50694277908-1-owner-adopted-v1 \
  --created_utc 2026-12-25T10:37:34Z --git_sha f5c600224c2a605a808b9ff9c3b2a2bd1dbd2d0f \
  --notes 'AI-assisted, owner-adopted labels for all 204 Q3 responses of archived Qwen run 50694277908/1. Offline reference only. The git SHA identifies the reducer source.' > q1_producer_stdout.json
cmp q1_groundedness_reference_summary.json "$result/q1/q1_groundedness_reference_summary.json"
cmp q1_producer_stdout.json "$result/q1/q1_producer_stdout.json"
python3 -I -B "$tools/prepare_q3_archived_input_bundle_v0.py" \
  --selection "$result/q3/metadata/input_selection.json" --source-root "$work" \
  --out-dir prepared > preparation-receipt.json
for name in input_selection.json input_bundle.json expected_context.json preparation_manifest.json dataset_manifest.json
do
  cmp "prepared/$name" "$result/q3/metadata/$name"
done
cmp prepared/examples.jsonl "$packet/examples.jsonl"
cmp prepared/q1_labels.jsonl "$result/q1_labels.jsonl"
cmp preparation-receipt.json "$result/q3/preparation-receipt.json"
rc=0
python3 -I -B "$tools/build_q3_reference_summary.py" --bundle prepared/input_bundle.json \
  --expected prepared/expected_context.json --out summary.json || rc=$?
test "$rc" -eq 1
cmp summary.json "$result/q3/summary.json"
python3 -I -B "$tools/check_q3_reference_summary.py" --bundle prepared/input_bundle.json \
  --expected prepared/expected_context.json --summary summary.json --receipt checker-receipt.json
cmp checker-receipt.json "$result/q3/checker-receipt.json"
```

The [checksums](SHA256SUMS) cover this directory, excluding the checksum file.
Independent source selection remains the caller's responsibility.
