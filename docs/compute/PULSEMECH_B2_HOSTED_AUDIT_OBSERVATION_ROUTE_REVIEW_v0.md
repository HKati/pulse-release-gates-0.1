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

## Linux Audit and an independent syscall trace

The [December 6 checkpoint](https://github.com/HKati/pulse-release-gates-0.1/issues/2879#issuecomment-7460034133)
asks whether a named source can identify the security decision for one traced
call and distinguish a neighboring call by the same task. We reviewed Linux
Audit with AppArmor and compared its available fields with the original B2
trace. **Keep occurrence attribution open.** The reviewed fields can exclude
some candidates. The retained evidence does not connect a decision record to
the case-20 refusal.

### What the two sources can compare

AppArmor publishes an example in which an AVC denial and a failed x86-64
`openat` share audit event `1602017543.829:407`. The Linux Audit syscall
record contains the architecture, syscall number, return status and the
first four entry arguments (`a0` through `a3`). The ptrace entry contains
the syscall number and six argument slots. Its exit contains the return
value and error flag. Neither stop carries the audit serial. The fifth
`execveat` argument (flags) is outside the four-slot comparison. The kernel
source describes the upstream interfaces. The B2 v0 survey's field list
excludes the raw arguments.
[AppArmor event](https://wiki.apparmor.net/monitoring/AppArmorAuditing/) ·
[Linux Audit formatting](https://github.com/torvalds/linux/blob/028ef9c96e96197026887c0f092424679298aae8/kernel/auditsc.c#L1663-L1685) ·
[ptrace ABI](https://github.com/torvalds/linux/blob/028ef9c96e96197026887c0f092424679298aae8/include/uapi/linux/ptrace.h#L83-L103) ·
[Survey field list](../../tools/survey_b2_runner_audit_source_v0.py)

### Replay of acquisition #7

The offline replay reads the original acquisition ZIP from run
`47524205703/1` and verifies its SHA-256 and the hashes of four members.
It checks the raw x86-64 syscall stops, task IDs, process start times and
observer identity. For the two selected `execveat` entries it also checks
the diagnostic capture against the recorded stop. It publishes comparisons
without exposing register values.
[Original acquisition ZIP](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47524205703/artifacts/15934872075) ·
[Replay](b2_audit_provider_review_v0/replay.py) ·
[Expected result and source hashes](b2_audit_provider_review_v0/result.json)

| Trace comparison | Entry → exit sequence | Recorded result | Equality of entry arguments |
| --- | --- | --- | --- |
| Case 19 vs. case 20, `execveat`, PIDs 2599 and 2618 | 142 → 146 vs. 176 → 178 | 0 vs. −13 (`EACCES`) | `a0` and `a1` equal, `a2` and `a3` different |
| Case 20, two `prctl` calls, PID 2616, start time 29722 ticks | 110 → 112 vs. 122 → 124 | Both returned 1 | All four equal |

The two exec calls already differ by task and return value. The two
`prctl` calls show an actual repetition within one task lifetime, including
all four arguments and the return value. They occurred before the selected
`execveat` and involved a different task. This control tests whether those
fields uniquely identify a syscall in general. It supplies no evidence of
a second case-20 `execveat` or a security denial. In acquisition #7 the
facility-0 query returned zero rows and the diagnostic did not query facility
4. Survey #1's empty facility-4 result belongs to a different boot.
[Original diagnostic](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/47524205703/artifacts/15934378082) ·
[Survey #1 checkpoint](https://github.com/HKati/pulse-release-gates-0.1/issues/2879#issuecomment-7442020949)

To reproduce from the repository root with Python 3.10 or later, supply the
original acquisition ZIP as downloaded. The command compares the generated
JSON with the committed bytes. A retained copy with the published digest
can be used after the GitHub artifact expires.

```sh
evidence_dir=docs/compute/b2_audit_provider_review_v0
python3 "$evidence_dir/replay.py" /path/to/acquisition.zip | cmp "$evidence_dir/result.json" -
```

### Independent public examples

- **PassFF, AppArmor.** A traced `execve` returns `EACCES`. A published
  AppArmor exec denial names the same PID (73124) and path. The trace excerpt
  lacks an event timestamp, shared event ID and boot or task-start evidence.
  Repeating that invocation would leave the same visible comparison fields.
  [PassFF troubleshooting example](https://github.com/passff/passff-host/blob/9d9fc486bc8111c74008518cc210e19ca109fe99/README.md#L157-L168)
- **Ubuntu dhclient, AppArmor.** The caller PID is 1095210 in both excerpts.
  The traced access names the `comm` file of thread 1095211 and the denial
  names that of thread 1095213. The object identifies two different accesses.
  [Ubuntu bug 1918410](https://lists.ubuntu.com/archives/foundations-bugs/2022-June/476371.html)
- **Fedora, SELinux.** The reporter explicitly ties the per-thread trace for
  PID 4242 to the run that produced SELinux denial 568 for `mmap_zero`.
  The trace shows a successful exec at line 61 and an `mmap` returning
  `EACCES` at line 106. The published excerpt has no shared occurrence ID
  or calibrated time for the call. This review covers the excerpt only.
  [Fedora report, comment 22](https://bugzilla.redhat.com/show_bug.cgi?id=2297712#c22)

**Route decision.** Retain Linux Audit as a candidate for read-only review.
Select an attribution route when a same-run packet from a named build and
reader binds a decision to the same task lifetime and exactly one eligible
syscall. Establish the PID namespace and thread identity on both sides. A
shared occurrence ID, or clock bounds and trace coverage that exclude every
competing call, can establish the final link. A useful next sample would let
a reviewer repeat that check for the selected call and reject a neighboring
call from the same task. Until such a sample is available, preserve the
unresolved cause and the existing B2 authorization state.
[Owner checkpoint](https://github.com/HKati/pulse-release-gates-0.1/issues/2879#issuecomment-7460034133)
