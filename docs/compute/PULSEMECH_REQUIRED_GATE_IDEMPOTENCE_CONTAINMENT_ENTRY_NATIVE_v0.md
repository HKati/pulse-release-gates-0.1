# B2 native-entry development core v0

**Status:** implemented data-only development components; original native
collection remains closed. **Issue:** #2879. **Baseline:**
`45475bfe027c6d5bd9e9bd89fea18559401ea1a8` after PR #3096.

This increment implements source-derived transition checks, seven raw snapshot
interpreters, bounded observation primitives, packet preparation and independent
replay. A complete result means that an **authored development control** satisfies
this increment's selected relations. It does not mean that bubblewrap, the
startup helper, the static entry, selected Python or a worker executed.

The [scripted task-control core](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_ENTRY_v0.md)
and its five implementation/schema files remain unchanged. The new development
profile is `linux_x86_64_containment_entry_native_development_v0`; its declared
origin is `authored_native_entry_development_control`. It does not relabel an old
scripted record as native evidence.

## 1. Why this increment is needed

The accepted scripted core checks task ownership, birth joins, raw syscall
entry/return pairing, exec stops and cleanup. The selected bubblewrap source
contains additional operations that this frozen scripted dispatcher deliberately
does not model. In particular:

| Source operation | Added development check |
| --- | --- |
| Launcher reasserts `PR_SET_NO_NEW_PRIVS` after startup guard installation | Require the selected launcher phase, inherited guard and NNP state, exact meaningful arguments and successful paired return. |
| Launcher and reaper restore dumpability | Check selected `PR_SET_DUMPABLE(1)` phases and return values. |
| Reaper drops bounding capabilities | Check bounded, ordered calls and phase separation. Exact selected capability-header loop closure remains open. |
| Launcher checks for existing children with `waitpid(..., WNOHANG)` | Check the prebirth wait route and its selected `ECHILD` result. |
| Reaper enters a second user namespace and tests that another is denied | Check the ordered successful transition and expected denial. |
| Setup creates selected directories, pivots, restores umask and zeroes capabilities | Check the modeled arguments, memory and paired results within their phases. |

The transition ledger also follows the two distinct eventfds, the child barrier
transfer and close, selected signalfd setup and L's terminal poll entry. L's poll,
R's wait4 entry and T's terminal exec stop remain held; restarting any of those
qualified development terminal states fails.

These are a **source-transition subset**. Networking setup remains explicitly
rejected: the complete selected libc `if_nametoindex` and netlink route has not
been qualified. A short authored capability-drop sequence does not certify the
selected build's complete `CAP_LAST_CAP` iteration.

## 2. Source and input custody

Preparation reconstructs the existing selected startup build and eleven input
payloads through the accepted data-only preparation/checking path. The current
legacy request, original startup report, exact payload roster and new source
inventory are bound into a separate development request. The checker repeats
the checks independently; it does not call the new preparer or import a fixture
generator.

Collection and replay share the pure transition/snapshot interpreters and the
observer module's safe packet reader. Separate replay reconstructs the saved
bytes in a fresh state; it is not a second independently developed implementation.

The original source archive remains:

`preservation/required_gate_idempotence_containment_entry_plan_v0/raw/bubblewrap_0.12.0.orig.tar.xz`

| Preserved object | Bytes | SHA-256 |
| --- | ---: | --- |
| Original source archive | 126,452 | `9760d007363e3abba7c747489910f9f82d9fca53ba3bd3282e396fa3c97a3314` |
| `bubblewrap-0.12.0/bubblewrap.c` | 113,001 | `3f17ee26057cae9d660801ca8d9ba84722f1bafdcd072d5151ee1c64eeeb15f4` |
| `bubblewrap-0.12.0/network.c` | 5,429 | `1cfe04fcc38d33d5197feb96fc503d3fd51d234fb9392699a00bf4780ed6e9f0` |

The additive [source selection](required_gate_idempotence_containment_entry_native_v0/reviewed_sources_v0.json)
does not rewrite the frozen old inventory. Archive decoding is bounded and checks
the selected member types and exact bytes. Reviewing `network.c` records a known
remaining obligation; it does not mark its full operation route accepted.

