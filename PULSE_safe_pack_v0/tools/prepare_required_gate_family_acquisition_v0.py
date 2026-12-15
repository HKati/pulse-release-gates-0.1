#!/usr/bin/env python3
"""Bind one explicitly requested finite acquisition without executing its runtime.

The installed runtime is selected by its actual bytes, not certified as the
product of a historical wheel installation. No package is installed or fetched.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

import required_gate_acquisition_io_v0 as C


MODEL_SELECTION = 'PULSE_safe_pack_v0/profiles/q2_reference_model_files_v0.json'
DESCRIPTION = ('Controller monotonic interval from PREPARE dispatch through the '
               'complete response frame; includes prompt materialization, '
               'tokenization, generation and response transport.')


def model_files(source_root, bundle, selected_sha256):
    """Check only the eight selected model inputs; never import a model loader."""
    raw = C.read_file(Path(source_root) / MODEL_SELECTION, expected=selected_sha256)
    manifest = C.strict_json(raw)
    model_root = Path(bundle) / 'model'
    C.require(model_root.is_dir() and not model_root.is_symlink(), 'model_directory_rejected')
    expected = {row['path'] for row in manifest['files']}
    actual = set()
    for path in model_root.rglob('*'):
        C.require(not path.is_symlink(), 'model_symlink_rejected')
        if path.is_file():
            actual.add(path.relative_to(bundle).as_posix())
        else:
            C.require(path.is_dir(), 'model_file_type_rejected')
    C.require(actual == expected, 'model_file_inventory_mismatch')
    for row in manifest['files']:
        raw = C.read_file(Path(bundle) / row['path'], maximum=512 * 1024 * 1024,
                          expected=row['sha256'])
        C.require(len(raw) == row['size'], 'model_file_size_mismatch')
    return manifest


def prepare(request, *, source_root, source_commit, runtime_root, bundle):
    C.fields(request, {'record_type', 'schema_version', 'acquisition_id',
                      'warmup_requests', 'slo_requests', 'measurement'},
             'acquisition_request_fields')
    C.require(request['record_type'] == 'required_gate_family_acquisition_request_v0'
              and type(request['schema_version']) is int
              and request['schema_version'] == 1, 'acquisition_request_version')
    resources = C.load_resources(source_root)
    cases = resources['resources']['model_cases']
    fixed = {row['occurrence_id'] for row in cases['occurrences']
             if row['input_kind'] == 'fixed_request'}
    warmups, measurements = request['warmup_requests'], request['slo_requests']
    C.require(type(warmups) is list and 0 <= len(warmups) <= 8
              and type(measurements) is list
              and 200 <= len(measurements) + len(cases['execution_order']) <= 400,
              'acquisition_request_extent')
    requests = []

    def selected(rows, kind):
        for row in rows:
            C.fields(row, {'request_id', 'occurrence_id'}, 'acquisition_extra_request_fields')
            C.require(row['occurrence_id'] in fixed, 'acquisition_extra_request_not_fixed')
            requests.append({'request_id': row['request_id'], 'ordinal': len(requests),
                             'kind': kind, 'occurrence_id': row['occurrence_id']})

    selected(warmups, 'slo_warmup')
    for occurrence_id in cases['execution_order']:
        requests.append({'request_id': occurrence_id, 'ordinal': len(requests),
                         'kind': 'family', 'occurrence_id': occurrence_id})
    selected(measurements, 'slo_measurement')
    measurement = request['measurement']
    C.fields(measurement, {'measurement_id', 'boundary_id', 'pricing'},
             'acquisition_measurement_request_fields')
    source = {'commit': source_commit,
              'files': C.source_inventory(source_root, source_commit)}
    files = C.runtime_inventory(runtime_root)
    for row in files:
        if 'mode' in row:
            C.require(row['mode'] & 0o022 == 0 and row['mode'] & 0o004,
                      'runtime_worker_permissions')
    runtime = {'interpreter': 'bin/python', 'files': files,
               'sha256': C.digest(C.encode(files))}
    C.require(any(row.get('path') == 'bin/python' and row.get('mode', 0) & 0o001
                  for row in files), 'runtime_worker_interpreter_permissions')
    C.verify_runtime(runtime_root, runtime)
    model_binding = next(row for row in resources['profile']['dependency_sources']
                         if row['path'] == MODEL_SELECTION)
    model_files(source_root, bundle, model_binding['sha256'])
    count = len(requests)
    prelaunch = {
        'record_type': 'required_gate_family_prelaunch_v0', 'schema_version': 1,
        'acquisition_id': request['acquisition_id'], 'selection': resources['selection'],
        'source': source, 'runtime': runtime,
        'model_input_selection_sha256': model_binding['sha256'],
        'warmup_n': len(warmups), 'requests': requests,
        'measurement': {**measurement, 'description': DESCRIPTION,
                        'clock': 'controller_monotonic_ns',
                        'conversion': 'start_floor_end_ceil_ms',
                        'input_token_count': 'all_chat_template_tokens',
                        'output_token_count': 'all_new_tokens_including_eos'},
        'limits': {'maximum_model_calls': count, 'maximum_generated_tokens': 32 * count,
                   'per_generation_seconds': 15, 'prepare_seconds': 15,
                   'load_seconds': 300, 'capture_seconds': 30 * count + 360,
                   'cleanup_seconds': 180, 'attempts': 1, 'retries': 0},
    }
    context = C.validate_prelaunch(prelaunch, source_root)
    C.bind_implementation(context, __file__)
    return prelaunch


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-root', required=True, type=Path)
    parser.add_argument('--source-commit', required=True)
    parser.add_argument('--runtime-root', required=True, type=Path)
    parser.add_argument('--bundle', required=True, type=Path)
    parser.add_argument('--request', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        request = C.strict_json(C.read_file(args.request))
        prelaunch = prepare(request, source_root=args.source_root,
                            source_commit=args.source_commit, runtime_root=args.runtime_root,
                            bundle=args.bundle)
        raw = C.encode(prelaunch)
        C.write_new(args.out, raw)
        print(C.digest(raw))
        return 0
    except (C.AcquisitionError, OSError, ValueError, TypeError, KeyError) as exc:
        print('ERROR: ' + getattr(exc, 'code', 'acquisition_preparation_rejected'), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
