#!/usr/bin/env python3
"""Closed IO for a finite joint family/Q4 acquisition, without release authority."""
from __future__ import annotations

import datetime as dt
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

# Isolated worker entry points load this selected sibling by absolute path.
# CPython -I omits the script directory; make only this bound tools directory
# available for its two existing structural IO dependencies.
_TOOLS_DIRECTORY = str(Path(__file__).resolve().parent)
if _TOOLS_DIRECTORY not in sys.path:
    sys.path.insert(0, _TOOLS_DIRECTORY)
import required_gate_family_io_v0 as F

MAX_BYTES = 64 * 1024 * 1024
MAX_SOURCE_BYTES = 2 * 1024 * 1024
MAX_RUNTIME_FILE_BYTES = 1024 * 1024 * 1024
MODEL_MANIFEST = 'PULSE_safe_pack_v0/profiles/q2_reference_model_files_v0.json'
BOUNDARY_DESCRIPTION = ('Controller monotonic interval from PREPARE dispatch through the '
    'complete response frame; includes prompt materialization, tokenization, generation '
    'and response transport.')
RUNTIME_EXPECTED = {'torch': '2.8.0+cpu', 'transformers': '4.57.6',
    'device': 'cpu', 'dtype': 'float32', 'attention': 'eager', 'threads': 1,
    'interop_threads': 1, 'deterministic': True, 'model_class': 'LlamaForCausalLM',
    'evaluation': True, 'seed': 1729, 'compile': False, 'quantization': 'none'}
NEW_TOOLS = (
    'required_gate_acquisition_io_v0.py',
    'prepare_required_gate_family_acquisition_v0.py',
    'acquire_required_gate_family_v0.py',
    'run_required_gate_family_subject_v0.py',
    'check_required_gate_family_tokens_v0.py',
    'project_required_gate_acquisition_v0.py',
    'check_required_gate_acquisition_projection_v0.py',
)
EXISTING_TOOLS = (
    'required_gate_family_io_v0.py', 'build_required_gate_family_report_v0.py',
    'check_required_gate_family_report_v0.py', 'q4_request_io_v0.py',
    'build_q4_request_report_v0.py', 'check_q4_request_report_v0.py',
    'q3_native_runtime_v1.py', 'q3_native_capture_contract_v1.py',
)


class AcquisitionError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def require(condition, code='acquisition_rejected'):
    if not condition:
        raise AcquisitionError(code)


def fields(value, names, code='acquisition_fields'):
    require(type(value) is dict and set(value) == set(names), code)
    return value


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def binding(raw):
    return {'sha256': digest(raw), 'size_bytes': len(raw)}


def encode(value):
    try:
        return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2,
                           allow_nan=False) + '\n').encode('utf-8')
    except (ValueError, TypeError, UnicodeError, RecursionError, OverflowError):
        raise AcquisitionError('acquisition_json_rejected') from None


def strict_json(raw, maximum=MAX_BYTES):
    require(type(raw) is bytes and 0 < len(raw) <= maximum and
            not raw.startswith(b'\xef\xbb\xbf'), 'acquisition_json_rejected')
    def pairs(items):
        require(len(items) == len({k for k, _ in items}), 'acquisition_json_rejected')
        return dict(items)
    def invalid(_value):
        raise AcquisitionError('acquisition_json_rejected')
    try:
        value = json.loads(raw.decode('utf-8'), object_pairs_hook=pairs,
                           parse_constant=invalid)
        require(type(value) is dict, 'acquisition_json_rejected')
        pending, count = [(value, 0)], 0
        while pending:
            item, depth = pending.pop(); count += 1
            require(depth <= 32 and count <= 6000000, 'acquisition_json_rejected')
            if type(item) is str:
                item.encode('utf-8')
            elif type(item) is float:
                require(math.isfinite(item), 'acquisition_json_rejected')
            elif type(item) is dict:
                pending.extend((p, depth + 1) for pair in item.items() for p in pair)
            elif type(item) is list:
                pending.extend((p, depth + 1) for p in item)
        return value
    except (ValueError, TypeError, UnicodeError, RecursionError, OverflowError) as exc:
        if isinstance(exc, AcquisitionError):
            raise
        raise AcquisitionError('acquisition_json_rejected') from None


def sha256(value):
    require(type(value) is str and re.fullmatch(r'[0-9a-f]{64}', value) is not None,
            'acquisition_digest')
    return value


def identifier(value, maximum=128):
    require(type(value) is str and 0 < len(value) <= maximum and
            re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]*', value) is not None,
            'acquisition_identifier')
    return value


def integer(value, low=0, high=2**63 - 1):
    require(type(value) is int and low <= value <= high, 'acquisition_integer')
    return value


