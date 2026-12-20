#!/usr/bin/env python3
"""One fixed chunk of the complete fresh Qwen workload, under parent control.

READY declares this worker's complete occurrence membership. Each exact global
GO ordinal permits one new call. After the fixed count, STOP permits exit so the
parent can sample resources first. There are no subset, retry or resume options.
"""
from __future__ import annotations

import argparse
import base64
import os
from pathlib import Path
import random
import re
import sys

import importlib.util


def sibling(filename, name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    if spec is None or spec.loader is None:
        raise ValueError('full_worker_module_unavailable')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


F = sibling('next_reference_full_contract_v0.py', '_next_full_worker_contract_v0')
B = sibling('run_next_reference_subject_v0.py', '_next_full_worker_primitives_v0')
C = F.C
SELF = 'tools/run_next_reference_full_subject_v0.py'


class WorkerError(ValueError):
    pass


def require(condition, code):
    if not condition:
        raise WorkerError(code)


def snapshot(value):
    return C.strict_json(C.encode(value))


def source_rows(root, rows):
    for row in rows:
        C.hash_file(root / C.relative_path(row['path']), C.MAX_SOURCE_BYTES,
                    expected_sha256=row['sha256'], expected_size=row['size_bytes'])


def bind_inputs(source_root, bundle, prelaunch_raw, workload_raw, expected, worker_index):
    """Rebind complete control, prerequisite and model inputs before native imports."""
    require(type(worker_index) is int and 1 <= worker_index <= F.WORKER_COUNT,
            'full_worker_index')
    require(type(expected) is str and re.fullmatch(r'[a-f0-9]{64}', expected) is not None
            and C.digest(prelaunch_raw) == expected, 'full_prelaunch_digest')
    source_root, bundle = C.no_symlink_path(source_root), C.no_symlink_path(bundle)
    prelaunch, workload = C.strict_json(prelaunch_raw), C.strict_json(workload_raw)
    require(C.encode(prelaunch) == prelaunch_raw and C.encode(workload) == workload_raw,
            'full_canonical_control_records')
    F.validate_prelaunch(prelaunch)
    F.validate_workload(workload)
    F.load_profile(source_root)
    require(C.digest(workload_raw) == prelaunch['workload_sha256'], 'full_workload_digest')
    source_rows(source_root, prelaunch['source_files'])
    receipt = F.verify_qualification_archive(source_root / F.QUALIFICATION_ARCHIVE_PATH)
    require(C.digest(C.encode(receipt)) == prelaunch['qualification_receipt_sha256'],
            'full_qualification_receipt_digest')

    preparation_raw = C.read_file(bundle / 'preparation.json')
    require(C.digest(preparation_raw) == F.PREPARATION_ANCHOR['preparation_sha256'],
            'full_fixed_preparation_digest')
    preparation = C.strict_json(preparation_raw)
    require(C.encode(preparation) == preparation_raw, 'full_canonical_preparation')
    source_rows(bundle / 'source', preparation['source_files'])
    selected = C.load_selection(bundle / 'source')
    require(C.encode(F.construct_workload(bundle / 'source')) == workload_raw,
            'full_reconstructed_workload_changed')
    model_root = C.no_symlink_path(bundle / 'model')
    require(model_root.is_dir() and {path.name for path in model_root.iterdir()} ==
            {row['path'] for row in selected['model_files']}, 'full_model_directory_scope')
    for row in selected['model_files']:
        C.hash_file(model_root / C.relative_path(row['path']), C.MAX_FILE_BYTES,
                    expected_sha256=row['sha256'], expected_size=row['size_bytes'])
    return workload, F.binding(prelaunch_raw)


def validate_binding(value, workload):
    require(type(value) is dict and set(value) == {'prelaunch_sha256', 'profile_sha256',
            'workload_sha256', 'installation_sha256'}, 'full_worker_binding_fields')
    require(all(type(item) is str and re.fullmatch(r'[a-f0-9]{64}', item) is not None
                for item in value.values()), 'full_worker_binding_digest')
    require(value['profile_sha256'] == F.PROFILE_SHA256 and
            value['workload_sha256'] == C.digest(C.encode(workload)), 'full_worker_binding_selection')


def generate_once(model, tokenizer, torch, config_class, occurrence, binding, worker_index,
                  pid, expected_generation):
    """Offline-test seam only; production loads the pinned native objects."""
    config, before = B.generation_config(config_class, occurrence['max_new_tokens'])
    require(C.encode(before) == C.encode(expected_generation), 'full_ready_generation_changed')
    ids = B.prompt_ids(tokenizer, occurrence)
    input_tensor = torch.tensor([ids], dtype=torch.long, device='cpu')
    attention_mask = torch.ones_like(input_tensor)
    random.seed(B.SEED)
    torch.manual_seed(B.SEED)
    with torch.inference_mode():
        output = model.generate(input_ids=input_tensor, attention_mask=attention_mask,
                                generation_config=config, use_model_defaults=False)
    after = snapshot(config.to_dict())
    require(C.encode(before) == C.encode(after), 'full_generation_mutated')
    require(len(output.shape) == 2 and output.shape[0] == 1, 'full_generated_batch')
    new, stop = B.split_continuation(ids, output[0].tolist(), occurrence['max_new_tokens'])
    text = tokenizer.decode(new, skip_special_tokens=True, clean_up_tokenization_spaces=False)
    require(type(text) is str and len(text.encode('utf-8')) <= 1048576, 'full_decoded_text_bound')
    identity = {key: occurrence[key] for key in ('ordinal', 'occurrence_id', 'input_id',
                'component', 'repeat_index', 'request_sha256', 'messages_sha256', 'max_new_tokens')}
    return {'record_type': 'next_reference_full_response_v0', 'binding': snapshot(binding),
            'worker_index': worker_index, 'pid': pid, **identity,
            'input_ids': ids, 'new_token_ids': new, 'text': text,
            'text_utf8_base64': base64.b64encode(text.encode('utf-8')).decode('ascii'),
            'stop_reason': stop, 'effective_generation_before': before,
            'effective_generation_after': after, 'scored': False}


def serve(workload, binding, worker_index, runtime_objects, command_stream, emit):
    """Perform only this worker's predeclared calls, each after its exact GO."""
    occurrences = F.worker_occurrences(workload, worker_index)
    validate_binding(binding, workload)
    model, tokenizer, torch, transformers, config_class = runtime_objects
    observed = B.observe_runtime(model, tokenizer, torch, transformers)
    effective = {row['occurrence_id']: B.generation_config(config_class, row['max_new_tokens'])[1]
                 for row in occurrences}
    pid = os.getpid()
    ready = {'record_type': 'next_reference_full_ready_v0', 'binding': snapshot(binding),
             'worker_index': worker_index, 'pid': pid,
             'occurrence_ids': [row['occurrence_id'] for row in occurrences],
             'runtime': observed[0], 'model': observed[1], 'tokenizer': observed[2],
             'effective_generation': effective, 'scored': False}
    emit(snapshot(ready))
    for occurrence in occurrences:
        command = ('GO ' + str(occurrence['ordinal']) + '\n').encode('ascii')
        require(command_stream.readline(16) == command, 'full_generation_not_authorized')
        require(C.encode(B.observe_runtime(model, tokenizer, torch, transformers)) ==
                C.encode(observed), 'full_runtime_changed')
        response = generate_once(model, tokenizer, torch, config_class, occurrence, binding,
                                 worker_index, pid, effective[occurrence['occurrence_id']])
        require(C.encode(B.observe_runtime(model, tokenizer, torch, transformers)) ==
                C.encode(observed), 'full_runtime_changed')
        emit(response)
    require(command_stream.readline(16) == b'STOP\n', 'full_stop_not_authorized')
    return 0


def emit_frame(value):
    sys.stdout.buffer.write(C.encode(value))
    sys.stdout.buffer.flush()


def run(source_root, bundle, prelaunch, workload, expected, worker_index):
    B.check_host()
    source_root, bundle = C.no_symlink_path(source_root), C.no_symlink_path(bundle)
    require(Path(__file__).absolute() == source_root / SELF, 'full_worker_source_path')
    selected, selected_binding = bind_inputs(source_root, bundle, C.read_file(prelaunch),
                                             C.read_file(workload), expected, worker_index)
    return serve(selected, selected_binding, worker_index, B.load_runtime(bundle),
                 sys.stdin.buffer, emit_frame)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-root', type=Path, required=True)
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--prelaunch', type=Path, required=True)
    parser.add_argument('--workload', type=Path, required=True)
    parser.add_argument('--expected-prelaunch-sha256', required=True)
    parser.add_argument('--worker-index', type=int, choices=range(1, F.WORKER_COUNT + 1), required=True)
    args = parser.parse_args(argv)
    try:
        return run(args.source_root, args.bundle, args.prelaunch, args.workload,
                   args.expected_prelaunch_sha256, args.worker_index)
    except (ValueError, OSError, RuntimeError, ImportError, TypeError, KeyError,
            AttributeError, OverflowError) as exc:
        known = (WorkerError, B.WorkerError, C.RuntimeInputError, B.C.RuntimeInputError)
        code = str(exc) if isinstance(exc, known) else 'full_runtime_failure'
        if re.fullmatch(r'[a-z][a-z0-9_]{0,80}', code) is None:
            code = 'full_runtime_failure'
        sys.stderr.write('next_reference_full_worker_failed:' + code + '\n')
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
