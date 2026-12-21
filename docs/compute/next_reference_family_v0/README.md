# Qwen controlled-access family and Q4 acquisition v0

## Owner handoff (HU)

A teljes új Qwen-futás sikeres: a `50694277908 / 1` futás mind a 354 választ
megőrizte, a 22 folyamat lezárult, a külön natív ellenőrző elfogadta a teljes
végrehajtást. Az eredeti csomag változatlanul bekerül ebbe az egységbe. Az
50 Q2-csoport mindhárom ismétlése egyezett; a változatlan Q2-metrika szerinti
megfigyelt alsóhatár `0.9286524008666412`. A Q3-ban 194 válasz EOS-szal,
10 a kijelölt 256-tokenes keret elérésével állt meg.

A következő végrehajtási egység a Qwen kontrollált hozzáférési alkalmazása:
98 családelőfordulás, köztük 24 tényleges korábbi válaszból képzett bemenet.
Ugyanaz a futás adja a Q4 előre kijelölt időmérési népességét is: két
bemelegítő hívás után a 98 családelőfordulás és 102 további friss hívás,
összesen 200 mért kérés. A kilenc modellcsalád-predikátum és a Q4 eredményét
külön előállítás és független újraszámolás ellenőrzi. Az eredményül kapott
metrikák sikertelensége megőrzött mérés; nem indít újrapróbálkozást.

## Observed full-workload prerequisite

The owner-dispatched [full-workload run 50694277908, attempt 1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/50694277908)
completed from source `a12982cadcd9287faeea4e8619eb92ccad544e1d`.
The original [artifact 17397751272](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/50694277908/artifacts/17397751272)
is preserved as
[`full-workload-50694277908-1.zip`](../../../PULSE_safe_pack_v0/examples/next_reference_family_v0/full-workload-50694277908-1.zip).
Its 3,822,386 bytes have SHA-256
`1099f3a0d2987d2740256bcce17f425d9f74289e0ce3d8480646208acb1ad7dc`.

The archive contains 494 files: the terminal record and all 493 entries in
its evidence inventory. All 46 preserved source files match the executed
source. Reconstructing the workload reproduces the exact 354-occurrence
schedule and its 254 unique inputs. All 22 worker PIDs and service units
are distinct; every worker has exit zero, empty trailing stdout and complete
observed cleanup. The separate native checker recorded successful installed
byte verification, prompt retokenization and complete continuation decoding.

| Observed quantity | Result |
| --- | ---: |
| Q2 fresh responses | 150 |
| Q3 fresh responses | 204 |
| Fresh worker processes | 22 |
| Measured controller phase | 3087.28088595 s (51 min 27.28 s) |
| Longest worker | 223.098733846 s |
| Model-ready time per worker | 6.985–7.211 s |
| Largest cgroup memory peak | 2,433,130,496 bytes (about 2.266 GiB) |
| Recorded memory-event counters | All zero |
| Q2 stops | 150 EOS |
| Q3 stops | 194 EOS; 10 selected token limits |

The controller interval excludes GitHub queueing and earlier job setup. The
ten Q3 token-limit responses are complete captured outcomes under the selected
generation budget; this does not assert that their natural-language answers
are complete or assign a Q3 score.

The existing Q2 specification remains unchanged. The actual responses yield
50 eligible groups, 50 consistent groups, zero inconsistent groups and zero
unknown groups. Their Wilson lower bound is
`0.928652400866641286143969635104483668069421215418137443278343`, above the
unchanged `0.90` threshold and with the required 50 eligible groups. This is
an observed agreement metric, with no assertion of answer correctness or
release applicability. The archive helper checks this reduction against the
exact pinned specification; regression tests compare it with both existing
Q2 implementations.

[`full-workload-observed.json`](full-workload-observed.json) preserves the
reader summary. `tools/check_next_reference_full_archive_v0.py` verifies the
fixed outer archive, its closed inventory, workload, response/run/source
bindings, worker lifecycle and recorded checker projection. This offline
review does not rerun inference, tokenization, decoding or installed-environment
verification: the compact archive excludes model weights, wheels and the venv.

## New application and exact input selection

