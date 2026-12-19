#!/usr/bin/env python3
"""Independently verify prepared Qwen bytes; never install or run the model.

The preparation digest and (for GitHub Actions) source/run anchors are supplied
by the caller. A self-consistent producer record is insufficient. The selected
payload is reconstructed from the separately pinned profile, then every source
and payload byte is checked. Native pip resolution is an explicit additional
check on the selected CPython/Linux host, still without installation.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import os
from pathlib import Path
import platform
import re
import stat
import subprocess
import sys
import tempfile
from urllib.parse import unquote, urlsplit


def _sibling(filename, module_name):
    specification = importlib.util.spec_from_file_location(
        module_name, Path(__file__).with_name(filename))
    if specification is None or specification.loader is None:
        raise ValueError('checker_module_unavailable')
    module = importlib.util.module_from_spec(specification)
    sys.modules[module_name] = module
    specification.loader.exec_module(module)
    return module


C = _sibling('next_reference_runtime_io_v0.py', '_next_reference_runtime_check_io_v0')
PREPARATION_FIELDS = {
    'record_type', 'context', 'selection_sha256', 'input_selection_sha256',
    'target', 'source_files', 'files', 'state',
}
MAX_RECORD_BYTES = 4194304


def verify_selected_weight(path, expected_sha256, expected_size):
    """Independent, fixed-model parser; a seam only for synthetic unit fixtures."""
    helper = _sibling('check_next_reference_weights_v0.py', '_next_reference_weight_check_v0')
    try:
        return helper.verify_weight(path, expected_sha256, expected_size)
    except helper.WeightVerificationError as exc:
        raise C.RuntimeInputError(exc.code) from exc


def inspect_selected_wheels(wheel_dir, rows):
    """Inspect the complete fixed wheel graph without importing its packages."""
    helper = _sibling('check_next_reference_wheels_v0.py', '_next_reference_wheel_check_v0')
    try:
        return helper.inspect_wheels(wheel_dir, rows)
    except helper.WheelError as exc:
        raise C.RuntimeInputError(exc.code) from exc


def _same(actual, expected, code):
    # Python equality alone treats True and 1 as equal.
    C.require(C.encode(actual) == C.encode(expected), code)


def _tree(root, expected_files):
    root = C.no_symlink_path(root)
    C.require(root.is_dir(), 'bundle_directory')
    expected_directories = set()
    for relative in expected_files:
        C.relative_path(relative)
        expected_directories.update(str(parent) for parent in Path(relative).parents
                                    if str(parent) != '.')
    files, directories = set(), set()
    pending = [root]
    while pending:
        directory = pending.pop()
        with os.scandir(directory) as entries:
            for entry in entries:
                path = Path(entry.path)
                relative = path.relative_to(root).as_posix()
                info = entry.stat(follow_symlinks=False)
                C.require(not stat.S_ISLNK(info.st_mode), 'bundle_symlink')
                if stat.S_ISDIR(info.st_mode):
                    C.require(relative in expected_directories, 'bundle_extra_directory')
                    directories.add(relative)
                    pending.append(path)
                else:
                    C.require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
                              'bundle_regular_single_link_required')
                    C.require(relative in expected_files, 'bundle_extra_file')
                    files.add(relative)
    C.require(files == expected_files and directories == expected_directories,
              'bundle_tree_mismatch')


def _verify_bytes(root, source_rows, payload_rows, preparation_sha256, limits):
    C.hash_file(root / 'preparation.json', MAX_RECORD_BYTES,
                expected_sha256=preparation_sha256)
    for row in source_rows:
        C.hash_file(root / 'source' / row['path'], limits['max_source_file_bytes'],
                    expected_sha256=row['sha256'], expected_size=row['size_bytes'])
    for row in payload_rows:
        C.hash_file(root / row['path'], limits['max_file_bytes'],
                    expected_sha256=row['sha256'], expected_size=row['size_bytes'])


def _native_environment():
    C.require(sys.implementation.name == 'cpython' and
              platform.python_implementation() == 'CPython' and
              platform.python_version() == '3.11.16' and
              platform.system() == 'Linux' and platform.machine() == 'x86_64',
              'native_python_platform')
    try:
        release = platform.freedesktop_os_release()
    except OSError as exc:
        raise C.RuntimeInputError('native_os_release') from exc
    C.require(release.get('ID') == 'ubuntu' and release.get('VERSION_ID') == '24.04',
              'native_os_release')
    return {'implementation': 'CPython', 'python': '3.11.16',
            'os': 'ubuntu-24.04', 'architecture': 'x86_64'}


def _normalized_name(value):
    C.require(type(value) is str and
              re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*', value) is not None,
              'pip_distribution_name')
    return re.sub(r'[-_.]+', '-', value).lower()


def _validate_pip_report(report, wheel_dir, rows):
    C.require(type(report) is dict and report.get('version') == '1' and
              type(report.get('pip_version')) is str and
              re.fullmatch(r'[A-Za-z0-9_.+-]+', report['pip_version']) is not None,
              'pip_report_format')
    environment = report.get('environment')
    C.require(type(environment) is dict, 'pip_report_environment')
    for key, expected in {
        'implementation_name': 'cpython', 'implementation_version': '3.11.16',
        'os_name': 'posix', 'platform_machine': 'x86_64',
        'platform_system': 'Linux', 'python_full_version': '3.11.16',
        'platform_python_implementation': 'CPython', 'python_version': '3.11',
        'sys_platform': 'linux',
    }.items():
        C.require(environment.get(key) == expected, 'pip_report_environment')
    installations = report.get('install')
    C.require(type(installations) is list and len(installations) == len(rows) == 30,
              'pip_install_roster')
    selected = {_normalized_name(row['distribution']): row for row in rows}
    C.require(len(selected) == 30, 'pip_selected_roster')
    seen, verified = set(), []
    for item in installations:
        C.require(type(item) is dict and type(item.get('metadata')) is dict,
                  'pip_install_record')
        name = _normalized_name(item['metadata'].get('name'))
        C.require(name in selected and name not in seen, 'pip_install_identity')
        row = selected[name]
        C.require(item['metadata'].get('version') == row['version'] and
                  item.get('is_yanked') is False, 'pip_install_version')
        download = item.get('download_info')
        C.require(type(download) is dict and type(download.get('url')) is str,
                  'pip_download_record')
        try:
            url = urlsplit(download['url'])
            local_path = unquote(url.path, encoding='utf-8', errors='strict')
        except (ValueError, UnicodeError) as exc:
            raise C.RuntimeInputError('pip_local_wheel_url') from exc
        C.require(url.scheme == 'file' and not url.netloc and not url.query and
                  not url.fragment and
                  local_path == str(wheel_dir / row['filename']),
                  'pip_local_wheel_url')
        archive = download.get('archive_info')
        C.require(type(archive) is dict and type(archive.get('hashes')) is dict and
                  archive['hashes'].get('sha256') == row['sha256'],
                  'pip_archive_hash')
        if 'hash' in archive:
            C.require(archive['hash'] == 'sha256=' + row['sha256'], 'pip_archive_hash')
        seen.add(name)
        verified.append({'distribution': name, 'version': row['version'],
                         'filename': row['filename'], 'sha256': row['sha256']})
    C.require(seen == set(selected), 'pip_install_roster')
    return {'record_type': 'next_reference_native_dependency_resolution_v0',
            'pip_version': report['pip_version'], 'wheel_count': len(verified),
            'wheels': sorted(verified, key=lambda row: row['distribution']),
            'offline': True, 'hashes_required': True, 'dry_run': True,
            'installation_performed': False, 'model_loaded': False,
            'inference_executed': False, 'native_runtime_qualified': False,
            'production_gate_eligible': False, 'authority_effect': 'none'}


def resolve_native_dependencies(root, selection):
    """Run the host's trusted pip resolver; selected wheels stay uninstalled."""
    target = _native_environment()
    wheel_dir = root / 'wheelhouse'
    with tempfile.TemporaryDirectory(prefix='next-reference-pip-check-') as scratch:
        report_path = Path(scratch) / 'pip-report.json'
        command = [
            sys.executable, '-I', '-m', 'pip', '--isolated',
            '--disable-pip-version-check', '--no-input', 'install',
            '--dry-run', '--ignore-installed', '--only-binary=:all:',
            '--no-cache-dir', '--no-index', '--find-links', str(wheel_dir),
            '--require-hashes', '-r', str(root / C.LOCK_NAME),
            '--report', str(report_path),
        ]
        environment = {
            'PATH': os.environ.get('PATH', os.defpath), 'HOME': scratch,
            'TMPDIR': scratch, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8',
            'PIP_CONFIG_FILE': os.devnull,
        }
        try:
            result = subprocess.run(command, cwd=scratch, env=environment,
                                    stdin=subprocess.DEVNULL,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                    check=False, timeout=180)
        except subprocess.TimeoutExpired as exc:
            raise C.RuntimeInputError('pip_resolution_timeout') from exc
        C.require(result.returncode == 0, 'pip_resolution_failed')
        report = C.read_json(report_path, MAX_RECORD_BYTES)
        result = _validate_pip_report(report, wheel_dir, selection['wheels'])
    result['target'] = target
    return result