def relative(value):
    require(type(value) is str and 0 < len(value) <= 512 and
            '\\' not in value and '\x00' not in value and
            not value.startswith('/') and
            all(p not in ('', '.', '..') for p in value.split('/')),
            'acquisition_relative_path')
    return Path(value)


def read_file(path, maximum=MAX_BYTES, expected=None):
    if expected is not None:
        sha256(expected)
    try:
        return F.read_file(path, maximum, expected)
    except (F.FamilyError, OSError, TypeError, ValueError):
        raise AcquisitionError('acquisition_file_rejected') from None


def write_new(path, raw):
    require(type(raw) is bytes and len(raw) <= MAX_BYTES, 'acquisition_output_bound')
    try:
        F._files.write_new(path, raw)
    except (F._files.Q4Error, OSError, TypeError, ValueError):
        raise AcquisitionError('acquisition_output_rejected') from None


def load_resources(source_root):
    root = Path(source_root)
    raw = read_file(root / F.PROFILE_PATH, 128 * 1024, F.PROFILE_SHA256)
    profile = strict_json(raw)
    resources, bindings = {}, {}
    for role in F.RESOURCE_ROLES:
        row = profile['resources'][role]
        data = read_file(root / relative(row['path']), MAX_SOURCE_BYTES, row['sha256'])
        require(len(data) == row['size_bytes'], 'acquisition_resource_size')
        resources[role], bindings[role] = strict_json(data), binding(data)
    for row in [*profile['dependency_sources'], *profile['schemas'].values()]:
        data = read_file(root / relative(row['path']), MAX_SOURCE_BYTES, row['sha256'])
        require(len(data) == row['size_bytes'], 'acquisition_dependency_size')
    return {'resources': resources, 'selection': {k: v['sha256'] for k, v in bindings.items()},
            'bindings': bindings, 'profile': profile}


def selected_source_paths(root):
    context = load_resources(root); p = context['profile']
    paths = {F.PROFILE_PATH}
    paths.update(row['path'] for row in p['resources'].values())
    paths.update(row['path'] for row in p['schemas'].values())
    paths.update(row['path'] for row in p['dependency_sources'])
    paths.update('PULSE_safe_pack_v0/tools/' + name for name in NEW_TOOLS + EXISTING_TOOLS)
    paths.update(('metrics/specs/q4_slo_v0.yml', 'schemas/dataset_manifest.schema.json'))
    paths.update('schemas/metrics/q4_request_' + kind + '_v0.schema.json'
                 for kind in ('plan', 'observations', 'report', 'verification'))
    return sorted(paths)


def _git(root, *args):
    try:
        result = subprocess.run(['/usr/bin/git', '-c', 'safe.directory=' + str(Path(root).resolve()),
            '-C', str(root), *args],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=30, env={'PATH': '/usr/bin:/bin', 'LANG': 'C',
                'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': '/dev/null',
                'GIT_NO_REPLACE_OBJECTS': '1', 'GIT_OPTIONAL_LOCKS': '0'})
        require(result.returncode == 0 and len(result.stdout) <= MAX_SOURCE_BYTES,
                'acquisition_git_rejected')
        return result.stdout
    except (OSError, subprocess.SubprocessError):
        raise AcquisitionError('acquisition_git_rejected') from None


def source_inventory(source_root, source_commit):
    require(type(source_commit) is str and re.fullmatch(r'[0-9a-f]{40}', source_commit),
            'acquisition_source_commit')
    root = Path(source_root)
    require(_git(root, 'cat-file', '-t', source_commit) == b'commit\n',
            'acquisition_source_commit')
    rows = []
    for name in selected_source_paths(root):
        entry = _git(root, 'ls-tree', '-z', source_commit, '--', name)
        try:
            meta, recorded_name = entry[:-1].split(b'\t')
            mode, kind, oid = meta.split()
        except ValueError:
            raise AcquisitionError('acquisition_source_missing') from None
        require(entry.endswith(b'\0') and recorded_name.decode() == name and
                kind == b'blob' and mode in (b'100644', b'100755'),
                'acquisition_source_kind')
        raw = read_file(root / name, MAX_SOURCE_BYTES)
        require(raw == _git(root, 'cat-file', 'blob', oid.decode()),
                'acquisition_source_changed')
        executable = bool((root / name).stat().st_mode & 0o111)
        require(executable == (mode == b'100755'), 'acquisition_source_mode')
        rows.append({'path': name, **binding(raw), 'executable': executable})
    return rows


