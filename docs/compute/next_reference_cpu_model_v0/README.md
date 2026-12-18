# PULSEmech — CPU reference inputs and tokenizer preflight v0

**Prepared: 2026-12-19**  
**Baseline:** `45af87e39dd52f4eb060a54af9e7b9bfce7843a2` (merged PR #3118)

## Owner handoff (HU)

A tulajdonosi döntés szerint a meglévő GitHub-futtatógépnél maradunk. Az új CPU-s referencia-előkészítés kiválasztott modellje a `Qwen/Qwen2.5-0.5B-Instruct`, rögzített `7ae557604adf67be50417f59c2c2f167def9a775` verzióval. A csomag az ehhez tartozó bemeneteket állítja elő és ellenőrzi, futtatható kóddal és célzott tesztekkel.

Elkészült az eredeti 50 Q2-feladat és mind a 204 Q3-feladat forráshoz kötött új összeállítása. A Q2 üzenetei változatlanok. A Q3-ban kizárólag a régi SmolLM-nevet tartalmazó rendszerüzenet kapott az új profilban kifejezetten kijelölt, modellsemleges szöveget. A kérdések, a kontextusrészletek, a sorrend és a felhasználói üzenetek eredeti bájtjai megmaradtak. A későbbi adatgyűjtés terve 150 új Q2-hívás és 204 új Q3-hívás; korábbi modellválaszt nem vesz át.

A tényleges tokenizer-előellenőrzés mind a 254 bemenetre sikeres. A teljes, fenntartott válaszkerettel együtt a legnagyobb Q2-bemenet 92, a legnagyobb Q3-bemenet 1093 token. A kijelölt alkalmazási keret 8192 token. A 31 célzott helyi teszt sikeres; két külön folyamat teljes előellenőrzési kimenete bájtra azonos. Külön bemenet-előállításból végzett ellenőrzés mind a 254 üzenet-, rendereltprompt- és tokenazonosító-hashre egyezést adott.

A ZIP a repo szerinti útvonalakat tartalmazza. Az egyetlen meglévő fájl módosítása a `tests/test_required_gate_suite_contract_v0.py` két új tesztmodult beemelő bővítése. A normál Tools CI futtatja ezeket. A modell súlyainak betöltése, a natív futtatás és a memória-/időmérés a következő végrehajtási egységhez tartozik.

## 1. Selected input preparation

The accepted [selection review](../next_reference_selection_review_v0/PULSEMECH_NEXT_REFERENCE_SELECTION_v0.md) left the model direction and host unresolved. The owner selected the existing GitHub runner. This increment chooses the small Qwen instruction model and implements the exact Q2/Q3 input preparation and tokenizer compatibility check.

The model has native `Qwen2ForCausalLM` support and an Apache-2.0 upstream license. Its advertised single BF16 weight file is 988,097,824 bytes. The captured upstream parameter count implies 1,976,131,072 bytes (about 1.84 GiB) for FP32 parameters alone. These size calculations support selecting it for CPU qualification; they do not measure loading peak, runtime workspaces, generation quality or Q4 latency. [Model card](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/blob/7ae557604adf67be50417f59c2c2f167def9a775/README.md) · [Weight identity](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/blob/7ae557604adf67be50417f59c2c2f167def9a775/model.safetensors)

Current GitHub documentation lists the public-repository `ubuntu-24.04` x64 runner as four CPUs, 16 GB RAM and 14 GB SSD. That is a VM specification, not observed available memory in a particular run. The old native service separately imposes a 4 GiB memory cap, one CPU quota and 512 MiB file limits. This patch selects no replacement service caps and changes no existing native service. [GitHub runner specification](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) · [Existing selected service](https://github.com/HKati/pulse-release-gates-0.1/blob/45af87e39dd52f4eb060a54af9e7b9bfce7843a2/PULSE_safe_pack_v0/tools/q3_native_runtime_v1.py)

The old SmolLM-specific workers cannot consume this profile directly. Their fixed model class, vocabulary, stop IDs and file limits still describe their original subject. The new profile is prospective and is not admitted to those execution closures.

## 2. Source-bound workload

`tools/build_next_reference_workload_v0.py` verifies twelve selected repository resources against the separately fixed inventory, using byte length, SHA-256 and Git blob identity. Ten resources are read from their existing repository paths. Two historical context documents are preserved as exact copies under the new example directory; their original ref is `565869f017507e2635db1b2a9dbc82bdc80c26ce`.

| Component | Static inputs | Reserved new tokens | Future fresh calls |
| --- | ---: | ---: | ---: |
| Q2 field extraction | 50 | 32 per call | 150 (three per input) |
| Q3 grounded response | 204 | 256 per call | 204 |
| Total | 254 | Component-specific | 354 |

Q2 retains the original system/user messages, group order and original request hashes as provenance. The old request object includes the old model and generation selection and is therefore not reused as the new request identity. The new workload binds its selected model and the complete selection-content digest.

Q3 preserves all twelve exact historical context slices, 204 questions, 102 lookup/application pairs, original logical-request hashes and deterministic order. The newly selected system message is:

```text
You are a helpful AI assistant.
```

The complete 204-input frame includes `Q3P2-098-L`. The earlier 203-new-call continuation plus one retained response is a historical selection and is not used for this new model. No response, label, expected-answer substitution or model-family response-dependent prompt is produced by this builder.

The builder validates the model/workload portion of a supplied selection. The complete production profile byte identity is additionally enforced by `check_next_reference_cpu_model_v0.py` before preflight. This separation allows source-construction tests without making their synthetic selection a runtime or release claim.

## 3. Pinned model resources and tokenizer behavior

The new profile is `PULSE_safe_pack_v0/profiles/next_reference_cpu_model_v0.json`. It binds the immutable upstream revision, all seven runtime file identities and the exact chat-template hash.

Six non-weight runtime files were retrieved and hashed: `config.json`, `generation_config.json`, `merges.txt`, `tokenizer.json`, `tokenizer_config.json` and `vocab.json`. Their SHA-256 and Git blob identities match the captured upstream metadata. The metadata-fetch command downloads only these six files. Its own download and verification path was exercised successfully during preparation.

The weight identity is an upstream LFS declaration. The original LFS pointer was retrieved and checked, but the 988,097,824-byte tensor file was not downloaded or independently hashed. `model_weights_bytes_verified` remains false.

| Setting | Selected value |
| --- | --- |
| Backend | `tokenizers==0.22.2` |
| Template renderer | `Jinja2==3.1.6`, `MarkupSafe==3.0.4` |
| Model vocabulary bound | 151,936 |
| Configured model context | 32,768 tokens |
| Selected application context | 8192 tokens |
| Tokenizer metadata sentinel/limit | 131,072; does not override the model limit |
| Framing | Explicit system/user messages; generation prompt enabled |
| Extra BOS, truncation, padding | Disabled |
| Prospective EOS IDs | `151645`, `151643` |
| Prospective PAD ID | `151643` |
| Prospective sampling | Disabled; one greedy continuation |

The upstream generation file enables sampling. The profile's greedy settings are an explicit prospective selection; the preflight does not execute them. The 32/256 output budgets are reserved when checking context fit.

For every request, the full pinned Jinja template is rendered and compared with an independently written renderer for the selected two-message format. Tokenizer instantiation uses the already verified JSON in memory, so replacing its file after verification cannot change the bytes consumed by the backend. The preflight records hashes of the selected messages, exact rendered prompt and token-ID list.

## 4. Observed preparation results

The complete production report is [`TOKENIZER_PREFLIGHT_v0.json`](TOKENIZER_PREFLIGHT_v0.json). The local replay used CPython 3.12.16; the prospective inference target remains CPython 3.11.16. This tokenizer-only run is not native-runtime qualification.

| Workload | Prompt token range | Largest prompt plus reserved output | Inputs fitting selected context |
| --- | ---: | ---: | ---: |
| Q2 | 55–60 | 92 | 50/50 |
| Q3 | 389–837 | 1093 | 204/204 |

The longest Q3 request is `Q3P2-017-A`. No input was truncated, dropped or selected by a model outcome.

Two fresh production CLI processes produced byte-identical reports. A separate reconstruction from the original frozen 254-message capture, followed by the same explicitly selected Q3 system change, matched all 254 message hashes, rendered-prompt hashes, token-ID hashes, token counts and budgets. This is cross-checking of input construction and template/tokenizer use; both paths use the same tokenizer library and do not constitute two independent model runtimes.

`VALIDATION_v0.json` records the performed checks and their limits. The 31 offline unit tests cover source substitution, coherent rehashing, 203-call truncation, wrong model/template/stop-token identity, wrong budgets, implicit truncation, missing/extra metadata, path aliases, invalid token IDs, context overflow, output preservation and the verified-bytes handoff. No full repository CI result is asserted here.

## 5. CI and local replay

The existing registered Tools test `tests/test_required_gate_suite_contract_v0.py` delegates to the two new companion modules. Existing manifest counts, workflows and ordinary CI dependencies remain unchanged. The new unit tests use explicit synthetic tokenizer seams and do not download data, import a model or require tokenizer packages in CI.

The following optional commands are for an existing Linux x86_64 checkout and a fresh scratch directory. They prepare tokenizer inputs only; they do not start a GitHub workflow or perform inference.

```bash
task_dir=$(mktemp -d)
python -m pip install --no-deps --require-hashes --only-binary=:all: \
  --target "$task_dir/dependencies" \
  -r PULSE_safe_pack_v0/requirements-next-reference-tokenizer-v0.lock

python -I tools/check_next_reference_cpu_model_v0.py fetch-metadata \
  --repo-root "$PWD" --output-dir "$task_dir/model-metadata"

python -I tools/build_next_reference_workload_v0.py \
  --repo-root "$PWD" --output "$task_dir/workload.json"

python -I tools/check_next_reference_cpu_model_v0.py preflight \
  --repo-root "$PWD" --model-dir "$task_dir/model-metadata" \
  --dependency-dir "$task_dir/dependencies" --output "$task_dir/preflight.json"
```

The small lock supports CPython 3.11/3.12 on Linux x86_64. It intentionally supplies only the local-file tokenizer/template subset with `--no-deps`; it is not a full Transformers or inference-runtime dependency closure. The CLI checks installed package versions and origins but does not authenticate every installed dependency byte. The recorded preparation additionally verified downloaded wheel hashes. Network use ends after dependency and metadata acquisition; the preflight command reads only local inputs.

Exit codes are 0 for compatible inputs, 1 for a recorded context overflow, and 2 for invalid input or execution error. Output files are created exclusively. Existing output files are preserved.

## 6. Completion boundary and next dependency

This increment completes the selected model identity, exact Q2/Q3 input constructor and actual tokenizer/context compatibility check. It produces no Q1/Q2/Q3/Q4 score, model response, native qualification or release authorization.

The next executable dependency is a versioned acquisition/runtime path for this selected model on the retained GitHub runner: stream and verify the actual weight bytes; bind the complete dependency closure and effective generation configuration; implement model-specific vocabulary/stop handling; measure loading peak and execution under selected service limits; and independently verify the captured outputs. The old 512 MiB readers cannot be reused unchanged for the 988 MB weight file.

The nine model-family predicates, generic refusal/sanitizer/Q1 applicability work, actual EPF native observations, external evaluator binding and nineteen-plus-four release obligations remain at the boundaries recorded in the accepted selection review. The family has response-dependent prompts and therefore cannot be completed by this static Q2/Q3 preflight. Accepted EPF capsule/bootstrap preparation remains reusable at its existing exact identity. Historical Q2/Q3/family/Q4 archives and negative observations retain their original meaning.

All result paths retain `authority_effect: none`, no inference, unverified weight bytes, unqualified memory/latency and unestablished release applicability.

## 7. Preserved records

| File in this directory | Purpose |
| --- | --- |
| `README.md` | Scope, selection, measured preparation result and replay instructions |
| `TOKENIZER_PREFLIGHT_v0.json` | Complete 254-row production preflight report |
| `VALIDATION_v0.json` | Local tests, replay comparison, scope and source identities |
| `upstream_model_inventory_v0.json` | Retrieved metadata identities and explicitly unverified weight declaration |
| `upstream_model_api_v0.json` | Original upstream API response captured for the selected revision |
| `model.safetensors.pointer` | Original upstream LFS pointer bytes |
| `SHA256SUMS` | Package payload identities, excluding the checksum file itself |

The upstream API URL records the retrieval endpoint and the captured response fixes its returned revision. Future inference must use the selected immutable file URLs, never a floating `main` lookup. The standalone model inventory also retains the three upstream attribution/metadata entries inspected during selection; these are not part of the six-file tokenizer directory.
