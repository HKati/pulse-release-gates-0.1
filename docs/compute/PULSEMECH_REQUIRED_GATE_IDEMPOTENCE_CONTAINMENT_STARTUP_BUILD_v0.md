# B2 containment startup helper: recorded compile-only build v0

## Purpose and place in the plan

This unit supplies a recorded build route for the existing
[containment startup helper](../../tools/required_gate_idempotence_containment_startup_v0.c).
It follows the worker/collector request preparation merged in
[#3093](https://github.com/HKati/pulse-release-gates-0.1/pull/3093), at source
`61d125c1916a3c88c349806ecdb4979474a8371c`.

The [B2 exit plan](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_B2_EXIT_PLAN_v0.md)
lists startup-helper/build admission in `CONTAINMENT_ORIGINAL`. The helper's
[source contract](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_STARTUP_v0.md#compile-only-validation)
already permits temporary compile-only checks. Those checks did not preserve a
selected repeated build. The earlier
[task-probe build](PULSEMECH_REQUIRED_GATE_IDEMPOTENCE_CONTAINMENT_TASK_PROBE_BUILD_RUN_46632758372_v0.md)
compiled a different C program and does not supply these helper bytes.

The endpoint here is a **recorded repeated helper build under the explicitly
accepted limited build policy**. A completed record makes exact helper bytes
available for later selection. It does not admit an executed helper, qualify a
host, resolve the case-20 refusal or complete original containment.

## Fixed selection

| Item | Selection |
| --- | --- |
| Source | `tools/required_gate_idempotence_containment_startup_v0.c` |
| Source size | 27,461 bytes |
| Source SHA-256 | `0ae15697c524fc13c2ac0f04d2a1c1d44c7e5952e6b285a4add2799a740d4409` |
| Recipe | The existing authored startup contract's freestanding, static GCC flags |
| Source/output names | `helper.c` and `helper.elf` in each owned build directory |
| Build directories | `build-1` and `build-2`, newly created within one private attempt |
| Compiler | An externally selected canonical absolute ELF path and SHA-256 |
| Compiler invocation | The same pinned read-only file descriptor for both builds |
| Build budget | Two compiler invocations maximum; 30 seconds per invocation; no retry |
| Cleanup budget | Five seconds for each invocation's owned process-group cleanup |
| Output limits | 64 KiB stdout, 64 KiB stderr and 256 KiB helper ELF per build |
| Record limit | 2 MiB canonical JSON |

The exact recipe is:

```text
-std=c11 -O2 -Wall -Wextra -Werror
-ffreestanding -fno-builtin -fno-stack-protector
-fno-pie -no-pie
-fno-asynchronous-unwind-tables -fno-unwind-tables
-nostdlib -static
-Wl,--build-id=none -Wl,-z,noexecstack -Wl,-e,_start
```

The environment is fixed to `PATH=/usr/bin:/bin`, `LC_ALL=C`, `TZ=UTC`,
`SOURCE_DATE_EPOCH=0` and `TMPDIR=.`. These compiler dependencies remain an
explicit builder trust assumption. Pinning the compiler executable does not
authenticate its assembler, linker, loader, libraries or other dependency
closure. The Python interpreter and installed checker dependencies also belong
to the declared build/check environment; they are not the selected B2 runtime.

## Implementation and evidence

| File | Responsibility |
| --- | --- |
| [Builder](../../tools/build_required_gate_idempotence_containment_startup_v0.py) | Pin the selected compiler, preserve the two fixed attempts and their bounded process observations, and stop on the first failure. |
| [Independent checker](../../tools/check_required_gate_idempotence_containment_startup_build_v0.py) | Reconstruct the fixed request, verify the record and inspect the retained compiler, source and output files without importing the builder. |
| [Build policy](required_gate_idempotence_containment_startup_build_v0/build_policy_v0.json) | Define the exact source, recipe, limits, accepted evidence origin and limited claim. |
| [Closed schema](../../schemas/required_gate_idempotence_containment_startup_build_v0.schema.json) | Describe the record's closed structure and bounded fields. |
| [Manual workflow](../../.github/workflows/required_gate_idempotence_containment_startup_build_v0.yml) | Preserve one owner-selected build attempt and two fresh checker reports. |
| [Focused tests](../../tests/test_required_gate_idempotence_containment_startup_build_v0.py) | Exercise the build/check boundary, incomplete prefixes, preservation substitutions and malformed inputs. |

The completed attempt contains seven files: `policy.json`, `build.json`, the
selected compiler's original bytes in `compiler.elf`, and `helper.c` plus
`helper.elf` in each of the two build directories. The retained compiler copy
is non-executable data. Compiler stdout/stderr are retained as bounded raw bytes
in the record. The checker compares each original file with its recorded bytes
or selected size/digest binding; a producer's `directory_verified` flag alone
does not establish preservation.

Each ELF is checked again by the existing independent
`verify_compiled_helper()` routine. It requires a static x86-64 executable,
bounded and non-overlapping load segments, a non-executable stack and the exact
272-byte read-only `.pulse_task_guard` section. Both outputs must be byte
identical. A changed guard or malformed ELF fails even if the two files agree.

The record retains its evidence origin. An injected test backend is labelled
`scripted_build_backend`; its observations cannot be accepted as a recorded
compiler build. Offline replay verifies recorded assertions and file bindings;
it cannot authenticate that a physical build occurred or prove source/binary
semantic equivalence.

## Owner-controlled hosted attempt

The workflow is manual only. It accepts a reviewed `main` commit, the expected
compiler digest, the accepted policy digest and the acknowledgement
`BUILD_CONTAINMENT_STARTUP_ONLY`. It requires the repository owner, the exact
source/workflow commit and the first run attempt. A pull request test run does
not dispatch it.

The hosted compiler path is fixed to
`/usr/bin/x86_64-linux-gnu-gcc-13`. Select its expected digest from an already
reviewed compiler source/profile; the workflow does not adopt whatever digest
the new runner happens to report. A mismatch stops before a compiler invocation.
There is no alternate compiler, package installation to repair compiler drift,
or automatic retry. Python checker dependencies are installed as declared build
tools and do not change the selected B2 runtime capsule.

After the fixed build, two fresh checker processes reconstruct the preserved
attempt. Their reports must agree byte for byte and both must accept the
recorded build. The checker exits zero only when `recorded_build_accepted` and
`preservation_verified` are both true; scripted or incomplete outcomes exit one.
The original prefix is uploaded even when the attempt is
incomplete. A green workflow requires successful build, independent checks,
unchanged checked-out source and successful artifact upload.

This implementation has not itself dispatched a hosted attempt. A later
checkpoint must name the actual run/attempt, source commit, accepted policy,
compiler and build-record digests, preserved artifact and checker result before
claiming a hosted recorded build.

## Offline replay of a preserved attempt

Use the reviewed implementation checkout and its checker dependencies. Set
`PULSE_PRESERVED_BUILD` to the absolute extracted build-directory path, and
`PULSE_BUILD_RECORD_SHA256` / `PULSE_POLICY_SHA256` to the selected record and
policy digests from the reviewed attempt. Choose a new absolute output path in
`PULSE_REPLAY_REPORT`. Then run the checker as data processing only:

```bash
python -I -B tools/check_required_gate_idempotence_containment_startup_build_v0.py \
  --record "$PULSE_PRESERVED_BUILD/build.json" \
  --expected-record-sha256 "$PULSE_BUILD_RECORD_SHA256" \
  --policy docs/compute/required_gate_idempotence_containment_startup_build_v0/build_policy_v0.json \
  --accepted-policy-sha256 "$PULSE_POLICY_SHA256" \
  --preservation-dir "$PULSE_PRESERVED_BUILD" \
  --out "$PULSE_REPLAY_REPORT"
```

This verifies the original selected bytes; it does not rerun the compiler or
either helper. A record-only API result is insufficient for packet acceptance:
the original seven-file tree must also pass `verify_preservation()`.

## Local implementation validation

The focused suite passed **80 tests** under Python 3.11.18. It covers the
producer CLI, two actual compiler invocations, two fresh checker processes with
identical reports, malformed/rehashed records and policies, source and raw-file
substitution, scripted-origin separation, incomplete prefixes, compiler
selection rejection and manual workflow admission gates. The record-only API
has an explicit regression: it cannot set `recorded_build_accepted=true`
before the raw preservation check succeeds.

The existing B3 calculation and carrier-capacity suites also passed
**30 tests** together. The repository's workflow parse/guardrail check accepted
all 86 workflow files, including the new manual route; every new shell step
also passed `bash -n`.

```bash
python -m pytest -q tests/test_required_gate_idempotence_containment_startup_build_v0.py
python -m pytest -q tests/test_required_gate_idempotence_calculation_v0.py tests/test_required_gate_idempotence_carrier_capacity_v0.py
```

The local regression selected `/usr/bin/x86_64-linux-gnu-gcc-14`, SHA-256
`a23ecab8ff08f09ad8c80602c2c5df7f49e09c25905cb8975902e101bf72635f`.
Both outputs were 16,408 bytes, SHA-256
`4d4369a56ee2f283f8e56122b2b1790557b23d8e73d4d45439c598dd7272e464`.
Neither output was executed. This local result validates the implementation;
it is not a recorded hosted attempt or a replacement for the hosted workflow's
separately selected GCC 13 digest.

## Failure handling and freshness

Preflight rejects invalid acknowledgements, policy/source changes, unsafe
compiler paths and compiler digest mismatches before invoking the compiler.
Once the private evidence directory is owned, a failure preserves the available
prefix with an incomplete outcome. No second compiler invocation follows an
incomplete first build. Timeouts, output overflow, nonzero exits, source or
compiler changes, unexpected files and cleanup failures prevent completion.
If an early failure leaves a mandatory policy, compiler or source file missing
or partial, the retained prefix may itself fail independent reconstruction.
The diagnostic files still survive; that outcome cannot become an accepted
build or a verified preserved prefix merely because `build.json` exists.

Publication uses create-only files. A late publication/close failure invalidates
the owned completed record when it can be identified safely; it never replaces
an unrelated file. A missing or unreadable record is not an accepted build.

Freshness is tied to the selected source/recipe/policy/compiler and recorded
implementation inventory. A changed bound input requires a new reviewed build
selection. An unrelated documentation merge does not invalidate already bound
bytes, but each manual dispatch still selects its exact current source commit.

## Next acceptance boundary

The next original-containment work must consume the exact selected helper bytes
and record their actual execution in the separately scoped host/collector path.
The full host qualification and original containment evidence remain required.
Worker descriptor transport and the remaining `WORKER_INTERFACE` obligations
also remain open. This build route does not change those contracts or the
selected runtime/bootstrap requests from #3091 and #3093.

Keep [#2879](https://github.com/HKati/pulse-release-gates-0.1/issues/2879) open:
`native_retry_authorized=false`, `b2_complete=false`, `metric_pass=null` and
`authority_effect=none`. B3's synthetic calculation remains available; B4/B5 and
the later resource and authority decisions keep their own acceptance objects.