def _source_shape(value, root):
    fields(value, {'commit', 'files'}, 'acquisition_source_fields')
    require(type(value['commit']) is str and re.fullmatch(r'[0-9a-f]{40}', value['commit']),
            'acquisition_source_commit')
    rows = value['files']
    require(type(rows) is list and 1 <= len(rows) <= 128, 'acquisition_source_extent')
    for row in rows:
        fields(row, {'path', 'size_bytes', 'sha256', 'executable'})
        relative(row['path']); integer(row['size_bytes'], 0, MAX_SOURCE_BYTES); sha256(row['sha256'])
        require(type(row['executable']) is bool, 'acquisition_source_mode')
    require([r['path'] for r in rows] == selected_source_paths(root),
            'acquisition_source_scope')


def verify_source(source_root, descriptor):
    """Check selected bytes; a frozen worker snapshot needs no Git database."""
    root = Path(source_root); _source_shape(descriptor, root)
    for row in descriptor['files']:
        path = root / relative(row['path'])
        raw = read_file(path, MAX_SOURCE_BYTES, row['sha256'])
        require(len(raw) == row['size_bytes'] and
                bool(path.stat().st_mode & 0o111) == row['executable'],
                'acquisition_source_changed')
    return digest(encode(descriptor))


def bind_implementation(context, entrypoint, helpers=()):
    """Bind the executing entry point and local control helpers by bytes/mode.

    Identical code may run from a separate checkout. A different controller
    cannot label itself as the selected source merely by staging that source.
    This checks selected Python files, not a certificate of interpreter memory.
    """
    inventory = {row['path']: row for row in context['prelaunch']['source']['files']}
    local = Path(__file__).absolute().parent
    files = [Path(entrypoint), Path(__file__), Path(F.__file__), Path(F._files.__file__),
             local / 'q3_native_runtime_v1.py', local / 'q3_native_capture_contract_v1.py',
             *(Path(path) for path in helpers)]
    for path in files:
        name = 'PULSE_safe_pack_v0/tools/' + path.name
        require(name in inventory and path.name in NEW_TOOLS + EXISTING_TOOLS,
                'acquisition_executing_source_scope')
        row = inventory[name]
        raw = read_file(path, MAX_SOURCE_BYTES, row['sha256'])
        require(len(raw) == row['size_bytes'] and
                bool(path.stat().st_mode & 0o111) == row['executable'],
                'acquisition_executing_source_changed')
    return True


def _runtime_shape(value):
    fields(value, {'interpreter', 'files', 'sha256'}, 'acquisition_runtime_fields')
    require(value['interpreter'] == 'bin/python', 'acquisition_interpreter')
    rows = value['files']
    require(type(rows) is list and 1 <= len(rows) <= 40000, 'acquisition_runtime_extent')
    names, total = [], 0
    for row in rows:
        require(type(row) is dict, 'acquisition_runtime_row')
        if 'symlink' in row:
            fields(row, {'path', 'symlink'})
            require(row == {'path': 'lib64', 'symlink': 'lib'}, 'acquisition_runtime_link')
        else:
            fields(row, {'path', 'size_bytes', 'sha256', 'mode'})
            integer(row['size_bytes'], 0, MAX_RUNTIME_FILE_BYTES); sha256(row['sha256'])
            integer(row['mode'], 0, 0o777)
            require(row['mode'] & 0o022 == 0, 'acquisition_runtime_writable')
            total += row['size_bytes']
        relative(row['path']); names.append(row['path'])
    require(names == sorted(set(names)) and total <= 8 * 1024**3,
            'acquisition_runtime_scope')
    python = [r for r in rows if r['path'] == 'bin/python']
    require(len(python) == 1 and 'mode' in python[0] and python[0]['mode'] & 0o111,
            'acquisition_interpreter')
    require(sha256(value['sha256']) == digest(encode(rows)), 'acquisition_runtime_digest')


def runtime_inventory(runtime_root):
    root = Path(runtime_root).absolute()
    require(not root.is_symlink() and root.is_dir(), 'acquisition_runtime_root')
    read_file(root / 'bin/python', MAX_RUNTIME_FILE_BYTES)
    rows, pending, entries, total = [], [(root, 0)], 0, 0
    while pending:
        parent, depth = pending.pop()
        require(depth <= 32, 'acquisition_runtime_depth')
        with os.scandir(parent) as directory:
            for entry in directory:
                entries += 1
                require(entries <= 60000 and len(rows) < 40000, 'acquisition_runtime_extent')
                path = Path(entry.path); item = entry.stat(follow_symlinks=False)
                rel = path.relative_to(root).as_posix()
                if stat.S_ISLNK(item.st_mode):
                    require(rel == 'lib64' and os.readlink(path) == 'lib', 'acquisition_runtime_link')
                    rows.append({'path': rel, 'symlink': 'lib'})
                elif stat.S_ISDIR(item.st_mode):
                    require(item.st_mode & 0o022 == 0, 'acquisition_runtime_writable')
                    pending.append((path, depth + 1))
                else:
                    total += item.st_size
                    require(total <= 8 * 1024**3, 'acquisition_runtime_extent')
                    raw = read_file(path, MAX_RUNTIME_FILE_BYTES)
                    rows.append({'path': rel, **binding(raw), 'mode': stat.S_IMODE(item.st_mode)})
    rows.sort(key=lambda r: r['path'])
    _runtime_shape({'interpreter': 'bin/python', 'files': rows, 'sha256': digest(encode(rows))})
    return rows