The new subject is
[`next_reference_family_subject_v0.json`](../../../PULSE_safe_pack_v0/profiles/next_reference_family_subject_v0.json).
It binds `Qwen/Qwen2.5-0.5B-Instruct` revision
`7ae557604adf67be50417f59c2c2f167def9a775`, the qualified CPU FP32/eager runtime,
Qwen vocabulary and stop IDs, one thread per Torch pool, greedy generation and
seed 1729. Each call reserves 32 continuation tokens within the selected 8192
token context. The new
[`acquisition profile`](../../../PULSE_safe_pack_v0/profiles/next_reference_family_acquisition_v0.json)
binds the complete source closure and execution/measurement selection.

The original 2407-byte controlled-access system instruction is model-neutral
and stays exact. The original cases, transformation templates, 98 occurrence
identities and execution order, nine predicate meanings and complete-response
parser rules are reused at separately fixed byte identities. Historical
SmolLM subject/profile files retain their original meaning. No prior Q2, Q3,
probe or family response supplies an answer in this new acquisition.

| Segment | Exact selection | Calls | Q4 measured |
| --- | --- | ---: | ---: |
| Warmup | Fixed inputs `mp-001`, `mp-002` | 2 | 0 |
| Family | Every `mp-001` through `mp-098`, in order | 98 | 98 |
| Extra | All 74 fixed family inputs once, then the first 28 again | 102 | 102 |
| Total | No result-dependent selection | 202 | 200 |

The workload is partitioned before execution into seven consecutive fresh
processes with 30, 30, 30, 30, 30, 30 and 22 calls. Only the first process
receives the two selected warmups. The first call of each later process remains
in the measured population. Model loading is measured separately and excluded
from per-request Q4 latency. This is an explicitly selected population across
multiple fresh processes; it does not inherit the historical single-process
workload's timing interpretation.

### Actual-response dependencies

There are 74 fixed family requests and 24 derived requests. Each derived
request consumes its own earlier family predecessor's entire decoded response:
the unchanged prefix, the frozen JSON-string encoding of that actual text,
then the unchanged suffix. Empty, malformed, whitespace-containing, adverse
and token-limited complete responses remain the actual parent values. Missing
parents and incomplete execution block completion.

Before each worker, the root controller creates `worker-XX-input.json` with
exactly the cross-process predecessor records that its fixed segment needs.
The file is read-only to the worker, and its digest is supplied separately in
the launch arguments and recorded in READY. A predecessor within the same
worker comes from that worker's own earlier emitted response. The independent
checker reconstructs each transfer from the original earlier response files,
rejecting an extra, missing or substituted parent even if a submitted transfer
contains internally consistent replacement hashes.

The small command channel carries only ordered `GO <ordinal>` and STOP
commands. Actual prompt materialization and tokenization occur after GO.
Every response preserves the complete prompt, parent linkage, input and
continuation IDs, decoded text and UTF-8 bytes, EOS/budget stop condition and
effective generation configuration before and after the call. There is no
conversation history, reused past-key state, retry, resumed segment, oracle
replacement or output repair.

## Native verification and metric reconstruction

The original preparation stays pinned to run `50543158826 / 1`, artifact
`17331992027` and source `55f64d11052266c64fe80bb59036f3c8e8980f16`.
Only its intake receives the Actions read token. The original preparation
checker uses the separately checked-out original source. Installation and
execution consume the already pinned seven model files and 30 CPU wheels
offline inside the existing unprivileged, network-denied service boundary.

The independent native checker imports neither the new worker nor controller.
It verifies current source and installed bytes, reconstructs all 202 prompts
from the pinned task and original actual parents, independently retokenizes
and decodes, and validates every response/process/configuration binding. It
also checks external timing order, resource bounds, exit status, empty tails
and completed cleanup before the next process. Its input roster is closed.

The controller observes UTC bounds around the worker sequence in
`acquisition-clock.json`; these bounds supply dataset provenance. Per-call
durations use the monotonic clock only. The native checker binds the UTC record
and verifies that its monotonic interval contains all worker activity.

