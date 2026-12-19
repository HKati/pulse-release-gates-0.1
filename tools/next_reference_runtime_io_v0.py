#!/usr/bin/env python3
"""Bounded structural I/O for the separately checked Qwen input bundle.

This module does not import the producer, install packages, load a model or
execute a selected runtime. Profile and historical input identities are fixed.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import platform
import re
import stat
import subprocess

REPOSITORY = 'HKati/pulse-release-gates-0.1'
PROFILE_REL = 'PULSE_safe_pack_v0/profiles/next_reference_runtime_inputs_v0.json'
PROFILE_SHA256 = '39cb48bc4aaf2939211227c1f6502a9bb7513950d74ddaca765b763853d0a1fd'
INPUT_SHA256 = 'e4340f7083c3f39183904cc15c01979a60195df7190b229804693c3e42be0f79'
WORKFLOW_PATH = '.github/workflows/next_reference_runtime_preparation_v0.yml'
LOCK_NAME = 'requirements-next-reference-cpu-v0.lock'
CHUNK_BYTES = 1048576
MAX_FILE_BYTES = 1073741824
MAX_TOTAL_BYTES = 1610612736
MAX_SOURCE_BYTES = 4194304
STATE = {'input_bytes_complete': True, 'installation_performed': False,
         'model_loaded': False, 'inference_executed': False,
         'native_runtime_qualified': False, 'materialized_subject_bound': False,
         'capture_authorized': False, 'production_gate_eligible': False,
         'authority_effect': 'none'}
CONTEXT_FIELDS = {'origin', 'repository', 'source_commit', 'run_id', 'run_attempt',
                  'workflow_path', 'workflow_sha', 'actor', 'triggering_actor',
                  'ref', 'event_name', 'python_version', 'platform_system',
                  'platform_machine', 'runner_image_os', 'runner_image_version'}


class RuntimeInputError(ValueError):
    pass


def require(condition, code):
    if not condition:
        raise RuntimeInputError(code)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    try:
        return (json.dumps(value, sort_keys=True, ensure_ascii=True,
                           separators=(',', ':'), allow_nan=False) + '\n').encode('utf-8')
    except (ValueError, TypeError, RecursionError, UnicodeError) as exc:
        raise RuntimeInputError('json_encoding') from exc


def _validate_json(value, depth=0):
    require(depth <= 64, 'json_depth')
    if isinstance(value, str):
        value.encode('utf-8', 'strict')
    elif type(value) is dict:
        for key, child in value.items():
            _validate_json(key, depth + 1)
            _validate_json(child, depth + 1)
    elif type(value) is list:
        for child in value:
            _validate_json(child, depth + 1)
    elif type(value) is float:
        require(math.isfinite(value), 'json_nonfinite')


def strict_json(raw):
    require(type(raw) is bytes and not raw.startswith(b'\xef\xbb\xbf'), 'json_bytes')
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, 'json_duplicate_key')
            result[key] = value
        return result
    def invalid(_value):
        raise RuntimeInputError('json_nonfinite')
    try:
        result = json.loads(raw.decode('utf-8'), object_pairs_hook=pairs, parse_constant=invalid)
        _validate_json(result)
        return result
    except RuntimeInputError:
        raise
    except (ValueError, UnicodeError, RecursionError, OverflowError) as exc:
        raise RuntimeInputError('invalid_json') from exc


def relative_path(value):
    require(type(value) is str and
            re.fullmatch(r'[A-Za-z0-9_.+-]+(?:/[A-Za-z0-9_.+-]+)*', value) is not None and
            all(part not in ('.', '..') for part in PurePosixPath(value).parts), 'relative_path')
    return value


def no_symlink_path(path):
    path = Path(path).absolute()
    require('..' not in path.parts, 'parent_path')
    for candidate in (path, *path.parents):
        require(not candidate.is_symlink(), 'symlink_path')
    return path


def _identity(value):
    return (value.st_dev, value.st_ino, value.st_size, value.st_mtime_ns,
            value.st_ctime_ns, value.st_nlink)


def _regular(path, maximum):
    path = no_symlink_path(path)
    info = path.stat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, 'regular_single_link_required')
    require(0 <= info.st_size <= maximum, 'file_size_limit')
    return path, info


def hash_file(path, max_bytes=MAX_FILE_BYTES, expected_sha256=None, expected_size=None):
    """Hash with a fixed one-MiB buffer, including before/after identity checks."""
    path, before = _regular(path, max_bytes)
    if expected_size is not None:
        require(type(expected_size) is int and before.st_size == expected_size, 'file_size_mismatch')
    hasher, count = hashlib.sha256(), 0
    flags = os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_BINARY', 0)
    with os.fdopen(os.open(path, flags), 'rb') as stream:
        opened = os.fstat(stream.fileno())
        require(_identity(opened) == _identity(before), 'file_replaced')
        while True:
            chunk = stream.read(CHUNK_BYTES)
            if not chunk:
                break
            count += len(chunk)
            require(count <= max_bytes, 'file_size_limit')
            if expected_size is not None:
                require(count <= expected_size, 'file_size_mismatch')
            hasher.update(chunk)
        after = os.fstat(stream.fileno())
    require(_identity(before) == _identity(after) == _identity(no_symlink_path(path).lstat()) and
            count == before.st_size, 'file_changed')
    result = {'size_bytes': count, 'sha256': hasher.hexdigest()}
    if expected_sha256 is not None:
        require(result['sha256'] == expected_sha256, 'file_digest_mismatch')
    return result


def read_file(path, maximum=MAX_SOURCE_BYTES):
    path, before = _regular(path, maximum)
    flags = os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_BINARY', 0)
    with os.fdopen(os.open(path, flags), 'rb') as stream:
        require(_identity(os.fstat(stream.fileno())) == _identity(before), 'file_replaced')
        raw = stream.read(maximum + 1)
        after = os.fstat(stream.fileno())
    require(len(raw) == before.st_size and
            _identity(before) == _identity(after) == _identity(no_symlink_path(path).lstat()), 'file_changed')
    return raw


def read_json(path, maximum=MAX_SOURCE_BYTES):
    return strict_json(read_file(path, maximum))


def requirement_entries(raw):
    entries = {}
    for line in raw.decode('utf-8').splitlines():
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        match = re.fullmatch(r'([a-z0-9][a-z0-9-]*)==([^\s]+) --hash=sha256:([a-f0-9]{64})', line)
        require(match is not None and match[1] not in entries, 'requirement_line')
        entries[match[1]] = (match[2], match[3])
    return entries


def load_selection(repo_root):
    root = no_symlink_path(repo_root)
    raw = read_file(root / PROFILE_REL, 65536)
    require(digest(raw) == PROFILE_SHA256, 'runtime_selection_digest')
    selected = strict_json(raw)
    require(selected['record_type'] == 'next_reference_runtime_input_selection_v0' and
            selected['repository'] == REPOSITORY, 'runtime_selection_identity')
    model_ref = selected['input_selection']
    model_raw = read_file(root / model_ref['path'], 65536)
    require(len(model_raw) == model_ref['size_bytes'] and
            digest(model_raw) == model_ref['sha256'] == INPUT_SHA256, 'input_selection_digest')
    model = strict_json(model_raw)
    expected_model = [{'path': row['path'], 'size_bytes': row['size_bytes'],
                       'sha256': row['sha256'], 'url': row['source_url']}
                      for row in model['model']['files']]
    require(selected['model_files'] == expected_model, 'model_roster_binding')
    attribution_ref = selected['attribution_source']
    attribution_raw = read_file(root / attribution_ref['path'], 65536)
    require(len(attribution_raw) == attribution_ref['size_bytes'] and
            digest(attribution_raw) == attribution_ref['sha256'], 'attribution_inventory_digest')
    upstream = strict_json(attribution_raw)
    attribution = [{'path': row['path'], 'destination': 'provenance/model/' + row['path'],
                    'size_bytes': row['size_bytes'], 'sha256': row['sha256'],
                    'git_blob_sha1': row['git_blob_sha1'], 'url': row['source_url']}
                   for row in upstream['inventory'] if row['path'] in ('LICENSE', 'README.md')]
    require(len(attribution) == 2 and selected['attribution_files'] == attribution,
            'attribution_roster_binding')
    for resource in selected['dependency_origin']['resources']:
        data = read_file(root / resource['path'], MAX_SOURCE_BYTES)
        blob = hashlib.sha1(b'blob ' + str(len(data)).encode('ascii') + b'\0' + data).hexdigest()
        require(len(data) == resource['size_bytes'] and digest(data) == resource['sha256'] and
                blob == resource['git_blob_sha1'], 'dependency_origin_binding')
    lock_ref = selected['lock']
    lock_raw = read_file(root / lock_ref['path'], 65536)
    require(len(lock_raw) == lock_ref['size_bytes'] and digest(lock_raw) == lock_ref['sha256'], 'lock_digest')
    expected_requirements = {row['distribution']: (row['version'], row['sha256']) for row in selected['wheels']}
    require(len(expected_requirements) == len(selected['wheels']) == 30 and
            requirement_entries(lock_raw) == expected_requirements, 'lock_wheel_binding')
    original_lock_ref = selected['dependency_origin']['resources'][0]
    require(requirement_entries(read_file(root / original_lock_ref['path'], 65536)) == expected_requirements,
            'historical_wheel_selection_changed')
    paths = selected['source_paths']
    require(type(paths) is list and paths == sorted(set(paths)) and PROFILE_REL in paths,
            'source_path_roster')
    for path in paths:
        relative_path(path)
    require(selected['limits']['chunk_bytes'] == CHUNK_BYTES and
            selected['limits']['max_file_bytes'] == MAX_FILE_BYTES and
            selected['limits']['max_total_bytes'] == MAX_TOTAL_BYTES, 'resource_limits')
    return selected


def bundle_expected(selection):
    result = [{'path': 'model/' + row['path'], 'size_bytes': row['size_bytes'], 'sha256': row['sha256']}
              for row in selection['model_files']]
    result += [{'path': 'wheelhouse/' + row['filename'], 'size_bytes': row['size_bytes'], 'sha256': row['sha256']}
               for row in selection['wheels']]
    result += [{'path': row['destination'], 'size_bytes': row['size_bytes'], 'sha256': row['sha256']}
               for row in selection['attribution_files']]
    result.append({'path': LOCK_NAME, 'size_bytes': selection['lock']['size_bytes'],
                   'sha256': selection['lock']['sha256']})
    require(len(result) == len({row['path'] for row in result}) == 40, 'payload_roster')
    for row in result:
        relative_path(row['path'])
        require(type(row['size_bytes']) is int and 0 < row['size_bytes'] <= MAX_FILE_BYTES, 'payload_size')
    require(sum(row['size_bytes'] for row in result) <= MAX_TOTAL_BYTES, 'payload_total_limit')
    return sorted(result, key=lambda row: row['path'])


def source_inventory(repo_root, selection):
    root, result = no_symlink_path(repo_root), []
    for path in selection['source_paths']:
        relative_path(path)
        data = read_file(root / path, MAX_SOURCE_BYTES)
        result.append({'path': path, 'size_bytes': len(data), 'sha256': digest(data),
                       'git_blob_sha1': hashlib.sha1(b'blob ' + str(len(data)).encode('ascii') + b'\0' + data).hexdigest()})
    return sorted(result, key=lambda row: row['path'])


def verify_source_commit(repo_root, source_rows, sha):
    require(type(sha) is str and re.fullmatch(r'[a-f0-9]{40}', sha) is not None, 'source_commit_format')
    root = no_symlink_path(repo_root)
    result = subprocess.run(['git', '-C', str(root), 'rev-parse', '--verify', 'HEAD'],
                            capture_output=True, check=False, timeout=30)
    require(result.returncode == 0 and result.stdout.decode('ascii').strip() == sha, 'source_head_mismatch')
    queries = ''.join(sha + ':' + relative_path(row['path']) + '\n' for row in source_rows)
    result = subprocess.run(['git', '-C', str(root), 'cat-file',
                             '--batch-check=%(objectname) %(objecttype) %(objectsize)'],
                            input=queries.encode('ascii'), capture_output=True, check=False, timeout=30)
    require(result.returncode == 0, 'source_git_read')
    lines = result.stdout.decode('ascii').splitlines()
    require(len(lines) == len(source_rows), 'source_git_roster')
    for line, row in zip(lines, source_rows):
        require(line == row['git_blob_sha1'] + ' blob ' + str(row['size_bytes']), 'source_git_binding')


def validate_context(context, expected_source_sha=None, expected_run_id=None):
    require(type(context) is dict and set(context) == CONTEXT_FIELDS, 'context_fields')
    require(context['repository'] == REPOSITORY and context['workflow_path'] == WORKFLOW_PATH,
            'context_identity')
    require(context['platform_system'] == 'Linux' and context['platform_machine'] == 'x86_64' and
            type(context['python_version']) is str, 'context_platform')
    git_fields = ('source_commit', 'run_id', 'run_attempt', 'workflow_sha', 'actor',
                  'triggering_actor', 'ref', 'event_name', 'runner_image_os', 'runner_image_version')
    if context['origin'] == 'local_preparation':
        require(expected_source_sha is None and expected_run_id is None and
                all(context[key] is None for key in git_fields), 'local_context_claim')
    else:
        require(context['origin'] == 'github_actions', 'context_origin')
        require(type(expected_source_sha) is str and re.fullmatch(r'[a-f0-9]{40}', expected_source_sha) and
                type(expected_run_id) is str and re.fullmatch(r'[1-9][0-9]*', expected_run_id), 'context_external_anchor')
        require(context['source_commit'] == context['workflow_sha'] == expected_source_sha and
                context['run_id'] == expected_run_id and type(context['run_attempt']) is int and
                context['run_attempt'] == 1 and context['actor'] == context['triggering_actor'] == 'HKati' and
                context['ref'] == 'refs/heads/main' and context['event_name'] == 'workflow_dispatch',
                'github_context_binding')
        require(context['python_version'] == '3.11.16' and context['runner_image_os'] == 'ubuntu24' and
                type(context['runner_image_version']) is str and bool(context['runner_image_version']),
                'github_target_environment')


def make_context(origin, expected_source_sha=None):
    context = {key: None for key in CONTEXT_FIELDS}
    context.update(origin=origin, repository=REPOSITORY, workflow_path=WORKFLOW_PATH,
                   python_version=platform.python_version(), platform_system=platform.system(),
                   platform_machine=platform.machine())
    if origin == 'github_actions':
        mapping = {'source_commit': 'GITHUB_SHA', 'run_id': 'GITHUB_RUN_ID',
                   'workflow_sha': 'GITHUB_WORKFLOW_SHA', 'actor': 'GITHUB_ACTOR',
                   'triggering_actor': 'GITHUB_TRIGGERING_ACTOR', 'ref': 'GITHUB_REF',
                   'event_name': 'GITHUB_EVENT_NAME', 'runner_image_os': 'ImageOS',
                   'runner_image_version': 'ImageVersion'}
        context.update({key: os.environ.get(value) for key, value in mapping.items()})
        require(os.environ.get('GITHUB_REPOSITORY') == REPOSITORY and
                os.environ.get('GITHUB_RUN_ATTEMPT') == '1', 'github_environment')
        context['run_attempt'] = 1
        validate_context(context, expected_source_sha, context['run_id'])
    else:
        validate_context(context, expected_source_sha, None)
    return context