def verify_runtime(runtime_root, descriptor):
    _runtime_shape(descriptor)
    rows = runtime_inventory(runtime_root)
    require(encode(rows) == encode(descriptor['files']), 'acquisition_runtime_changed')
    return descriptor['sha256']


def limits_for(count):
    integer(count, 200, 408)
    return {'maximum_model_calls': count, 'maximum_generated_tokens': 32 * count,
        'per_generation_seconds': 15, 'prepare_seconds': 15, 'load_seconds': 300,
        'capture_seconds': 30 * count + 360, 'cleanup_seconds': 180,
        'attempts': 1, 'retries': 0}


def _price(value):
    fields(value, {'pricing_table_id', 'currency', 'input_usd_per_million_tokens',
                   'output_usd_per_million_tokens', 'cost_basis'})
    identifier(value['pricing_table_id'])
    require(value['currency'] == 'USD', 'acquisition_currency')
    for key in ('input_usd_per_million_tokens', 'output_usd_per_million_tokens'):
        require(type(value[key]) is str and len(value[key]) <= 31 and
                re.fullmatch(r'(?:0|[1-9][0-9]{0,11})(?:\.[0-9]{1,18})?', value[key]),
                'acquisition_price')
    require(type(value['cost_basis']) is str and 0 < len(value['cost_basis'].encode()) <= 2000
            and value['cost_basis'].strip(), 'acquisition_cost_basis')


def validate_prelaunch(value, source_root):
    """Pure shape/resource validation; executable entry points also bind files."""
    fields(value, {'record_type', 'schema_version', 'acquisition_id', 'selection',
        'source', 'runtime', 'model_input_selection_sha256', 'warmup_n', 'requests',
        'measurement', 'limits'}, 'acquisition_prelaunch_fields')
    require(value['record_type'] == 'required_gate_family_prelaunch_v0' and
            type(value['schema_version']) is int and value['schema_version'] == 1,
            'acquisition_prelaunch_kind')
    identifier(value['acquisition_id'], 80)
    context = load_resources(source_root)
    require(value['selection'] == context['selection'], 'acquisition_selection')
    model_map = next(r for r in context['profile']['dependency_sources']
                     if r['path'] == MODEL_MANIFEST)
    require(value['model_input_selection_sha256'] == model_map['sha256'],
            'acquisition_model_manifest')
    _source_shape(value['source'], source_root); _runtime_shape(value['runtime'])
    warmup = integer(value['warmup_n'], 0, 8)
    rows = value['requests']
    require(type(rows) is list and 200 <= len(rows) - warmup <= 400,
            'acquisition_request_extent')
    cases = context['resources']['model_cases']
    family_ids = cases['execution_order']
    fixed_ids = {r['occurrence_id'] for r in cases['occurrences']
                 if r['input_kind'] == 'fixed_request'}
    require(len(family_ids) == 98 and len(fixed_ids) == 74, 'acquisition_catalog_extent')
    ids = set()
    for ordinal, row in enumerate(rows):
        fields(row, {'request_id', 'ordinal', 'kind', 'occurrence_id'})
        identifier(row['request_id']); identifier(row['occurrence_id'])
        require(type(row['ordinal']) is int and row['ordinal'] == ordinal,
                'acquisition_request_ordinal')
        require(row['request_id'] not in ids, 'acquisition_request_reused')
        ids.add(row['request_id'])
        if warmup <= ordinal < warmup + 98:
            require(row['kind'] == 'family' and row['request_id'] == row['occurrence_id']
                    == family_ids[ordinal - warmup], 'acquisition_family_roster')
        else:
            require(row['kind'] == ('slo_warmup' if ordinal < warmup else 'slo_measurement')
                    and row['occurrence_id'] in fixed_ids and row['request_id'] not in family_ids,
                    'acquisition_slo_roster')
    measurement = value['measurement']
    fields(measurement, {'measurement_id', 'boundary_id', 'description', 'clock', 'conversion',
                        'input_token_count', 'output_token_count', 'pricing'})
    identifier(measurement['measurement_id']); identifier(measurement['boundary_id'])
    require(measurement['description'] == BOUNDARY_DESCRIPTION and
            measurement['clock'] == 'controller_monotonic_ns' and
            measurement['conversion'] == 'start_floor_end_ceil_ms' and
            measurement['input_token_count'] == 'all_chat_template_tokens' and
            measurement['output_token_count'] == 'all_new_tokens_including_eos',
            'acquisition_measurement_boundary')
    _price(measurement['pricing'])
    require(encode(value['limits']) == encode(limits_for(len(rows))), 'acquisition_limits')
    return {**context, 'root': Path(source_root), 'prelaunch': value, 'request': value,
            'subject': context['resources']['model_subject'], 'cases': cases}