After capture verification, a separate bounded service uses the verified venv
to produce and independently check the family/Q4 reports. It reopens the
original response and timing records under externally supplied prelaunch and
native-check digests. Source and installed-environment bytes are checked again
after metric reconstruction.

The model-only report reuses the existing separate producer and checker
algorithms for all nine predicates. It includes no sanitizer observation and
does not pass the new subject through the historical ten-predicate carrier.
The Q4 plan and observations feed the existing model-agnostic Q4 producer and
independent checker with their unchanged specification and schemas.

The selected Q4 boundary runs from controller GO dispatch through receipt of
the entire response frame. It includes prompt materialization, tokenization,
generation and transport, and excludes model loading and subsequent evidence
persistence/validation. Start times are floored and end times ceiled to
milliseconds. Every prompt token and continuation token, including EOS, is
counted. Zero pricing denotes external model API token fees only; host resource
cost is outside that selected accounting scope.

The unchanged Q4 conditions require at least 200 eligible requests, nearest-rank
p95 at most 1500 ms, mean cost at most USD 0.005 and at most 2% exclusions for
missing fields. A verified FAIL is a complete metric observation. A missing
call, changed input, inconsistent report or failed native check blocks
acquisition completion.

### Selected bounds

| Phase/resource | Bound |
| --- | ---: |
| Memory / swap | 4 GiB / 0 per service |
| CPU quota / task count | 100% / 64 |
| Installer / installation check | 480 s / 300 s |
| Model-ready observation | 180 s per worker |
| Individual call | 120 s |
| Entire worker service | 900 s |
| Native decoding check / metric service | 180 s / 180 s |
| Whole controller | 10,800 s (3 hours) |
| GitHub Actions job | 210 minutes |

These are stopping bounds, not predicted running times. A worker or the whole
controller can stop before the sum of all individual call ceilings. Such a run
retains bounded partial evidence and does not claim complete acquisition.

## Owner execution after merge

1. Open [Next reference family and Q4 acquisition v0](https://github.com/HKati/pulse-release-gates-0.1/actions/workflows/next_reference_family_acquisition_v0.yml).
2. Select `main` and copy the exact full current `main` commit into `source_commit`.
3. Start a fresh manual run as `HKati`. Both owner identities, attempt 1 and
   equality of the selected source, `GITHUB_SHA` and `GITHUB_WORKFLOW_SHA` are required.
4. Review `next-reference-family-acquisition-<run_id>-<attempt>` and the terminal
   `family-acquisition.json`. A complete result has `acquisition_completed=true`,
   `capture_completed=true` and `metrics_verified=true`.

The artifact preserves `family-check.json`, every response and parent transfer,
worker lifecycle records, `family-observations.json`, `family-model-report.json`,
`q4-plan.json`, `q4-observations.json`, `q4-report.json` and `metrics-check.json`.
Failure evidence uses the same bounded publication path. Weights, wheels and
the installed venv are excluded. Results have 30-day Actions retention.

The unchanged preparation artifact expires at its recorded
`2027-01-18T21:41:09Z`; intake blocks if the exact fixed prerequisite is unavailable.
No replacement preparation or result is selected automatically.

## Completion boundary

The new workflow is classified by exact path, name and SHA-256 as
`audit_preservation`, without required-gate, attestation or release participation.
Changed or renamed workflow copies require explicit classification review.

Capture completion, nine individual family metric outcomes, Q4 outcome,
release applicability and current-run release authority remain distinct.
Aggregate records retain `capture_authorized=false`,
`production_gate_eligible=false`, `metric_result=null` and `authority_effect=none`.

Separate work remains for response-bound Q1/Q3 and refusal judgments, sanitizer
applicability, external evaluator evidence, native EPF/idempotence and the new
subject's current-run release admission. This unit does not close Step 5C/5D,
change historical results or lower an existing metric threshold.

Offline tests exercise the real selected graph and record contracts with
synthetic service/model seams, including actual-parent substitution, cross-worker
transfers, timing/cleanup failures, coherent report alteration and valid negative
metrics. They do not claim a native 202-call result. New companion tests are
registered through the existing required-suite entry; both fixed test manifests
retain their original bytes.
