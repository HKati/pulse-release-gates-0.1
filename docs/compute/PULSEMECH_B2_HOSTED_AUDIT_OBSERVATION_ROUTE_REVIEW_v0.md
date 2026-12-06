# B2 hosted audit observation route review v0

**Proposed decision for review.** Keep the normal non-root account in the
retained GitHub-hosted `ubuntu-24.04` job as a candidate for a future read-only
observation. Defer operational selection. The v0 survey can measure visibility
and count audit pairs. Its published report loses the information needed to
attribute a pair to one independently selected syscall.

This review addresses the [owner's route proposal](https://github.com/HKati/pulse-release-gates-0.1/issues/2879#issuecomment-7456697220)
against repository revision `b3d2872822e43013a21d598bd339a3b9f644f8f8`.
The [B2 status record](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_B2_EXIT_STATUS_v1.md)
retains the native outcome and authority boundary. Acquisition #7 stopped at
case 20. Survey #1 ran on another boot and returned zero rows to its reader.

## What the offline control establishes

The [survey regression](../../tests/test_survey_b2_runner_audit_source_v0.py)
passes three authored alternatives through the existing collector's command-line
entry point. A mocked reader supplies one visibility witness and one paired
AVC/SYSCALL event in each alternative. All three use the same boot, query
window, source commit, run and attempt. Each pair has a source monotonic value
on both rows. The fixture declares a selected PID of 8735 and an interval from
100000 through 100009 microseconds inclusive in a single synthetic clock.

| Alternative | Pair PID | Source time on both rows (µs) | Relation to the fixture |
| --- | ---: | ---: | --- |
| Selected call | 8735 | 100004 | Selected PID and time inside the interval |
| Later call | 8735 | 100024 | Same PID, outside the interval |
| Other process | 8736 | 100004 | Inside the interval, different PID |

All three produce byte-identical `survey.json` files. Each reports an observed
witness and one paired `execveat` event. All retain
`independent_trace_binding=not_assessed` and `trace_occurrence_bound=false`.
A checker receiving only those bytes and the same independent trace has the
same input in all three cases. It cannot recover which alternative occurred.
The fixture establishes this limitation even under a favorable common-clock
assumption. It provides no hosted clock calibration, denial observation or
evidence about the historical refusal.

## Conditions for reviewing a future source-side observer

1. **Reader and visibility.** Fix the retained job, boot, reader identity and
   effective permissions. Before requesting owner approval, require one valid
   witness from that reader and boot. The v0 candidate bounds are a 300-second
   window, one current-boot witness, at most 256 detail rows, an eight-second
   timeout and a 512 KiB output limit per query. The source is the audit
   transport, facility 4. The detail query selects AVC and SYSCALL records.
   Missing witness, read failure and over-limit input have explicit stop outcomes.
2. **Attribution.** Use the existing trace-side
   [selected-window reconstruction](../../tools/collect_b2_exec_audit_v1.py)
   to identify the boot, task lifetime and original syscall interval. A future
   audit reader must establish the source timestamp's clock, precision and
   uncertainty relative to that trace. It must verify one decision/syscall pair
   for the selected task instance, call and security decision, including the
   selected profile and object where needed. Require the full time uncertainty
   interval to fit. Journal receipt time, a PID alone and the presence of a
   monotonic field cannot establish that relation. The existing kernel-journal
   matcher uses a different transport and facility.
3. **Offline acceptance.** Before integration, exercise a known matching pair
   and decoys from a neighboring call, a reused PID and a different boot.
   Include multiple candidates, missing source fields, unknown clock relation
   and a time interval crossing a boundary. Require one uniquely bound match
   for the positive control and an explicit unresolved result for ambiguous
   or insufficient evidence. The three controls above establish only what the
   current aggregate report can distinguish.
4. **Acceptance artifact and privacy.** Define a separate diagnostic report
   tied to the exact run, attempt, source and collector. Include boot, bounded
   reader and permissions metadata, query definition, witness, counts, trace
   and input digests, the evidence for task and time agreement, and a reason
   for the result. Check that a reviewer can reconstruct the decision from
   the allowed evidence. Keep raw messages, command lines, unrelated host
   records and unselected object paths out of the public artifact.
5. **Stop and freshness.** Keep missing or ambiguous attribution unresolved.
   A query failure or overflow leaves affected counts unknown. A completed
   empty read establishes zero only over returned rows. Reassess on changes
   to the reader, permissions, workflow or collector, boot, security context,
   source fields, query bounds, clocks, selected trace or acceptance claim.
   If the configured reader cannot supply the required evidence, document the
   missing capability and review an alternative environment separately.

The question left open by #3086 was whether the selected source could supply
an independently verifiable task and time binding **before aggregation**, within
the stated privacy boundary. Another run of the v0 survey cannot answer that
question from its published counts. Native selection and owner approval remain
separate later steps. The 21-case qualification endpoint and both independent
checkers retain their requirements. Issue #2879 remains open with
`execution_authorized=false`, `native_retry_authorized=false`,
`runtime_accepted=false`, `b2_complete=false`, `metric_pass=null` and
`authority_effect=none`.

## December 6 follow-up: source fields before aggregation

**Decision.** Keep the v0 report for visibility and pair counts. Defer the
hosted route for occurrence attribution using the currently reviewed fields.
Even the two projected input rows can be identical when either of two
same-task calls in one millisecond accounts for the visible pair. This is a
decision about the evidence available to the reader.

### Producer and runner evidence

Survey #1's job setup identifies Ubuntu 24.04.5 and image `20261129.29.1`.
The image manifest lists systemd `255.4-1ubuntu8.19`. Ubuntu publishes the
identity of that package's source and Debian patch archive. The source-path
inspection below covers upstream v255.4. Applying and checking the complete
Ubuntu patch series, and establishing the identity of the running journal
producer on a selected boot, remain separate provenance questions.
[Survey #1 job](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47545605275/job/145753417024) ·
[Image manifest](https://github.com/actions/runner-images/blob/869a8c5bac4db14fb1aa56a3a3aa28db5b23e253/images/ubuntu/Ubuntu2404-Readme.md#L7-L11) ·
[Ubuntu source publication](https://lists.ubuntu.com/archives/noble-changes/2026-November/060633.html)

| Producer or reader | Evidence available to the review |
| --- | --- |
| Upstream v255.4 audit input | The handler maps audit `pid=` to `_PID`. It reads seconds, milliseconds and serial from the audit envelope, writes `_SOURCE_REALTIME_TIMESTAMP` in microseconds and `_AUDIT_ID`, and labels the rows with audit transport and facility 4. This handler does not supply an event-side monotonic timestamp or a task start time. [PID mapping](https://github.com/systemd/systemd/blob/387a14a7b67b8b76adaed4175e14bb7e39b2f738/src/journal/journald-audit.c#L206-L214) · [Audit handler](https://github.com/systemd/systemd/blob/387a14a7b67b8b76adaed4175e14bb7e39b2f738/src/journal/journald-audit.c#L356-L404) |
| Journal receipt and kernel messages | `__MONOTONIC_TIMESTAMP` dates receipt by the journal. The upstream kernel-message handler writes `_SOURCE_MONOTONIC_TIMESTAMP` for its own transport. Neither fact establishes a source-side monotonic clock for an audit-transport pair. [Journal field definitions](https://www.freedesktop.org/software/systemd/man/255/systemd.journal-fields.html) · [Kernel-message handler](https://github.com/systemd/systemd/blob/387a14a7b67b8b76adaed4175e14bb7e39b2f738/src/journal/journald-kmsg.c#L251-L266) |
| B2 independent trace | The trace-side selector verifies the original task and syscall window. The audit serial pairs the two audit records. The reviewed trace-side selector supplies no corresponding audit serial, and the facility-4 projection supplies no task start time. [Trace selector](../../tools/collect_b2_exec_audit_v1.py) · [Survey reader](../../tools/survey_b2_runner_audit_source_v0.py) |

### Offline control at the detailed reader

Both synthetic histories contain the same independent trace and the same
two disjoint calls by one task. The first occupies offsets 100–110 µs and the
second 800–810 µs within one millisecond. Each alternative presents exactly
one visible AVC/SYSCALL pair with the same PID and serial. Its authored event
time is 105 µs in one alternative and 805 µs in the other. Both event times
encode the same audit millisecond. The modeled receipt timestamps are later
than either call and identical across alternatives. No event-side monotonic
timestamp is supplied.

The [regressions](../../tests/test_survey_b2_runner_audit_source_v0.py) supply
the modeled rows at the journal command boundary. They compare the complete
decoded pair returned by the existing detail reader **before** it is passed
to the summary function. Both alternatives produce equal rows and one valid
paired `execveat`. Changing the PID changes the detail rows. Moving the event
from offset 999 µs to 1000 µs changes the encoded source time by 1000 µs.
These controls distinguish information lost at input timestamp encoding from
the later loss of even the visible PID when #3086's summary is published.

Under the fixture's favorable exact clock mapping, the encoded timestamps
still leave both calls possible. One millisecond here describes the encoding
step. It is not a measured upper bound on host clock error or the delay between
a syscall and a security decision. Visibility on survey #1's boot and the
cause of acquisition #7's refusal remain unresolved.

### What would change this decision

Review a source that can independently distinguish the two alternatives.
Acceptance requires evidence from the selected build and reader that binds
the decision to the same task lifetime and syscall occurrence as the trace.
A shared occurrence identifier visible to both sides is one candidate. A
time-based route must establish the timestamped event, cross-clock relation
and error bounds, and reject any interval compatible with competing calls.
The reviewer must be able to reconstruct the binding from the allowed
diagnostic evidence. A new reader, provider or environment requires separate
review. The offline result supplies no authorization for a native retry.
