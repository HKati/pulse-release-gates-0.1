# B2 native-entry development core v0

**Status:** implemented data-only development components; original native
collection remains closed. **Issue:** #2879. **Initial development baseline:**
`45475bfe027c6d5bd9e9bd89fea18559401ea1a8` after PR #3096.

The selected capability-iteration increment is based on
`311ef8f50521c49e094790298ea82c6e97c8bb05` after PR #3098. It adds a mandatory
exact-binary/argument witness and complete attempted iterations; its recorded
build metadata does not authenticate compiler dependency consumption.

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

[Section 10](#10-strict-authored-loopback-replay) adds a separate authored loopback profile.
Sections 1–9 describe the base profile, which still rejects network setup.

## 1. Why this increment is needed

The accepted scripted core checks task ownership, birth joins, raw syscall
entry/return pairing, exec stops and cleanup. The selected bubblewrap source
contains additional operations that this frozen scripted dispatcher deliberately
does not model. In particular:

| Source operation | Added development check |
| --- | --- |
| Launcher reasserts `PR_SET_NO_NEW_PRIVS` after startup guard installation | Require the selected launcher phase, inherited guard and NNP state, exact meaningful arguments and successful paired return. |
| Launcher and reaper restore dumpability | Check selected `PR_SET_DUMPABLE(1)` phases and return values. |
| Reaper drops bounding capabilities | Require two complete ordered passes over capabilities 0–40, bound to the exact selected ELF and argument route, with paired raw capability checks. |
| Launcher checks for existing children with `waitpid(..., WNOHANG)` | Check the prebirth wait route and its selected `ECHILD` result. |
| Reaper enters a second user namespace and tests that another is denied | Check the ordered successful transition and expected denial. |
| Setup creates selected directories, pivots, restores umask and zeroes capabilities | Check the modeled arguments, memory and paired results within their phases. |

The transition ledger also follows the two distinct eventfds, the child barrier
transfer and close, selected signalfd setup and L's terminal poll entry. L's poll,
R's wait4 entry and T's terminal exec stop remain held; restarting any of those
qualified development terminal states fails.

These are a **source-transition subset**. Networking setup remains explicitly
rejected: the complete selected libc `if_nametoindex` and netlink route has not
been qualified. Each selected capability pass now requires all 41 paired calls;
short prefixes cannot complete it. The selected ELF fixes the loop bound, and
the retained header agrees with that bound. Authenticated build dependencies,
compiler header consumption and full source/binary equivalence remain unproved.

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

The implementation consists of eight Python modules, the schema, policy and
source selections. The capability verifier adds three exact preserved inputs:
the recorded buildinfo, selected header package and extracted header. It also
reuses the existing original-input ZIP and bubblewrap source archive.

Native fixtures now supply both complete capability passes and consistent
paired credential observations. New regression cases are appended to the
already registered `tests/test_required_gate_idempotence_containment_v0.py`.
The preceding legacy scripted test section is unchanged; no test-manifest or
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

1. Complete the remaining selected source/syscall closure, including the
   selected glibc networking route, and authenticate build dependencies where
   such a provenance claim is required. The selected capability loop's finite
   binary/argument relation is now checked separately as described below.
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

## 9. Selected capability-iteration evidence

### The selected bound and its evidence

The [capability selection](required_gate_idempotence_containment_entry_native_v0/capability_selection_v0.json)
records one fixed source and binary review. The
[data-only verifier](../../tools/required_gate_idempotence_containment_entry_capability_v0.py)
reconstructs the following joins from exact bytes:

1. The preserved bubblewrap buildinfo names the same package version and
   SHA-256 as the bubblewrap package inside the original-input archive.
2. The package's `usr/bin/bwrap` equals the archive's selected `native/bwrap`
   and the freshly prepared payload, byte for byte.
3. The buildinfo declares `linux-libc-dev (= 6.12.94-1)`. The preserved header
   package has that exact package identity, and its capability header equals
   the separately retained header.
4. The header defines `CAP_LAST_CAP` through `CAP_CHECKPOINT_RESTORE` as 40.
   The exact selected ELF contains the reviewed loop and wrapper in its
   executable `PT_LOAD` segment. Its increment-and-compare route ends at 41.
   The verifier checks the selected function spans, wrapper/caller relations
   and the call's `prctl` PLT/GOT relocation.
5. The complete selected `arguments.bin` supplies `--cap-drop ALL` and no
   capability-add route. The binary loop bound is interpreted under that
   independently checked source-route selection.

The reviewed machine-code spans are the 350-byte loop at virtual address and
file offset `0x5680`, and the 19-byte wrapper at `0x5e00`. These are a finite
selected-byte witness, not a general machine-code verifier. The selection
records their exact digests and the relevant call-site addresses.

| Preserved object | Bytes | SHA-256 |
| --- | ---: | --- |
| Bubblewrap buildinfo | 7,988 | `0253bcb9174aa8ad3531bf65c826b27ad45b5e2e4358cd7825df4eaae3e95a61` |
| `linux-libc-dev_6.12.94-1_all.deb` | 2,847,668 | `6183985d8fa4b97d277e8b55b10ad247bd98bc23aa8b531c1f79f05bfbf50997` |
| Selected `linux/capability.h` | 13,523 | `52ba398e069d5d0188434361ceaf3915256a01df205d331d23ea3536cd464ccd` |
| Selected bubblewrap package, already preserved | 56,876 | `70aca4fa8daeacb677ec00e8063eb586f08ae3d94b1f11e684370b5524c43431` |
| Selected bubblewrap ELF, already preserved | 80,248 | `573236e5328ac2ebb08f59ae3a9805b4f8d12bdef14be8af4450d5463294985f` |
| Selected arguments, reconstructed by the legacy preparer | 454 | `52757caea06d247ac1cf3433c06974bdecba7ecb069e8759f07a91465c882847` |

The retained inputs are available under
[`preservation/required_gate_idempotence_containment_entry_native_v0/capability_selection_v0/`](../../preservation/required_gate_idempotence_containment_entry_native_v0/capability_selection_v0/).
The selection also records the original
[buildinfo URL](https://buildinfos.debian.net/buildinfo-pool/b/bubblewrap/bubblewrap_0.12.0-1~deb13u1_amd64.buildinfo)
and [header-package snapshot URL](https://snapshot.debian.org/file/3ce41db3e9e4c73adc415c26ce4325b66f67586d).
Replay uses the preserved bytes and makes no network request.

### Two complete attempted passes

R must supply exactly one matched entry/resume/return for each capability from
0 through 40 in each of two passes. The first pass completes before the
modeled root-filesystem setup operations. The second completes after the
successful second-userns transition and before the additional-userns denial
probe. Another syscall cannot split a live capability-drop pass. Missing,
duplicated, reordered or extra members cannot satisfy either boundary.

The kernel's
[`cap_prctl_drop` implementation](https://github.com/torvalds/linux/blob/c1481c94e74c955e0448ddf46b8615a44d840c1e/security/commoncap.c)
supplies the reviewed operation-local capability relation. Each selected entry
and return carries canonical raw `CapEff`, `CapPrm`, `CapInh`, `CapAmb` and
`CapBnd`. Effective capabilities must be a subset of permitted capabilities.
Ambient capabilities must belong to both the permitted and inheritable sets,
as specified by the [Linux capability contract](https://man7.org/linux/man-pages/man7/capabilities.7.html).

For a successful return, entry `CapEff` must contain `CAP_SETPCAP` (bit 8), and:

```text
exit CapBnd = entry CapBnd & ~(1 << selected_capability)
exit CapEff/CapPrm/CapInh/CapAmb = their entry values
```

An already-clear bounding bit may be successfully dropped. Dropping bounding
bit 8 does not itself clear effective bit 8. The source-tolerated raw results
`-1` (`EPERM`) and `-22` (`EINVAL`) retain all five capability sets unchanged.
The verifier does not infer a missing effective bit from `EPERM`, because
another policy may deny an otherwise capable caller.

The next entry in the same pass must agree with the previous verified exit.
Thus a self-consistent entry/return pair cannot silently regain a previously
dropped bit or change the other sets between calls. A private witness enforces
this relation without turning an authored status into a physical observation.

The ledger advances only after the selected return and these relations pass.
The report field `selected_capability_iterations_complete` describes the two
observed attempted iterations. It can remain true for a completed iteration
prefix whose later terminal state or cleanup is incomplete. In particular,
tolerated failures do not establish that the bounding set is empty. The full
development completion condition separately requires terminal snapshots,
the joint checkpoint and cleanup.

### Mandatory request binding and retained limits

Preparation and independent request verification both reconstruct the
capability witness in `reviewed_inputs.capability_iteration`. The source
inventory contains the new verifier and selection document, for twelve
entries in total. The original eleven payloads and request-packet roster
remain the same. A changed witness, source inventory or evidence byte cannot
be admitted by recomputing the request or capture digest.

The strengthened development profile has changed implementation and policy
bindings. Earlier requests remain records of their selected source revision;
they do not replay as current requests under the changed source inventory.
The five legacy scripted implementation/schema files remain unchanged.

The buildinfo signature is preserved but has not been authenticated. The
declared header dependency does not prove which header the compiler consumed.
The binary-only report therefore names its count
`calls_per_pass_if_requested_words_zero`; the full report joins the exact
selected argument route without claiming a runtime bitmap readback.

These flags remain false:

```text
signature_verified
authenticated_build_dependency_closure
compiler_header_consumption_verified
source_binary_equivalence_verified
native_execution_observed
runtime_requested_capabilities_observed
```

The full native source/syscall route, original signature and policy admission,
same-host qualification, transport/watchdog and owner-authorized native attempt
remain outstanding. All original development and authority limits in section 7
continue to apply.

## 10. Strict authored loopback replay

The companion [checker](../../tools/check_required_gate_idempotence_containment_entry_loopback_v0.py)
replays `linux_x86_64_authored_containment_entry_loopback_v0`. Its input is a
constructed event stream with empty stdout and stderr. It never opens a
socket, starts a subject or requests a native attempt. The original entry
reader keeps its fixed interpreter. The companion requires the added stops
in the same ordered stream as the original observations.

### Source selection

The [source check](../../tools/required_gate_idempotence_containment_entry_loopback_sources_v0.py)
requires the exact launch arguments with one `--unshare-net`. It rechecks the
preserved bubblewrap 0.12.0 original and Debian archives, the three parts of the
glibc 2.41 original, their joined bytes and the Debian glibc archive. It checks
the patch scope and binds three bubblewrap and seventeen glibc source members.
The canonical `source_route` SHA-256 is
`582f8e1ac0bc59d4f69e7527a8e3c3ad2041acfb950b8ce6c73f2b443ec3f701`.

The selected branch succeeds on the first `AF_UNIX` lookup socket. Source
checks cover the launcher order, the loopback helper, the selected libc
calls and their Linux x86-64 syscall numbers. This narrow branch leaves
fallbacks, retries, build provenance and full source-to-binary equivalence open.

### Ordered observations

The [interpreter](../../tools/required_gate_idempotence_containment_entry_loopback_v0.py)
anchors role R at the last return of the first 41-call capability pass.
Both namespace PID lists, all four UIDs and GIDs and all five capability
sets must agree at the following 30 stops and at the initial `umask` entry.
The inner PID is 1. L and T retain their base transition rules.

| Pairs | Required observations |
| --- | --- |
| 1–4 | `getpid`, open the lookup socket, obtain a positive index for `lo` with `SIOCGIFINDEX`, close the descriptor. |
| 5–6 | Reuse that descriptor number for `NETLINK_ROUTE` and bind it to the inner PID without multicast groups. |
| 7–10 | `getpid`, send `RTM_NEWADDR` for `127.0.0.1/8`, receive the acknowledgement, check `getpid`. |
| 11–14 | `getpid`, send `RTM_NEWLINK` with `IFF_UP`, receive the acknowledgement, check `getpid`. |
| 15 | Close the route socket successfully. The next R syscall must be the initial `umask`. |

The checker derives both requests from the observed index, uses sequence
numbers 0 and 1 and requires the kernel destination. Each reply must be a
single 36-byte capped `NLMSG_ERROR` with zero error and the corresponding
echoed header. A short send, changed buffer, alternate destination, duplicate
pair or malformed acknowledgement prevents completion. The existing snapshot
joins, joint L/R/T checkpoint, first failure and cleanup rules still apply.

### Reproduce the offline controls

From the repository root with the test dependencies installed, run

```sh
python3 -B -m pytest -q tests/test_required_gate_idempotence_containment_v0.py -k entry_native_loopback
```

For an independently selected authored stream, use the base preparer in
section 6 to create a fresh request. The original twelve-entry source roster
includes the shared checker, whose implementation bytes changed. Old requests
remain tied to their old revision. The companion also binds its own checker,
the source reader, the interpreter and the entry plan reader in `selection.json`.

The Bash example assumes a fresh external output directory `OUT` containing
`request/`, an authored input file `EVENTS` and the expected observer PID.
Select the SHA-256 values outside the packet at each stage. Preserve the
selection before recording and the original record digest before verification.

```bash
checker=tools/check_required_gate_idempotence_containment_entry_loopback_v0.py
args=(--request-dir "$OUT/request" --request-sha256 "$REQUEST_SHA256" --observer-pid "$OBSERVER_PID")
python3 -I -B "$checker" select "${args[@]}" > "$OUT/selection.json"
# Pin SELECTION_SHA256 from this output and EVENTS_SHA256 from the original stream.
args+=(--selection-sha256 "$SELECTION_SHA256" --events-sha256 "$EVENTS_SHA256" --packet-dir "$OUT/packet")
python3 -I -B "$checker" record "${args[@]}" --events-file "$EVENTS" > "$OUT/record.json"
# Pin RECORD_SHA256 from the original record before replay.
python3 -I -B "$checker" verify "${args[@]}" --record-sha256 "$RECORD_SHA256" > "$OUT/replayed.json"
cmp "$OUT/record.json" "$OUT/replayed.json"
```

The packet contains exactly `selection.json`, `events.json` and `record.json`.
Verification rebuilds all three with the same replay implementation and
compares their bytes. For `record` and `verify`, exit 0 means the selected
authored control completed, 1 means a replayed incomplete control and 2 means
invalid inputs or bindings.

`loopback.complete_prefix` describes only the fifteen pairs. A later failure
can keep this flag true while `selected_development_complete` is false.
The inherited `selected_network_setup_source_closure` obligation remains open
for the full native route. All section 7 limits remain in force, including
`native_execution_observed=false`, `b2_complete=false`, `metric_pass=null` and
`authority_effect=none`. [Issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879)
remains open.

## 11. Watchdog for offline loopback replay

The [supervisor](../../tools/check_required_gate_idempotence_containment_entry_watchdog_v0.py)
runs one [fixed Python worker](../../tools/required_gate_idempotence_containment_entry_watchdog_v0.py)
on the authored section 10 packet. It measures the worker's elapsed time with
the parent process's monotonic clock. The timestamps in the input events
belong to the authored stream and cannot extend this deadline. The original
request, selection, events and record keep their external SHA-256 bindings.

### What the supervisor checks

1. Bind both additional source files, the four input digests, the authored
   observer PID and the fixed limits. Start the isolated reader with
   `sys.executable -I -B`. The reader checks the selection and validates the
   packet, request, sources and event schema before the first progress frame.
2. Emit one acknowledgement after each outer event returns to the iterator.
   The count includes rejected events and subsequent cleanup controls. Preserve
   the first observed control failure with its outer index. Record the final
   analysis failure separately, including failures discovered at end of input.
3. Within the same attempt, call the original loopback verifier on the packet
   and compare the complete analysis, loopback observations and original record
   bytes. Only the original `selected_development_complete` result permits a
   positive terminal frame. Check the additional source bindings again.
4. Require the exact positive frame sequence, both pipe EOFs, a worker exit
   observed before the deadline, a collected zero exit status, empty stderr
   and complete cleanup. A terminal frame alone cannot complete the replay.

The parent polls the two nonblocking pipes and the direct child's Linux pidfd.
The 30 s budget starts immediately before process creation. It includes both
checks. A stall, read error, overflow or interruption closes the attempt.
The parent targets only its child and allows 5 s for cleanup with nonblocking
`waitpid`. If opening the pidfd fails, it aborts and requests termination
through the direct child handle. The observer PID in the packet is data only.
The supervisor never signals an identifier taken from the packet.

There is one attempt and no automatic retry. A blocked process creation call
can only be checked when it returns. Supervisor startup, source selection in
the parent and journal publication are outside the worker timeout. The
supervisor cannot guarantee immediate termination of an uninterruptible task.
A signal error, missed reap or expired cleanup window keeps the result
incomplete. The CLI defers SIGINT and SIGTERM during supervision to allow
cleanup. A forced parent exit or failed publication can leave no receipt.

### Preserved journal and verification

The create-only output directory has exactly three files.

| File | Meaning |
| --- | --- |
| `progress.bin` | Up to 64 KiB of the received stdout prefix. Only complete, ordered frames count. |
| `stderr.bin` | Up to 4 KiB of diagnostics. Any stderr precludes success. |
| `receipt.json` | Canonical selection, stream bindings, progress, first failure, stop reason, exit status, elapsed times, cleanup errors and scope. |

The journal binds the two readers and the original selection without changing
the section 10 packet. Preserve its receipt digest externally. Verification
recomputes the receipt from the bounded streams and recorded process facts.
For a positive receipt it also requires a fresh supervised replay with the
same progress bytes and a successful outcome. The fresh elapsed times can
differ. The returned bytes are the original receipt. Verification cannot
authenticate historical timing or process facts independently of the external
receipt pin. For an incomplete receipt it checks the saved journal only,
preserves the negative outcome and does not reopen or retry the input packet.

Use Linux with pidfd support and the repository test dependencies installed in
the selected Python environment. Continue from section 10 with the same Bash
`args` array, external digests and a fresh journal path.

```bash
watch=tools/check_required_gate_idempotence_containment_entry_watchdog_v0.py
inputs=("${args[@]}" --record-sha256 "$RECORD_SHA256" --output-dir "$OUT/journal")
python3 -I -B "$watch" record "${inputs[@]}" > "$OUT/watchdog.json"
# Retain the SHA-256 of watchdog.json outside the journal as RECEIPT_SHA256.
python3 -I -B "$watch" verify "${inputs[@]}" --receipt-sha256 "$RECEIPT_SHA256" > "$OUT/verified.json"
cmp "$OUT/watchdog.json" "$OUT/verified.json"
```

Exit 0 requires a complete offline replay. Exit 1 preserves an incomplete
outcome. Exit 2 indicates a worker input error or a rejected command, binding,
packet or receipt. A missing receipt is never a successful result.

Run the regression cases with

```sh
python3 -B -m pytest -q tests/test_required_gate_idempotence_containment_v0.py -k entry_native_watchdog
```

This checks supervision of the offline reader only. It does not qualify the
native acquisition watchdog or cleanup of L, R and T. No sanitizer application
is performed. The 12 paired idempotence checks and their applicability to
`psf_idempotence_ok` remain open under
[issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879).
The boundary retains `native_watchdog_qualified=false`, `native_cleanup_verified=false`,
`execution_authorized=false`, `b2_complete=false`, `metric_pass=null` and
`authority_effect=none`.

## 12. Offline admission of original entry inputs

The [entry input checker](../../tools/check_required_gate_idempotence_containment_entry_admission_v0.py)
answers one question from section 7. Can a reviewer reconstruct the selected
distribution and source-build evidence from the original bytes and match
those bytes to this exact development request?

### What is checked

1. Reconstruct the complete section 6 request, including the recorded
   compile-only startup helper. Compare all 14 files and check the loopback
   source witness against the supplied arguments. Recheck the entry plan
   from its source inventory and 14 fixed inputs.
2. Reopen the original [launcher distribution](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_LAUNCHER_DISTRIBUTION_v0.md)
   archive. Check the 111 inputs and 43 historical source files, rerun the
   Debian signature verifier and reconstruct the distribution report.
   The signed Release, package index, package and extracted bubblewrap
   must agree. Compare the launcher, dynamic loader, libc, libcap,
   libpcre2-8 and libselinux byte for byte with the request. Both preserved
   static entry builds must also match `entry.elf`.
3. Recheck the [selected glibc rebuild evidence](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_LOADER_REBUILD_ACCEPTANCE_v0.md)
   for `libc6` and `libc6-dbg` under the exact policy selected by the caller.
   Its trust assumptions and scope carry over. Supplying a policy digest
   does not establish owner adoption or authenticate the entire build.

The verifier runs now at the historical evaluation time
`1794787200` (2026-11-16 00:00 UTC). A positive
`distribution_signature_freshly_verified` records this repeat check.
Current repository freshness and admission of a runtime for a new native
attempt remain open. The plan retains its design-only report. The native
boundary retains `original_signature_admitted=false` for original execution.

### Record and verify

Use a trusted checkout on Linux with the exact GPG executable selected by
the archived distribution policy and the OpenSSL Ed25519 verifier required
by the rebuild checker. A missing or mismatched verifier must stop the
check. The portable tests use a scripted signature fixture and cannot
supply an admission receipt for an actual request.

Continue from section 6. Set `REQUEST_DIR` to the prepared request directory,
`REQUEST_SHA256` to its separately retained request digest and `OUT` to a
fresh directory outside the request. Review both policy digests below before
selecting them. Keep the selection and receipt digests outside the packet.
Use a trusted, stable checkout and private directories throughout.

```bash
set -euo pipefail
checker=tools/check_required_gate_idempotence_containment_entry_admission_v0.py
inputs=(--request-dir "$REQUEST_DIR" --request-sha256 "$REQUEST_SHA256"
  --distribution-policy-sha256 a42134bbe9cc26a0ce5d41a37004342962aed5493d630a7a1994bd02f07bd997
  --accepted-policy-sha256 1b1e4f414ffa7e56a8494f8a6d6051594c800cae978fa90585c4a02041bed953)
python3 -I -B "$checker" select "${inputs[@]}" > "$OUT/selection.json"
# Review the selection and retain its SHA-256 separately as SELECTION_SHA256.
inputs+=(--selection-sha256 "$SELECTION_SHA256" --output-dir "$OUT/packet")
python3 -I -B "$checker" record "${inputs[@]}" > "$OUT/receipt.json"
# Retain the SHA-256 of receipt.json separately as RECEIPT_SHA256.
python3 -I -B "$checker" verify "${inputs[@]}" --receipt-sha256 "$RECEIPT_SHA256" > "$OUT/verified.json"
cmp "$OUT/receipt.json" "$OUT/verified.json"
```

`select` binds the request, policies and source files without issuing a verdict.
`record` checks the originals and creates a new packet of at most 256 KiB
containing exactly `selection.json`, `plan.json`, `distribution.json`,
`rebuild.json` and `receipt.json`. Both checks require disjoint request and
packet paths. `verify` checks the external receipt digest, repeats the
original checks and compares all stable facts. It validates the allowed
process diagnostics separately. A successful verification returns the
original receipt bytes. Process IDs and timing can vary between recordings.
The receipt cannot independently authenticate a past verification process.
Exit 2 indicates rejected inputs or a failed check. Require exit 0 and
the expected output for each command.

The offline replay watchdog in section 11 supervises the authored reader
only. This input check starts no native subject, helper or selected Python.
The remaining source review, runtime decision, same-host qualification,
launch and cleanup controls, owner decision and 12 paired sanitizer checks
remain open under [issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879).
The receipt retains `execution_authorized=false`, `b2_complete=false`,
`metric_pass=null` and `authority_effect=none`.

Run the focused tests with

```sh
python3 -B -m pytest -q tests/test_required_gate_idempotence_containment_v0.py -k entry_native_admission
```

## 13. Namespace identity across the complete trace

The base and loopback development readers now follow each single-threaded
task from its first identity sample through its last held stop. They also
check any recorded adoption during cleanup. The input is an authored trace.
This check does not create namespaces, launch the subject or qualify a host.

### Why independent samples are insufficient

Consider a trace in which the reaper R has inner PID 1 and the target T
has inner PID 2 at birth. A coordinated edit can replace T's inner PID
with 1 at the terminal exec stop and in every snapshot of that stop.
Those final samples agree with one another. They contradict T's birth and
assign R's PID to T. Similarly, changing both roles' map selections and
raw maps can preserve agreement between R and T while contradicting the
launcher's credentials.

The [transition checker](../../tools/required_gate_idempotence_containment_entry_native_state_v0.py)
binds the following facts before accepting later observations.

| Role | Required PID vector in the selected observer view |
| --- | --- |
| L, the launcher and external monitor | L's outer PID only |
| R, the reaper | R's outer PID followed by 1 |
| T, the target | T's outer PID followed by its own positive inner PID distinct from 1 |

The first sample binds role, parent, start time and PID vector. Either birth
notification may arrive first. A pending sample grants no ownership. The
existing birth, clone-return and child-TID checks still apply. The selected
single-threaded profile requires matching `NSpid` and `NStgid`. The authored
pidfd record may supply just the outer PID or the complete matching vector.
Adoption permits the checked parent change while preserving the task's
identity and observer-visible credentials.

The selected arguments contain no UID or GID override and no devpts request.
Each of the four observer-visible UID values must equal the initial nonzero
launcher UID. The corresponding rule applies separately to the GID.
The two numbers may differ. This rule leaves the selected capability
transitions to their existing checks.

### Terminal namespace relationships

The [complete replay checker](../../tools/check_required_gate_idempotence_containment_entry_native_v0.py)
joins both snapshot status samples to the consumed stop, including the thread
group vector. At the joint checkpoint the namespace snapshots must refer to
the same held stops as the terminal task snapshots for R and T.

- Both final maps must consist of one identity mapping of length one for
  the corresponding launcher ID. The existing `setgroups=deny` check remains.
- The selected new namespaces have the first user namespace as their owner.
  This includes the second, final user namespace. The optional time entries
  occur together and retain the declared host owner.
- The selected namespace and owner handles must have regular-file mode.
  The namespace objects use one device. Distinct namespace types cannot
  share an inode there. The PID and PID-for-children handles still agree.
- The two roles must still agree on the complete checked namespace report.
  Matching selections alone cannot satisfy these relations.

The checks use the recorded handles, maps and declared host and first-user
identities. They establish consistency within the authored trace. Physical
namespace ownership, actual host support and live observation still require
separate evidence. The checks grant no execution or release authority.
The twelve paired applications remain open under
[issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879).

### Reproduction and compatibility

The request binds the source bytes of both changed readers. Prepare a fresh
development request as in section 6 and derive new selections for sections
10–12. Preserve historical packets and their original source pins.
The scripted core, standalone snapshot format and stored input archives
are unchanged. The watchdog retains the first inconsistent event on replay.

Run the focused regressions with

```sh
python3 -B -m pytest -q tests/test_required_gate_idempotence_containment_v0.py -k entry_native_lineage
```

## 14. Source and ABI checks for loopback replay

The [source reader](../../tools/required_gate_idempotence_containment_entry_loopback_sources_v0.py) now checks the selected
bubblewrap 0.12.0 and glibc 2.41 success path against the
[replay interpreter](../../tools/required_gate_idempotence_containment_entry_loopback_v0.py). This applies to
the authored Linux x86-64 loopback profile in section 10. The base profile
continues to reject network setup.

### From the original sources to the recorded calls

The [contract reader](../../tools/required_gate_idempotence_containment_entry_loopback_contract_v0.py)
expands the two request sites in `loopback_setup`, follows the selected
helpers and checks the final descriptor cleanup. The successful lookup
uses the first `AF_UNIX` socket. The glibc `recv` branch uses `recvfrom`
with two null arguments. The reader looks up the syscall numbers in the
archived x86-64 table and compares all 15 ordered occurrences with the
interpreter. The PID check for the first reply immediately precedes the
PID lookup for the next request. Each has its own position in the sequence.

The reader checks five additional glibc headers and six Linux UAPI headers
from the preserved `linux-libc-dev` package, version `6.12.94-1`. It checks
structure declarations, alignment, interface identifiers and message flags
without compiling code or consulting the replay machine's headers.
The Debian patch check includes the five additional glibc members.

| Observation | Required relation |
| --- | --- |
| Interface lookup | The positive index returned for `lo` supplies the index in both requests. |
| Address request | 40 bytes, sequence 0, host-scope IPv4 `127.0.0.1/8`, `IFA_LOCAL` followed by `IFA_ADDRESS`. |
| Link request | 32 bytes, sequence 1, `IFF_UP` in both the flags and change fields. |
| Send buffer | Both calls use the same observed base. The mapped range covers the writable 1024-byte array at entry and return. Only the initialized message bytes are read. |
| Reply | The authored profile selects a single 36-byte capped success with the corresponding echoed header for each request. |

For example, moving the second send by 64 bytes and updating its register
and memory observations preserves the message contents. It breaks the
shared-buffer relation. Moving both sends together preserves that relation
when the new range satisfies the mapping checks. The recorded mapping
cannot establish the exact physical placement of compiler stack objects.

### Selection, admission and reproduction

The [loopback checker](../../tools/check_required_gate_idempotence_containment_entry_loopback_v0.py)
preserves the section 10 `source_route` digest. The new `network_contract`
in `selection.json` has canonical SHA-256
`86405247d82d37a1c8d683eadbc3f42a8ae86a50c1b24f4d993aabb7996965d7`.
The selection includes reference bytes for interface index 1. Packet
reconstruction repeats the byte comparison using the actual recorded
index whenever the lookup succeeded. The low-level `analyze` function
alone checks a stream without performing source admission.

The [original input checker](../../tools/check_required_gate_idempotence_containment_entry_admission_v0.py)
checks the same contract and includes `loopback_contract_sha256` in its
receipt. The section 6 request is unchanged from #3140. Use the existing
commands in sections 10–12 with new output directories and fresh selection,
record and receipt digests. Retain historical packets with their original
source versions. Section 11 still supervises offline replay only.

Run the additional regression cases with

```sh
python3 -B -m pytest -q tests/test_required_gate_idempotence_containment_v0.py -k entry_native_route
```

This is a static check of one selected successful route. The capped reply
and the exclusion of retries and fallback sockets are profile restrictions.
The check does not authenticate compiler header consumption, establish full
source-to-binary equivalence or demonstrate live network configuration.
Host qualification, original execution and the twelve paired applications
remain open under [issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879).
The result keeps `b2_complete=false`, `metric_pass=null` and `authority_effect=none`.

## 15. Observer preflight for offline input checks

After #3141 the [preflight checker](../../tools/check_required_gate_idempotence_containment_entry_preflight_v0.py)
can compare the process that begins the section 12 verification with the
process that finishes it. The scope is one invocation of the offline verifier
on Linux x86-64. The checker opens a pidfd for itself and holds it across the
fresh check of the original inputs and one read-only access to the verified
admission receipt. It never starts the selected launcher, helper or worker.

### Recorded relations

- Before and after verification, require a single untraced task. Match the
  process, parent, start time, proc and pidfd identities, nonroot credentials,
  capability sets, namespace links and objects, ID maps, boot, kernel and
  running interpreter. Require the child PID namespace to match the current
  one. Apply the same rule to the time namespace pair when present.
- Compare both samples with strictly increasing boot-clock readings. The
  selected profile requires 4 KiB pages and a 100 Hz process start clock.
  Keep only selected status fields and digests for the boot ID, kernel
  version, maps and current security label. The seccomp mode and filter
  count cannot authenticate the filter policy.
- Request `/receipt.json` relative to the section 12 packet with one
  `openat2` call using `RESOLVE_IN_ROOT | RESOLVE_NO_MAGICLINKS`. Check the
  file object and the exact receipt bytes. Recheck the input packet after
  sampling. A denied operation has no retry or fallback.
- The four output files are `before.json`, `after.json`, `openat2.json`
  and `receipt.json`. Both commands repeat the section 12 input checks.
  Replay reconstructs the verdict from the recorded observations without
  sampling the replay host. Retain the output digest separately. A new
  digest selected from replacement observations cannot establish their
  origin.

### Record and replay

Use the trusted checkout, private directories, verifier versions and
separately retained digests from section 12. The existing GitHub runner
label alone does not establish that the required verifiers are available.
Set `PREFLIGHT_SOURCE_SHA256` to the independently reviewed checker digest.
Use a fresh `PF` directory outside the request and previous packet. The
packet subdirectory must be absent. Keep `RECEIPT_SHA256` for the section
12 receipt and `PREFLIGHT_SHA256` for the new receipt.

```bash
set -euo pipefail
tool=tools/check_required_gate_idempotence_containment_entry_preflight_v0.py
args=(--request-dir "$REQUEST_DIR" --request-sha256 "$REQUEST_SHA256"
  --distribution-policy-sha256 a42134bbe9cc26a0ce5d41a37004342962aed5493d630a7a1994bd02f07bd997
  --accepted-policy-sha256 1b1e4f414ffa7e56a8494f8a6d6051594c800cae978fa90585c4a02041bed953
  --admission-dir "$OUT/packet" --selection-sha256 "$SELECTION_SHA256"
  --receipt-sha256 "$RECEIPT_SHA256" --source-sha256 "$PREFLIGHT_SOURCE_SHA256"
  --output-dir "$PF/packet")
record_rc=0
python3 -I -B "$tool" record "${args[@]}" > "$PF/record.json" || record_rc=$?
test "$record_rc" -le 1
# Review the result and retain its digest separately as PREFLIGHT_SHA256.
verify_rc=0
python3 -I -B "$tool" verify "${args[@]}" --preflight-sha256 "$PREFLIGHT_SHA256" \
  > "$PF/verified.json" || verify_rc=$?
test "$verify_rc" -eq "$record_rc"
cmp "$PF/record.json" "$PF/verified.json"
test "$verify_rc" -eq 0
```

| Exit | Interpretation |
| --- | --- |
| 0 | All selected endpoint and readback checks completed. |
| 1 | Incomplete observation. Inspect `incomplete_reasons` and the recorded errno. |
| 2 | Rejected inputs, inconsistent observations or failed verification. |

For example, identical `ENOENT` results for the task's `children` file leave
`observer_children_unavailable` on the receipt. An empty successful read at
both endpoints is required. Missing security labels, visible child processes
or unavailable receipt probes also prevent completion. Changing a success
flag and recomputing its digest cannot override these relations.

Endpoint agreement cannot establish continuous monitoring or qualify the
observer of a future native run. The runner image, outer policy, native
transport, cleanup and 12 paired operator checks remain open under
[issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879).
This step retains `operator_application_count=0`, `b2_complete=false`,
`metric_pass=null` and `authority_effect=none`.

## 16. Hosted offline observer preflight

The [manual workflow](../../.github/workflows/required_gate_idempotence_containment_entry_preflight_v0.yml)
runs the section 15 check on the existing `ubuntu-24.04` runner. The
[controller](../../tools/run_required_gate_idempotence_containment_entry_preflight_v0.py)
uses the [selected loader build environment](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_LOADER_RESOLUTION_HOSTED_v0.md)
for the verifier. It never dispatches the original loader workflow.
Only the offline verifier observes its own process. This step cannot
authorize an original attempt or qualify the future native observer.

### Dispatch after merge

Select **B2 offline observer preflight v0** on `main`. Review the
[scoped rebuild policy](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_LOADER_REBUILD_ACCEPTANCE_v0.md)
and the section 12 distribution selection before dispatch. The workflow
requires HKati as both actor and triggering actor in repository 1061766508.
The selected commit must equal both the event SHA and the workflow SHA.
Only attempt 1 of a fresh manual dispatch is eligible.

| Required input | Value |
| --- | --- |
| `expected_source_commit` | Full 40-character lowercase SHA of the reviewed main commit containing the workflow |
| `accepted_policy_sha256` | `1b1e4f414ffa7e56a8494f8a6d6051594c800cae978fa90585c4a02041bed953` |
| `acknowledgement` | `CHECK_B2_OBSERVER_ONLY` |

### Source and process checks

1. Compare 201 existing input files against the selection reviewed at
   [#3142](https://github.com/HKati/pulse-release-gates-0.1/pull/3142).
   Bind these files and the two new carrier files to the exact Git tree.
   The controller checks the private copy before use and rechecks both
   inventories before reporting success.
2. Obtain the pinned base image and hash-checked package inputs. Build
   without network access using the existing lock, builder and environment
   selection. The hosted runner's system Python coordinates the job.
   Inside the image, check Python 3.11.16, the selected GPG and OpenSSL
   files, package versions, loader cache absence and build record.
3. Start one nonroot recording container with a read-only root, read-only
   sources and controls, no network, all capabilities dropped and the
   selected AppArmor profile. The supervisor prepares the section 6 request
   in temporary storage and reconstructs the section 12 admission packet.
   A separate child performs the section 15 measurement. Its PID must be
   greater than one. The supervisor and child have distinct roles.
4. Bind every retained admission and observer member to the run selection
   before starting a second container from the same image ID. Mount the
   recording read-only. Reconstruct the request, rerun admission and replay
   the observations using the externally retained receipt digests. The
   replay process does not substitute its own endpoints.
5. Check both exit codes, byte-identical receipts, unchanged input files,
   distinct container IDs and the exact output tree. For each container
   inspect ownership, remove only its verified ID and check absence.
   A rejected phase stops the job without a new attempt or weaker profile.

The source inventory SHA-256 for the 201 existing files is
`37516393dd40e174d949bbe59291959e692ac9415ecffd9d21910034aa61378d`.
The request SHA-256 is
`cfe9e91c8c9b84fcbd8ea8e27c7c724043d860dcec50aab5e53c50edd658b339`.
The section 12 selection SHA-256 is
`ebf3562fa99f8ca0bcfba12740489346acc92ab890ee0b6f9b76fdd83fb13bc8`.
A changed input set requires review before updating these selections.

### Reading a result

Preserve the original `b2-observer-preflight-<run_id>-1` ZIP and the
service artifact digest separately. The retention period is 30 days.
A completed comparison retains 16 files. The nine packet members are
under `admission/` and `observer/`. The remaining files are
`context.json`, `selection.json`, `build.json`, `handoff.json`,
`record.json`, `verify.json` and `summary.json`. The output excludes
the original executables, Docker images, credentials, package cache and
temporary request. Recreate that request from the selected source for
offline review under sections 6, 12 and 15.

| Controller exit | Meaning |
| --- | --- |
| 0 | Both commands returned 0 and the selected endpoint and readback checks completed. |
| 1 | Both commands returned 1 and reproduced the same incomplete observation. Review `summary.json` and the packet errno values. |
| 2 | Rejection. If available, inspect `failure.json` and the previously checked evidence prefix. |

The upload step also runs after controller failure. An interrupted or
rejected job can leave no artifact. A successful upload alone carries
no verdict. Local tests use authored Docker responses and cannot verify
package availability, actual Docker behavior or the hosted kernel.

The existing limitations under [issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879)
remain. Endpoint agreement in this offline verifier does not establish
continuous observation, outer policy authenticity, native containment
or any of the twelve paired operator checks. The workflow has read-only
repository permissions and no release or attestation role.

## 17. Preserved observer preflight and offline replay

[Run 52094174569, attempt 1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/52094174569)
completed on 2026-12-27 at [the source merged in #3143](https://github.com/HKati/pulse-release-gates-0.1/commit/2b2ae4dddad6e6d876fbb408a6454c18fb280d84).
The [preflight job](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/52094174569/job/161079736728)
recorded two distinct container IDs for the same image. Both phase records
report exit 0 and bind the same 2,358-byte observer receipt. The ZIP retains
one copy of that receipt and the three observations used to reconstruct it.

| Recorded check | Result |
| --- | --- |
| Runner and verifier | Ubuntu 24.04 image `20261129.29.1`, Linux x86-64, Python 3.11.16 |
| Selected sources | 201 reviewed inputs plus the workflow and controller |
| Admission | Request reconstructed, distribution signature checked at the section 12 epoch and selected glibc policy satisfied |
| Process identity | PID 13, parent PID 1, same pidfd identity at both endpoints |
| Children | Read succeeded at both endpoints, each list was empty |
| Rooted receipt read | `openat2` returned errno 0 and the admission receipt binding matched |
| Observed interval | 26,354,868,471 ns on the recording process's boot clock |
| Preflight | Complete, with no incomplete reasons |

### Preserved inputs and result

- [Original ZIP](../../preservation/required_gate_idempotence_containment_entry_preflight_v0/run_52094174569_attempt_1/b2-observer-preflight-52094174569-1.zip) from
  Actions artifact `17970410358`.
  The 37,590 bytes are preserved without repacking. The service and upload
  log reported SHA-256 `9c1737ec085b0f66a289b6bd1089e36e704db532e756b0a960f209a989006b07`.
- [GitHub record](../../preservation/required_gate_idempotence_containment_entry_preflight_v0/run_52094174569_attempt_1/github_record_v0.json).
  This is a projection of the run, job, artifact and log fields used for
  checking. The summary digest covers the JSON line with its final LF
  and excludes the log timestamp. The metadata is an archival snapshot.
- [Offline verification record](../../preservation/required_gate_idempotence_containment_entry_preflight_v0/run_52094174569_attempt_1/verification_record_v0.json).
  This is the deterministic output of a separate local check. It binds
  all 16 members and the recorded interval. Its SHA-256 is
  `b6c914dd1ec5912b1fc364e764f350a784621d4321d3ee752ad0c1c4b35b1701`.

### Recheck from a trusted checkout

Use the revision containing this preservation change with the 203 selected
files unchanged. Use Linux x86-64 with `jsonschema`, the section 12 GPG
binary and the required OpenSSL 3 Ed25519 verifier. The GPG SHA-256 is
`7c9d2f9416aabcd10199e2984439f49612644a948279ac56bdf70d69c8958ddf`.
Review the [rebuild policy](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_LOADER_REBUILD_ACCEPTANCE_v0.md)
and the service digest before supplying both explicit selections.

```bash
python3 -I -B tools/check_required_gate_idempotence_containment_entry_preflight_result_v0.py \
  --artifact-sha256 9c1737ec085b0f66a289b6bd1089e36e704db532e756b0a960f209a989006b07 \
  --accepted-policy-sha256 1b1e4f414ffa7e56a8494f8a6d6051594c800cae978fa90585c4a02041bed953
```

The [offline checker](../../tools/check_required_gate_idempotence_containment_entry_preflight_result_v0.py) checks
the external selections before decoding the ZIP, bounds the member set
and reads it in memory. It connects the run metadata to the logged summary,
build record, source inventory, handoff and two phase reports. It reconstructs
the observer receipt from the two endpoint samples and the rooted read.

The checker then prepares the request in a private temporary directory and
runs the section 15 verifier. This repeats section 12 admission from the
original inputs, including the signature checks at the historical evaluation
time. It rechecks the sources and archive and compares the regenerated
record byte for byte with the preserved reference. Exit 0 emits the verified
record. A mismatch or unavailable prerequisite stops verification. The
ordinary CI tests use a scripted boundary for the machine-specific call.
They cannot substitute for the full command above.

### Scope of the result

The replay uses recorded observations and performs no sampling of the
replay host. It does not rebuild the image, start containers, authenticate
the physical runner or prove uninterrupted observation between the samples.
Empty child lists describe only the two sampled instants. Native containment
and the twelve paired operator checks remain open under
[issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879). The result carries
`operator_application_count=0`, `b2_complete=false`, `metric_pass=null`
and `authority_effect=none`.

## 18. Direct child events during offline replay

The two empty child lists in section 17 describe two instants. To see
which direct children start and finish during a **fresh local replay**, the
[recorder](../../tools/record_required_gate_idempotence_containment_entry_interval_v0.py)
runs the unchanged section 17 verifier once. Its observations belong to
that invocation. They cannot fill the historical interval of run
`52094174569/1` or change the section 15 endpoint requirements.

### What the recorder measures

The recorder checks the selected archive, policy, source inventory and
reference result against the section 17 baseline at
`a15437f180536da5b53d13649b4b5d5f21084367`. It binds both new tools by
content. The original verifier still has to regenerate the complete
verification record byte for byte.

| Order | Direct child operation | Expected exit |
| --- | --- | --- |
| 1 | GPG verifies the distribution signature with the selected historical evaluation time | 0 |
| 2 | OpenSSL reports its version | 0 |
| 3 | OpenSSL accepts the known valid signature | 0 |
| 4 | OpenSSL rejects the deliberately altered signature | 1 |
| 5 | OpenSSL verifies the libc6 attestation | 0 |
| 6 | OpenSSL verifies the libc6-dbg attestation | 0 |

A CPython audit hook records each `subprocess.Popen` request. It checks
the sealed GPG descriptors without moving their offsets. It binds the
OpenSSL key, message and signature bytes by digest, so identical argument
lists cannot hide an exchange of the two attestation inputs. Only the
normalized command binding is retained. The local OpenSSL executable
digest must remain stable. It describes the local installation and does
not authenticate the provider or the rest of the host.

For each launch, a temporary profiling callback follows the same Popen
object through construction, the actual `waitpid` calls and exit handling.
A child may already be a zombie at the first observation. Its PID,
parent PID, start tick and held pidfd must agree. An empty poll cannot
supply an exit. The successful wait must return that PID and the expected
raw status. The retained pidfd must then report both `POLLIN` and
`POLLHUP`, retired PID fields and `ECHILD` on a non-consuming wait.
The recorder uses boot time to order these observations. It sends no
signals and consumes no wait on behalf of the original verifier.

At each endpoint, the parent must have the same identity and one visible
thread. A non-consuming `waitid(P_ALL)` must return `ECHILD`. This is a
separate test from reading the procfs children file in section 15. Minor
page faults in `RUSAGE_CHILDREN` must increase across each successful
wait, major faults cannot decrease and both counters must agree across
the gaps. These counters can include descendants. They serve as a
consistency check only. The profile admits six sequential launches, at most
1,024 wait calls per child and an interval of at most 480 seconds. The
interval limit is checked after capture and does not interrupt the verifier.

### Record and recheck

Use a trusted checkout and the section 17 dependencies on Linux x86-64.
The recorder targets isolated CPython 3.11–3.13 without another trace or
profile hook, 100 clock ticks per second, procfs, distinct pidfd identities
and post-reap `Pid` and `NSpid` values of `-1`. Older kernels exposing a
shared anonymous inode for different pidfds cannot satisfy this profile.
Run once in a dedicated process. Keep the output in a fresh private
directory outside the checkout. The packet directory must be absent.

```bash
set -euo pipefail
umask 077
out=$(mktemp -d)
args=(--packet-dir "$out/packet"
  --artifact-sha256 9c1737ec085b0f66a289b6bd1089e36e704db532e756b0a960f209a989006b07
  --accepted-policy-sha256 1b1e4f414ffa7e56a8494f8a6d6051594c800cae978fa90585c4a02041bed953)
python3 -I -B tools/record_required_gate_idempotence_containment_entry_interval_v0.py \
  "${args[@]}" > "$out/record.json"
sha256sum "$out/record.json"
```

Review the result and retain its SHA-256 separately. For a later check,
supply that value as `RECEIPT_SHA256` and use the same packet and explicit
selections. Keep the receipt digest independent of the packet being checked.

```bash
python3 -I -B tools/check_required_gate_idempotence_containment_entry_interval_v0.py \
  "${args[@]}" --receipt-sha256 "${RECEIPT_SHA256:?}" > "$out/verified.json"
cmp "$out/record.json" "$out/verified.json"
```

The [data-only checker](../../tools/check_required_gate_idempotence_containment_entry_interval_v0.py)
checks the section 17 inputs and the two tool bindings, reads exactly
`interval.json` and `receipt.json`, reconstructs the six event sequences
and compares the complete receipt with the external selection. It
never acts on recorded PIDs or runs GPG or OpenSSL. Exit 0 emits the
reconstructed receipt. Treat a nonzero exit, incomplete observation or
publication failure as unusable. Never reuse an earlier output directory.

### Evidence boundary

The packet contains local process IDs, start ticks, boot-relative times,
pidfd identities and fault counters. Review it before sharing. It excludes
raw commands, environment values, temporary paths and signature material.
The audit and profile hooks observe this trusted verifier's direct Popen
calls. They cannot establish uninterrupted kernel coverage, identify all
descendants, authenticate a host or detect a compromised recorder. The
ordinary regression tests use authored observations. Live recording is
a separate check on a compatible machine.

The native L/R/T route, full host qualification and all twelve operator
pairs remain open under [issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879).
The receipt retains `continuous_observation_established=false`,
`operator_application_count=0`, `b2_complete=false`, `metric_pass=null`
and `authority_effect=none`.

## 19. Native child adoption and final removal

The [child adoption control](../../tools/record_required_gate_idempotence_containment_entry_subreaper_v0.py) tests a Linux
observer prerequisite from the entry plan. Section 18 measured direct
children during verification. Here the observer must also take responsibility
for two indirect descendants when their respective parents exit.

This is a fixed test process tree. A, B and C are inert test roles, separate
from the selected launcher, reaper and terminal task. No helper, worker,
model or original acquisition runs. The control installs no tracing or
filters and sends no signals. It changes only the dedicated observer's
child subreaper setting and checks its restoration after cleanup.

### What distinguishes the three states

The observer requires one thread, equal nonzero real, effective and saved
user IDs, equal nonzero group IDs, default SIGCHLD handling with zero flags
and an initial empty wait set. It reads the original subreaper bit, sets it
and checks it before starting A. A may create B only after the observer
confirms A's identity. B follows the same rule for C. Private Unix socket
pairs carry the fixed permissions to proceed. Kernel sender credentials
must match the announced process and observer credentials. EOF or an
unexpected message stops that branch.

| Observation | Evidence required |
| --- | --- |
| Live A, B and C | Parent chain observer → A → B → C, distinct pidfds, matched PIDs and start ticks, no readable exit |
| C exits before B | C is a zombie with B as parent. Its pidfd is readable. The observer still receives `ECHILD` for C. |
| B exits before A | B is a zombie with A as parent. C now has the observer as parent. A non-consuming wait reports C's exact exit. |
| A exits | A is waitable. B now has the observer as parent and its exit can be inspected without consuming it. |
| Final removal | Each offered PID is consumed once with its own status. The retained pidfd reports `POLLIN` and `POLLHUP`, retired PID fields and `ECHILD`. |
| Observer restoration | The global wait set returns `ECHILD` before the original subreaper bit is restored and checked. |

The fixture exits with distinct codes 41, 42 and 43 for A, B and C.
A readable pidfd alone can describe a zombie. The checker tracks the
same process across reparenting and requires all three removals. It
allows all six orders for consuming the pending statuses. Only the
order of the exit requests is fixed, C then B then A.

The observer uses a setup window of 30 seconds and a cleanup window of
5 seconds. These are elapsed-time checks around returning operations.
They do not supply a watchdog for a blocked kernel operation. On failure,
the recorder closes its channels, attempts a bounded drain even for
unannounced children and keeps the first failure separate from cleanup
errors. Treat a nonzero exit, missing result or nonempty diagnostic as
incomplete. Never infer success from the existence of output files.

### Local recording and data-only verification

Use a trusted checkout on Linux x86-64 with glibc and CPython 3.11–3.14.
The host needs procfs, 100 clock ticks per second, Unix sequenced-packet
sockets with sender credentials, child subreaper support and distinct
pidfd identities with post-reap hangup and retired PID fields. Use a
dedicated nonroot process. No additional Python packages are needed.

The [offline checker](../../tools/check_required_gate_idempotence_containment_entry_subreaper_v0.py) binds the reviewed
[entry plan](required_gate_idempotence_containment_entry_plan_v0/plan_v0.json),
three existing modules, the workflow and both new tools. Its baseline
is `82ba64c18d96a89254cfb4632936700f83247b71` after #3145. Review the
selection before recording. Keep the printed receipt digest separately.

```bash
set -euo pipefail
umask 077
out=$(mktemp -d)
check=tools/check_required_gate_idempotence_containment_entry_subreaper_v0.py
record=tools/record_required_gate_idempotence_containment_entry_subreaper_v0.py
pin=77784894105dc61cdb939a5da774a4b197d31a329258bd7bff2732dcebd5f1cd
test "$(python3 -I -S -B "$check" source)" = "$pin"
args=(--packet-dir "$out/packet" --source-sha256 "$pin")
python3 -I -S -B "$record" "${args[@]}" > "$out/record.json" 2> "$out/diagnostic.json"
test ! -s "$out/diagnostic.json"
receipt=$(sha256sum "$out/record.json" | cut -d ' ' -f1)
printf '%s\n' "$receipt"
python3 -I -S -B "$check" verify "${args[@]}" --receipt-sha256 "$receipt" > "$out/verified.json"
cmp "$out/record.json" "$out/verified.json"
```

The packet directory must be absent at recording time. Successful
publication creates exactly `events.json` and `receipt.json`. The latter
binds the 23 ordered events through the digest of the complete record.
Verification reads data only and never performs a wait on a recorded PID.

### Optional owner dispatch on the existing runner

Choose [B2 child adoption control v0](../../.github/workflows/required_gate_idempotence_containment_entry_subreaper_v0.yml)
on `main` after merge. Use a fresh manual dispatch with the owner account.
The job requires the first attempt and a five-minute job limit. It runs
the fixed control on `ubuntu-24.04` using the host's system Python.

| Input | Value |
| --- | --- |
| `expected_source_commit` | Exact 40-character main commit containing the reviewed change |
| `source_sha256` | `77784894105dc61cdb939a5da774a4b197d31a329258bd7bff2732dcebd5f1cd` |
| `acknowledgement` | `CHECK_B2_SUBREAPER_ONLY` |

The workflow compares both GitHub commit fields and the checkout with the
selected main commit. It writes the allowlisted run context to `run.json`
and checks the recorded packet in a separate process. On success retain
the logged `run_sha256` and `receipt_sha256` outside the artifact. Preserve
the original `b2-subreaper-<run_id>-1` download before its 30-day expiry.
After checking the run metadata against GitHub, supply the retained context
digest with `--run-sha256` in addition to the packet directory, source and
receipt digest for hosted replay. A local packet cannot satisfy this check.

### Evidence boundary

The packet contains numeric process and user identifiers, start ticks,
pidfd identities and host version information. The manual workflow
publishes these observations or an available diagnostic prefix. A local
run has no GitHub context. The tests do not authenticate the physical
machine or cover a traced process tree or a PID namespace transition.

The outcome is specific to the authored process chain. It grants no
native retry, host qualification, execution permission or release
authority. The original L/R/T route and all twelve operator pairs remain
open under [issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879).

## 20. Preserved child adoption control and offline replay

[Run 52184150746, attempt 1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/52184150746)
completed on 2026-12-27 UTC at [the source merged in #3146](https://github.com/HKati/pulse-release-gates-0.1/commit/7e1b3a62f1eed58890fba16a98534a6a95a32a48).
The [control job](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/52184150746/job/161368372529)
recorded the three test processes from section 19. A separate process
replayed the 23 events on the runner. The diagnostic stream was empty.

| Recorded observation | Result |
| --- | --- |
| Runner | Ubuntu 24.04 image `20261129.29.1`, Linux `7.0.0-1020-azure`, x86-64, Python 3.12.3, glibc 2.39 |
| Original parent chain | Observer 2139 → A 2140 → B 2141 → C 2142 |
| Exit requests | C, B, A with respective exit codes 43, 42, 41 |
| Adoption | C moved from B to the observer, then B moved from A to the observer. Both retained their start ticks and pidfd identities. |
| Final removal | A, C, B each yielded one exit status. All three pidfds reported hangup and retired PID fields. |
| Observer | The final wait returned `ECHILD`. The subreaper bit returned from 1 to its original value of 0. |
| Recorded intervals | 4,754,063 ns for setup and 3,201,397 ns for cleanup |

The observed order A, C, B describes this run. Section 19 permits all
six orders for consuming the pending exit statuses.

### Archived evidence

- [Original Actions ZIP](../../preservation/required_gate_idempotence_containment_entry_subreaper_v0/run_52184150746_attempt_1/b2-subreaper-52184150746-1.zip)
  retains all 4,383 bytes of artifact `18003989859`. The upload log and
  GitHub artifact metadata agree on the SHA-256 used below.
- [GitHub record](../../preservation/required_gate_idempotence_containment_entry_subreaper_v0/run_52184150746_attempt_1/github_record_v0.json)
  preserves selected workflow, job, artifact and log fields separately
  from the ZIP. The job logged `run_sha256` as
  `bdd48861602898f8ba91b88c82c1e4fe0f86bccb2afdc5f8e50bfe685d06629f`
  and `receipt_sha256` as
  `d9d7866f388126a736218ef68dd42d76702994bca0d1ce7a9f91624a13311a6d`.
- [Offline verification record](../../preservation/required_gate_idempotence_containment_entry_subreaper_v0/run_52184150746_attempt_1/verification_record_v0.json)
  binds the archive, GitHub record and six members to the reconstructed
  result. Its SHA-256 is
  `eb32c5ec137a58a2cf97793be29a42b65ade37e782fbe63a86a2b8a636d468ee`.

### Recheck the preserved result

Use a trusted Linux checkout containing this record and the seven
unchanged files selected in section 19. Review the service digest before
running the [offline checker](../../tools/check_required_gate_idempotence_containment_entry_subreaper_result_v0.py).

```bash
python3 -I -S -B tools/check_required_gate_idempotence_containment_entry_subreaper_result_v0.py \
  --artifact-sha256 a913a8590098c04b34cfceabae5ed641dc28f24b26150806236002fd4358fb88
```

The checker verifies the compressed bytes before reading the six members
in memory. It checks the standalone and embedded run contexts against the
logged digest and reconstructs the receipt from `packet/events.json`.
The reconstructed bytes must match the logged receipt digest and all
three copies in `packet/receipt.json`, `record.json` and `verified.json`.
The checker rechecks its inputs and emits the verification record only
on an exact match. Replay requires no network or new process observation.

### Scope of the control

The two adoptions and three removals apply to this untraced test tree.
The [entry plan](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_ENTRY_PLAN_v0.md#terminal-cleanup-and-incomplete-attempts)
requires separate accounting for tracing notifications, parent reaping
and final removal during PID namespace teardown. A fixed count of waits
cannot establish that result. The original L/R/T route, full host
qualification and twelve operator pairs remain open under
[issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879).
The result retains `native_cleanup_verified=false`, `b2_complete=false`,
`operator_application_count=0`, `metric_pass=null` and `authority_effect=none`.

## 21. Traced child cleanup control

The [preserved untraced control](#20-preserved-child-adoption-control-and-offline-replay)
established two adoptions and three removals on its fixed tree. The new
control tests what remains after a tracer consumes a termination status
while the real parent is still stopped. A successful run must show the
same task as a zombie, then as an adopted child, then as a removed task.

The [recorder](../../tools/record_required_gate_idempotence_containment_entry_traced_cleanup_v0.py)
creates only its own three test processes A, B and C. It accepts no PID,
program, signal, command or trace option from the caller. It uses no
external executable, namespace creation, memory writes, register changes
or privilege elevation. The [checker](../../tools/check_required_gate_idempotence_containment_entry_traced_cleanup_v0.py)
reconstructs the observations using data only. It never uses the recorded
PIDs to operate on running processes.

### Fixed stops and owned identities

A dedicated, single-threaded observer verifies its credentials, SIGCHLD
disposition and empty wait set, saves its child subreaper bit and arms
the subreaper before creating A. A waits on a private socket. Its kernel
sender credentials and live sample must identify the direct child.

The observer seizes A with the entry plan's option mask `0x0010001f`,
interrupts it and consumes its stop before releasing the barrier. A and
then B each receive one zero-signal continuation to reach a fork. Both
newborns inherit tracing. For each birth the observer joins the parent's
fork event and kernel event-message PID to the newborn's stop, in either
notification order. A and B remain at their respective fork events. C
stays at its initial stop and receives no continuation. A joint sample
must confirm all three stopped identities and their retained pidfds.

This fixture uses two ordinary forks and two `PTRACE_CONT` operations.
The original L/R/T route has its own syscall, namespace, guard and
terminal exec-stop requirements. See the [entry plan](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_ENTRY_PLAN_v0.md#terminal-cleanup-and-incomplete-attempts).

### Staged termination and global waits

The recorder sends SIGKILL only through retained pidfds after rechecking
each held identity. Staging keeps the real parent alive long enough to
make the intermediate zombie observable. A global non-consuming wait
selects a pending task. The single consumer takes its exact offered
status. Both the sender identity and the exit cause are checked.

| Stage | Required observations before advancing |
| --- | --- |
| Signal C | Consume C's tracer status. C remains a zombie under B with no tracer. Its pidfd is readable without hangup. The observer has no parent wait for C yet. |
| Signal B | Consume B's tracer status and reap adopted C in either order. B remains a zombie under A. The observer must be C's new parent before the final wait for C. |
| Signal A | Reap direct child A and adopted B in either order. The observer must be B's new parent before the final wait for B. |
| Drain | Each retained pidfd shows readability and hangup, retired PID fields and `ECHILD`. The global wait set must return `ECHILD` before the observer restores its original setting. |

For this staged tree, a complete record contains **two tracer-only
notifications and three final waits**. The check binds each one to its
role, PID, start ticks, parent transition and pidfd identity. The two
birth pairs and two cleanup pairs give 16 allowed delivery orders.
A wait count alone cannot identify the five transitions. This count
applies only to the fixture. The checker rejects an untraced section 19
record, even when its three final waits and outer digests are consistent.

### Reproduce the control

Use a trusted Linux x86-64 checkout with CPython 3.11–3.14, glibc,
procfs and the section 19 pidfd facilities. The host must allow the
unprivileged observer to trace its own direct child and inherit tracing
across the two forks. Run the recorder in a dedicated process. A denied
operation leaves the attempt incomplete. Keep the existing host policy.

The source selection binds the seven files used by section 19, the
new workflow and both new tools against the baseline after #3147.
The setup budget is 30 seconds. Cleanup has a separate five-second
budget. These checks bound returning operations. The hosted job adds a
five-minute outer limit.

```bash
set -euo pipefail
umask 077
out=$(mktemp -d)
check=tools/check_required_gate_idempotence_containment_entry_traced_cleanup_v0.py
record=tools/record_required_gate_idempotence_containment_entry_traced_cleanup_v0.py
pin=689d8e3bbbea3a6aef64d4f6751f69234ce6588690a2bbb2e02e2822148ebf29
test "$(python3 -I -S -B "$check" source)" = "$pin"
args=(--packet-dir "$out/packet" --source-sha256 "$pin")
python3 -I -S -B "$record" "${args[@]}" > "$out/record.json" 2> "$out/diagnostic.json"
test ! -s "$out/diagnostic.json"
receipt=$(sha256sum "$out/record.json" | cut -d ' ' -f1)
printf 'receipt_sha256=%s\n' "$receipt"
python3 -I -S -B "$check" verify "${args[@]}" --receipt-sha256 "$receipt" > "$out/verified.json"
cmp "$out/record.json" "$out/verified.json"
cmp "$out/record.json" "$out/packet/receipt.json"
```

The packet directory must be absent. Preserve the receipt digest
separately. A failed attempt reports the first error, operation, event
prefix, consumed waits, unjoined stops, cleanup errors and pending
restoration or removal. A consumed newborn stop remains a cleanup
obligation if its matching notification or event-message read fails.
A diagnostic prefix, timeout or incomplete packet cannot establish success.

### Manual GitHub control

After merge, use [B2 traced cleanup control v0](../../.github/workflows/required_gate_idempotence_containment_entry_traced_cleanup_v0.yml)
on `main` with a fresh owner dispatch. Only the first attempt is eligible.

| Input | Value |
| --- | --- |
| `expected_source_commit` | Exact reviewed 40-character main commit containing this workflow |
| `source_sha256` | `689d8e3bbbea3a6aef64d4f6751f69234ce6588690a2bbb2e02e2822148ebf29` |
| `acknowledgement` | `CHECK_B2_TRACED_CLEANUP_ONLY` |

The read-only workflow records and checks in separate processes on
`ubuntu-24.04`. Preserve the original `b2-traced-cleanup-<run_id>-1` ZIP
before its 30-day expiry. Check the run against GitHub and retain both
`run_sha256` and `receipt_sha256` from the job log outside the ZIP.
Hosted replay additionally requires `--run-sha256` with that logged run
digest. The packet includes process and user identifiers, start ticks,
host versions, pidfd identities and the selected run context.

### Evidence boundary

This is an owner-dispatched development control. Offline fixtures and
regression tests cannot establish a successful hosted measurement.
PID namespace teardown, complete same-host qualification, the original
L/R/T acquisition and twelve operator pairs remain open under
[issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879).
The receipt keeps `native_cleanup_verified=false`,
`pid_namespace_teardown_verified=false`, `operator_application_count=0`,
`b2_complete=false`, `metric_pass=null` and `authority_effect=none`.

## 22. Preserved traced cleanup and offline replay

[Run 52278846971, attempt 1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/52278846971)
executed the [section 21 control](#21-traced-child-cleanup-control) on
2026-12-28 UTC at [the source merged in #3148](https://github.com/HKati/pulse-release-gates-0.1/commit/18b224b0f635c9cf7956db45afea4834117c45ae).
The [control job](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/52278846971/job/161673782079)
recorded 23 events on Ubuntu 24.04 image `20261129.29.1`, x86-64,
Linux `7.0.0-1020-azure`, CPython 3.12.3 and glibc 2.39. A second
process reproduced the recorder's receipt on that runner.

### What the five waits established

Observer 2161 retained handles for A (2162), B (2163) and C (2164).
The parent reported the fork first at B's birth. The child's stop
arrived first at C's birth. Both pairs matched the corresponding kernel
event-message PID. The joint sample showed all three tasks stopped.

| Event index | Wait consumed | Evidence after consumption |
| --- | --- | --- |
| 14 | C, tracer | C remained a zombie under B. The tracer had detached and C's pidfd was readable without hangup. |
| 16 | C, adopting parent | The observer was C's parent before this wait. C's pidfd then showed hangup and retired PID fields. |
| 17 | B, tracer | B remained a zombie under A with a readable pidfd and no tracer. |
| 19 | A, direct parent | A's pidfd showed hangup and retired PID fields. |
| 20 | B, adopting parent | The observer was B's parent before this wait. B's pidfd then showed hangup and retired PID fields. |

C and B each retained their start ticks and pidfd identity across the
change of parent. The first wait for each left an outstanding obligation
to reap that task. All three final waits yielded `POLLIN | POLLHUP`,
both PID fields at `-1` and `ECHILD` for the retained handle. Event 21
recorded global `ECHILD` and event 22 showed restoration of the original
subreaper bit to 0. The measured intervals were 5,395,886 ns for setup
and 4,633,881 ns for cleanup.

### Preserved inputs and verification

- [Original ZIP](../../preservation/required_gate_idempotence_containment_entry_traced_cleanup_v0/run_52278846971_attempt_1/b2-traced-cleanup-52278846971-1.zip)
  contains the original 4,757 bytes of artifact `18042769657`. The
  service metadata and upload log agree on the archive digest below.
- [GitHub record](../../preservation/required_gate_idempotence_containment_entry_traced_cleanup_v0/run_52278846971_attempt_1/github_record_v0.json)
  contains a projection of the API responses and job log. The job logged
  `run_sha256` as `5f7a002fa51d735c77aeca82615fc74a32853fa98474fa1897369796eaf90c73`
  and `receipt_sha256` as `152165fc4942ed607b8c84daecf69812de1f52c85ef0e9d237a5d4dc9add187c`.
- [Verification record](../../preservation/required_gate_idempotence_containment_entry_traced_cleanup_v0/run_52278846971_attempt_1/verification_record_v0.json)
  binds all six members to the archive and reconstructed result. Its
  SHA-256 is `2c3bd8749ee8e42dd67d7986fed929c092ee4ad6479f74a4c623bde2c11b4894`.

Run the [offline checker](../../tools/check_required_gate_idempotence_containment_entry_traced_cleanup_result_v0.py)
in a trusted Linux checkout with the ten unchanged section 21 source files.

```bash
python3 -I -S -B tools/check_required_gate_idempotence_containment_entry_traced_cleanup_result_v0.py \
  --artifact-sha256 b50f3fa792687f4da46e317955f40b549116f9c7916c2b1cdfe264723d6e7e3b
```

The checker selects the compressed bytes before decoding any member.
It validates the original ZIP order, the empty diagnostic and both
copies of the run context. It derives the receipt from the events and
checks the logged digest and all three receipt copies. It rechecks the
inputs before emitting the exact verification record. All checks use
recorded bytes. Replay needs no network and never operates on a live PID.

### Remaining scope

The observed order and five waits describe this particular staged tree.
The [entry plan](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_ENTRY_PLAN_v0.md#terminal-cleanup-and-incomplete-attempts)
still requires identity-bound accounting during PID namespace teardown.
Complete host qualification, the original L/R/T route and twelve
operator pairs remain open under [issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879).
This control retains `native_cleanup_verified=false`,
`pid_namespace_teardown_verified=false`, `operator_application_count=0`,
`b2_complete=false`, `metric_pass=null` and `authority_effect=none`.

## 23. PID namespace cleanup control

### Prediction before the hosted run

In the [same-namespace control](#22-preserved-traced-cleanup-and-offline-replay),
the external observer consumed C's tracer status and later reaped C as its
adopting parent. This control keeps the staged C, B, A signal order. It
places B and C inside a new PID namespace with B as PID 1.

**Prediction.** After the first external wait for C, C remains a zombie under
the stopped B. Signal B. When a global non-consuming wait first offers B's
terminal status, C's retained pidfd will already show final removal. The
external observer will have consumed only C's tracer status. The observer
will subsequently adopt B and consume the final parent waits for A and B.

The [Linux v6.12 teardown implementation](https://github.com/torvalds/linux/blob/v6.12/kernel/pid_namespace.c#L170-L253)
motivates the prediction. The test observes the states on the selected
runner. It cannot identify an internal kernel call from a missing wait.
The fixture changes both the user and PID namespace setup. It does not
isolate the effect of the user namespace or prove destruction of every
reference to a namespace object.

### What distinguishes the two C observations

The observer retains the original pidfd. The table gives the expected
readings at the two checkpoints. Event indices start at zero.

| Observation | 14, after consuming C's tracer status | 16, B offered but still unconsumed |
| --- | --- | --- |
| Readable | Yes | Yes |
| Non-consuming wait on C's pidfd | `ECHILD` | `ECHILD` |
| Hangup | Absent | Present |
| PID and namespace PID vector | C and its original outer and inner PIDs | `-1` and `[-1]` |
| Other evidence | C is a zombie under B, with tracer zero | The offered termination belongs to B |

Readability and the per-handle wait alone give the same reading at both
checkpoints. Adding the hangup bit separates the two predicted states
for this pair. The PID fields supply a separate consistency check on that
distinction. Acceptance requires the complete record, including stable
device and inode, observed parentage and the final drain. This is a
two-sample test of observation loss. It makes no general claim about
other process trees or the scope of the RVE phase-transition theorem.

### Measurement and rejection conditions

The [recorder](../../tools/record_required_gate_idempotence_containment_entry_pid_namespace_v0.py)
runs in a dedicated nonroot Linux x86-64 process with the
[section 21 prerequisites](#21-traced-child-cleanup-control). It accepts
no child program, host PID, namespace path, signal or trace option.
A requests `CLONE_NEWUSER | CLONE_NEWPID` once before the private
barrier. It writes no ID maps. A remains in the observer's PID namespace.
B and C inherit A's new user namespace. The observer stays outside both.

The recorder joins the two fork notifications to the newborn stops in
either delivery order. It binds the outer PID, start ticks, parent,
observer-visible IDs, tracer, status vectors and pidfd to each role.
The held tree must satisfy all of the following.

- A has a single PID. Its namespace for children matches B's active PID namespace.
- B has inner PID 1. C has another positive inner PID in the same namespace.
- Task `NSpid`, `NStgid` and pidfd `NSpid` agree. The observer checks
  the PID, PID-for-children and user namespace objects for all four tasks.
- A and B are stopped at their fork events. C stays at its initial stop.

The observer sends SIGKILL only through checked, owned pidfds. A single
consumer selects offers globally. Event 16 records the offer and C's
handle state before the comparison with the prediction. A contrary
observation remains in the diagnostic prefix. It cannot produce a
successful receipt. After consuming B's tracer status the observer
requires a zombie under A. The final A and B waits may arrive in either
order. All three handles must show hangup, retired PID fields and
`ECHILD`. The global wait set must return `ECHILD` before restoration
of the saved subreaper bit. Four terminal waits follow from this staged
prediction. A count alone cannot establish completion.

The setup and cleanup budgets are 30 seconds and five seconds. The
outer job limit is five minutes. An unsupported operation, denial,
timeout, changed binding or missing observation leaves the attempt
incomplete. A failure before event 16 leaves the prediction untested.
Inspect the first failure, cleanup failures, consumed waits and pending
obligations separately. Keep the existing host policy. No automatic
retry, elevated execution, substitute backend or same-namespace fallback
is available.

### Manual run and offline verification

After merge, the owner can select [B2 PID namespace control v0](../../.github/workflows/required_gate_idempotence_containment_entry_pid_namespace_v0.yml)
on `main`. Only attempt 1 is eligible. The workflow has read-only
repository permissions. It checks out the selected commit, checks the
source digest and binds the run context before starting the recorder.

| Input | Value |
| --- | --- |
| `expected_source_commit` | Reviewed 40-character main commit containing the new workflow |
| `source_sha256` | `232fcd3475236e5f7e673925f492ff9dbecf3f3ddc1c47282660aae3954acc36` |
| `acknowledgement` | `CHECK_B2_PID_NAMESPACE_ONLY` |

Preserve the original `b2-pid-namespace-<run_id>-1` artifact within 30 days.
Retain the run URL, commit, job log, service artifact identity and digest.
The artifact may contain process and user identifiers, start ticks, host
versions, namespace and pidfd identities. On success retain the logged
`run_sha256` and `receipt_sha256` independently of the artifact.

The [checker](../../tools/check_required_gate_idempotence_containment_entry_pid_namespace_v0.py)
uses data only. It checks the thirteen selected files and reconstructs
the receipt from the two-member packet. In a trusted checkout set
`artifact` to the unpacked artifact directory and the two digest variables
to their separately recorded values.

```bash
set -euo pipefail
check=tools/check_required_gate_idempotence_containment_entry_pid_namespace_v0.py
pin=232fcd3475236e5f7e673925f492ff9dbecf3f3ddc1c47282660aae3954acc36
test "$(python3 -I -S -B "$check" source)" = "$pin"
test ! -s "$artifact/diagnostic.json"
test -f "$artifact/diagnostic.json"
test "$(sha256sum "$artifact/run.json" | cut -d ' ' -f1)" = "$run_sha256"
python3 -I -S -B "$check" verify --packet-dir "$artifact/packet" \
  --source-sha256 "$pin" --run-sha256 "$run_sha256" \
  --receipt-sha256 "$receipt_sha256" | cmp - "$artifact/verified.json"
cmp "$artifact/verified.json" "$artifact/record.json"
cmp "$artifact/record.json" "$artifact/packet/receipt.json"
```

The check establishes consistency of the recorded fixture. The hosted
run, artifact and original source still require separate verification.
The [original entry plan](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_ENTRY_PLAN_v0.md#terminal-cleanup-and-incomplete-attempts),
full same-host qualification, actual L/R/T acquisition and twelve
operator pairs remain open under [issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879).
The boundary retains `native_cleanup_verified=false`,
`pid_namespace_teardown_verified=false`, `operator_application_count=0`,
`b2_complete=false`, `step5c_complete=false`, `metric_pass=null` and
`authority_effect=none`.

## 24. Preserved PID namespace cleanup result

The [section 23 prediction](#23-pid-namespace-cleanup-control) matched
[run 52545395148, attempt 1](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/52545395148).
The prediction was in [the main commit](https://github.com/HKati/pulse-release-gates-0.1/commit/d9b25bef92f36373c6ed0c8175eba9f2ff9345b1)
before the owner dispatched the [control job](https://github.com/HKati/pulse-release-gates-0.1/actions/runs/52545395148/job/162573692766)
on 2026-12-29. B was PID 1 and C was PID 2 in the new PID namespace.
C's retained pidfd already showed removal when the observer saw B's
terminal status pending. The observer consumed B's status one event later.

### Measured distinction

The observer held the same pidfd for C at both checkpoints (device 6,
inode 4688). The indices below are zero-based. Event 15 records the
signal to B between the two observations.

| Recorded field | Event 14, after C's tracer wait | Event 16, B's status pending |
| --- | --- | --- |
| Readable | Yes | Yes |
| Per-handle wait on C | `ECHILD` | `ECHILD` |
| `POLLHUP` | Absent | Present |
| Poll mask | `1` | `17` |
| PID and namespace PID vector | `2165`, `[2165, 2]` | `-1`, `[-1]` |

At event 14 C was a zombie under B with tracer zero. Readability and
the wait error alone give identical readings for these two states.
Adding one bit, `POLLHUP`, separates them. The PID fields corroborate
the distinction. The samples were 1,327,922 ns apart. They bound the
change without locating the instant of removal.

The external observer consumed four terminal waits in order, C at 14,
B at 17, A at 19 and B at 20. Only B was adopted. The observer received
no second wait for C. The [earlier traced control](#22-preserved-traced-cleanup-and-offline-replay)
recorded C, C, B, A, B. The two controls differ in both PID and user
namespace setup, so this comparison does not isolate either change.

At event 21 all three pidfds showed retirement and the global wait
returned `ECHILD`. Event 22 restored the original subreaper bit to zero.
The receipt records 23 events and zero outstanding tasks.

### Preserved inputs and offline replay

- [Original GitHub ZIP](../../preservation/required_gate_idempotence_containment_entry_pid_namespace_v0/run_52545395148_attempt_1/b2-pid-namespace-52545395148-1.zip)
  contains six members in 5,215 bytes. Artifact ID is `18155660054`.
- [GitHub record](../../preservation/required_gate_idempotence_containment_entry_pid_namespace_v0/run_52545395148_attempt_1/github_record_v0.json)
  retains selected run, job, artifact and log fields.
- [Verification record](../../preservation/required_gate_idempotence_containment_entry_pid_namespace_v0/run_52545395148_attempt_1/verification_record_v0.json)
  includes the observed pair, wait order, receipt digest and scope limits.

The [offline checker](../../tools/check_required_gate_idempotence_containment_entry_pid_namespace_result_v0.py)
checks the compressed archive against the service digest, verifies the
thirteen selected source files and reconstructs the receipt from the
events. All three archived copies must match byte for byte. It also
reads the two observations directly from the event stream and compares
the complete result with the preserved verification record.

Run from a trusted checkout using the independently recorded ZIP digest.

```bash
set -euo pipefail
check=tools/check_required_gate_idempotence_containment_entry_pid_namespace_result_v0.py
pin=92cdd300bf2d48d274f52bd3f4f5db2e2a2e1c9c29b480db4d8b9336e7d6ee8a
root=preservation/required_gate_idempotence_containment_entry_pid_namespace_v0
python3 -I -S -B "$check" --artifact-sha256 "$pin" | \
  cmp - "$root/run_52545395148_attempt_1/verification_record_v0.json"
```

Replay checks the preserved evidence for this single control. It does
not repeat the measurement, authenticate the runner or establish that
every reference to the namespace was released. Full same-host
qualification, original L/R/T acquisition and twelve operator pairs
remain open under [issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879).
The boundary retains `native_cleanup_verified=false`,
`pid_namespace_teardown_verified=false`, `operator_application_count=0`,
`b2_complete=false`, `step5c_complete=false`, `metric_pass=null` and
`authority_effect=none`.

## 25. Staged cleanup order for authored L/R/T traces

The [scripted core](../../tools/check_required_gate_idempotence_containment_entry_v0.py)
requires a consumed termination for the original parent at the point of
adoption. In [run 52278846971/1](#22-preserved-traced-cleanup-and-offline-replay)
the observer reaped C as its new parent at event 16 and consumed B's
tracer notification at 17. This order rules out using that condition
as a general test for adoption. The control had its own event format
and ran outside the new PID namespace used in the next experiment.

### Three independent records

Each row names roles within one run. The letters give the order of
terminal waits consumed by the outside observer. Repeated letters reflect
different waits for the same task.

| Preserved control | Measured order | Valid orders / permutations tested |
| --- | --- | ---: |
| [Untraced](#20-preserved-child-adoption-control-and-offline-replay) | `ACB` | 6 / 6 |
| [Traced in one PID namespace](#22-preserved-traced-cleanup-and-offline-replay) | `CCBAB` | 4 / 120 |
| [Traced with B as namespace PID 1](#24-preserved-pid-namespace-cleanup-result) | `CBAB` | 2 / 24 |

The [regressions](../../tests/test_required_gate_idempotence_containment_v0.py)
verify each original ZIP with its pinned result reader. They permute
only terminal wait payloads in the fixed event slots, keeping the
births, signals, other samples and timestamps fixed. Only the original
ordering in each row was measured. The other permutations test the
corresponding replay rules. The totals describe this finite experiment.

In the last row, the second accepted order is `CBBA`. Both orders
have C's tracer wait, C's retirement while B's offer is pending,
and B's tracer wait. The two final parent waits concern A and B.
The older adoption condition rejects the authored variant that reaps
B first. No additional B-before-A measurement is claimed.

### A separate development reader

The [cleanup order reader](../../tools/required_gate_idempotence_containment_entry_cleanup_order_v0.py)
exposes `analyze(events, request, payloads, observer_pid)` for in-memory
authored data. Its profile is `b2_authored_pid_namespace_cleanup_order_v0`.
It runs the existing loopback transition checks, including all 15 call
pairs, and the shared outer replay with 13 snapshot relations and the
joint checkpoint. The tests use the selected entry payloads and construct
new L/R/T events. They transfer only the last row's two orderings,
mapping A to L, B to R and C to T. The resulting authored sequences are
`TRLR` and `TRRL`.

After a successful normal checkpoint this profile requires the following
ordered evidence within the existing cleanup budget.

1. Signal T through its owned pidfd. Consume its tracer wait and observe
   poll mask 1. Signal R, then observe mask 17 on T before consuming
   R's tracer wait. T has no second external wait in this profile.
2. Consume R's tracer wait and observe mask 1 on R before signaling L.
3. Check two chains. One consumes L's direct wait and then observes
   mask 17 on L. The other verifies R's adoption, consumes its parent
   wait and then observes mask 17 on R. The chains may interleave.
4. Require the global drained wait with `ECHILD` after all three removals.

R's adoption requires matching PID, start time, original lineage, namespace
vectors and credentials. Both proc records must show the observer as the
new parent, one thread and zombie state. The tracer must be zero. The
adoption leaves L's own wait and removal outstanding if they have yet to
arrive. Of the 120 permutations of the five operations in step 3, exactly
10 preserve both chains. The tests check every permutation against those
two independent ordering conditions.

For this authored profile, R's adoption sample must match its last held
stop on all five capability fields, `NoNewPrivs`, `Seccomp` and
`Seccomp_filters`. The last held stop is also checked against the terminal
snapshot. The positive fixture carries these values forward and changes
`State`, `PPid` and `TracerPid`. Rebuilding the adoption sample from the
initial task defaults would restore three capability masks and change
the filter count from three to two. The reader rejects that change.
This is a constraint on the constructed data. The preserved PID namespace
control did not measure these eight fields at adoption.

The returned `cleanup_order` ledger uses inner control sequence numbers.
It exposes pending waits and removals separately. It is unavailable
(`null`) if normal staged cleanup never began. A failed prefix keeps the
inherited cleanup diagnostics. Missing joint coverage, a failed operation,
an expired deadline or an outstanding obligation precludes
`authored_order_complete=true`.

### Offline packet replay

The command line adds an externally selected request and source check to
the in-memory analysis. The selection binds this reader and the full
section 10 selection, including the observer PID, source witness and
network contract. Replay checks the interface index actually recorded.
It validates the shared event and analysis schemas and checks descriptor
selection rows before the lifecycle and signal joins.

Use the section 6 preparer for a fresh request and supply an authored
event file with the staged cleanup above. In this Bash example, `OUT`
is an existing private directory containing `request/`. The `packet/`
destination must be new. Use the original request digest, observer PID
and event file digest from outside the packet. Retain the SHA-256 of
each original selection and record before using it as a replay input.

```bash
checker=tools/required_gate_idempotence_containment_entry_cleanup_order_v0.py
args=(--request-dir "$OUT/request" --request-sha256 "$REQUEST_SHA256" --observer-pid "$OBSERVER_PID")
python3 -I -B "$checker" select "${args[@]}" > "$OUT/selection.json"
# Pin SELECTION_SHA256 from the selection just produced.
args+=(--selection-sha256 "$SELECTION_SHA256" --events-sha256 "$EVENTS_SHA256" --packet-dir "$OUT/packet")
python3 -I -B "$checker" record "${args[@]}" --events-file "$EVENTS" > "$OUT/record.json"
# Pin RECORD_SHA256 from the original record.
python3 -I -B "$checker" verify "${args[@]}" --record-sha256 "$RECORD_SHA256" > "$OUT/replayed.json"
cmp "$OUT/record.json" "$OUT/replayed.json"
```

Verification reconstructs exactly `selection.json`, `events.json` and
`record.json` and compares all three byte strings. It preserves the input
event bytes, including accepted whitespace. A rewritten summary with a
fresh digest still has to match the replay of the selected events. The
reader checks the selection again after replay and rereads the packet.

For `record` and `verify`, exit 0 means authored completion, 1 means a
reproducible incomplete trace and 2 means invalid input or packet failure.
A trace ending just before the global drain can have both pending lists
empty. Its `global_wait_drained` and `authored_order_complete` remain false.

Run the focused checks from a Linux checkout with the repository's test
dependencies and preserved input files.

```sh
python3 -B -m pytest -q tests/test_required_gate_idempotence_containment_v0.py -k test_q5_b2_cleanup_
```

This reader leaves the frozen readers, packet formats and source selections
unchanged. The authored poll records bind descriptor numbers and masks.
They cannot independently establish live handle continuity, the original
kernel wait offers or namespace destruction. The separate controls do
not establish a common host or observer. Full same-host qualification,
original acquisition and twelve operator pairs remain open under
[issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879).
The boundary retains `native_cleanup_verified=false`,
`pid_namespace_teardown_verified=false`, `operator_application_count=0`,
`b2_complete=false`, `step5c_complete=false`, `metric_pass=null` and
`authority_effect=none`.


## 26. Handle identity and pending waits in authored cleanup

The [order reader](#25-staged-cleanup-order-for-authored-lrt-traces)
can establish that the observer sampled T after sending R a signal
and before consuming R's tracer wait. The same ordered operations allow
different observations. For example, changing the inode reported for T
at retirement leaves the descriptor number, poll mask and all wait
positions unchanged. The order packet also lacks the pending offer
at that point.

The [evidence reader](../../tools/check_required_gate_idempotence_containment_entry_cleanup_evidence_v0.py)
checks those distinctions in a stricter, optional development profile.
It first verifies the selected order packet and requires a complete
normal cleanup. Keep the extra file outside the three-member packet.
A missing sample cannot be filled from a different run.

### One packet and one supplement

The supplement is canonical ASCII JSON with sorted keys, compact
separators and one trailing newline, at most 32,768 bytes. It has six
fields. All `at` positions refer to the **outer** event sequence.

| Field | Required content |
| --- | --- |
| `profile` | `b2_authored_cleanup_evidence_v0` |
| `record_sha256` | SHA-256 of the verified order record |
| `events_sha256` | SHA-256 of the original event bytes, including whitespace |
| `handles` | L, R and T acquisition samples with `at`, `fd`, `mnt_id` and `pidfd` |
| `joint` | Checkpoint `at` and the three held `tasks` |
| `steps` | Ordered observations with `at`, `kind` and `value` |

Each pidfd sample carries `device`, `inode`, `pid` and `ns_pid`. The
acquisition event supplies the descriptor number and raw fdinfo.
Require a positive mount ID and inode and the complete namespace PID
vector from proc status, including R's inner PID 1 and T's inner PID.
Earlier outer-only examples remain valid for the order profile.
They fail this additional check. The device number is an authored
declaration. Each mount ID selects one device in this profile, and
all three device/inode pairs must be distinct. The held stops supply
the original parent, start ticks, namespace vectors, tracer and credentials.
Both stat and status at each referenced stop must show a tracing stop.

### What distinguishes the two waits for R

The profile takes one sample at each of 14 operations immediately after
normal cleanup begins. Each signal and each poll refers to its selected
handle. A wait includes the offered PID, UID, signal, code and status
together with the consumed PID and status. Values use the terminal
observation fields from the [PID namespace control](#24-preserved-pid-namespace-cleanup-result).

1. Check T's signal and tracer wait. The retained T handle is readable
   with mask 1, zombie state, tracer zero and a per-handle `ECHILD`.
2. After R's signal, require a pending global offer for R alongside
   T's retired handle. Its mask is 17, PID is −1, namespace vector is
   `[-1]` and the peek returns `ECHILD`. The same R offer must appear
   at the next operation, R's consumed tracer wait.
3. R is still readable with mask 1 and its original parent. After
   L's signal, require a fresh R zombie sample with the observer as
   parent and an available per-handle offer before R's parent wait.
   L's direct wait may intervene. Each parent wait precedes its
   corresponding retirement sample.
4. Require the final global `ECHILD` for the same observer and a fresh
   retirement sample for each of the three original handles.

The tracer and parent offers for R can have identical field values.
Their positions relative to R's readable state and adoption distinguish
them. The terminal checks admit 10 of the 120 permutations of the
five final parent operations. Of these, seven give `TRLR` and three give
`TRRL`. These counts describe the finite ordering test, not probabilities.

### Reproduce the checks

The [tests](../../tests/test_required_gate_idempotence_containment_v0.py)
include a complete example in `_q5_evidence_fixture`. A separate test
verifies the original pinned archive for run `52545395148/1` and applies
the same terminal checks to its observations. Combined wait samples
retain their original event positions. The control's A, B and C keep
their own identities. Only the role names change for that test.
The archive supplies no observation to either authored example.

```sh
python3 -B -m pytest -q tests/test_required_gate_idempotence_containment_v0.py -k test_q5_b2_cleanup_evidence_
```

For a complete section 25 packet with full fdinfo, use the same Bash
`args` array from the verify step. Supply independently selected
digests for the supplement and the additional reader. Exit 0 emits
one canonical consistency report. Exit 2 rejects the inputs.

```bash
reader=tools/check_required_gate_idempotence_containment_entry_cleanup_evidence_v0.py
python3 -I -B "$reader" "${args[@]}" --record-sha256 "$RECORD_SHA256" \
  --witness-file "$OUT/observations.json" --witness-sha256 "$WITNESS_SHA256" \
  --reader-sha256 "$READER_SHA256" > "$OUT/consistency.json"
```

`authored_evidence_consistent=true` concerns only the supplied bytes.
Actual handle continuity between observations, native collection,
host qualification, cleanup on incomplete prefixes and the twelve
paired operator applications remain open. The report preserves
`native_cleanup_verified=false`, `pid_namespace_teardown_verified=false`,
`operator_application_count=0`, `b2_complete=false`, `step5c_complete=false`,
`metric_pass=null` and `authority_effect=none`.

## 27. Continuations of normal cleanup prefixes

The [offline prefix reader](../../tools/required_gate_idempotence_containment_entry_cleanup_prefix_v0.py)
answers a narrow question. Given the staged ledger at a cut through
normal cleanup, which observation sequences may still complete the
specified order? For example, a cut immediately after T's tracer wait
requires a readability sample next. After that sample the same ledger
requires R's signal. After the signal the same ledger requires T's
retirement. A reader that sees only the ledger cannot choose among the
three.

### What the reader retains

Fix the profile and the sequence number of the normal begin record.
Count subsequent records from zero, excluding begin. Keep the four
kinds of information in the [section 25](#25-staged-cleanup-order-for-authored-lrt-traces)
ledger. These are the ordered wait pairs with their indices, R's adoption
index, the two lists of outstanding waits and removals, and the global
drain flag. Both lists can be empty before the final drain. R's tracer
wait leaves its parent wait outstanding.

The two profiles use different units for counting and for ledger indices.

- `authored_steps` uses the strict [section 26](#26-handle-identity-and-pending-waits-in-authored-cleanup)
  schedule. Each of the 14 steps has its own inner control index. The
  first eight steps are fixed. Interleave L's two parent operations and
  R's three parent operations in their respective orders, then drain.
  This permits ten words. A repeated readability sample permitted by the
  broader section 25 protocol lies outside this schedule.
- `control_rows` uses the [PID namespace control](#23-pid-namespace-cleanup-control)
  format. Use each original event index once. Each tracer wait includes its
  readability sample. L's parent wait includes retirement. R's parent wait
  includes both the prior adoption sample and retirement. A `+` in the
  output joins names within one indivisible row. These rows give a
  projection into the ledger fields, with the same index for observations
  in one row. The two final parent rows may occur in either order. The
  restoration row follows the modeled interval.

### Minimum extra information

For a valid prefix `p` let `F(p)` be the set of all remaining record
sequences that lead to a complete word. A complete word has one possible
suffix, the empty sequence, and no next record. For each fixed ledger,
count the distinct sets `F(p)` among prefixes with that ledger. A decoder
must distinguish at least the maximum such count. Otherwise two prefixes
with different futures would receive identical inputs.

| Profile | Full words | Distinct prefixes | Incomplete | Ledgers | Distinct futures | Minimum tag values |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Individual steps | 10 | 52 | 42 | 41 | 21 | 3 |
| Grouped rows | 2 | 13 | 11 | 10 | 11 | 2 |

The following lists give all record counts at which a ledger admits
multiple futures. Each parenthesized group shares one ledger.

- Individual steps have `(0, 1)`, `(2, 3, 4)` and `(6, 7, 8)`.
  The last two groups each require three values.
- Grouped rows have `(0, 1)`, `(2, 3)` and `(5, 6)`.
  Each group requires two values.

The reader enumerates all valid prefixes and compares the entire suffix
sets in each ledger class. Within each listed group the record count
modulo three for steps, or modulo two for grouped rows, distinguishes
every future. All other classes have a unique future. This attains the
lower bound with two fixed-width bits or one bit respectively. The bound
assumes a fixed ledger representation, a known begin index and no separate
current position. If the record count is already available, compute the
tag directly. No additional observation of a live process is needed for
this order question.

The tag cannot detect a missing event or prove a history was valid.
It selects a continuation class only after checking the prefix. The
bound does not cover arbitrary failures, retries, deadlines, extensions
of the event grammar or loss inside a combined row.

### Check the projection

Use `project(profile, begin_seq, prefix)` for a sequence of record names.
For controls that already passed the upstream checks through the cut,
`from_controls(controls, roles, ledger)` takes the inner controls starting
at the normal begin, the section 25 control report's `roles` and the
`cleanup_order` object at that cut. It cross-checks the projected ledger.
Use `recover(profile, begin_seq, ledger, phase)` to obtain the allowed
next records, remaining length, suffix count and structural end flag
from a summary. Treat those names as a description of valid data only.
The reader cannot authorize or perform a recovery operation.

```sh
reader=tools/required_gate_idempotence_containment_entry_cleanup_prefix_v0.py
python3 -I -B "$reader"
python3 -I -B "$reader" --artifact-sha256 92cdd300bf2d48d274f52bd3f4f5db2e2a2e1c9c29b480db4d8b9336e7d6ee8a
python3 -B -m pytest -q tests/test_required_gate_idempotence_containment_v0.py -k test_q5_b2_cleanup_prefix_
```

The first command studies both finite models. The second additionally
checks the pinned ZIP and service metadata, reconstructs the receipt
from the stored events, compares all three receipt copies and reads back
the two inputs. It omits the source inventory and reference report checks
performed by the [full section 24 verification](#24-preserved-pid-namespace-cleanup-result).
The command exits 0 for a successful analysis or 2 for invalid inputs.
The [tests](../../tests/test_required_gate_idempotence_containment_v0.py)
independently filter all 120 parent permutations and exercise each
single-record extension of every valid prefix.

For run `52545395148/1` the reader retains the ten cuts at records 12
through 21, without splitting any measured row. It maps A, B and C to
L, R and T by role for this projection. The measured final parent order
was A then B. The reversed order is a synthetic test only. At record 20
both pending lists are empty. Only record 21 supplies the global drain.
These cuts are projections of one complete recording. No interrupted
run was collected.

`word_complete` refers only to the ordering of names. The diagnostic
leaves offer validity, handle continuity and the underlying observations
to their respective checks. Native cleanup on interruption, namespace
teardown and all twelve paired operator applications remain open. The
report keeps `b2_complete=false`, `step5c_complete=false`,
`metric_pass=null` and `authority_effect=none`.

## 28. Evidence and history at a normal cleanup cut

Consider two authored traces after the eight fixed steps in
[section 27](#27-continuations-of-normal-cleanup-prefixes). Both record
`adopt_R`, `parent_R` and `parent_L`. One then records `retire_L` followed
by `retire_R`. The other records the two retirements in reverse order.
At step 13 both ledgers show the same waits and adoption, both lists of
pending tasks are empty, and both traces require `drain` next. Even the
exact step count cannot distinguish which handle retired first.

This difference matters when checking observations. Swapping the two
retirement samples and correcting their positions leaves the summary
unchanged. A verifier that compares only summaries could accept the
wrong sample for each control.

### Checking the recorded part

The [cut reader](../../tools/check_required_gate_idempotence_containment_entry_cleanup_cut_v0.py)
takes a [section 25 packet](#25-staged-cleanup-order-for-authored-lrt-traces)
whose event file ends at the cut. Supply a separate
[section 26 supplement](#26-handle-identity-and-pending-waits-in-authored-cleanup)
with the same six fields, profile and byte limit. Bind it to that packet's
record and event bytes. Include only the steps present, in order. The
first possible cut contains the joint checkpoint and normal
`cleanup_begin` with an empty `steps` list. A stream that ends at the
checkpoint alone has no such cut.

1. Reconstruct the packet. Require the joint checkpoint, snapshot coverage,
   loopback prefix and terminal task control. A partial replay must have
   exactly one diagnostic, `containment_entry_cleanup_incomplete`, at
   the end of each stream. Check the first failure and cleanup failure
   lists on both clocks. Reject earlier failures even when a rejected
   control would have left the ledger unchanged.
2. Check the three acquisitions and held tasks. Match every observation
   to its actual control by operation, role, outer position and value.
   Check the strict order and the staged ledger using inner indices.
   A repeated readability sample is outside this profile.
3. At T's retirement retain the global R offer until `trace_R`. At R's
   adoption retain the per-handle R offer until `parent_R`, even when L's
   wait or retirement intervenes. An unconsumed offer stays pending.
4. Decode the continuation from the ledger and phase. Independently
   recover the ordered names from the ledger and history tag below.
   At step 14 also require the original complete evidence check.

The report gives outer anchors, the unresolved offer if present, the
section 27 projection, the history tag and the original end diagnostic.
Only a complete trace has `terminal_evidence`. The reader accepts no
later observations and constructs no missing suffix.

### Recovering the history of names

Fix the profile and begin index. Assume a valid prefix, its section 27
ledger and one auxiliary state. The decoder receives no separate position
or event log. The state starts at zero and updates once per record.
The following counts group distinct name prefixes by equal decoder inputs.

| Profile | Prefixes | Ledger alone | Ledger and phase | Ledger and exact count | Ledger and history tag |
| --- | ---: | ---: | ---: | ---: | ---: |
| Individual steps | 52 | 41 | 46 | 46 | 52 |
| Grouped rows | 13 | 10 | 13 | 13 | 13 |

For individual steps, 40 of the 46 ledger-and-phase classes contain one
prefix each. The other six contain two each. To see the six pairs, order
`adopt_R`, `parent_R` and `parent_L` before either final retirement.
There are three orders because adoption precedes R's parent wait. Each
allows both retirement orders. The ambiguity remains after the final
drain, giving three pairs at length 13 and three at length 14. The tests
enumerate every legal interleaving and exclude further collisions.
Every counter updated solely by the number of steps has identical state
within each pair, regardless of its size. Both swapped controls use the same
operation (`pidfd_poll`) and mask (17). An update that reads only those
two fields also receives identical inputs. The distinguishing observation
in the following construction is the role of the retiring handle.

**Three states suffice for exact name history when the update can
recognize one event.** For individual steps, keep a state `z` modulo
three. On `retire_L` replace `z` by `−z`. On every other step advance
to `z + 1`. Before either final retirement this agrees with the ordinary
phase. The early collisions at lengths (0, 1), (2, 3, 4) and (6, 7, 8)
therefore remain separated. Starting at a common state `z`, L then R
gives `1 − z` and R then L gives `−1 − z`. Their difference is two
modulo three. The common drain preserves it. A ledger shared by the
three prefixes of lengths 2, 3 and 4 proves the matching lower bound.

For grouped rows, parity already separates every prefix within its
ledger class. The shared ledger at lengths 0 and 1 requires at least
two states. Count each original row once, including a combined row.

Use `history_tag(profile, word)` and
`recover_history(profile, begin_seq, ledger, tag)` for these finite
models. The ordinary `phase` still selects continuations in section 27.
Keep the two fields distinct. Recovering a name sequence from a valid
summary cannot authenticate field values, prove absence of dropped
observations or recover events inside a grouped row. Only the individual
step profile is accepted for the packet and supplement check.

### Reproduce the cut checks

Run the [offline tests](../../tests/test_required_gate_idempotence_containment_v0.py)
from the repository root. They use independent permutations and ledgers,
check all 42 partial and ten complete individual prefixes, and exercise
both complete wait orders and a partial packet through the CLI.

```sh
python3 -B -m pytest -q tests/test_required_gate_idempotence_containment_v0.py -k test_q5_b2_cleanup_cut_
```

For an independently selected packet use the section 25 verify arguments
for that cut. Supply the record and supplement digests and the digests
of the cut, evidence and prefix readers in sections 28, 26 and 27.

```bash
reader=tools/check_required_gate_idempotence_containment_entry_cleanup_cut_v0.py
python3 -I -B "$reader" "${args[@]}" --record-sha256 "$RECORD_SHA256" \
  --witness-file "$OUT/observations.json" --witness-sha256 "$WITNESS_SHA256" \
  --reader-sha256 "$CUT_READER_SHA256" --evidence-sha256 "$EVIDENCE_READER_SHA256" \
  --prefix-sha256 "$PREFIX_READER_SHA256" > "$OUT/cut.json"
```

Exit 1 emits a consistent but incomplete prefix. Exit 0 emits a complete
authored result after the global drain. Exit 2 rejects the input and
emits no report. A consistent cut establishes agreement of the supplied
bytes only. Actual interrupted cleanup, continuous handle identity,
namespace teardown, host qualification and all twelve paired operator
applications remain open. No execution is authorized. The report retains
`native_cleanup_verified=false`, `pid_namespace_teardown_verified=false`,
`operator_application_count=0`, `model_call_count=0`, `b2_complete=false`,
`step5c_complete=false`, `metric_pass=null` and `authority_effect=none`.

## 29. A wait result before its row

The [PID namespace recorder](../../tools/record_required_gate_idempotence_containment_entry_pid_namespace_v0.py)
records each successful terminal wait in two places. In `Attempt.consume` it appends the return
pair to `terminal_waits`, checks the PID and status, and advances to an
`after_*` operation. It then samples the task or the retained handle
and appends the grouped `wait` event. A failure during sampling can
leave a consumed status in the first log only.

### Two failures with the same recorded history

In the scripted fixture the last complete row is 18, the signal to A.
The observer has already consumed the tracer notifications for C and B.
Both parent waits are eligible. Let the next wait return successfully
and make the following handle sample fail with `EIO`.

| Last complete row | PIDs in the terminal log | Failing operation | Missing row |
| --- | --- | --- | --- |
| 18 | 403, 402, 401 | `after_direct_A` | A's parent wait and retirement |
| 18 | 403, 402, 402 | `after_adopt_B` | B's adoption, parent wait and retirement |

The event arrays through row 18 are byte-identical under canonical
encoding. Both logs have three entries, each with status 9. The second
402 in the last log belongs to the parent phase. The first belongs to
the tracer phase. The recorder's operation and returned PID must agree
with the same allowed next row. Swapping the two logs fails that check.

This gives a limit on the [section 28](#28-evidence-and-history-at-a-normal-cleanup-cut)
result. Any function of the completed rows and the exact log length
has identical inputs in these two cases. It cannot determine which
parent status was consumed. At this particular boundary, given that
one of the two expected waits returned, one bit distinguishing A from
B suffices to identify that status. The checker uses the existing PID,
status and operation. It leaves the missing sample and row absent.

### Evidence at the original row boundaries

The [offline reader](../../tools/check_required_gate_idempotence_containment_entry_cleanup_wait_v0.py)
has two inputs with different origins. In `preserved` mode it first
checks the entire [section 24 archive](#24-preserved-pid-namespace-cleanup-result),
including the source inventory, the three receipts and the stored
verification record. It then gives `check_rows` only rows 0 through
the requested boundary, for each index 12 through 21. The reader
checks the observer, births, joint task and namespace identities,
clocks, signals, offers, waits and handle samples available so far.
Each grouped wait occupies one index. A, B and C map to L, R and T
only in the [section 27 projection](#27-continuations-of-normal-cleanup-prefixes).

| Last row | Evidence available through this row |
| --- | --- |
| 16 | C's handle shows removal while B's tracer offer is visible. |
| 17 | The recorded tracer wait matches the offer at 16. |
| 18 | A was signalled. Either parent wait may come next. |
| 19 | The preserved control records A first. |
| 20 | Both parent waits are recorded and the two pending lists are empty. |
| 21 | The observer records the global drain and all three retired handles. |

Restoration of the saved subreaper bit at 22 is checked separately.
These are ten prefixes of one completed control. The original archive
contains no interrupted run. Only the scripted fixtures exercise both
final orders and failures inside a row.

### Reading a failure diagnostic

In `diagnostic` mode supply the original canonical JSON emitted on
standard error and its independently retained SHA-256. The reader checks
the pinned recorder sources and reconciles the stop log and every
completed wait with the event prefix. The supported operations are
`trace_C`, `trace_B`, `direct_A`, `adopt_B` and their `after_*` phases.
The table describes the additional result beyond the completed rows.

| Operation | Additional pair | Diagnostic state |
| --- | --- | --- |
| Before the `after_*` phase | None | `no_result_recorded` |
| Before the `after_*` phase | `[0, 0]` | `no_status_returned` |
| In the `after_*` phase | `[expected_pid, 9]` | `terminal_status_without_row` |

The middle case requires the recorder's consumption failure. The other
two cases cover an OS error or the recorder's deadline. A missing result
does not establish that no system call occurred. An unexpected status,
an incomplete birth, a failure outside these phases or a contradictory
log falls outside this profile.

`last_complete_row` describes the earlier record boundary. In particular,
an offer at row 16 can coexist with a later logged result for B before
row 17. The possible next rows in that projection describe normal
ordering only. A retry could consume another status. The reader
authorizes no action and never appends a row. It preserves the first
failure separately from the reported fallback waits, errors and pending
flags. The fallback outcome and any supplied run digest remain unverified.

### Offline replay

From a trusted checkout, run either command with the corresponding
previously selected input.

```bash
reader=tools/check_required_gate_idempotence_containment_entry_cleanup_wait_v0.py
pin=92cdd300bf2d48d274f52bd3f4f5db2e2a2e1c9c29b480db4d8b9336e7d6ee8a
python3 -I -S -B "$reader" preserved --artifact-sha256 "$pin"
python3 -I -S -B "$reader" diagnostic --diagnostic-file "$DIAGNOSTIC" \
  --diagnostic-sha256 "$DIAGNOSTIC_SHA256"
```

Exit 0 reports the preserved control. Exit 1 reports a consistent
failure diagnostic and leaves it incomplete. Exit 2 rejects the input
without a report. A digest binds the selected bytes. It cannot establish
who produced a diagnostic or whether the reported failure occurred.

The [tests](../../tests/test_required_gate_idempotence_containment_v0.py)
exercise the recorder's wait logic and diagnostic serialization with
scripted operating system calls. They check four wait positions, both
parent orders and three outcomes at each position.

```sh
python3 -B -m pytest -q tests/test_required_gate_idempotence_containment_v0.py -k test_q5_b2_cleanup_wait_
```

Actual interrupted cleanup, continuous handle observation, namespace
teardown, host qualification and all twelve operator pairs remain open
under [issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879).
The boundary retains `native_cleanup_verified=false`,
`pid_namespace_teardown_verified=false`, `operator_application_count=0`,
`model_call_count=0`, `b2_complete=false`, `step5c_complete=false`,
`metric_pass=null` and `authority_effect=none`.

## 30. Parent waits across fallback cleanup

After row 18 the observer has signalled all three tasks. C's handle has
shown retirement and the observer has consumed the tracer notifications
for C and B. It still expects two parent results, one for A and one for B.
After row 19 it has recorded one of those results. If the next parent
wait fails, which results can we account for when the recorder returns?

The [offline checker](../../tools/check_required_gate_idempotence_containment_entry_cleanup_fallback_v0.py)
takes the original failure diagnostic. It first applies the
[section 29 checks](#29-a-wait-result-before-its-row). The additional
profile covers interruptions inside the waits for rows 19 and 20 only.
Earlier failures can leave a different set of tasks to signal or reap.

### Accounting for each parent once

Use the outer PIDs from the joint observation at row 11. Read the
following sources in order. Each receipt reports its role, PID/status
pair, source name and zero-based index in that source.

| Source | Rule |
| --- | --- |
| `event_prefix` | Count a completed parent row once. Its copy in the terminal log is already checked. |
| `terminal_waits` | Count an additional positive result only when the interrupted operation and the pair agree. |
| `cleanup_waits` | Accept each remaining A or B once in either order, with raw status 9. |

The tracer wait for B and the parent wait for B share a PID. Only the
latter counts here. An absent return and a zero return contribute no
receipt. The former leaves the call outcome unknown. A role listed in
`parents_without_receipts` has no matching return in these records.
This list gives no instruction to wait again.

The [abort loop](../../tools/record_required_gate_idempotence_containment_entry_traced_cleanup_v0.py)
inherits the cleanup deadline. With the same working monotonic clock,
an already expired deadline stops the loop before its first wait.
The checker requires an empty fallback log, one fallback deadline
error and pending removal in this case. The first deadline error ends
the loop. Other error strings remain unverified.

The checker rejects a cleared removal flag with a missing parent
result. Both results can be present while removal and restoration
are still pending.

### Five failures with the same diagnostic

In one scripted example the observer consumes A's status and loses its
next handle sample. The last complete row is 18. The fallback loop then
records B's parent status. Inject one additional I/O error at any one
of the following calls. The test records the preceding successful
checkpoints separately from the recorder's standard error.

| Failing call | Completed checkpoints after the last parent result |
| --- | --- |
| Next global wait | None |
| Sample A's handle | Global wait returned `ECHILD` |
| Sample B's handle | `ECHILD`, A |
| Sample C's handle | `ECHILD`, A, B |
| Global non-consuming check | `ECHILD`, A, B, C |

The five complete diagnostics are byte-identical. The original failure,
both wait logs, the fallback error and both pending flags agree. Even
the question of whether the global wait returned `ECHILD` has different
answers for identical input. The [recorder](../../tools/record_required_gate_idempotence_containment_entry_pid_namespace_v0.py)
clears its removal flag only after all three handle checks and the
global check succeed.

For these five cases a separate count of completed checkpoints, from
zero through four, identifies the failing call. Fewer than five values
would assign the same value to at least two cases. Thus a fixed-width
label requires three bits. A single bit suffices for the narrower
question about `ECHILD`. The current diagnostic carries neither value.
Only the test harness observes the checkpoints. This calculation assumes
the indicated call order and one injected fallback failure. It makes no
claim about which errors a particular kernel will produce.

### Reproduction and limits

From a trusted checkout, use the original canonical JSON from standard
error and its separately retained digest.

```bash
reader=tools/check_required_gate_idempotence_containment_entry_cleanup_fallback_v0.py
python3 -I -S -B "$reader" --diagnostic-file "$DIAGNOSTIC" \
  --diagnostic-sha256 "$DIAGNOSTIC_SHA256"
```

Exit 1 emits a consistent, incomplete diagnostic. Exit 2 rejects the
input without a report. A cleared flag describes the recorder's claim.
The returned data cannot independently verify the fallback observations
or the restored subreaper bit. A matching pair never fills a missing
event row. The original failure stands.

The [regressions](../../tests/test_required_gate_idempotence_containment_v0.py)
drive the existing cleanup and abort code with scripted system calls.
They repeat the five failures for both parent orders and both interrupted
rows. A separate enumeration checks the two orders, two rows, three
primary outcomes, two removal flags and all sequences of length zero
through three over A, B, C and a foreign PID. Of 2,040 combinations,
50 satisfy the receipt rules and 1,990 fail. The counts describe the enumerated inputs only.

```bash
python3 -B -m pytest -q tests/test_required_gate_idempotence_containment_v0.py -k test_q5_b2_cleanup_fallback_
```

The [preserved control](#24-preserved-pid-namespace-cleanup-result)
completed successfully. Its identifiers and timestamps also serve as
scripted test inputs. No native interruption was observed. Verification
of interrupted cleanup, handle continuity, namespace teardown, host
qualification and all twelve operator pairs remains open under
[issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879).
The boundary retains `native_cleanup_verified=false`,
`pid_namespace_teardown_verified=false`, `operator_application_count=0`,
`model_call_count=0`, `b2_complete=false`, `step5c_complete=false`,
`metric_pass=null` and `authority_effect=none`.

## 31. Five fallback checkpoints with repeated waits

Can the total number of calls distinguish the five failures in
[section 30](#30-parent-waits-across-fallback-cleanup)? With one parent
result outstanding, all five failures can occur on **call six** of the
scripted fallback. The recorder emits exactly the same bytes in each
case. Even a counter with unlimited range loses the distinction if its
only input is the number of calls.

### What the observer measures

The [test harness](../../tests/test_required_gate_idempotence_containment_v0.py)
wraps the scripted calls during the existing `abort()` only. It passes
each return or exception to a passive observer and preserves the
recorder's diagnostic separately. The observer never receives the
injected fault name. Count one call for each global wait, each
`removal(fd)` sample and the final global peek. A handle sample can
itself contain several system calls.

The primary failure is an I/O error after a checked parent return and
before row 19 or 20 is complete. Both parent results appear somewhere
in the three sources checked in section 30. Both pending flags remain
set. There is one fallback error, also I/O, and no run claim.

If the interrupted row is 19, fallback records the remaining parent
result (`P`). The script allows zero through four empty `(0, 0)` returns
(`Z`) before that result. The abort loop takes another turn on each
empty return without adding it to the diagnostic. If the interrupted
row is 20, both results are already accounted for at handoff. This
profile then permits neither `Z` nor `P`. These bounds define the test
population and make no prediction about scheduling on a host.

After the last parent result, `E` denotes a global wait that raises
`ChildProcessError(ECHILD)`. Letters `A`, `B` and `C` denote successful
samples of the corresponding retained handle, in that order. The
following examples all start from the same interruption at row 19.
Each word excludes the sixth call, which raises `OSError(EIO)`.

| First five outcomes | Failing call | Phase |
| --- | --- | --- |
| `ZZZZP` | Global wait | 0 |
| `ZZZPE` | Sample A | 1 |
| `ZZPEA` | Sample B | 2 |
| `ZPEAB` | Sample C | 3 |
| `PEABC` | Global peek | 4 |

### Minimum information given the call count

Let `j` be the length of the completed prefix of `EABC`. The online
label starts at zero, stays there through empty waits and the parent
return, changes to one at `E` and advances once per completed handle
sample. A failing call leaves it unchanged.

For row 19 with `z` empty waits, the total including the failure is
`n = 2 + z + j`. Fix an upper bound `r` on `z`, from zero to four.
For a given `n`, possible phases form an interval of at most `r + 1`
consecutive integers. At `n = 2 + r` every phase from zero through
`r` occurs with identical diagnostic bytes. Thus exactly `r + 1`
labels are necessary and sufficient alongside the count. The residue
of `j` modulo `r + 1` separates every such interval. For row 20,
`n = 1 + j` and the count already suffices.

With four permitted empty waits, exact classification needs five
values, or three fixed-width bits. One bit still answers whether the
global wait reported `ECHILD`. These sizes apply to classification of
valid traces. They exclude the observations needed to check validity.

### Checking the observations

The [offline reader](../../tools/check_required_gate_idempotence_containment_entry_cleanup_checkpoint_v0.py)
checks the diagnostic through the [fallback reader](../../tools/check_required_gate_idempotence_containment_entry_cleanup_fallback_v0.py).
It then checks the complete ordered calls against the diagnostic and
the joint task identities from row 11. It verifies the global wait
arguments, every empty return, the exact remaining PID and status when
present, the exception type and number, and the full returned handle
samples. A failed sample has a target and an exception, with no claimed
result. A missing suffix never establishes an error. The reader requires
an explicit final I/O error at the next call and compares the resulting
phase with the separately recorded label.

Swapping A's and B's retired samples preserves their unordered values,
the phase, the target order and the diagnostic. Both samples have poll
mask 17, retired PID fields and an empty peek. The scripted recorder
reaches the same failing global peek. The reader rejects the swap
because the device and inode pair must match the specific task.

The trace carries the diagnostic's size and digest. Supply a separate
expected digest for each file. Several valid traces can match the same
diagnostic. Selecting a trace by digest cannot establish that the two
files came from the same attempt. An old diagnostic alone remains
ambiguous. The live recorder produces no companion file.

```bash
reader=tools/check_required_gate_idempotence_containment_entry_cleanup_checkpoint_v0.py
python3 -I -S -B "$reader" --diagnostic-file "$DIAGNOSTIC" \
  --diagnostic-sha256 "$DIAGNOSTIC_SHA256" --trace-file "$TRACE" \
  --trace-sha256 "$TRACE_SHA256"
```

Exit 1 emits the incomplete diagnostic with a `scripted_observation`.
Exit 2 rejects the input without a report. A consistent trace preserves
the original error, the missing normal row and both pending flags.

### Reproduction and limits

```bash
python3 -B -m pytest -q tests/test_required_gate_idempotence_containment_v0.py -k test_q5_b2_cleanup_checkpoint_
```

The tests cover four birth notification orders, two parent orders and
two original subreaper values. For each of these 16 settings, row 19
gives 25 traces and row 20 gives five, for 480 trials. A separate test
pairs every word of length zero through four over `E,A,B,C` with all
five possible failing calls after both receipts. Exactly five of the
1,705 combinations pass. The tests also check stale pins, substitution,
missing observations and changes during reading.

The [preserved control](#24-preserved-pid-namespace-cleanup-result)
supplies additional scripted inputs only. No native interruption,
continuous handle observation, namespace teardown, restored state or
host qualification has been verified here. All twelve operator pairs
remain open under [issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879).
The boundary retains `native_cleanup_verified=false`,
`pid_namespace_teardown_verified=false`, `operator_application_count=0`,
`model_call_count=0`, `b2_complete=false`, `step5c_complete=false`,
`metric_pass=null` and `authority_effect=none`.

## 32. Pairing scripted trials with fallback traces

Which trial stopped on the global peek? In the five examples from
[section 31](#31-five-fallback-checkpoints-with-repeated-waits), a trace
identifies the failing call. All five trials have the same diagnostic
bytes and all five traces contain six calls. With the traces shuffled
and their original filenames and order discarded, any trace is
compatible with any of the five diagnostics.

### What the harness observes

The [harness](../../tests/test_required_gate_idempotence_containment_v0.py) chooses
five distinct trial IDs before assigning the scripted faults. A trial ID
is an opaque 64-character lowercase hexadecimal value. The controller
must keep it unique within the batch. The observer never receives the
selected fault name.

1. Bind the observer to the fresh recorder attempt before the scripted
   retirement starts. Record the primary exception object and freeze the
   normal prefix, wait results, handles, task identities, retirement
   state and deadlines at entry to `abort()`.
2. Collect the existing checkpoint trace from calls made during that
   attempt. Check that the terminal exception is the one leaving
   `abort()` and that the frozen fields still match. Both errors can
   have errno 5, so comparing errno alone would lose their identities.
3. At the recorder's stderr write, check the original exception object,
   frozen fields, fallback waits and cleanup failures. The harness
   checks exit 2, empty stdout, absence of an output packet and exact
   stderr readback before collecting the pair digest. The observer is
   single-use. A failed transition invalidates it.

The controller keeps the trial ID and pair digest separately from the
two candidate files. The digest covers the canonical JSON object with
`profile` set to `b2_scripted_fallback_pair_v0`, `trial_id`,
`checkpoint_reader_sha256`, and the two named bindings `diagnostic`
and `trace`. Each binding carries the size in bytes and SHA-256 of
the original bytes. The encoding uses sorted keys, compact separators,
ASCII and one trailing newline.

### How much association information is missing?

Assume a known complete pool of five distinct valid traces, five
known slots, one trace per slot and no other ordering information.
There are 5! = 120 possible assignments. Fixing any k correct
slot-to-trace equalities leaves exactly (5 − k)! permutations of the
remaining slots.

| Fixed pairs | Possible assignments |
| ---: | ---: |
| 0 | 120 |
| 1 | 24 |
| 2 | 6 |
| 3 | 2 |
| 4 | 1 |
| 5 | 1 |

Four exact pairs suffice under these assumptions. With only three, the
two remaining traces can still be exchanged. For a single fixed-width
code specifying the whole permutation, seven bits are necessary and
sufficient. Six bits encode 64 choices. Ranking the permutations in
lexicographic order gives codes 0 through 119. This bound concerns the
assignment alone. The reader checks every supplied pair individually
and never infers an absent file or an unobserved event.

The tests run all 120 permutations and every subset of fixed slots
in each of 16 settings (four birth orders, two parent orders and two
initial subreaper values). They also repeat each fault at row 20 under
two distinct trial IDs. In each repeat the two files are byte-identical
across trials. Their physical exchange cannot be detected from those
files, even though the retained pair digests differ.

### Offline replay and limits

Use the [pair reader](../../tools/check_required_gate_idempotence_containment_entry_cleanup_pair_v0.py)
with the ID and digest saved by the controller at capture time.

```bash
reader=tools/check_required_gate_idempotence_containment_entry_cleanup_pair_v0.py
python3 -I -S -B "$reader" --diagnostic-file "$DIAGNOSTIC" \
  --trace-file "$TRACE" --trial-id "$TRIAL_ID" --pair-sha256 "$PAIR_SHA256"
python3 -B -m pytest -q tests/test_required_gate_idempotence_containment_v0.py -k test_q5_b2_cleanup_pair_
```

Exit 1 emits a report for the matching failed trial. Exit 2 rejects
the input without a report. A matching digest still requires the
complete checkpoint validation. Replacing the independently held
selection along with the files is outside this check. Earlier callers
who retained both file digests per trial already had sufficient
information for byte comparison. The new observer checks the handoff
during the scripted run and binds that selection to the assigned slot.

The report retains `same_attempt_authenticated=false`,
`actual_interruption_observed=false`, `fallback_verified=false`,
`missing_row_reconstructed=false`, `recovery_authorized=false` and
`authority_effect=none`. The native recorder is unchanged. Native
interruption and all twelve operator pairs remain open under
[issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879).

## 33. Forecasting the sixth cleanup operation

Can the phase rule from [section 31](#31-five-fallback-checkpoints-with-repeated-waits)
identify the next operation **before it starts**, with real Linux wait
results? This local control allows the sixth operation to finish so that
the prediction can be scored against the actual call.

### Controlled inputs and measured outcomes

The [recorder](../../tools/record_required_gate_idempotence_containment_entry_cleanup_forecast_v0.py)
creates three direct children in order A, B, C. Each waits for one
byte on a private pipe, with a timeout. The parent keeps all three
pidfds and reaps C and one of A or B before measurement. The other
child stays alive for exactly `z` empty global waits. The controller
then releases it and waits for pidfd readiness before the next wait.
Ten fresh groups cover both outstanding roles and all five values of
`z` from zero to four. The schedule is fixed in the source.

This exercises the existing `abort()` wait loop and `confirm()` checks.
Emergency signalling is disabled for this fixture. The children exit
normally. The fixture uses no tracing, adoption, namespace setup or
subreaper change. A wait, a complete handle sample and a global peek
each count as one operation. Setup, release barriers and operations
inside a handle sample are outside this count.

Write `Z` for an empty wait, `P` for the one remaining exit receipt,
`E` for a global wait raising `ECHILD`, and `A B C` for completed
handle samples. A per-handle `ECHILD` stays inside its sample. The final
global peek is `G`. The required complete sequence is `Z^z P E A B C G`.

The predictor receives the completed receipt, global wait exhaustion
and each completed sample as event types. It has no slot, delay, role,
clock, call count or upcoming target as input. Each of its five choices
is recorded after the preceding operation ends and before control
returns to the loop. At the cut after five operations, the number of
completed symbols of `EABC` is `j = 4 - z`.

| First five outcomes | Phase j | Next operation | Global ECHILD already seen |
| --- | ---: | --- | --- |
| `ZZZZP` | 0 | Global wait | No |
| `ZZZPE` | 1 | Sample A | Yes |
| `ZZPEA` | 2 | Sample B | Yes |
| `ZPEAB` | 3 | Sample C | Yes |
| `PEABC` | 4 | Global peek | Yes |

For either outstanding role, the completed count, role of the single
exit receipt and exit status are identical in all five rows. A decoder
given just that projection must give the same answer in all five.
Distinguishing the five targets needs five labels (three fixed-width
bits), and the phase supplies them. The Boolean question in the last
column needs one bit. This comparison drops task IDs, handle identities
and times. The raw traces differ. The control checks the next operation
on a fixed path and makes no prediction about scheduling or failures.

### Capture and replay

Run the [tests](../../tests/test_required_gate_idempotence_containment_v0.py)
with inert fixtures. They do not start the live control.

```bash
python3 -B -m pytest -q tests/test_required_gate_idempotence_containment_v0.py -k test_q5_b2_cleanup_forecast_
```

Local capture is optional. Use a fresh, single-threaded interpreter on
Linux x86-64 with glibc, procfs, pidfds and 100 clock ticks per second.
The recorder rejects a pre-existing child and a GitHub Actions environment.
Compare the source digest with an independently reviewed value and set
`SOURCE` to that value before capture.

```bash
reader=tools/check_required_gate_idempotence_containment_entry_cleanup_forecast_v0.py
recorder=tools/record_required_gate_idempotence_containment_entry_cleanup_forecast_v0.py
python3 -I -S -B "$reader" --print-source
WORK=$(mktemp -d)
python3 -I -S -B "$recorder" --local-direct-children --source-sha256 "$SOURCE" > "$WORK/packet.json"
sha256sum "$WORK/packet.json"
```

Retain the source and packet digests separately. Set `PACKET` to the
retained packet digest for offline replay with the
[reader](../../tools/check_required_gate_idempotence_containment_entry_cleanup_forecast_v0.py).

```bash
python3 -I -S -B "$reader" --source-sha256 "$SOURCE" \
  --packet-file "$WORK/packet.json" --packet-sha256 "$PACKET"
```

The reader treats recorded PIDs as data. It checks the full batch,
task and handle identities, order, release times, actual outcomes,
observer endpoints and every forecast against the recorded operation
intervals. Exit 0 emits the report. Exit 2 rejects the selection or
data without a report. A digest and internal clock order alone cannot
authenticate physical execution or establish when a file was written.

The direct-child control does not reproduce an interrupted B2 run.
The inherited native flags describe the B2 target. They remain false.
The report keeps `actual_interruption_observed=false`,
`fallback_verified=false`, `metric_pass=null` and `authority_effect=none`.
Native interruption and the twelve operator pairs remain open under
[issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879).

## 34. Interrupting the sixth cleanup operation

[Section 33](#33-forecasting-the-sixth-cleanup-operation) predicts which
operation the loop will enter next. If the loop stops before it gets the
result, can its wait log and a fresh inspection tell us whether the
wrapper already saw that result?

### Two cuts at the same operation

The [recorder](../../tools/record_required_gate_idempotence_containment_entry_cleanup_interrupt_v0.py)
runs the existing fallback loop with three direct children. Each child
acknowledges startup over a pipe before the parent samples it. C and one
of A or B exit and are reaped during setup. The remaining role is called
`pending` throughout the report, even after its status has been collected.
A separate pipe controls when that child exits. No child receives a signal
from the observer.

After five completed operations the observer enters a sixth wrapper.
The wrapper raises `SIGUSR1` in the observer itself at one of two points.

| Cut | State when the observer raises the signal | Has the outer loop received outcome six? |
| --- | --- | --- |
| Before | The wrapper has recorded its target and has yet to call it. | No |
| After | The wrapper has recorded the return value or caught the expected global `ECHILD`. | No |

The handler records whether the wrapper has stored an outcome and raises
a dedicated exception. The recorder restores the previous handler, saves
the outer wait log, samples all three retained pidfds and performs a
global `WNOWAIT` peek before any additional reap. A handle sample counts
as one operation, including its internal peek. Setup, release barriers
and the post-stop survey are outside the count.

Each pair uses two fresh groups of children. The order of the two cuts
alternates across pairs. The ten schedules from section 33 give **20
scored entries**. The predictor receives completed events only. Its last
choice must precede entry into wrapper six, including when the wrapper
stops before dispatch. The score concerns the target entered. The two
extra pairs below exercise a consuming wait without scoring a forecast.

### What the reduced observation can recover

Keep the initially pending role, wrapper entry count, outer wait log
with role and status, three post-stop poll masks in A/B/C order and the
role offered by the global peek, if any. Drop the schedule, clocks,
numeric identities, full prefix, forecasts and internal wrapper record.

For either fixed role `r`, the reduced observation in all five rows is
`(r, 6, [(r, 0)], [17, 17, 17], no offer)` at both cuts. Here `17`
means `POLLIN | POLLHUP`. Symbols follow section 33.

| Completed prefix | Sixth target | Outcome recorded only at the after cut |
| --- | --- | --- |
| `ZZZZP` | Global wait | `ChildProcessError(ECHILD)` |
| `ZZZPE` | Sample A | Retired A |
| `ZZPEA` | Sample B | Retired B |
| `ZPEAB` | Sample C | Retired C |
| `PEABC` | Global peek | No child |

For one fixed observation, the joint question *which target and had the
wrapper seen its outcome?* has ten possible answers. Three fixed-width
bits give at most eight labels. Four suffice by encoding the phase from
section 33 and the handler's `outcome_seen` bit. With the target already
known, both answers still occur and **one additional bit** is necessary
and sufficient. The raw traces retain the distinctions. This bound
applies to classifying valid observations at these two cuts. It does
not authenticate a trace or specify a crash-safe logging protocol.

### Consuming wait as a control

For each role, let the first five waits return empty (`ZZZZZ`). Release
the child and establish pidfd readiness before wrapper six in both runs.
The outer wait log is empty at both cuts.

| Cut | Pending pidfd poll | Global peek | Additional reap |
| --- | ---: | --- | --- |
| Before the positive wait | 1 | Pending role, exit status 0 | Once, after the survey |
| After the positive wait | 17 | `ECHILD` | None |

Here the wait consumes the only remaining exit status. The survey
distinguishes the two cuts even though the outer log is empty. The
recorder never inserts the inner result into that log.

### Reproduce the control locally

The [regression tests](../../tests/test_required_gate_idempotence_containment_v0.py)
use inert inputs and simulated delivery.

```bash
python3 -B -m pytest -q tests/test_required_gate_idempotence_containment_v0.py -k test_q5_b2_cleanup_interrupt_
```

For optional live capture, use a fresh, single-threaded CPython process
on Linux x86-64 with glibc, procfs, pidfds and 100 clock ticks per second.
The recorder requires a default, unblocked, nonpending `SIGUSR1` and
rejects an existing child or a GitHub Actions environment. Compare the
printed source digest with an independently reviewed value and set
`SOURCE` to that value before capture.

```bash
reader=tools/check_required_gate_idempotence_containment_entry_cleanup_interrupt_v0.py
recorder=tools/record_required_gate_idempotence_containment_entry_cleanup_interrupt_v0.py
python3 -I -S -B "$reader" --print-source
WORK=$(mktemp -d)
python3 -I -S -B "$recorder" --local-self-signal --source-sha256 "$SOURCE" > "$WORK/packet.json"
sha256sum "$WORK/packet.json"
```

Retain both digests separately. Set `PACKET` to the retained packet
digest. The [offline reader](../../tools/check_required_gate_idempotence_containment_entry_cleanup_interrupt_v0.py)
uses recorded PIDs only as data. It reconstructs the target from the
prefix, checks the forecast times, handler record, wait log, retained
handle identities, survey, final reap and observer endpoints, then
compares the two cuts. Exit 0 emits a complete report. Exit 2 rejects
invalid input without a report.

```bash
python3 -I -S -B "$reader" --source-sha256 "$SOURCE" \
  --packet-file "$WORK/packet.json" --packet-sha256 "$PACKET"
```

The signal stops a Python wrapper at a chosen boundary. The interval
between kernel completion and storage of a result is untested. This
control establishes neither an in-flight `EINTR` result nor recovery
from an interrupted native B2 acquisition. The inherited B2 flags
remain `actual_interruption_observed=false`, `fallback_verified=false`,
`b2_complete=false`, `metric_pass=null` and `authority_effect=none`.
The twelve operator pairs and [issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879)
remain open.

## 35. Missing waits in a completed cleanup order

The [offline checker](../../tools/check_required_gate_idempotence_containment_entry_cleanup_gap_v0.py)
asks which terminal wait was lost when a log preserves only the ordered
roles of its surviving waits. In the traced controls a task can produce
a tracer notification and a parent wait with the same PID and status.
The two waits discharge different obligations.

### Observation and scope

The checker verifies the three original ZIPs, source selections and
verification records from sections 20, 22 and 24. It repeats the payload
permutations from [section 25](#25-staged-cleanup-order-for-authored-lrt-traces)
in the original event slots. The three measured orders are `ACB`,
`CCBAB` and `CBAB` respectively. The other nine accepted orders are
synthetic. Every deletion below is simulated in memory.

Assume a complete accepted order in a known control family. Each case
consists of that order and a subset of its terminal waits to delete.
Wait ordinals start at one and exclude signals, samples and other events.
The base observation consists of the family and the surviving role string.
It excludes times, ordinals, phase tags, poll masks, the original order,
other events and any private copy of a lost receipt. The experiment
models information loss after completion. It cannot determine whether
a real interruption prevented a wait from running.

A target is resolved only when it is constant over **all** cases with the
same observation. Counts refer to cases, with no frequency or probability
assumption. The targets are the missing role multiset, the missing
(role, tracer or parent) multiset and the complete wait order together
with the deleted ordinals. The last target excludes the order of other
operations and all raw bytes.

| Exactly one lost wait | Orders | Cases | Role | Role and phase | Order and lost ordinal |
| --- | ---: | ---: | ---: | ---: | ---: |
| Untraced | 6 | 18 | 18 | 18 | 0 |
| Traced, shared PID namespace | 4 | 20 | 20 | 10 | 2 |
| Traced, nested PID namespace | 2 | 8 | 8 | 5 | 3 |
| Total | 12 | 46 | 46 | 33 | 5 |

For example, the nested control has three sources of the surviving
string `CBA`. The masks are the samples attached to the surviving waits,
in their original relative order. They are excluded from the base key.

| Complete order | Lost ordinal | Lost event | Surviving masks |
| --- | ---: | --- | --- |
| `CBAB` | 4 | B parent | 1, 1, 17 |
| `CBBA` | 2 | B tracer | 1, 17, 17 |
| `CBBA` | 3 | B parent | 1, 1, 17 |

The second and third cases start from the same word. Any summary solely
of that word still leaves their missing phases ambiguous. The first and
third cases have equal surviving masks, yet their missing ordinals differ.
Within this control C has one external tracer wait. Its later retirement
does not add an external parent wait.

### Side information in the finite model

Each family fixes its full multiset. Subtracting surviving role counts
therefore gives the missing role counts. The following tight bounds
assume reliable additional data available to the decoder. Some codes
require the original ordinals or an independently retained order index.

| Target | Exactly one deletion | One or more deletions |
| --- | ---: | ---: |
| Missing role multiset | 0 bits | 0 bits |
| Missing role and phase multiset | 1 bit | 2 bits |
| Wait order and deletion positions | 2 bits | 4 bits |

For each observation let `k` be the number of distinct target values.
Any fixed-width supplement needs at least `ceil(log2(k))` bits for
that observation. The following witnesses and encodings attain the
worst-case bounds across these three families.

- For one deletion, `CBA` above requires a phase distinction. In the
  validated wait rows, tracer samples have mask 1 and parent samples
  have mask 17. The parity of the number of surviving tracer samples,
  compared with the known total parity, determines the missing phase.
  This use of masks is specific to these wait rows.
- The shared-namespace observation `CCBA` has four possible pairs of
  order and deleted ordinal. The sum of surviving wait ordinals modulo
  four separates the pairs for every single-deletion observation in
  the enumeration. Knowing the full ordinals works as well.
- Under unrestricted nonempty deletions, shared-namespace `CB` has
  four missing typed multisets and fourteen order/position pairs.
  Two flags indicating whether the B and C tracer rows survive determine
  the typed multiset by subtraction. For the full target, retain the
  complete order index as well. The shared-namespace family has four
  orders and needs at most two index bits plus two flags. The nested
  family has two orders and only B repeats. The untraced family has six
  orders with distinct roles, so its order index alone suffices.
  With the order fixed, the surviving multiplicities and tracer flags
  select the exact positions of every repeated role.

There are `6 × (2³ − 1) + 4 × (2⁵ − 1) + 2 × (2⁴ − 1) = 196` cases
with losses, including the 46 single deletions. The base observation
resolves the three targets in 196, 102 and 6 cases respectively.
Keeping every surviving ordinal resolves the full target in 108 cases.
For example, losing both final waits leaves the same first two slots in
`CBAB` and `CBBA`. The report also includes the 12 intact orders as a
separate comparison with 208 total cases.

### Evidence boundary and regression

The original event readers reject all 196 shortened streams at the
event-count check even after resequencing. A separate
[regression](../../tests/test_required_gate_idempotence_containment_v0.py)
uses the authored L/R/T state machine. All ten valid interleavings
of the final chains pass its normal cleanup checks. Seven have wait
order `TRLR` and three have `TRRL`. Each has fifteen nonempty subsets
of its four waits. Removing only those waits while retaining signals,
polls, adoption and the final drain gives 150 incomplete results.
The test resequences the events and requires a recorded first failure,
cleanup diagnostics, no completed drain and no acceptance. These
interleavings exercise the staged reader separately from the grouped
archive events. Their counts are not added to the 196.

Run from the repository root with the preserved files in place.

```bash
python3 -I -S -B tools/check_required_gate_idempotence_containment_entry_cleanup_gap_v0.py
python3 -m pytest -q tests/test_required_gate_idempotence_containment_v0.py -k test_q5_b2_cleanup_gap_
```

The checker accepts no arguments. Exit 0 emits a deterministic diagnostic
report. Exit 2 emits no report. A role or phase inference cannot supply
a raw receipt, certify a cleanup, or establish the ordering of a syscall
and the first store of its result. No runtime recording channel is added.
The original native acquisition, all twelve operator pairs and
[issue #2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879)
remain open. The report keeps `b2_complete=false`, `step5c_complete=false`,
`metric_pass=null` and `authority_effect=none`.
