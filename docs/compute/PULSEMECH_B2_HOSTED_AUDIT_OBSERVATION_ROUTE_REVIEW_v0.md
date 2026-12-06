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

The immediate engineering question is whether the selected source can supply
an independently verifiable task and time binding **before aggregation**, within
the stated privacy boundary. Another run of the v0 survey cannot answer that
question from its published counts. Native selection and owner approval remain
separate later steps. The 21-case qualification endpoint and both independent
checkers retain their requirements. Issue #2879 remains open with
`execution_authorized=false`, `native_retry_authorized=false`,
`runtime_accepted=false`, `b2_complete=false`, `metric_pass=null` and
`authority_effect=none`.
