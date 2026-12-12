# B2 containment entry: scripted task-control core v0

## Status and purpose

This unit implements the finite **scripted task-control and replay core** for
the original containment-entry workstream. It selects the preserved startup
helper, reconstructs the fixed input packet, interprets raw authored task events,
and preserves a separately replayable record with its exact event and output
bytes. The public native collection function is closed.

The implementation base is `baedbb32baa375f1dccd2bfea25ab69bbba04ca3`.
The [owner checkpoint](https://github.com/HKati/pulse-release-gates-0.1/issues/2879#issuecomment-7603904233)
accepts startup build
[`48668069644/1`](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/48668069644)
under its limited compile-only policy. The
[original ZIP attachment](https://github.com/HKati/pulse-release-gates-0.1/issues/2879#issuecomment-7604016843)
and the byte-identical [preserved archive](../../preservation/required_gate_idempotence_containment_entry_v0/startup_build_48668069644_1.zip)
supply the selected helper bytes for this development unit.

The historical [entry plan](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_ENTRY_PLAN_v0.md)
and [startup source contract](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_STARTUP_v0.md)
retain their original requirements. This core does not complete
`CONTAINMENT_ORIGINAL`, native guard qualification, selected-runtime execution,
worker integration, B2, or any release decision. A complete scripted control
record is not a completed native containment observation.

## Selected bytes and fresh reconstruction

The preparer accepts one fixed selection. It has no arbitrary executable,
command, helper, policy, source, host or native-backend parameter.

| Object | Size in bytes | SHA-256 |
| --- | ---: | --- |
| Original startup artifact ZIP | 1,480,287 | `aa770c3ea2422e1b10a04937b4f316106c0a52347f3604f6a2c29b6cda5af22d` |
| Startup build record | 350,632 | `f824ff423d93302da0d137599db2b0087447955ad69e0646189ce8cb309bffdc` |
| Each original startup report | 5,724 | `a2ddb134366914651e01f508187e02e3eb750e4569f6f00a514f0f478f6b7ac0` |
| Selected startup helper | 16,552 | `8685dea24697a628c244f6fe9e2a0c43e38c95edcf1209e1c6912c3d0091a90a` |
| NUL-separated argument bytes | 454 | `52757caea06d247ac1cf3433c06974bdecba7ecb069e8759f07a91465c882847` |
| Original launcher | 80,248 | `573236e5328ac2ebb08f59ae3a9805b4f8d12bdef14be8af4450d5463294985f` |
| Static entry | 9,568 | `7a21b2e4d60dc080149d9a919b604e39f6fb29be42d462e979b46d3c439b95ab` |
| Containment filter | 1,160 | `9f3570a87b1fde59299d69d242496cbd9d2f1b1631a40dbc5ed8e4976edfa6ab` |
| Startup task guard | 272 | `cc75cb083fb0f6b235eb429384dfb5aaffdd4653891eb2010cd0fd5b6939a51f` |

Preparation reconstructs the seven preserved startup build files in a private
temporary directory, with no executable permission, and runs the existing
data-only `verify_preservation()` verifier. The fresh accepted report must equal
both original reports byte for byte. A stored success flag or record-only check
cannot replace that reconstruction. The original source, compiler and helper
remain data throughout this operation.

The remaining native objects and the static entry are selected from the exact
original-input carrier already preserved by the repository. The fixed plan
supplies the argument tokens. The pinned containment-policy source is parsed as
data to derive its 145-instruction filter. The independent startup source checker
supplies the selected 34-instruction task-guard bytes.

The resulting payload roster contains exactly eleven files:

```text
arguments.bin
containment.bpf
entry.elf
helper.elf
native/bwrap
native/ld-linux-x86-64.so.2
native/libc.so.6
native/libcap.so.2
native/libpcre2-8.so.0
native/libselinux.so.1
task-guard.bpf
```

The request binds every payload and the 22 implementation/prerequisite source
files. It records the original build source and run identity separately from
those current implementation-file bindings. It does not relabel the old build
as a new run or claim that a source inventory authenticates execution.

This selection is static input reconstruction. Fresh original cryptographic
admission, executed-image relationships and current-host eligibility remain
pending. In particular, a selected native file in the packet is not an observed
mapping or a dynamically consumed dependency.

## Control and replay responsibilities

| Component | Responsibility |
| --- | --- |
| [Input core](../../tools/required_gate_idempotence_containment_entry_v0.py) | Reconstruct the selected bytes and request; publish/read a bounded fixed-roster packet. |
| [Preparation CLI](../../tools/prepare_required_gate_idempotence_containment_entry_v0.py) | Prepare and independently verify the request before publishing its new directory. |
| [Scripted collector](../../tools/collect_required_gate_idempotence_containment_entry_v0.py) | Snapshot authored event data, derive the control result, and preserve the original event encoding, outputs and bound record. |
| [Independent checker](../../tools/check_required_gate_idempotence_containment_entry_v0.py) | Reconstruct request inputs, interpret raw task/control evidence, start a fresh replay state, and reject inconsistent producer summaries. It never imports the new producer or preparer. |
| [Closed schema](../../schemas/required_gate_idempotence_containment_entry_v0.schema.json) | Separate request, capture and verification shapes and keep native/authority fields closed. |

The producer may use the checker's pure state machine while forming a control
record. Independent verification creates a new state machine and replays the
preserved original data. Agreement with a producer verdict is checked only after
the verdict has been reconstructed; the verdict itself supplies no proof.

Authored raw stat/status, register, syscall-info, event-message and control-memory
bytes drive the L/R/T role joins, paired syscall interpretation, guard/filter
submissions, selected exec boundaries and cleanup accounting. A producer field
such as "filter installed" or "cleanup complete" cannot stand in for these
relations.

The two source-selected creation shapes remain distinct:

- L creates R with syscall 56, flags `0x7e020011` and a zero child stack.
  The selected raw-clone source does not define all trailing registers; the
  checker must not require every ignored register to be zero.
- R creates T with syscall 56, flags `0x01200011`, zero stack and parent-TID
  arguments, a nonzero dynamically checked child-TID location, and zero TLS.

The parent FORK notification and newborn stop can arrive in either order. The
state machine joins the event-message PID to the consumed child stop before
permitting the next relevant continuation. It rejects role reuse, extra births,
changed identities and unsupported control operations.

R and T require separate containment-filter submissions. T remains stopped while
R reaches its selected wait4 control point. T's selected static-entry exec stop
must identify the exact ELF and its initial entry instruction. The terminal T
cannot be resumed. These are control-protocol checks over authored data; they
are not observations that the real helper or launcher executed.

## Explicitly incomplete observation obligations

The original plan also requires full same-host qualification, original input
admission, startup descriptor/seal/parent observations, fresh native mapping and
backing-file admission, final namespace relationships, read-only view/mount
reconstruction, complete descriptor identities and a qualified L monitor park.
This task-control core does not establish those relations.

The source-selected L monitor eventually uses a two-entry poll array and relies
on L releasing R's inherited eventfd barrier. Authored controls include plausible
barrier progress, but descriptor numbers or a poll syscall alone do not prove
the required eventfd/signalfd object identities or lifetime relationships.
`l_monitor_park_qualified` and `full_joint_terminal_qualified` remain false.

The same is true of namespace, mount, descriptor and native-mapping qualification.
Those flags remain false even when every implemented control check succeeds.
This distinction prevents a partial controller from becoming an apparent
implementation of the plan's complete fourteen-case acceptance matrix.

## Bounds, failure and preservation

The core retains one attempt, no retries, three admitted roles and two admitted
births. It permits at most 8,192 events, reserving 128 for cleanup, with a
30-second observation interval and a separate 5-second cleanup interval in
the authored event timestamps. These are replay checks, not a native watchdog.
The selected stdout/stderr bounds are 65,536/4,096 bytes; a control-memory read
is at most 64 KiB and aggregate memory per stop at most 1 MiB. The complete
capture is bounded by 32 MiB.

The result retains the first failing event and cleanup failures separately.
Cleanup accounting in incomplete role graphs covers only identities actually
acquired; an observed but unacquired child keeps cleanup incomplete.
Initial spawn events create this obligation before event-shape or executable,
task and pidfd admission. Rejected spawns receive no owned role. Invalid or
already-owned spawn PIDs retain an unresolved obligation, so removing an
earlier task cannot discharge an ambiguous second spawn.
Final accounting uses owned terminal states, pidfd hangup and a global drained
wait ledger. A fixed count of three waits, a readable pidfd or an isolated ESRCH
does not establish complete removal.

The collector preserves four files: `record.json`, `events.json`, `stdout.bin`
and `stderr.bin`. The record binds the exact other files and request. Its
analysis is independently reconstructed on replay. The collection CLI preserves
the caller-selected original event-file encoding rather than substituting a
canonical re-encoding for those source bytes.

Publication is create-only. Packet names are fixed before any output directory
is created. Files and directories are opened without following symlinks, file
hardlinks are rejected on read, and publication rechecks both the public output
path and exact file roster/bytes. A displaced or replaced directory is not
reported as a successful publication. Failed publication may leave an owned
partial directory; it never replaces or removes someone else's replacement.

Malformed or unselected inputs can fail before a capture directory is created.
An incomplete control result is a diagnostic record, not an accepted observation.
The implementation neither starts cleanup syscalls nor signals real processes:
cleanup operations here are authored input data interpreted by the state machine.

## Local data-only procedure

Create a new request packet from the selected preserved inputs:

```sh
python -B tools/prepare_required_gate_idempotence_containment_entry_v0.py \
  --out /tmp/containment-entry-request-v0
```

The command prints the exact request digest. Separately select the digest of an
authored event file and the intended authored observer PID, then collect it:

```sh
python -B tools/collect_required_gate_idempotence_containment_entry_v0.py \
  --request-packet /tmp/containment-entry-request-v0 \
  --expected-request-sha256 SELECTED_REQUEST_SHA256 \
  --events authored-events.json \
  --expected-events-sha256 SELECTED_EVENTS_SHA256 \
  --observer-pid AUTHORED_OBSERVER_PID \
  --out /tmp/containment-entry-control-v0
```

The uppercase values are explicit selections, not literal working values or
authorization to run the helper. The regression fixtures author event data in
memory using the actual selected payloads. They do not execute those payloads.
Replay uses the independent checker with the request, eleven payload files,
record, event stream, stdout/stderr and their selected record/request digests.

```sh
python -B tools/check_required_gate_idempotence_containment_entry_v0.py \
  --request /tmp/containment-entry-request-v0/request.json \
  --payloads-dir /tmp/containment-entry-request-v0/payloads \
  --record /tmp/containment-entry-control-v0/record.json \
  --events /tmp/containment-entry-control-v0/events.json \
  --stdout /tmp/containment-entry-control-v0/stdout.bin \
  --stderr /tmp/containment-entry-control-v0/stderr.bin \
  --expected-record-sha256 SELECTED_RECORD_SHA256 \
  --expected-request-sha256 SELECTED_REQUEST_SHA256 \
  --out /tmp/containment-entry-verification-v0.json
```

An empty stdout or stderr is a valid stream, including when either or both
files are explicitly supplied to the collection CLI. Both collection and
checker CLIs use the empty-aware stream reader. The reader retains bounded
reads, no-follow path traversal, regular-file and single-link checks, and fresh
public-path identity verification. Request, record, event and payload files
retain their nonempty requirements.

## Development validation

The focused registered-module selection passed **195 tests**: 191 new controls
and four existing preservation/registration checks. The new cases cover valid
notification orders, raw-evidence contradictions, ABI-sensitive clone/wait and
filter details, incomplete cleanup, deadline handling, publication races and
both CLIs' empty-output and unsafe-output-input behavior. The 25 review
regressions additionally cover rejected initial spawns, malformed or reused
spawn identities, retained first failures and rejection of forged successful
cleanup summaries.

Preparation and collection completed through their Python CLIs using selected
payloads and an authored event stream. Two fresh checker CLI processes returned
success and byte-identical reports, including valid zero-byte stdout/stderr.
The original noncanonical event-file encoding was preserved exactly. This is
data-only development validation; it does not report a full CI run or selected
helper, compiler, launcher or runtime execution.

The new tests are appended to the already registered containment test module.
Its complete historical prefix, both CI test manifests and the selected frozen
prerequisite sources retain their original bytes.

## Progress and next boundary

The implemented result is a bounded, independently replayable **scripted
task-control record** using the accepted startup-helper bytes. The next native
adapter must add the missing original-admission, observer, host, mapping,
descriptor and final-view observations and satisfy the complete original plan.
It must not silently promote these authored controls into native evidence or
enable execution merely by changing an origin string.

Keep [#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879) open.
Native retry, actual containment and B2 remain unaccepted; `metric_pass=null`
and `authority_effect=none`. B3's synthetic calculation remains a separate
implemented component, while the actual acquisition, B4/B5 and later resource
and release-authority decisions retain their own acceptance objects.


## Additive native-entry development work

The [native-entry development core](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_ENTRY_NATIVE_v0.md)
adds a separate authored source-transition subset, raw snapshot interpretation
and bounded packet replay. It leaves this scripted profile and its implementation
unchanged. Complete native source/host qualification and original acquisition
remain open; the new development result cannot promote a scripted record to
native evidence or release authority.
