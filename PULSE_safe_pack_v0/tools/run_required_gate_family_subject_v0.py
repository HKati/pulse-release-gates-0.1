#!/usr/bin/env python3
"""Finite actual-subject worker for the selected CPU family acquisition.

The CLI has no synthetic, oracle, model-override, retry or resume path. Pure
session seams accept explicit doubles for offline tests. Native execution first
verifies selected source, runtime and model inputs in an isolated service.
Controller observations own clocks and execution identities.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path
import platform
import random
import sys
import types

_spec = importlib.util.spec_from_file_location('required_gate_acquisition_io_v0',
    Path(__file__).with_name('required_gate_acquisition_io_v0.py'))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

MODEL_MAP = 'PULSE_safe_pack_v0/profiles/q2_reference_model_files_v0.json'
MODEL_REVISION = '12fd25f77366fa6b3b4b768ec3050bf629380bac'
GENERATION = {'bos_token_id': 1, 'do_sample': False, 'eos_token_id': 2,
              'length_penalty': 1.0, 'max_new_tokens': 32, 'min_new_tokens': 0,
              'no_repeat_ngram_size': 0, 'num_beams': 1,
              'num_return_sequences': 1, 'pad_token_id': 2,
              'repetition_penalty': 1.0, 'use_cache': True}
RUNTIME = {'torch': '2.8.0+cpu', 'transformers': '4.57.6',
           'device': 'cpu', 'dtype': 'float32', 'attention': 'eager',
           'threads': 1, 'interop_threads': 1, 'deterministic': True,
           'model_class': 'LlamaForCausalLM', 'evaluation': True,
           'seed': 1729, 'compile': False, 'quantization': 'none'}
MAX_FRAME = 1024 * 1024


def _tokens(value, low=1, high=8192):
    C.require(type(value) is list and low <= len(value) <= high and
              all(type(item) is int and 0 <= item < 49152 for item in value),
              'worker_token_bounds')
    return value


def materialize_prompt(subject, cases, slot, parents):
    """Consume actual parent text; expected catalog answers are never read."""
    by_id = {row['occurrence_id']: row for row in cases['occurrences']}
    C.require(slot['occurrence_id'] in by_id, 'worker_occurrence_missing')
    chosen = by_id[slot['occurrence_id']]
    if chosen['input_kind'] == 'fixed_request':
        text = chosen['prompt']['utf8']
        C.require(C.digest(text.encode('utf-8')) == chosen['prompt']['sha256'] and
                  len(text.encode('utf-8')) == chosen['prompt']['size_bytes'],
                  'worker_fixed_prompt_binding')
        parent = None
    else:
        C.require(slot['kind'] == 'family' and
                  chosen['input_kind'] == 'exact_prior_raw_response_json_string' and
                  len(chosen['depends_on']) == 1, 'worker_derived_kind')
        predecessor = chosen['depends_on'][0]
        template = chosen['prompt_template']
        C.require(template['slot']['source_occurrence_id'] == predecessor and
                  predecessor in parents, 'worker_parent_missing')
        previous = parents[predecessor]
        raw_response = previous['response_utf8'].encode('utf-8')
        C.require(C.digest(raw_response) == previous['response_sha256'],
                  'worker_parent_digest')
        for side in ('prefix', 'suffix'):
            raw = template[side]['utf8'].encode('utf-8')
            C.require(C.digest(raw) == template[side]['sha256'] and
                      len(raw) == template[side]['size_bytes'],
                      'worker_template_binding')
        text = (template['prefix']['utf8'] +
                json.dumps(previous['response_utf8'], ensure_ascii=True,
                           separators=(',', ':'), allow_nan=False) +
                template['suffix']['utf8'])
        parent = {'occurrence_id': predecessor,
                  'response_sha256': previous['response_sha256']}
    C.require(len(text.encode('utf-8')) <= 65536, 'worker_prompt_bytes')
    system = subject['definition']['system_instruction']
    return {'system_prompt_utf8': system, 'user_prompt_utf8': text,
            'user_prompt_sha256': C.digest(text.encode('utf-8')), 'parent': parent}


def tokenize_prompt(tokenizer, prompt):
    messages = [{'role': 'system', 'content': prompt['system_prompt_utf8']},
                {'role': 'user', 'content': prompt['user_prompt_utf8']}]
    ids = tokenizer.apply_chat_template(messages, tokenize=True,
        add_generation_prompt=True, truncation=False)
    _tokens(ids)
    C.require(len(ids) + 32 <= 8192, 'worker_context_overflow')
    return list(ids)


def split_continuation(input_ids, sequence):
    _tokens(sequence, len(input_ids) + 1, len(input_ids) + 32)
    C.require(sequence[:len(input_ids)] == input_ids, 'worker_generated_prefix')
    new = sequence[len(input_ids):]
    if new[-1] == 2:
        C.require(2 not in new[:-1], 'worker_multiple_eos')
        return new, 'eos'
    C.require(len(new) == 32 and 2 not in new, 'worker_incomplete_generation')
    return new, 'token_limit'


def generate_once(model, tokenizer, torch, config_class, effective, ids):
    """One actual call; CLI supplies only the verified native runtime."""
    config = config_class(**GENERATION, disable_compile=True)
    C.require(C.encode(config.to_dict()) == C.encode(effective),
              'worker_generation_drift')
    tensor = torch.tensor([ids], dtype=torch.long, device='cpu')
    mask = torch.ones_like(tensor)
    random.seed(1729)
    torch.manual_seed(1729)
    with torch.inference_mode():
        output = model.generate(input_ids=tensor, attention_mask=mask,
                                generation_config=config, use_model_defaults=False)
    C.require(len(output.shape) == 2 and output.shape[0] == 1,
              'worker_generated_batch')
    new, stop = split_continuation(ids, output[0].tolist())
    response = tokenizer.decode(new, skip_special_tokens=True,
                                clean_up_tokenization_spaces=False)
    C.require(type(response) is str and len(response.encode('utf-8')) <= 8192,
              'worker_response_bytes')
    return {'new_token_ids': new, 'response_utf8': response,
            'response_sha256': C.digest(response.encode('utf-8')), 'stop_reason': stop}


def capture_session(ctx, model, tokenizer, torch, config_class, effective,
                    read_command, emit):
    """Finite protocol seam for explicit synthetic doubles in offline tests."""
    pre, subject, cases = ctx['prelaunch'], ctx['subject'], ctx['cases']
    C.require(C.encode(subject['definition']['generation']) == C.encode(GENERATION),
              'worker_generation_selection')
    anchor = ctx['binding']['sha256']
    fixed_map = []
    for row in cases['occurrences']:
        if row['input_kind'] == 'fixed_request':
            prompt = materialize_prompt(subject, cases,
                {'occurrence_id': row['occurrence_id'], 'kind': 'family'}, {})
            fixed_map.append({'occurrence_id': row['occurrence_id'],
                              'prompt_token_ids': tokenize_prompt(tokenizer, prompt)})
    C.require(len(fixed_map) == 74, 'worker_fixed_coverage')
    emit({'record_type': 'model_ready', 'prelaunch_sha256': anchor,
          'model_revision': MODEL_REVISION,
          'model_input_selection_sha256': pre['model_input_selection_sha256'],
          'effective_generation': effective, 'runtime': dict(RUNTIME),
          'fixed_token_map': fixed_map})
    parents, frames = {}, []
    for slot in pre['requests']:
        request_id = slot['request_id']
        C.require(read_command() == ('PREPARE ' + request_id + '\n').encode('ascii'),
                  'worker_prepare_order')
        prompt = materialize_prompt(subject, cases, slot, parents)
        ids = tokenize_prompt(tokenizer, prompt)
        identity = {'request_id': request_id, 'ordinal': slot['ordinal'],
                    'occurrence_id': slot['occurrence_id']}
        emit({'record_type': 'slot_ready', 'prelaunch_sha256': anchor,
              **identity, **prompt, 'prompt_token_ids': ids})
        C.require(read_command() == ('GENERATE ' + request_id + '\n').encode('ascii'),
                  'worker_generate_order')
        observed = generate_once(model, tokenizer, torch, config_class, effective, ids)
        response = {'record_type': 'response', 'prelaunch_sha256': anchor,
                    **identity, 'user_prompt_sha256': prompt['user_prompt_sha256'],
                    **observed}
        emit(response)
        frames.append(response)
        if slot['kind'] == 'family':
            C.require(slot['occurrence_id'] not in parents, 'worker_family_repeated')
            parents[slot['occurrence_id']] = response
    C.require(read_command() == b'FINISH\n', 'worker_finish_required')
    C.require(list(parents) == cases['execution_order'], 'worker_family_coverage')
    emit({'record_type': 'session_end', 'prelaunch_sha256': anchor,
          'completed_count': len(frames),
          'response_frames_sha256': C.digest(C.encode(frames))})


def verify_model_files(source, bundle, selected_sha256):
    raw = C.read_file(source / MODEL_MAP, expected=selected_sha256)
    selected = C.strict_json(raw)
    C.require(selected['model_repository'] == 'HuggingFaceTB/SmolLM2-135M-Instruct' and
              selected['model_revision'] == MODEL_REVISION, 'worker_model_selection')
    names = {Path(row['path']).name for row in selected['files']}
    C.require(len(names) == len(selected['files']) == 8 and
              {path.name for path in (bundle / 'model').iterdir()} == names,
              'worker_model_scope')
    for row in selected['files']:
        C.require(row['path'] == 'model/' + Path(row['path']).name, 'worker_model_path')
        data = C.read_file(bundle / row['path'], 512 * 1024 * 1024, row['sha256'])
        C.require(len(data) == row['size'], 'worker_model_size')
    for name in ('config.json', 'generation_config.json'):
        cfg = C.strict_json(C.read_file(bundle / 'model' / name))
        C.require(all(type(cfg.get(key)) is int and cfg[key] == value for key, value
                      in (('bos_token_id', 1), ('eos_token_id', 2), ('pad_token_id', 2))),
                  'worker_special_tokens')
        if name == 'config.json':
            C.require(cfg['max_position_embeddings'] == 8192, 'worker_model_context')


def native_platform(runtime_root):
    C.require(platform.python_implementation() == 'CPython' and
              platform.python_version() == '3.11.16' and
              platform.system() == 'Linux' and platform.machine() == 'x86_64',
              'worker_native_platform')
    os_release = platform.freedesktop_os_release()
    C.require(os_release.get('ID') == 'ubuntu' and os_release.get('VERSION_ID') == '24.04',
              'worker_native_os')
    C.require(sys.flags.isolated and sys.dont_write_bytecode and
              sys.prefix != sys.base_prefix and os.getuid() == 65534 and
              Path(sys.prefix).resolve() == runtime_root.resolve(),
              'worker_isolated_runtime')


def load_model_runtime(bundle):
    import torch
    import transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer, GenerationConfig
    C.require(torch.__version__ == '2.8.0+cpu' and transformers.__version__ == '4.57.6'
              and torch.version.cuda is None, 'worker_runtime_versions')
    for module in (torch, transformers):
        C.require(Path(module.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()),
                  'worker_foreign_module')
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    random.seed(1729)
    torch.manual_seed(1729)
    tokenizer = AutoTokenizer.from_pretrained(str(bundle / 'model'),
        local_files_only=True, trust_remote_code=False, use_fast=True)
    C.require(tokenizer.is_fast and (tokenizer.bos_token_id, tokenizer.eos_token_id,
              tokenizer.pad_token_id) == (1, 2, 2), 'worker_tokenizer_configuration')
    model = AutoModelForCausalLM.from_pretrained(str(bundle / 'model'),
        local_files_only=True, trust_remote_code=False, use_safetensors=True,
        torch_dtype=torch.float32, attn_implementation='eager', device_map=None)
    model.to('cpu')
    model.eval()
    C.require(type(model).__name__ == 'LlamaForCausalLM' and not model.training and
              model.config._attn_implementation == 'eager' and
              not getattr(model, 'is_quantized', False) and
              all(p.device.type == 'cpu' and p.dtype == torch.float32 for p in model.parameters()),
              'worker_model_configuration')
    C.require(torch.get_num_threads() == torch.get_num_interop_threads() == 1 and
              torch.are_deterministic_algorithms_enabled(), 'worker_runtime_configuration')
    effective = GenerationConfig(**GENERATION, disable_compile=True).to_dict()
    return model, tokenizer, torch, GenerationConfig, effective


def load_selected_sanitizer(ctx):
    """Load four selected source buffers without executing package init."""
    rows = ctx['resources']['sanitizer_protocol']['source_inventory']
    selected = {Path(row['path']).stem: row for row in rows}
    order = ('epf_hazard_features', 'epf_hazard_forecast',
             'epf_hazard_field_spec', 'epf_hazard_adapter')
    C.require(set(selected) == set(order), 'worker_sanitizer_source_scope')
    buffers = {}
    for name in order:
        row = selected[name]
        raw = C.read_file(ctx['root'] / row['path'], expected=row['sha256'])
        C.require(len(raw) == row['size_bytes'], 'worker_sanitizer_source_size')
        buffers[name] = raw
    for package in ('PULSE_safe_pack_v0', 'PULSE_safe_pack_v0.epf'):
        C.require(package not in sys.modules, 'worker_ambient_sanitizer_package')
        module = types.ModuleType(package)
        module.__path__ = []
        module.__package__ = package
        sys.modules[package] = module
    for name in order:
        qualified = 'PULSE_safe_pack_v0.epf.' + name
        C.require(qualified not in sys.modules, 'worker_ambient_sanitizer_module')
        module = types.ModuleType(qualified)
        module.__file__ = str(ctx['root'] / selected[name]['path'])
        module.__package__ = 'PULSE_safe_pack_v0.epf'
        sys.modules[qualified] = module
        exec(compile(buffers[name], module.__file__, 'exec'), module.__dict__)
    return sys.modules['PULSE_safe_pack_v0.epf.epf_hazard_adapter'].sanitize_snapshot_for_log


def sanitizer_session(ctx, sanitize, read_command, emit):
    anchor = ctx['binding']['sha256']
    configuration = ctx['resources']['sanitizer_protocol']['operator']['configuration']
    emit({'record_type': 'sanitizer_ready', 'prelaunch_sha256': anchor})
    records, execution_ids = [], set()
    for case in ctx['resources']['sanitizer_cases']['cases']:
        for phase in ('baseline', 'variant'):
            app_id = case['planned_' + phase + '_application_id']
            command = read_command()
            C.require(type(command) is bytes and command.endswith(b'\n') and
                      len(command) <= 512, 'worker_sanitizer_command')
            try:
                parts = command[:-1].decode('ascii').split(' ')
            except UnicodeError:
                raise C.AcquisitionError('worker_sanitizer_command') from None
            C.require(len(parts) == 3 and parts[:2] == ['SANITIZE', app_id],
                      'worker_sanitizer_order')
            execution_id = parts[2]
            C.identifier(execution_id)
            C.require(execution_id not in execution_ids, 'worker_sanitizer_execution_reused')
            execution_ids.add(execution_id)
            original = case[phase]['utf8'].encode('utf-8')
            C.require(C.digest(original) == case[phase]['sha256'] and
                      len(original) == case[phase]['size_bytes'],
                      'worker_sanitizer_input_binding')
            value = C.strict_json(original)
            snapshot, metadata = sanitize(value, **configuration)
            def payload(item):
                return (json.dumps(item, sort_keys=True, separators=(',', ':'),
                                   ensure_ascii=True, allow_nan=False) + '\n')
            snapshot_text, metadata_text = payload(snapshot), payload(metadata)
            C.require(len(snapshot_text.encode('utf-8')) <= 8192 and
                      len(metadata_text.encode('utf-8')) <= 8192,
                      'worker_sanitizer_output_bound')
            record = {'application_id': app_id, 'ordinal': len(records),
                      'execution_id': execution_id, 'terminal_status': 'completed',
                      'input_utf8': original.decode('utf-8'),
                      'input_sha256': C.digest(original),
                      'snapshot_utf8': snapshot_text,
                      'snapshot_sha256': C.digest(snapshot_text.encode('utf-8')),
                      'metadata_utf8': metadata_text,
                      'metadata_sha256': C.digest(metadata_text.encode('utf-8'))}
            emit({'record_type': 'sanitizer_response', 'prelaunch_sha256': anchor,
                  'record': record})
            records.append(record)
    C.require(len(records) == 16 and read_command() == b'FINISH\n',
              'worker_sanitizer_finish')
    emit({'record_type': 'sanitizer_session_end', 'prelaunch_sha256': anchor,
          'completed_count': 16, 'records_sha256': C.digest(C.encode(records))})


def _read_command():
    raw = sys.stdin.buffer.readline(513)
    C.require(0 < len(raw) <= 512 and raw.endswith(b'\n'), 'worker_control_frame')
    return raw


def _emit(value):
    # Compact JSON Lines are transport only; selected content hashes use C.encode.
    raw = (json.dumps(value, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=False, allow_nan=False) + '\n').encode('utf-8')
    C.require(len(raw) <= MAX_FRAME, 'worker_output_frame_bound')
    sys.stdout.buffer.write(raw)
    sys.stdout.buffer.flush()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=('model', 'sanitizer'), required=True)
    parser.add_argument('--source-root', type=Path, required=True)
    parser.add_argument('--runtime-root', type=Path, required=True)
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--prelaunch', type=Path, required=True)
    parser.add_argument('--expected-prelaunch-sha256', required=True)
    args = parser.parse_args(argv)
    try:
        native_platform(args.runtime_root)
        raw = C.read_file(args.prelaunch)
        ctx = C.load_prelaunch(args.source_root, raw, args.expected_prelaunch_sha256)
        C.bind_implementation(ctx, __file__)
        C.verify_runtime(args.runtime_root, ctx['prelaunch']['runtime'])
        if args.mode == 'model':
            verify_model_files(args.source_root, args.bundle,
                               ctx['prelaunch']['model_input_selection_sha256'])
            model, tokenizer, torch, config_class, effective = load_model_runtime(args.bundle)
            capture_session(ctx, model, tokenizer, torch, config_class, effective,
                            _read_command, _emit)
        else:
            sanitizer_session(ctx, load_selected_sanitizer(ctx), _read_command, _emit)
        return 0
    except (C.AcquisitionError, OSError, ValueError, TypeError, KeyError) as exc:
        print('ERROR: ' + str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
