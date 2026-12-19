# PULSEmech — complete Qwen runtime inputs v0

**Prepared:** 2026-12-19  
**Baseline:** `55d82c8531ad9a690e472cf1bd3210910a78e006` (merged PR #3119)

## Owner handoff (HU)

Ez a lépés elkészíti a kiválasztott Qwen modell teljes, bájtra ellenőrzött futtatási bemeneti csomagját. A tényleges súlyfájl, mind a hét modellfájl és a korábban rögzített 30 CPU-s Python-csomag teljes letöltése és SHA-256-ellenőrzése sikeres. A külön ellenőrző megvizsgálta a súlyfájl 290 tenzorának szerkezetét, valamint a 30 csomag 39 aktív függőségi kapcsolatát. Az upstream LICENSE és README eredeti bájtjai is a megőrzött csomag részei.

A helyi előkészítésből létrejött teljes csomag 71 fájlt és 1 234 524 165 bájtot tartalmaz. Két külön ellenőrzőfolyamat jelentése bájtra azonos. A 128 új célzott teszt és a #3119-ben megőrzött 31 bemeneti/tokenizer-teszt együtt 159/159 sikeres.

Az új, kézzel indítható GitHub-workflow a meglévő `ubuntu-24.04` futtatógépen, CPython 3.11.16-tal készíti elő ugyanezt a kiválasztott készletet. Ott a külön ellenőrzés az offline, hash-kötött pip-feloldást is elvégzi `--dry-run` módban. A helyi ellenőrzés CPython 3.12.16-on történt; ezért a helyi jelentésben a natív pip-feloldás állapota kifejezetten `false`.

A csomag bemeneti előkészítés. A modell betöltése, az effektív generálási beállítások ellenőrzése, a memória- és időmérés, a friss válaszok előállítása és az EPF/native admission a következő végrehajtási egységhez tartozik. A történeti Q2/Q3-archívumok és a #3119 előellenőrzésének eredeti állapotjelzései megmaradnak.

## 1. Selected input identities

The accepted [CPU input and tokenizer preflight](../next_reference_cpu_model_v0/README.md) fixes the model and all 254 static Q2/Q3 inputs. This increment retrieves the full model bytes and binds a complete, already selected dependency set. It does not choose package versions through an online resolver.

| Resource | Fixed selection |
| --- | --- |
| Model | `Qwen/Qwen2.5-0.5B-Instruct` |
| Upstream revision | `7ae557604adf67be50417f59c2c2f167def9a775` |
| Model-input profile SHA-256 | `e4340f7083c3f39183904cc15c01979a60195df7190b229804693c3e42be0f79` |
| Complete runtime-input profile SHA-256 | `39cb48bc4aaf2939211227c1f6502a9bb7513950d74ddaca765b763853d0a1fd` |
| Weight size | 988,097,824 bytes |
| Weight SHA-256 | `fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe` |
| Seven model files | 999,586,347 bytes |
| Thirty CPU wheels | 234,317,144 bytes |
| Upstream LICENSE and README | 16,260 bytes |
| Target | CPython 3.11.16, Ubuntu 24.04, Linux x86_64, CPU, prospective FP32 |

The new profile is `PULSE_safe_pack_v0/profiles/next_reference_runtime_inputs_v0.json`. It retains the immutable file URLs, exact sizes, hashes, dependency provenance, complete source roster and resource limits. The selected model's [upstream files](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775) and the captured [inventory](../next_reference_cpu_model_v0/upstream_model_inventory_v0.json) supply the original identities. Actual complete weight verification is newly recorded in this increment; the earlier inventory's explicit unverified-weight status describes its earlier preparation and is not rewritten.

The 30 wheel identities are reused from the preserved [Q2 preparation, run 37148637546](../../../PULSE_safe_pack_v0/examples/q2_runtime_preparation_v0/run_37148637546/preparation.json). The original lock, preparation and independent check are separately size/hash/Git-blob bound. The new lock retains exactly their package/version/hash entries. Reuse applies to dependency inputs; it does not transfer the old model's responses, execution qualification or authority.

The four dependency roots are `torch==2.8.0+cpu`, `transformers==4.57.6`, `jsonschema==4.25.1` and `rfc8785==0.1.4`. All active requirements, requested extras, target Python constraints and wheel tags are checked against the selected graph. The selected graph contains 30 reachable distributions and 39 active edges, with no missing or unused selected wheel. The check rejects URL dependencies and active GPU dependencies.

## 2. Producer and separate checker

`tools/prepare_next_reference_runtime_v0.py` downloads only the selected URLs, with one attempt per file, HTTPS redirect restrictions, a 60-second socket timeout and a one-MiB streaming buffer. The weight file is never read into one large byte array. A one-GiB per-file limit and 1.5-GiB complete-bundle budget cover the selected bytes and source records.

Preparation verifies each complete file before creating its record. It stages the result in a private directory and publishes through Linux `renameat2(RENAME_NOREPLACE)`. Existing destinations are preserved, including an empty directory created immediately before publication. Failure removes only the producer's own staging directory. Optional local inputs undergo the same full size/hash checks; model, wheel and attribution directories must all be supplied together.

`tools/check_next_reference_runtime_v0.py` does not import the producer. It reconstructs the expected payload from the separately pinned selection, reads the source inventory from the reviewed checkout, verifies every bundle byte and checks the canonical preparation record against an externally supplied digest. Producer and checker share only the structural I/O/profile module. The checker uses separate weight and wheel parsers and repeats the byte/source checks after semantic inspection or native resolution.

| Bundle location | Files | Purpose |
| --- | ---: | --- |
| `model/` | 7 | Exact runtime model/tokenizer files |
| `wheelhouse/` | 30 | Complete pinned CPU dependency wheels |
| `provenance/model/` | 2 | Original upstream LICENSE and README |
| `requirements-next-reference-cpu-v0.lock` | 1 | Offline hash-enforced dependency selection |
| `source/` | 30 | Exact reviewed producer/checker/workflow/profile/workload sources |
| `preparation.json` | 1 | Canonical input inventory and recorded preparation context |
| Total | 71 | Complete prepared input candidate |

Extra files, extra directories, missing members, symlinks, hardlinks, invalid JSON, duplicate keys, type substitutions, coherent manifest rehashing and source changes are rejected. File descriptors, inode metadata and no-symlink ancestor checks are used before and after reads. A checksum supplied by the bundle alone cannot select different bytes: the checker additionally enforces the fixed profile and reviewed sources.

The 32,280-byte safetensors header has SHA-256 `bd808652be103f0e4e29786b9aa8829e0f38607880486926c7246ee2de577a76`. The weight parser checks 290 BF16 tensors, exact names and shapes, 494,032,768 stored elements, and complete nonoverlapping coverage of 988,065,536 payload bytes. The stored embedding layout is consistent with the selected tied-embedding declaration. Runtime aliasing has not been observed.

The wheel helper opens only ZIP metadata and uses the host pip's vendored `packaging` parser. It does not import any selected wheel code. Its own report states that it performs metadata analysis; the enclosing checker separately records full-wheel SHA-256 verification. Neither result proves that Torch has loaded or that model inference works.

## 3. Performed local verification

The full production producer ran from local copies of the actual downloaded bytes. Its complete canonical record is [`PREPARATION_LOCAL_v0.json`](PREPARATION_LOCAL_v0.json). The separate production checker ran twice in fresh processes; both reports are byte-identical. One exact copy is preserved as [`RUNTIME_CHECK_LOCAL_v0.json`](RUNTIME_CHECK_LOCAL_v0.json).

| Check | Observed result |
| --- | --- |
| Complete selected model files | 7/7 full size/hash matches |
| Complete selected wheels | 30/30 full size/hash matches |
| Upstream attribution | 2/2 full size/hash matches |
| Safetensors structure | 290 exact BF16 tensors; complete payload coverage |
| Dependency metadata | 30 reachable wheels, 39 active edges |
| Final prepared bundle | 71 files, 1,234,524,165 bytes |
| Separate checker replays | Two successful processes; identical 26,788-byte reports |
| New preparation/checker/weight/wheel tests | 128 passed |
| Preserved #3119 input/tokenizer tests | 31 passed |
| Combined targeted tests | 159 passed, no skips/errors/failures |
| Workflow validation | YAML parsed, embedded Python compiled, trigger/target/anchor/artifact checks passed |
| Native CPython 3.11.16 pip resolution | Not performed locally |
| Selected package installation, model loading, inference | Not performed |
| Complete repository CI | Not run during file preparation |

The local interpreter was CPython 3.12.16. Metadata evaluation explicitly used the selected CPython 3.11.16/Linux target markers; it does not replace native resolution. The local preparation has `origin: local_preparation`, null GitHub run/commit fields and `source_commit_bound: false`. Its source bytes are recorded, but no GitHub execution origin is asserted. Two identical reports establish repeatability of this checker on the recorded inputs, not two independent implementations.

Preparation SHA-256: `1363edd092962f0b584530e3d17638a123d76fc63d7503520fcb33732e9b9039`.

Checker receipt SHA-256: `f0c160189ad4cb41492b214aa903127034e0af9c2cb9d323f68f3d7383385033`.

[`VALIDATION_v0.json`](VALIDATION_v0.json) records the exact source identities, test commands, checks and limits. The raw header fixture intentionally retains one trailing padding space and no final LF; those bytes are part of its fixed hash.

## 4. GitHub preparation after merge

The new `.github/workflows/next_reference_runtime_preparation_v0.yml` exposes only `workflow_dispatch`. It requires repository owner `HKati`, `main`, attempt 1 and equality of the supplied `source_commit`, the run's source SHA and workflow SHA. It verifies all 30 staged source files against that exact Git commit before and after preparation/checking. The workflow has `contents: read` permission and all three action revisions are pinned.

After this patch is merged, the owner can open **Actions → Next reference runtime preparation v0 → Run workflow**, select `main`, and paste its current full 40-character commit SHA into `source_commit`. This must be the main commit that contains this workflow and its selected code; the earlier #3119 baseline does not contain them. A new manual run is required instead of retrying an old attempt.

The workflow prepares the bundle, fixes `preparation.json`'s digest in a separate step, and invokes the checker with the external preparation digest, source SHA and run ID. `--resolve-native` requires Ubuntu 24.04, x86_64 and CPython 3.11.16, then runs the trusted host pip resolver using `--isolated`, `--no-index`, local `--find-links`, `--require-hashes`, `--only-binary=:all:`, `--ignore-installed` and `--dry-run`. Its report must select exactly the 30 expected local wheel URLs and hashes. The environment is isolated from ambient pip configuration. No package is installed by this operation.

Only a successful checker permits the artifact upload. The artifact `next-reference-runtime-inputs-<run_id>-1` contains `bundle/`, `preparation.sha256` and `runtime-check.json`, including hidden `.github` source paths. It uses no compression and has a 30-day retention. Before using it as a long-term input, preserve the successful artifact and independently review its run/source binding and receipt. Automatic workflow dispatch, release publication and repository writes are outside this file handoff.

The four new offline test modules join the existing Tools companion-test tuple in `tests/test_required_gate_suite_contract_v0.py`. This is the only existing file modified by the patch. The ordinary CI manifest and existing workflows retain their registrations. The manual preparation is not started by a push or pull request.

## 5. Remaining execution boundary

The full selected input bytes, their structure and target dependency graph are now checked locally. A successful manual run will additionally preserve GitHub source/run context and the target interpreter's offline resolver result. These are preparation results.

The next runtime unit must still install this exact closure offline, bind the effective greedy generation configuration, implement the selected vocabulary/stop behavior, load the model under declared service limits, and measure actual memory and latency. It must construct fresh requests and independently check captured results. The accepted static workload remains 150 future Q2 calls and all 204 future Q3 calls; it does not reuse the historical 203-call continuation or old responses.

Actual EPF/native observations, model-family response-dependent requests, native qualification, subject/admission binding and the remaining release obligations retain their existing boundaries. The previous SmolLM-specific runtime and its accepted archives are unchanged. This receipt retains `installation_performed`, `model_loaded`, `inference_executed`, `native_runtime_qualified`, `materialized_subject_bound`, `capture_authorized` and `production_gate_eligible` as `false`, with `authority_effect: none`.