def check(input_dir, repo_root, expected_preparation_sha256,
          expected_source_sha=None, expected_run_id=None, resolve_native=False):
    """Return a receipt only after independent verification succeeds."""
    C.require(type(expected_preparation_sha256) is str and
              re.fullmatch(r'[a-f0-9]{64}', expected_preparation_sha256) is not None,
              'expected_preparation_digest')
    C.require(type(resolve_native) is bool, 'resolution_mode')
    root, repository = C.no_symlink_path(input_dir), C.no_symlink_path(repo_root)
    selection = C.load_selection(repository)
    payload_rows = C.bundle_expected(selection)
    source_rows = C.source_inventory(repository, selection)
    raw = C.read_file(root / 'preparation.json', MAX_RECORD_BYTES)
    C.require(hashlib.sha256(raw).hexdigest() == expected_preparation_sha256,
              'preparation_digest_mismatch')
    preparation = C.strict_json(raw)
    C.require(type(preparation) is dict and set(preparation) == PREPARATION_FIELDS,
              'preparation_fields')
    C.require(raw == C.encode(preparation), 'preparation_canonical')
    C.require(preparation['record_type'] == 'next_reference_runtime_preparation_v0',
              'preparation_record_type')
    C.require(preparation['selection_sha256'] == C.PROFILE_SHA256 and
              preparation['input_selection_sha256'] == selection['input_selection']['sha256'],
              'preparation_selection_binding')
    _same(preparation['target'], selection['target'], 'preparation_target')
    _same(preparation['files'], payload_rows, 'preparation_payload_binding')
    _same(preparation['source_files'], source_rows, 'preparation_source_binding')
    _same(preparation['state'], C.STATE, 'preparation_state')
    context = preparation['context']
    C.validate_context(context, expected_source_sha, expected_run_id)
    github_bound = context['origin'] == 'github_actions'
    if github_bound:
        C.verify_source_commit(repository, source_rows, expected_source_sha)
    expected_files = {'preparation.json'} | {row['path'] for row in payload_rows}
    expected_files.update('source/' + row['path'] for row in source_rows)
    C.require(len(expected_files) == 1 + len(payload_rows) + len(source_rows),
              'bundle_path_collision')
    total_bytes = len(raw) + sum(row['size_bytes'] for row in payload_rows + source_rows)
    C.require(total_bytes <= selection['limits']['max_total_bytes'], 'bundle_total_limit')
    _tree(root, expected_files)
    _verify_bytes(root, source_rows, payload_rows, expected_preparation_sha256, selection['limits'])
    weights = [row for row in selection['model_files'] if row['path'] == 'model.safetensors']
    C.require(len(weights) == 1, 'selected_weight_roster')
    weight_row = weights[0]
    weight_check = verify_selected_weight(root / 'model' / weight_row['path'],
                                          weight_row['sha256'], weight_row['size_bytes'])
    C.require(weight_check.get('weight_bytes_verified') is True and
              weight_check.get('file_sha256') == weight_row['sha256'] and
              type(weight_check.get('file_size_bytes')) is int and
              weight_check['file_size_bytes'] == weight_row['size_bytes'],
              'weight_check_result')
    C.require(all(weight_check.get(key) is False for key in (
        'model_weights_loaded', 'inference_executed', 'runtime_qualified',
        'production_gate_eligible')) and weight_check.get('authority_effect') == 'none',
        'weight_check_authority')
    wheel_check = inspect_selected_wheels(root / 'wheelhouse', selection['wheels'])
    C.require(type(wheel_check.get('wheel_count')) is int and
              wheel_check['wheel_count'] == len(selection['wheels']) == 30,
              'wheel_check_result')
    C.require(all(wheel_check.get(key) is False for key in (
        'full_wheel_sha256_verified', 'native_resolution_performed',
        'installation_performed', 'inference_executed')) and
        wheel_check.get('authority_effect') == 'none', 'wheel_check_authority')
    native_check = resolve_native_dependencies(root, selection) if resolve_native else None
    # Helpers and the optional resolver must not change any prepared input.
    _tree(root, expected_files)
    _verify_bytes(root, source_rows, payload_rows, expected_preparation_sha256, selection['limits'])
    _same(C.source_inventory(repository, selection), source_rows, 'source_changed_during_check')
    if github_bound:
        C.verify_source_commit(repository, source_rows, expected_source_sha)
    return {
        'record_type': 'next_reference_runtime_check_v0',
        'check_mode': 'native_dependency_resolution' if resolve_native else 'metadata_only',
        'preparation_sha256': expected_preparation_sha256,
        'selection_sha256': C.PROFILE_SHA256,
        'input_selection_sha256': selection['input_selection']['sha256'],
        'context': context, 'target': selection['target'],
        'source_commit_bound': github_bound,
        'source_files_verified': len(source_rows),
        'payload_files_verified': len(payload_rows),
        'bundle_files_verified': len(expected_files), 'bundle_bytes_verified': total_bytes,
        'model_file_bytes_verified': sum(row['size_bytes'] for row in selection['model_files']),
        'wheel_file_bytes_verified': sum(row['size_bytes'] for row in selection['wheels']),
        'full_wheel_sha256_verified': True,
        'weight_check': weight_check, 'wheel_metadata_check': wheel_check,
        'native_dependency_resolution_checked': resolve_native,
        'native_dependency_resolution': native_check, 'state': dict(C.STATE),
    }