The selected upstream source is inspectable at
[bubblewrap.c](https://github.com/containers/bubblewrap/blob/2a76602a8c71f36c1527cf9fc3417d9149822e0c/bubblewrap.c)
and [network.c](https://github.com/containers/bubblewrap/blob/2a76602a8c71f36c1527cf9fc3417d9149822e0c/network.c).
The byte checks above, rather than a mutable branch name, select this review.

## 3. Raw snapshot relations

Each snapshot carries raw before/after proc stat and status, role, PID, starttime
and the consumed stop's outer sequence. The checker derives the owner, parent,
observer, current stop, last resume, syscall number and registers from replay.
It rejects a stale stop, replaced identity, resume between observations,
disagreement with the control stop's identity/credential fields, an unexpected
selection key, duplicate group or changed namespace/descriptor relation.

The `selection` in an authored event declares expected inputs. It cannot replace
replay-derived identity, a previous filter-entry witness or the source entry
object reconstructed from the helper snapshot. These declared selections are
explicit development inputs, not an assertion that an observer obtained them
from a real host.

| Snapshot kind | Relations reconstructed from raw bytes |
| --- | --- |
| `helper_fds` | Complete FD enumeration through EOF; exact roles 0–7; sealed selected input bytes, access/CLOEXEC/nonblocking flags, object identities and ownership. |
| `native_maps` | Six exact preserved backing objects; ELF load-to-map relationships; complete selected backing and kernel-mapping roster at the first clone-entry checkpoint. |
| `terminal_task` | Complete per-role FD roster; helper-to-terminal stdio identities; credential/filter state; selected proc cmdline and environment bytes. |
| `l_monitor` | Exact signalfd/eventfd objects, SIGCHLD mask and two-entry poll array at the consumed L poll stop. |
| `namespace_state` | Namespace directory and handle roster; namespace type/owner relations; final userns, UID/GID maps and `setgroups=deny`; equal final R/T relationships. |
| `readonly_view` | Exact five-path view, directory EOF, effective readonly mount flags, file modes/owners, copied and unlinked entry bytes, executable and root/cwd identities. |
| `filter_submission` | Raw `sock_fprog`, exact selected BPF, readable mappings, same-role entry/return continuity, successful return and increased filter count. |

R's raw `/proc/PID/environ` is treated as the kernel's initial-exec environment
range. It is not a readback of libc's subsequently modified environment vector.
T's successful exec supplies its own required `PWD=/empty` proc environment.

The complete development fixture needs thirteen distinct snapshot labels:
helper and native maps for L; terminal task for L/R/T; L monitor; readonly view
for T; namespace state for R/T; and separate filter entry/return snapshots for
R/T. A final joint checkpoint binds the **currently held** L/R/T stop sequences.
There must then be complete owned-task cleanup. Zero stdout and stderr are part
of this selected development result.

## 4. Total order, first failure and cleanup

The outer stream contains three closed event forms:

```json
{"seq":0,"t_ns":1000000000,"kind":"control","control":{}}
{"seq":1,"t_ns":1000000001,"kind":"snapshot","snapshot":{},"selection":{}}
{"seq":2,"t_ns":1000000002,"kind":"joint_checkpoint","stops":{"L":0,"R":0,"T":0}}
```

These examples show envelope shapes only; their empty bodies are not valid
observations. Inner control events retain the legacy raw event structure and
their own contiguous sequence. The checker binds inner and outer times and
maps consumed inner stops to the outer sequence before interpreting snapshots.

The first failed observation is retained. Further observation/resume cannot
repair it; cleanup still has a separate path. Rejected creation records retain
unresolved cleanup debt. Neither reused PID numbers nor a wait-drained receipt
recorded before removals can discharge a new creation obligation.

`development_checks_complete=true` requires the checked transition subset,
all required snapshot relations, the joint checkpoint, no first failure, and
complete cleanup. A preserved negative result remains negative when replayed.
Producer analysis is compared with fresh reconstruction, including after an
attacker recomputes outer file hashes.

## 5. Bounded observation and packet I/O

The observer component supplies an ownership ledger, immutable bounded journal,
fixed-response authored observation transport and create-only packet I/O. Its
private Linux transport implements read-only getters only. It has no launch,
attach, continue, mutation, signal or qualification operation, and it is not
connected to an available native acquisition route.

The ordinary `ObservationIO` constructor and all `collect_native` entry points
reject before argument inspection or observation side effects. An authored
transport takes a fixed queue of operation/argument/result records, never an
executable callback that could be relabeled as native observation.

| Limit | Value |
| --- | ---: |
| Attempts / retries | 1 / 0 |
| Tasks / births | 3 / 2 |
| Total outer events | 8,192 |
| Cleanup event reserve | 128 |
| Observation / cleanup windows | 30 s / 5 s |
| Capture bytes / members | 32 MiB / 2,048 |
| Cleanup bytes / record reserve | 256 KiB / 256 KiB |
| Individual raw read | 64 KiB |
| Memory at one held stop | 1 MiB |
| stdout / stderr caps | 64 KiB / 4 KiB |

Deadline checks surround returned operations. They do not interrupt a blocked
kernel call and do not establish the separately required native watchdog.
Replay checks the recorded monotonic sequence and budgets; authored timestamps
do not establish elapsed wall time of a physical acquisition.

Packet publication validates the fixed roster, safe nested paths and bounds,
writes a private staging tree, checks its bytes, then uses `RENAME_NOREPLACE`.
An existing output cannot be overwritten. Reads reject symlink ancestors,
symlink/hardlinked files, nonregular files, extra members, premature EOF, changed
file identities and replaced public paths. Empty output files are preserved.
The historical pinned input archives remain external repository prerequisites;
they do not become an unbounded sidecar for newly collected evidence.

## 6. Files and data-only commands

The implementation consists of seven Python tools, the new schema, policy and
source selection. Regression cases are appended to the already registered
`tests/test_required_gate_idempotence_containment_v0.py`; no test-manifest or
workflow topology change is required.

Prepare a fresh development request directory:

```sh
python3 tools/prepare_required_gate_idempotence_containment_entry_native_v0.py \
  --output-dir /tmp/b2-native-development-request
```

The command prints the required request SHA-256. A development harness may
provide its explicitly authored outer stream to the collector:

```sh
python3 tools/collect_required_gate_idempotence_containment_entry_native_v0.py \
  --mode authored-development \
  --request-dir /tmp/b2-native-development-request \
  --request-sha256 REQUEST_SHA256 \
  --events-file /tmp/authored-development-events.json \
  --events-sha256 EVENTS_FILE_SHA256 \
  --observer-pid AUTHORED_OBSERVER_PID \
  --output-dir /tmp/b2-native-development-capture
```

The separate checker reconstructs that packet in a fresh process:

```sh
python3 tools/check_required_gate_idempotence_containment_entry_native_v0.py \
  --request-dir /tmp/b2-native-development-request \
  --request-sha256 REQUEST_SHA256 \
  --capture-dir /tmp/b2-native-development-capture \
  --capture-sha256 CAPTURE_JSON_SHA256
```

The event-file route preserves the exact supplied bytes, including accepted
noncanonical whitespace, and checks their separately selected SHA-256. The
in-memory development API can instead generate a canonical stream from values.

The placeholders are output digests and an authored fixture identity, not live
process instructions. A checker exits 0 for verified authored development,
1 for a replayed refusal, and 2 for invalid inputs or an unavailable native
route. It does not require the offline replay machine to be the original host.

## 7. Remaining native obligations

The following work remains outside this increment:

1. Complete selected source/syscall closure, including networking and the
   selected capability header/iteration.
2. Fresh original distribution signature and explicit runtime policy admission.
3. Full same-observer, same-host qualification at original acquisition time.
4. Reviewed launch/control/cleanup transport and interruptible attempt watchdog.
5. Separate owner decision to execute the original native attempt.

The native qualification matrix has not been run. No original subject or helper
was started by this development change. The report retains
`native_collection_available=false`, `full_native_source_closure_reviewed=false`,
`native_retry_authorized=false`,
`full_host_qualification_completed=false`, `original_signature_admitted=false`,
`native_execution_observed=false`, `execution_authorized=false`,
`operator_application_count=0`, `model_call_count=0`, `b2_complete=false`,
`metric_pass=null` and `authority_effect=none`. Issue #2879 remains open.

Byte custody, schema validity, a verified authored relation, physical execution
and release authority remain separate stages.

## 8. Review corrections after the first implementation

Review of commit `98bd7bedbadf279fa15e15d32db737e0e652f30b` in
[PR #3098](https://github.com/HKati/pulse-release-gates-0.1/pull/3098) identified
three missing relations. Each reported counterexample was reproduced against
the reviewed code and is now covered by explicit rejection controls.

### One held stop, one consistent signalfd observation

`terminal_task:L` and `l_monitor:L` must agree on the signalfd descriptor and
the device/inode identity decoded from their verified raw `statx` observations.
The shared witness is recorded only after the first group passes snapshot
verification; a conflicting second group fails before entering coverage. The
witness also binds PID, starttime and held-stop sequence. Either snapshot order
is accepted when the observations agree.

### A shared barrier handoff

The state now links L's selected write and R's selected read through one private
handoff ledger, bound to the L/R clone relationship and inherited barrier FD.
A successful R read return requires an earlier validated resume of L's matching
write. A writer held at syscall entry cannot supply that witness.

L's observed write return is not required to precede R's read return. R may
enter and block in its read first, L may then resume its write, and R may return
before the observer sees L's return. Complete development replay still requires
both successful returns; failed or short writes cannot complete the handoff.
These are ordering checks on preserved authored controls, not authentication
of physical kernel execution.

### The observed effect of zero capset

For the selected PID-zero header and all-zero capability data, the matched raw
exit status must show canonical zero `CapEff`, `CapPrm` and `CapInh`. Memory
continuity and these three fields are checked before increasing `capset_count`.
The check applies to L and both R capset phases. Missing, nonzero or malformed
values fail at that exit, retaining the already completed call count.

### Source and schema agreement

The selected bubblewrap capability-drop source tolerates both `EPERM` and
`EINVAL`. The state already retained their distinct raw returns, `-1` and `-22`;
the capture schema now permits both alongside success `0`. Roundtrip controls
check that these source-tolerated results survive collection and independent
replay with their exact values preserved.

The review fixes leave the development origin, native execution closure and
remaining qualification requirements unchanged. Recomputing event/capture
hashes cannot turn any of the three rejected counterexamples into a verified
successful producer summary.
