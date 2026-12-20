#!/usr/bin/env python3
"""Bounded, unscored Qwen worker controlled by an external native supervisor.

There are no model imports at module import time. The verified interpreter loads
only preserved local inputs, emits READY, and performs exactly one probe for each
ordered GO command. It remains alive until STOP so the supervisor can sample its
cgroup. The separate checker reconstructs prompts and decodes the complete output.
"""
from __future__ import annotations

import argparse
import base64
import copy
import importlib.util
import os
from pathlib import Path
import platform
import random
import re
import sys


def _sibling(filename, name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    if spec is None or spec.loader is None:
        raise ValueError('native_worker_module_unavailable')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


N = _sibling('next_reference_native_contract_v0.py', '_next_native_worker_contract_v0')
C = N.C
SELF = 'tools/run_next_reference_subject_v0.py'
VOCAB_SIZE = 151936
PARAMETER_COUNT = 494032768
TOKENIZER_TEMPLATE_SHA256 = 'cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f'
EOS_IDS = (151645, 151643)
SEED = 1729


class WorkerError(ValueError):
    pass


def require(condition, code):
    if not condition:
        raise WorkerError(code)


def snapshot(value):
    """Detach reports from mutable framework objects and reject non-JSON values."""
    return C.strict_json(C.encode(value))


def _source_rows(root, rows):
    for row in rows:
        relative = C.relative_path(row['path'])
        C.hash_file(root / relative, C.MAX_SOURCE_BYTES,
                    expected_sha256=row['sha256'], expected_size=row['size_bytes'])


def bind_inputs(source_root, bundle, prelaunch_raw, probes_raw, expected, worker_index):
    """Rebind source, fixed preparation and model bytes before native imports."""
    require(type(worker_index) is int and worker_index in (1, 2), 'worker_index')
    require(type(expected) is str and re.fullmatch(r'[a-f0-9]{64}', expected) is not None
            and C.digest(prelaunch_raw) == expected, 'prelaunch_digest')
    source_root, bundle = C.no_symlink_path(source_root), C.no_symlink_path(bundle)
    prelaunch, probes = C.strict_json(prelaunch_raw), C.strict_json(probes_raw)
    require(C.encode(prelaunch) == prelaunch_raw and C.encode(probes) == probes_raw,
            'canonical_control_records')
    N.validate_prelaunch(prelaunch)
    N.validate_probes(probes)
    N.load_profile(source_root)
    require(C.digest(probes_raw) == prelaunch['probes_sha256'], 'probes_digest')
    _source_rows(source_root, prelaunch['source_files'])

    preparation_raw = C.read_file(bundle / 'preparation.json')
    require(C.digest(preparation_raw) == N.ANCHOR['preparation_sha256'],
            'fixed_preparation_digest')
    preparation = C.strict_json(preparation_raw)
    require(C.encode(preparation) == preparation_raw, 'canonical_preparation')
    _source_rows(bundle / 'source', preparation['source_files'])
    selected = C.load_selection(bundle / 'source')
    require(C.encode(N.construct_probes(bundle / 'source')) == probes_raw,
            'reconstructed_probes_changed')
    model_root = C.no_symlink_path(bundle / 'model')
    require(model_root.is_dir() and {path.name for path in model_root.iterdir()} ==
            {row['path'] for row in selected['model_files']}, 'model_directory_scope')
    for row in selected['model_files']:
        # The pinned 988,097,824-byte weights exceed the old 512-MiB worker cap.
        # Stream them under the selected 1-GiB limit; never read them into Python.
        C.hash_file(model_root / C.relative_path(row['path']), C.MAX_FILE_BYTES,
                    expected_sha256=row['sha256'], expected_size=row['size_bytes'])
    binding = {'prelaunch_sha256': expected,
               'profile_sha256': prelaunch['profile_sha256'],
               'probes_sha256': prelaunch['probes_sha256'],
               'installation_sha256': prelaunch['installation_sha256']}
    return probes, binding


def check_host():
    require(platform.python_implementation() == 'CPython' and
            platform.python_version() == N.PROFILE['target']['python'], 'python_target')
    require(platform.system() == 'Linux' and platform.machine() == 'x86_64', 'machine_target')
    os_release = platform.freedesktop_os_release()
    require(os_release.get('ID') == 'ubuntu' and os_release.get('VERSION_ID') == '24.04',
            'os_target')
    require(sys.flags.isolated == 1 and sys.prefix != sys.base_prefix and
            os.getuid() == 65534 and os.getgid() == 65534, 'isolated_worker_required')


def generation_config(config_class, budget):
    require(type(budget) is int and budget in (32, 256), 'generation_budget')
    selected = copy.deepcopy(N.GENERATION)
    selected['max_new_tokens'] = budget
    config = config_class(**selected)
    value = snapshot(config.to_dict())
    require(type(value) is dict and all(key in value for key in selected) and
            C.encode({key: value[key] for key in selected}) == C.encode(selected),
            'effective_generation_changed')
    return config, value


def observe_runtime(model, tokenizer, torch, transformers):
    """Inspect the actual loaded objects, rather than echoing profile settings."""
    require(torch.__version__ == '2.8.0+cpu' and transformers.__version__ == '4.57.6'
            and torch.version.cuda is None, 'runtime_versions')
    require(type(tokenizer).__name__ == 'Qwen2TokenizerFast' and tokenizer.is_fast is True,
            'tokenizer_class')
    require(tokenizer.bos_token_id is None and type(tokenizer.eos_token_id) is int and
            tokenizer.eos_token_id == 151645 and type(tokenizer.pad_token_id) is int and
            tokenizer.pad_token_id == 151643, 'tokenizer_special_tokens')
    require(type(tokenizer.chat_template) is str and
            C.digest(tokenizer.chat_template.encode('utf-8')) == TOKENIZER_TEMPLATE_SHA256,
            'tokenizer_chat_template')
    require(type(model).__name__ == 'Qwen2ForCausalLM' and model.training is False and
            model.config.model_type == 'qwen2' and
            type(model.config.vocab_size) is int and model.config.vocab_size == VOCAB_SIZE and
            model.config._attn_implementation == 'eager' and
            model.config.tie_word_embeddings is True and
            type(model.config.max_position_embeddings) is int and
            model.config.max_position_embeddings >= N.LIMITS['selected_context_tokens'] and
            not getattr(model, 'is_quantized', False) and
            getattr(model, 'hf_quantizer', None) is None and
            getattr(model, '_orig_mod', None) is None, 'loaded_model_configuration')
    parameters = list(model.parameters())
    require(parameters and all(parameter.device.type == 'cpu' and
            parameter.dtype == torch.float32 for parameter in parameters), 'model_parameter_storage')
    count = sum(parameter.numel() for parameter in parameters)
    require(type(count) is int and count == PARAMETER_COUNT, 'model_parameter_count')
    input_weight, output_weight = (model.get_input_embeddings().weight,
                                    model.get_output_embeddings().weight)
    require(tuple(input_weight.shape) == tuple(output_weight.shape) and
            input_weight.data_ptr() == output_weight.data_ptr(), 'model_embeddings_not_tied')
    require(type(torch.get_num_threads()) is int and torch.get_num_threads() == 1 and
            type(torch.get_num_interop_threads()) is int and torch.get_num_interop_threads() == 1
            and torch.are_deterministic_algorithms_enabled() is True,
            'effective_thread_configuration')
    runtime = {'python': platform.python_version(), 'torch': torch.__version__,
               'transformers': transformers.__version__, 'device': 'cpu', 'dtype': 'float32',
               'attention_implementation': model.config._attn_implementation,
               'deterministic_algorithms': torch.are_deterministic_algorithms_enabled(),
               'intraop_threads': torch.get_num_threads(),
               'interop_threads': torch.get_num_interop_threads(), 'seed_per_call': SEED,
               'compile': False, 'quantization': 'none'}
    model_record = {'class': type(model).__name__, 'vocab_size': model.config.vocab_size,
                    'parameter_count': count, 'tied_embeddings': True}
    tokenizer_record = {'class': type(tokenizer).__name__, 'bos_token_id': tokenizer.bos_token_id,
                        'eos_token_id': tokenizer.eos_token_id, 'pad_token_id': tokenizer.pad_token_id,
                        'chat_template_sha256': C.digest(tokenizer.chat_template.encode('utf-8'))}
    return runtime, model_record, tokenizer_record


def load_runtime(bundle):
    # These imports are downstream of fixed source/model-byte checks and the
    # supervisor's independently observed unprivileged service barrier.
    import torch
    import transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig

    for module in (torch, transformers):
        require(Path(module.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()),
                'module_outside_venv')
    require(torch.__version__ == '2.8.0+cpu' and transformers.__version__ == '4.57.6'
            and torch.version.cuda is None, 'runtime_versions')
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    random.seed(SEED)
    torch.manual_seed(SEED)
    tokenizer = AutoTokenizer.from_pretrained(str(bundle / 'model'), local_files_only=True,
                                              trust_remote_code=False, use_fast=True)
    model = AutoModelForCausalLM.from_pretrained(str(bundle / 'model'), local_files_only=True,
        trust_remote_code=False, use_safetensors=True, torch_dtype=torch.float32,
        attn_implementation='eager', device_map=None)
    model.to('cpu')
    model.eval()
    observe_runtime(model, tokenizer, torch, transformers)
    return model, tokenizer, torch, transformers, GenerationConfig


def prompt_ids(tokenizer, probe):
    prompt = tokenizer.apply_chat_template(probe['messages'], tokenize=False,
                                           add_generation_prompt=True, tools=None)
    require(type(prompt) is str and 0 < len(prompt.encode('utf-8')) <= 262144,
            'rendered_prompt_bound')
    encoded = tokenizer(prompt, add_special_tokens=False, truncation=False, padding=False)
    ids = encoded['input_ids']
    require(type(ids) is list and 1 <= len(ids) and
            len(ids) + probe['max_new_tokens'] <= N.LIMITS['selected_context_tokens'] and
            all(type(value) is int and 0 <= value < VOCAB_SIZE for value in ids),
            'prompt_token_bounds')
    if 'attention_mask' in encoded:
        require(type(encoded['attention_mask']) is list and
                all(type(value) is int and value == 1 for value in encoded['attention_mask']) and
                len(encoded['attention_mask']) == len(ids), 'prompt_attention_mask')
    return ids


def split_continuation(input_ids, sequence, budget):
    require(type(budget) is int and budget in (32, 256), 'generation_budget')
    require(type(sequence) is list and
            all(type(value) is int and 0 <= value < VOCAB_SIZE for value in sequence),
            'generated_token_type')
    require(sequence[:len(input_ids)] == input_ids, 'generated_prefix_changed')
    new = sequence[len(input_ids):]
    require(1 <= len(new) <= budget, 'generated_token_bounds')
    require(not any(value in EOS_IDS for value in new[:-1]), 'generated_early_eos')
    if new[-1] in EOS_IDS:
        return new, 'eos'
    require(len(new) == budget, 'incomplete_generation')
    return new, 'token_limit'


def generate_once(model, tokenizer, torch, config_class, probe, binding, worker_index,
                  pid, expected_generation):
    """Execution seam for offline framework doubles; the CLI has no fixture mode."""
    config, before = generation_config(config_class, probe['max_new_tokens'])
    require(C.encode(before) == C.encode(expected_generation), 'ready_generation_changed')
    ids = prompt_ids(tokenizer, probe)
    input_tensor = torch.tensor([ids], dtype=torch.long, device='cpu')
    attention_mask = torch.ones_like(input_tensor)
    random.seed(SEED)
    torch.manual_seed(SEED)
    with torch.inference_mode():
        output = model.generate(input_ids=input_tensor, attention_mask=attention_mask,
                                generation_config=config, use_model_defaults=False)
    after = snapshot(config.to_dict())
    require(C.encode(before) == C.encode(after), 'generation_mutated')
    require(len(output.shape) == 2 and output.shape[0] == 1, 'generated_batch')
    new, stop = split_continuation(ids, output[0].tolist(), probe['max_new_tokens'])
    text = tokenizer.decode(new, skip_special_tokens=True, clean_up_tokenization_spaces=False)
    require(type(text) is str and len(text.encode('utf-8')) <= 1048576, 'decoded_text_bound')
    return {'record_type': 'next_reference_native_probe_response_v0', 'binding': snapshot(binding),
            'worker_index': worker_index, 'pid': pid, 'probe_id': probe['probe_id'],
            'input_id': probe['input_id'], 'max_new_tokens': probe['max_new_tokens'],
            'input_ids': ids, 'new_token_ids': new, 'text': text,
            'text_utf8_base64': base64.b64encode(text.encode('utf-8')).decode('ascii'),
            'stop_reason': stop, 'effective_generation_before': before,
            'effective_generation_after': after, 'scored': False}


def serve(probes, binding, worker_index, runtime_objects, command_stream, emit):
    """Emit three frames and wait for STOP, with no unsolicited generation."""
    require(type(worker_index) is int and worker_index in (1, 2), 'worker_index')
    N.validate_probes(probes)
    model, tokenizer, torch, transformers, config_class = runtime_objects
    observed = observe_runtime(model, tokenizer, torch, transformers)
    effective = {probe['probe_id']: generation_config(config_class, probe['max_new_tokens'])[1]
                 for probe in probes['probes']}
    pid = os.getpid()
    ready = {'record_type': 'next_reference_native_ready_v0', 'binding': snapshot(binding),
             'worker_index': worker_index, 'pid': pid, 'runtime': observed[0],
             'model': observed[1], 'tokenizer': observed[2],
             'effective_generation': effective, 'scored': False}
    emit(ready)
    for ordinal, probe in enumerate(probes['probes'], 1):
        require(command_stream.readline(16) == ('GO ' + str(ordinal) + '\n').encode('ascii'),
                'generation_not_authorized')
        require(C.encode(observe_runtime(model, tokenizer, torch, transformers)) ==
                C.encode(observed), 'runtime_changed')
        response = generate_once(model, tokenizer, torch, config_class, probe, binding,
                                 worker_index, pid, effective[probe['probe_id']])
        require(C.encode(observe_runtime(model, tokenizer, torch, transformers)) ==
                C.encode(observed), 'runtime_changed')
        emit(response)
    require(command_stream.readline(16) == b'STOP\n', 'stop_not_authorized')
    return 0


def emit_frame(value):
    sys.stdout.buffer.write(C.encode(value))
    sys.stdout.buffer.flush()


def run(source_root, bundle, prelaunch, probes, expected, worker_index):
    check_host()
    source_root, bundle = C.no_symlink_path(source_root), C.no_symlink_path(bundle)
    require(Path(__file__).absolute() == source_root / SELF, 'worker_source_path')
    selected_probes, binding = bind_inputs(source_root, bundle, C.read_file(prelaunch),
                                           C.read_file(probes), expected, worker_index)
    return serve(selected_probes, binding, worker_index, load_runtime(bundle),
                 sys.stdin.buffer, emit_frame)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-root', type=Path, required=True)
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--prelaunch', type=Path, required=True)
    parser.add_argument('--probes', type=Path, required=True)
    parser.add_argument('--expected-prelaunch-sha256', required=True)
    parser.add_argument('--worker-index', type=int, choices=(1, 2), required=True)
    args = parser.parse_args(argv)
    try:
        return run(args.source_root, args.bundle, args.prelaunch, args.probes,
                   args.expected_prelaunch_sha256, args.worker_index)
    except (ValueError, OSError, RuntimeError, ImportError, TypeError, KeyError,
            AttributeError, OverflowError) as exc:
        code = str(exc) if isinstance(exc, (WorkerError, C.RuntimeInputError)) else 'runtime_failure'
        if re.fullmatch(r'[a-z][a-z0-9_]{0,80}', code) is None:
            code = 'runtime_failure'
        sys.stderr.write('next_reference_native_worker_failed:' + code + '\n')
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
