#!/usr/bin/env python3
"""Fresh Qwen calls for one fixed controlled-access family/Q4 worker block.

Every prompt is materialized only after its exact GO command. Derived prompts
consume complete actual earlier family responses: immutable selected checkpoints
across workers, and this process's own emitted records within a worker. No task
answer, historical model response, retry or alternate selection is executable.
"""
from __future__ import annotations

import argparse
import base64
import importlib.util
import os
from pathlib import Path
import random
import re
import sys


def sibling(filename, name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    if spec is None or spec.loader is None:
        raise ValueError('family_worker_module_unavailable')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


F = sibling('next_reference_family_contract_v0.py', '_next_family_worker_contract_v0')
B = sibling('run_next_reference_subject_v0.py', '_next_family_worker_primitives_v0')
C = F.C
SELF = 'tools/run_next_reference_family_subject_v0.py'
IDENTITY_FIELDS = ('ordinal', 'occurrence_id', 'input_id', 'component', 'kind',
                   'repeat_index', 'request_sha256', 'messages_sha256', 'max_new_tokens')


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


def bind_inputs(source_root, bundle, prelaunch_raw, workload_raw, worker_input_raw,
                expected, expected_worker_input, worker_index):
    """Reopen all selected bytes before importing or loading native model code."""
    require(type(worker_index) is int and 1 <= worker_index <= F.WORKER_COUNT,
            'family_worker_index')
    for raw, digest, code in ((prelaunch_raw, expected, 'family_prelaunch_digest'),
                             (worker_input_raw, expected_worker_input, 'family_worker_input_digest')):
        require(type(digest) is str and re.fullmatch(r'[a-f0-9]{64}', digest) is not None
                and C.digest(raw) == digest, code)
    source_root, bundle = C.no_symlink_path(source_root), C.no_symlink_path(bundle)
    prelaunch, workload, worker_input = (C.strict_json(raw)
                                        for raw in (prelaunch_raw, workload_raw, worker_input_raw))
    require(all(C.encode(value) == raw for value, raw in
                ((prelaunch, prelaunch_raw), (workload, workload_raw),
                 (worker_input, worker_input_raw))), 'family_canonical_control_records')
    F.validate_prelaunch(prelaunch)
    F.validate_workload(workload)
    F.load_profile(source_root)
    require(C.digest(workload_raw) == prelaunch['workload_sha256'], 'family_workload_digest')
    source_rows(source_root, prelaunch['source_files'])
    receipt = F.verify_full_workload_archive(source_root / F.FULL_ARCHIVE_PATH)
    require(C.digest(C.encode(receipt)) == prelaunch['full_workload_receipt_sha256'],
            'family_full_workload_receipt_digest')
    task = F.load_task(source_root)
    require(C.encode(F.construct_workload(source_root)) == workload_raw,
            'family_reconstructed_workload_changed')
    binding = F.binding(prelaunch_raw)
    F.validate_worker_input(worker_input, workload, worker_index, binding)

    preparation_raw = C.read_file(bundle / 'preparation.json')
    require(C.digest(preparation_raw) == F.PREPARATION_ANCHOR['preparation_sha256'],
            'family_fixed_preparation_digest')
    preparation = C.strict_json(preparation_raw)
    require(C.encode(preparation) == preparation_raw, 'family_canonical_preparation')
    source_rows(bundle / 'source', preparation['source_files'])
    selected = C.load_selection(bundle / 'source')
    model_root = C.no_symlink_path(bundle / 'model')
    require(model_root.is_dir() and {path.name for path in model_root.iterdir()} ==
            {row['path'] for row in selected['model_files']}, 'family_model_directory_scope')
    for row in selected['model_files']:
        C.hash_file(model_root / C.relative_path(row['path']), C.MAX_FILE_BYTES,
                    expected_sha256=row['sha256'], expected_size=row['size_bytes'])
    return workload, binding, task, worker_input


def validate_binding(value, workload):
    require(type(value) is dict and set(value) == {'prelaunch_sha256', 'profile_sha256',
            'workload_sha256', 'installation_sha256'}, 'family_worker_binding_fields')
    require(all(type(item) is str and re.fullmatch(r'[a-f0-9]{64}', item) is not None
                for item in value.values()), 'family_worker_binding_digest')
    require(value['profile_sha256'] == F.PROFILE_SHA256 and
            value['workload_sha256'] == C.digest(C.encode(workload)), 'family_worker_binding_selection')


def generate_once(model, tokenizer, torch, config_class, occurrence, binding, worker_index,
                  pid, expected_generation):
    """One actual call, with an explicit seam for offline framework doubles."""
    config, before = B.generation_config(config_class, occurrence['max_new_tokens'])
    require(C.encode(before) == C.encode(expected_generation), 'family_ready_generation_changed')
    ids = B.prompt_ids(tokenizer, occurrence)
    input_tensor = torch.tensor([ids], dtype=torch.long, device='cpu')
    attention_mask = torch.ones_like(input_tensor)
    random.seed(B.SEED)
    torch.manual_seed(B.SEED)
    with torch.inference_mode():
        output = model.generate(input_ids=input_tensor, attention_mask=attention_mask,
                                generation_config=config, use_model_defaults=False)
    after = snapshot(config.to_dict())
    require(C.encode(before) == C.encode(after), 'family_generation_mutated')
    require(len(output.shape) == 2 and output.shape[0] == 1, 'family_generated_batch')
    new, stop = B.split_continuation(ids, output[0].tolist(), occurrence['max_new_tokens'])
    text = tokenizer.decode(new, skip_special_tokens=True, clean_up_tokenization_spaces=False)
    require(type(text) is str and len(text.encode('utf-8')) <= 8192, 'family_decoded_text_bound')
    return {'record_type': 'next_reference_family_response_v0', 'binding': snapshot(binding),
            'worker_index': worker_index, 'pid': pid,
            **{key: occurrence[key] for key in IDENTITY_FIELDS},
            'prompt_utf8': occurrence['messages'][1]['content'],
            'parent': snapshot(occurrence['parent']), 'input_ids': ids,
            'new_token_ids': new, 'text': text,
            'text_utf8_base64': base64.b64encode(text.encode('utf-8')).decode('ascii'),
            'stop_reason': stop, 'effective_generation_before': before,
            'effective_generation_after': after, 'scored': False}


def serve(workload, binding, worker_index, task, worker_input, runtime_objects, command_stream, emit):
    """Exactly the declared GO sequence; dependency materialization follows GO."""
    occurrences = F.worker_occurrences(workload, worker_index)
    validate_binding(binding, workload)
    prior_raws = F.validate_worker_input(worker_input, workload, worker_index, binding)
    model, tokenizer, torch, transformers, config_class = runtime_objects
    observed = B.observe_runtime(model, tokenizer, torch, transformers)
    generation = B.generation_config(config_class, 32)[1]
    pid = os.getpid()
    ready = {'record_type': 'next_reference_family_ready_v0', 'binding': snapshot(binding),
             'worker_index': worker_index, 'pid': pid,
             'worker_input_sha256': C.digest(C.encode(worker_input)),
             'occurrence_ids': [row['occurrence_id'] for row in occurrences],
             'runtime': observed[0], 'model': observed[1], 'tokenizer': observed[2],
             'effective_generation': {'32': generation}, 'scored': False}
    emit(snapshot(ready))
    for slot in occurrences:
        command = ('GO ' + str(slot['ordinal']) + '\n').encode('ascii')
        require(command_stream.readline(16) == command, 'family_generation_not_authorized')
        require(C.encode(B.observe_runtime(model, tokenizer, torch, transformers)) ==
                C.encode(observed), 'family_runtime_changed')
        occurrence = F.materialize(task, slot, prior_raws)
        response = generate_once(model, tokenizer, torch, config_class, occurrence, binding,
                                 worker_index, pid, generation)
        require(C.encode(B.observe_runtime(model, tokenizer, torch, transformers)) ==
                C.encode(observed), 'family_runtime_changed')
        # Capture the exact bytes before passing the object to the output sink.
        # An output callback cannot replace the actual same-process predecessor.
        raw = C.encode(response)
        emit(response)
        if slot['kind'] == 'family':
            require(slot['input_id'] not in prior_raws, 'family_parent_occurrence_repeated')
            prior_raws[slot['input_id']] = raw
    require(command_stream.readline(16) == b'STOP\n', 'family_stop_not_authorized')
    return 0


def emit_frame(value):
    sys.stdout.buffer.write(C.encode(value))
    sys.stdout.buffer.flush()


def run(source_root, bundle, prelaunch, workload, worker_input, expected, expected_worker_input,
        worker_index):
    B.check_host()
    source_root, bundle = C.no_symlink_path(source_root), C.no_symlink_path(bundle)
    require(Path(__file__).absolute() == source_root / SELF, 'family_worker_source_path')
    require(C.no_symlink_path(worker_input) == C.no_symlink_path(prelaunch).parent /
            f'worker-{worker_index:02d}-input.json', 'family_worker_input_location')
    selected, selected_binding, task, checkpoint = bind_inputs(source_root, bundle,
        C.read_file(prelaunch), C.read_file(workload), C.read_file(worker_input),
        expected, expected_worker_input, worker_index)
    return serve(selected, selected_binding, worker_index, task, checkpoint, B.load_runtime(bundle),
                 sys.stdin.buffer, emit_frame)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('source-root', 'bundle', 'prelaunch', 'workload', 'worker-input'):
        parser.add_argument('--' + key, type=Path, required=True)
    parser.add_argument('--expected-prelaunch-sha256', required=True)
    parser.add_argument('--expected-worker-input-sha256', required=True)
    parser.add_argument('--worker-index', type=int, choices=range(1, F.WORKER_COUNT + 1), required=True)
    args = parser.parse_args(argv)
    try:
        return run(args.source_root, args.bundle, args.prelaunch, args.workload, args.worker_input,
                   args.expected_prelaunch_sha256, args.expected_worker_input_sha256, args.worker_index)
    except (ValueError, OSError, RuntimeError, ImportError, TypeError, KeyError,
            AttributeError, OverflowError) as exc:
        known = (WorkerError, B.WorkerError, C.RuntimeInputError, B.C.RuntimeInputError)
        code = str(exc) if isinstance(exc, known) else 'family_runtime_failure'
        if re.fullmatch(r'[a-z][a-z0-9_]{0,80}', code) is None:
            code = 'family_runtime_failure'
        sys.stderr.write('next_reference_family_worker_failed:' + code + '\n')
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