def write_receipt(path, receipt, input_dir):
    path, root = C.no_symlink_path(path), C.no_symlink_path(input_dir)
    C.require(path != root and root not in path.parents, 'receipt_inside_bundle')
    C.require(path.parent.is_dir(), 'receipt_parent_directory')
    C.require(not path.exists(), 'receipt_already_exists')
    raw = C.encode(receipt)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0)
    with os.fdopen(os.open(path, flags, 0o600), 'wb') as stream:
        stream.write(raw)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input-dir', required=True)
    parser.add_argument('--repo-root', required=True)
    parser.add_argument('--expected-preparation-sha256', required=True)
    parser.add_argument('--expected-source-sha')
    parser.add_argument('--expected-run-id')
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--metadata-only', action='store_true')
    mode.add_argument('--resolve-native', action='store_true')
    parser.add_argument('--output', required=True)
    arguments = parser.parse_args(argv)
    try:
        receipt = check(arguments.input_dir, arguments.repo_root,
                        arguments.expected_preparation_sha256,
                        arguments.expected_source_sha, arguments.expected_run_id,
                        resolve_native=arguments.resolve_native)
        write_receipt(arguments.output, receipt, arguments.input_dir)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        # Stable error codes are safe; arbitrary paths/server output are not needed.
        code = str(exc) if isinstance(exc, C.RuntimeInputError) else type(exc).__name__
        print('next_reference_runtime_check_failed: ' + code, file=sys.stderr)
        return 2
    print('next_reference_runtime_check_ok')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