def load_prelaunch(source_root, prelaunch_raw, expected_digest):
    sha256(expected_digest)
    require(digest(prelaunch_raw) == expected_digest, 'acquisition_prelaunch_digest')
    context = validate_prelaunch(strict_json(prelaunch_raw), source_root)
    verify_source(source_root, context['prelaunch']['source'])
    bind_implementation(context, __file__)
    context['binding'] = binding(prelaunch_raw)
    return context


def tokens(value, low=1, high=8192):
    require(type(value) is list and low <= len(value) <= high and
            all(type(n) is int and 0 <= n < 49152 for n in value), 'acquisition_tokens')
    return value


def _literal(value, key, maximum):
    require(type(value[key + '_utf8']) is str, 'acquisition_literal')
    try:
        raw = value[key + '_utf8'].encode('utf-8')
    except UnicodeError:
        raise AcquisitionError('acquisition_literal') from None
    require(len(raw) <= maximum and digest(raw) == sha256(value[key + '_sha256']),
            'acquisition_literal_binding')
    return raw


def validate_model_ready(frame, context):
    fields(frame, {'record_type', 'prelaunch_sha256', 'model_revision',
        'model_input_selection_sha256', 'effective_generation', 'runtime', 'fixed_token_map'})
    p = context['prelaunch']; definition = context['subject']['definition']
    require(frame['record_type'] == 'model_ready' and
            frame['prelaunch_sha256'] == context['binding']['sha256'] and
            frame['model_revision'] == definition['model']['revision'] and
            frame['model_input_selection_sha256'] == p['model_input_selection_sha256'],
            'acquisition_model_ready_binding')
    require(encode(frame['runtime']) == encode(RUNTIME_EXPECTED), 'acquisition_model_runtime')
    effective = frame['effective_generation']
    require(type(effective) is dict and len(encode(effective)) <= 65536,
            'acquisition_generation')
    for key, expected in {**definition['generation'], 'disable_compile': True}.items():
        require(key in effective and type(effective[key]) is type(expected) and
                effective[key] == expected, 'acquisition_generation')
    fixed = [row['occurrence_id'] for row in context['cases']['occurrences']
             if row['input_kind'] == 'fixed_request']
    token_map = frame['fixed_token_map']
    require(type(token_map) is list and len(token_map) == len(fixed), 'acquisition_fixed_token_map')
    for row, occurrence in zip(token_map, fixed):
        fields(row, {'occurrence_id', 'prompt_token_ids'})
        require(row['occurrence_id'] == occurrence, 'acquisition_fixed_token_map')
        tokens(row['prompt_token_ids'], 1, 8192 - 32)


def validate_ready(frame, request, context):
    fields(frame, {'record_type', 'prelaunch_sha256', 'request_id', 'ordinal', 'occurrence_id',
        'system_prompt_utf8', 'user_prompt_utf8', 'user_prompt_sha256', 'prompt_token_ids', 'parent'})
    require(frame['record_type'] == 'slot_ready' and
            frame['prelaunch_sha256'] == context['binding']['sha256'], 'acquisition_ready_binding')
    require(type(frame['ordinal']) is int and all(frame[k] == request[k]
            for k in ('request_id', 'ordinal', 'occurrence_id')), 'acquisition_ready_identity')
    require(frame['system_prompt_utf8'] == context['subject']['definition']['system_instruction'],
            'acquisition_system_prompt')
    _literal(frame, 'user_prompt', 65536); tokens(frame['prompt_token_ids'], 1, 8192 - 32)
    if frame['parent'] is not None:
        fields(frame['parent'], {'occurrence_id', 'response_sha256'})
        identifier(frame['parent']['occurrence_id']); sha256(frame['parent']['response_sha256'])


def validate_response(frame, ready, context):
    fields(frame, {'record_type', 'prelaunch_sha256', 'request_id', 'ordinal', 'occurrence_id',
        'user_prompt_sha256', 'new_token_ids', 'response_utf8', 'response_sha256', 'stop_reason'})
    require(frame['record_type'] == 'response' and
            frame['prelaunch_sha256'] == context['binding']['sha256'] and
            type(frame['ordinal']) is int and all(frame[k] == ready[k] for k in
            ('request_id', 'ordinal', 'occurrence_id', 'user_prompt_sha256')),
            'acquisition_response_identity')
    _literal(frame, 'response', 8192)
    generated = tokens(frame['new_token_ids'], 1, 32)
    require(len(ready['prompt_token_ids']) + len(generated) <= 8192, 'acquisition_context')
    require(frame['stop_reason'] in ('eos', 'token_limit'), 'acquisition_stop_reason')
    if frame['stop_reason'] == 'eos':
        require(generated[-1] == 2 and 2 not in generated[:-1], 'acquisition_eos')
    else:
        require(len(generated) == 32 and 2 not in generated, 'acquisition_token_limit')


def sanitizer_selections(context):
    return [(case['planned_' + phase + '_application_id'], case[phase])
            for case in context['resources']['sanitizer_cases']['cases']
            for phase in ('baseline', 'variant')]


def _utc(value):
    require(type(value) is str and re.fullmatch(
        r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z', value),
        'acquisition_utc_timestamp')
    try:
        return dt.datetime.fromisoformat(value[:-1] + '+00:00')
    except ValueError:
        raise AcquisitionError('acquisition_utc_timestamp') from None


def _native_observer_contract():
    # Pure validation functions from the same selected low-level implementation
    # that records these existing service properties; no service is launched.
    spec = importlib.util.spec_from_file_location('family_observer_native_contract',
        Path(__file__).with_name('q3_native_runtime_v1.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _observer(value, context, complete, origin):
    fields(value, {'service', 'cleanup', 'cleanup_diagnostics', 'partial_stdout_utf8',
        'stderr_sha256', 'source_after_sha256', 'runtime_after_sha256',
        'started_at_utc', 'finished_at_utc'}, 'acquisition_observer_fields')
    require(type(value['partial_stdout_utf8']) is str and
            len(value['partial_stdout_utf8'].encode('utf-8')) <= 1024 * 1024,
            'acquisition_partial_stdout_bound')
    require(type(value['cleanup_diagnostics']) is dict and
            len(encode(value['cleanup_diagnostics'])) <= 4 * 1024 * 1024,
            'acquisition_cleanup_diagnostics')
    require(_utc(value['finished_at_utc']) >= _utc(value['started_at_utc']),
            'acquisition_wall_clock_order')
    for key in ('stderr_sha256', 'source_after_sha256', 'runtime_after_sha256'):
        if value[key] is not None:
            sha256(value[key])
    for key in ('service', 'cleanup'):
        require(value[key] is None or type(value[key]) is dict, 'acquisition_observer_shape')
    if not complete or origin == 'synthetic':
        return
    require(value['partial_stdout_utf8'] == '' and value['stderr_sha256'] is not None,
            'acquisition_unfinished_output')
    require(value['source_after_sha256'] == digest(encode(context['prelaunch']['source'])) and
            value['runtime_after_sha256'] == context['prelaunch']['runtime']['sha256'],
            'acquisition_postrun_input_binding')
    services = fields(value['service'], {'model', 'sanitizer'}, 'acquisition_services')
    native = _native_observer_contract()
    units = []
    for role, observation in services.items():
        fields(observation, {'stage', 'unit', 'pid', 'host_netns', 'child_netns', 'uid',
            'no_new_privs', 'capabilities', 'ipv4_blocked', 'ipv6_blocked', 'memory_max',
            'memory_swap_max', 'pids_max', 'cpu_max', 'properties', 'run_mount',
            'capture_runtime_seconds'}, 'acquisition_service_fields')
        require(observation['stage'] == 'captureworker' and
                type(observation['unit']) is str and re.fullmatch(
                r'pulse-q3-[0-9a-f]{24}-captureworker\.service', observation['unit']),
                'acquisition_service_identity')
        integer(observation['pid'], 2)
        integer(observation['capture_runtime_seconds'], 1, 14400)
        require(type(observation['uid']) is int and observation['uid'] == 65534 and
                observation['no_new_privs'] is True and
                observation['capabilities'] == '0000000000000000' and
                observation['ipv4_blocked'] is True and observation['ipv6_blocked'] is True,
                'acquisition_service_privileges')
        require(all(type(observation[k]) is str and
                    re.fullmatch(r'net:\[[0-9]+\]', observation[k])
                    for k in ('host_netns', 'child_netns')) and
                observation['host_netns'] != observation['child_netns'],
                'acquisition_service_network')
        require({k: observation[k] for k in ('memory_max', 'memory_swap_max', 'pids_max', 'cpu_max')}
                == {'memory_max': '4294967296', 'memory_swap_max': '0',
                    'pids_max': '64', 'cpu_max': '100000 100000'}, 'acquisition_service_limits')
        property_names = set(native.OBSERVED_PROPERTIES) - {'MainPID'}
        properties = fields(observation['properties'], property_names,
                            'acquisition_service_properties')
        for key in property_names - {'RuntimeMaxUSec'}:
            require(properties[key] == native.PROPERTIES[key], 'acquisition_service_properties')
        try:
            require(native.duration_microseconds(properties['RuntimeMaxUSec']) ==
                    observation['capture_runtime_seconds'] * 1000000,
                    'acquisition_service_lifetime')
            native.validate_run_mount(observation['run_mount'], observation['unit'])
        except (ValueError, TypeError, KeyError):
            raise AcquisitionError('acquisition_service_contract') from None
        require(observation['capture_runtime_seconds'] <= context['prelaunch']['limits']['capture_seconds'],
                'acquisition_service_lifetime')
        units.append(observation['unit'])
    require(len(set(units)) == 2, 'acquisition_service_reused')
    cleanup = fields(value['cleanup'], {'cleanup_complete', 'errors', 'services', 'timers'},
                     'acquisition_cleanup_fields')
    require(cleanup['cleanup_complete'] is True and cleanup['errors'] == [] and
            type(cleanup['services']) is list and len(cleanup['services']) == 2 and
            type(cleanup['timers']) is list, 'acquisition_cleanup_incomplete')
    closed_units = []
    for record in cleanup['services']:
        fields(record, {'unit', 'launch_attempted', 'properties',
                        'cgroup_empty_or_removed', 'client_reaped'})
        require(record['launch_attempted'] is True and record['cgroup_empty_or_removed'] is True
                and record['client_reaped'] is True, 'acquisition_cleanup_incomplete')
        props = fields(record['properties'], {'LoadState', 'ActiveState', 'ControlGroup'})
        require(props['LoadState'] in ('loaded', 'not-found') and
                props['ActiveState'] == 'inactive' and
                props['ControlGroup'] in ('', '/system.slice/' + record['unit']),
                'acquisition_cleanup_active')
        closed_units.append(record['unit'])
    require(sorted(closed_units) == sorted(units), 'acquisition_cleanup_identity')
    for timer in cleanup['timers']:
        fields(timer, {'prefix', 'closure'})
        require(type(timer['prefix']) is str and type(timer['closure']) is dict,
                'acquisition_timer_unclosed')
        closure = fields(timer['closure'], {'units', 'closed_ns'})
        integer(closure['closed_ns'], 0)
        require(type(closure['units']) is list and len(closure['units']) == 2,
                'acquisition_timer_unclosed')
        for unit in closure['units']:
            fields(unit, {'unit', 'LoadState', 'ActiveState'})
            require(unit['LoadState'] in ('loaded', 'not-found') and unit['ActiveState'] == 'inactive',
                    'acquisition_timer_unclosed')


def validate_transcript(value, context, require_complete=True):
    fields(value, {'record_type', 'schema_version', 'prelaunch_sha256', 'acquisition_id',
        'record_origin', 'clock', 'model_ready', 'model_records', 'session_end',
        'sanitizer_records', 'terminal', 'observer'}, 'acquisition_capture_fields')
    p = context['prelaunch']; planned = p['requests']
    require(value['record_type'] == 'required_gate_family_capture_v0' and
            type(value['schema_version']) is int and value['schema_version'] == 1,
            'acquisition_capture_kind')
    require(value['prelaunch_sha256'] == context['binding']['sha256'] and
            value['acquisition_id'] == p['acquisition_id'], 'acquisition_capture_binding')
    require(value['record_origin'] in ('synthetic', 'recorded_unattested') and
            value['clock'] == 'controller_monotonic_ns', 'acquisition_capture_origin')
    terminal = fields(value['terminal'], {'status', 'failure_code', 'attempted_request_id',
        'attempted_sanitizer_id',
        'unstarted_request_ids', 'unstarted_sanitizer_ids'}, 'acquisition_terminal_fields')
    require(terminal['status'] in ('complete', 'incomplete'), 'acquisition_terminal_status')
    complete = terminal['status'] == 'complete'
    require(not require_complete or complete, 'acquisition_incomplete')
    records = value['model_records']
    require(type(records) is list and len(records) <= len(planned), 'acquisition_capture_extent')
    if value['model_ready'] is not None:
        validate_model_ready(value['model_ready'], context)
    else:
        require(not records and not complete, 'acquisition_model_not_ready')
    execution_ids, last_end = set(), None
    for ordinal, (record, request) in enumerate(zip(records, planned)):
        fields(record, {'request_id', 'ordinal', 'execution_id', 'terminal_status',
            't_start_ns', 't_generate_ns', 't_end_ns', 'ready', 'response'})
        identifier(record['execution_id'])
        require(record['execution_id'] not in execution_ids, 'acquisition_execution_reused')
        execution_ids.add(record['execution_id'])
        require(type(record['ordinal']) is int and record['ordinal'] == ordinal and
                record['request_id'] == request['request_id'] and record['terminal_status'] == 'completed',
                'acquisition_completion_order')
        start, generated, end = [integer(record[k], 0) for k in
                                ('t_start_ns', 't_generate_ns', 't_end_ns')]
        require(start <= generated <= end and (last_end is None or start >= last_end),
                'acquisition_clock_order')
        require(generated - start <= 15 * 10**9 and end - generated <= 15 * 10**9,
                'acquisition_call_deadline')
        last_end = end
        validate_ready(record['ready'], request, context)
        validate_response(record['response'], record['ready'], context)
    if records:
        require(records[-1]['t_end_ns'] - records[0]['t_start_ns'] <=
                p['limits']['capture_seconds'] * 10**9, 'acquisition_phase_deadline')
    end = value['session_end']
    if end is not None:
        fields(end, {'record_type', 'prelaunch_sha256', 'completed_count', 'response_frames_sha256'})
        require(len(records) == len(planned) and end['record_type'] == 'session_end' and
                end['prelaunch_sha256'] == context['binding']['sha256'] and
                type(end['completed_count']) is int and end['completed_count'] == len(planned) and
                end['response_frames_sha256'] == digest(encode([r['response'] for r in records])),
                'acquisition_session_end')
    selected_sanitizer = sanitizer_selections(context)
    sanitizer = value['sanitizer_records']
    require(type(sanitizer) is list and len(sanitizer) <= 16 and
            (not sanitizer or end is not None), 'acquisition_sanitizer_extent')
    for ordinal, (record, (application, selected)) in enumerate(zip(sanitizer, selected_sanitizer)):
        fields(record, {'application_id', 'ordinal', 'execution_id', 'terminal_status',
            'input_utf8', 'input_sha256', 'snapshot_utf8', 'snapshot_sha256',
            'metadata_utf8', 'metadata_sha256'})
        identifier(record['execution_id'])
        require(record['execution_id'] not in execution_ids, 'acquisition_execution_reused')
        execution_ids.add(record['execution_id'])
        require(type(record['ordinal']) is int and record['ordinal'] == ordinal and
                record['application_id'] == application and record['terminal_status'] == 'completed',
                'acquisition_sanitizer_order')
        require(_literal(record, 'input', 65536) == selected['utf8'].encode('utf-8'),
                'acquisition_sanitizer_input')
        _literal(record, 'snapshot', 8192); raw = _literal(record, 'metadata', 8192)
        try:
            F._metadata(raw, context['resources']['sanitizer_protocol']['operator']['configuration'])
        except F.FamilyError:
            raise AcquisitionError('acquisition_sanitizer_metadata') from None
    attempted = terminal['attempted_request_id']
    offset = len(records)
    if attempted is not None:
        require(offset < len(planned) and attempted == planned[offset]['request_id'],
                'acquisition_attempted_request')
        offset += 1
    san_offset = len(sanitizer)
    attempted_sanitizer = terminal['attempted_sanitizer_id']
    if attempted_sanitizer is not None:
        require(end is not None and attempted is None and san_offset < len(selected_sanitizer)
                and attempted_sanitizer == selected_sanitizer[san_offset][0],
                'acquisition_attempted_sanitizer')
        san_offset += 1
    require(terminal['unstarted_request_ids'] == [r['request_id'] for r in planned[offset:]] and
            terminal['unstarted_sanitizer_ids'] == [r[0] for r in selected_sanitizer[san_offset:]],
            'acquisition_unstarted_suffix')
    if complete:
        require(len(records) == len(planned) and end is not None and len(sanitizer) == 16 and
                terminal['failure_code'] is None and attempted is None and attempted_sanitizer is None,
                'acquisition_incomplete_coverage')
    else:
        identifier(terminal['failure_code'])
    _observer(value['observer'], context, complete, value['record_origin'])
    if complete and value['record_origin'] == 'recorded_unattested':
        span = records[-1]['t_end_ns'] - records[0]['t_start_ns']
        require(span <= value['observer']['service']['model']['capture_runtime_seconds'] * 10**9,
                'acquisition_model_service_too_short')
    return value


def load_capture(source_root, prelaunch_path, expected_prelaunch_sha256,
                 transcript_path, expected_transcript_sha256, require_complete=True):
    sha256(expected_prelaunch_sha256); sha256(expected_transcript_sha256)
    prelaunch_raw = read_file(prelaunch_path, MAX_BYTES, expected_prelaunch_sha256)
    context = load_prelaunch(source_root, prelaunch_raw, expected_prelaunch_sha256)
    raw = read_file(transcript_path, MAX_BYTES, expected_transcript_sha256)
    capture = strict_json(raw)
    validate_transcript(capture, context, require_complete=require_complete)
    return {**context, 'transcript': capture, 'transcript_binding': binding(raw)}
