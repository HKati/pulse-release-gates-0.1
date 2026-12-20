#!/usr/bin/env python3
"""Retrieve and safely unpack the single externally pinned Qwen preparation.

Network access is confined to this owner-run intake step. No Python wheel or
model is imported here. The exact ZIP digest is verified before extraction.
"""
from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path, PurePosixPath
import resource
import shutil
import stat
import subprocess
import sys
import zipfile
import importlib.util


def _contract():
    spec = importlib.util.spec_from_file_location('_next_intake_contract_v0',
        Path(__file__).with_name('next_reference_native_contract_v0.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


N = _contract(); C = N.C
MAX_METADATA = 4 * 1024 * 1024


def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    path.chmod(0o644)


def verify_remote_metadata(run, artifact):
    a = N.ANCHOR
    C.require(type(run) is dict and type(artifact) is dict, 'intake_metadata_shape')
    expected_run = {'id': int(a['run_id']), 'run_attempt': 1, 'workflow_id': a['workflow_id'],
                    'head_sha': a['source_commit'], 'head_branch': 'main',
                    'event': 'workflow_dispatch', 'status': 'completed', 'conclusion': 'success',
                    'path': a['workflow_path']}
    for key, value in expected_run.items():
        N.same(run.get(key), value, 'intake_run_identity')
    for key in ('actor', 'triggering_actor'):
        C.require(type(run.get(key)) is dict and run[key].get('login') == 'HKati',
                  'intake_run_actor')
    C.require(type(run.get('repository')) is dict and
              run['repository'].get('full_name') == a['repository'], 'intake_run_repository')
    expected_artifact = {'id': a['artifact_id'], 'name': a['artifact_name'],
                         'size_in_bytes': a['archive_size_bytes'], 'expired': False,
                         'digest': 'sha256:' + a['archive_sha256']}
    for key, value in expected_artifact.items():
        N.same(artifact.get(key), value, 'intake_artifact_identity')
    relation = artifact.get('workflow_run')
    C.require(type(relation) is dict and relation.get('id') == int(a['run_id']) and
              relation.get('head_sha') == a['source_commit'] and
              relation.get('head_branch') == 'main', 'intake_artifact_run_binding')


def _gh_environment():
    token = os.environ.get('GH_TOKEN', '')
    C.require(type(token) is str and 0 < len(token) <= 8192, 'intake_token_unavailable')
    # Do not inherit alternate API hosts, credential helpers, hooks or model env.
    return {'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8', 'GH_TOKEN': token,
            'GH_HOST': 'github.com', 'GH_PROMPT_DISABLED': '1',
            'HOME': '/nonexistent', 'GH_CONFIG_DIR': '/nonexistent'}


def _gh_json(path):
    result = subprocess.run(['/usr/bin/gh', 'api', '--hostname', 'github.com', path],
        stdin=subprocess.DEVNULL, capture_output=True, timeout=60, env=_gh_environment())
    C.require(result.returncode == 0 and 0 < len(result.stdout) <= MAX_METADATA,
              'intake_metadata_request_failed')
    return C.strict_json(result.stdout)


def download_archive(path):
    anchor = N.ANCHOR
    prefix = '/repos/' + anchor['repository'] + '/actions/'
    run = _gh_json(prefix + 'runs/' + anchor['run_id'])
    artifact = _gh_json(prefix + 'artifacts/' + str(anchor['artifact_id']))
    verify_remote_metadata(run, artifact)
    def limits():
        bound = anchor['archive_size_bytes']
        resource.setrlimit(resource.RLIMIT_FSIZE, (bound, bound))
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    with path.open('xb') as stream:
        done = subprocess.run(['/usr/bin/gh', 'api', '--hostname', 'github.com',
            prefix + 'artifacts/' + str(anchor['artifact_id']) + '/zip'],
            stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.PIPE,
            timeout=600, env=_gh_environment(), preexec_fn=limits)
    C.require(done.returncode == 0, 'intake_archive_download_failed')
    C.hash_file(path, anchor['archive_size_bytes'], anchor['archive_sha256'],
                anchor['archive_size_bytes'])
    return {'run': run, 'artifact': artifact}


def expected_members(selection):
    expected = {'bundle/preparation.json': (MAX_METADATA, None, None),
                'runtime-check.json': (MAX_METADATA, None, None),
                'preparation.sha256': (200, None, None)}
    for row in C.bundle_expected(selection):
        expected['bundle/' + row['path']] = (row['size_bytes'], row['size_bytes'], row['sha256'])
    for path in selection['source_paths']:
        expected['bundle/source/' + C.relative_path(path)] = (C.MAX_SOURCE_BYTES, None, None)
    return expected


def extract_archive(archive_path, destination, selection):
    """Closed roster, no links/aliases, streaming inflation, atomic caller staging."""
    anchor = N.ANCHOR
    C.hash_file(archive_path, anchor['archive_size_bytes'], anchor['archive_sha256'],
                anchor['archive_size_bytes'])
    expected = expected_members(selection)
    C.require(not destination.exists() and not destination.is_symlink(), 'intake_destination_exists')
    C.no_symlink_path(destination)
    destination.mkdir(mode=0o700)
    try:
        with zipfile.ZipFile(archive_path) as archive:
            infos = archive.infolist()
            C.require(1 <= len(infos) <= 256, 'intake_archive_member_count')
            seen = set(); files = {}; total = 0
            ancestors = {str(parent) + '/' for name in expected
                         for parent in PurePosixPath(name).parents if str(parent) != '.'}
            for info in infos:
                name = info.filename
                C.require(name not in seen, 'intake_duplicate_member'); seen.add(name)
                C.require(info.flag_bits & 1 == 0 and info.compress_type in
                          (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED), 'intake_zip_encoding')
                mode = stat.S_IFMT(info.external_attr >> 16)
                if info.is_dir():
                    C.relative_path(name[:-1])
                    C.require(name in ancestors and info.file_size == 0 and
                              mode in (0, stat.S_IFDIR), 'intake_directory_member')
                    continue
                C.relative_path(name)
                C.require(name in expected and mode in (0, stat.S_IFREG), 'intake_unexpected_member')
                maximum, size, _ = expected[name]
                C.require(0 <= info.file_size <= maximum and
                          (size is None or info.file_size == size), 'intake_member_size')
                total += info.file_size
                C.require(total <= selection['limits']['max_total_bytes'] + 2 * MAX_METADATA,
                          'intake_archive_total_size')
                files[name] = info
            C.require(set(files) == set(expected), 'intake_incomplete_archive')
            for name in sorted(files):
                maximum, expected_size, expected_sha = expected[name]
                target = destination / name
                target.parent.mkdir(parents=True, exist_ok=True, mode=0o755)
                digest = hashlib.sha256(); count = 0
                with archive.open(files[name]) as source, target.open('xb') as output:
                    while True:
                        block = source.read(C.CHUNK_BYTES)
                        if not block: break
                        count += len(block)
                        C.require(count <= maximum, 'intake_inflation_bound')
                        digest.update(block); output.write(block)
                target.chmod(0o644)
                C.require(count == files[name].file_size and
                          (expected_size is None or count == expected_size), 'intake_member_size')
                C.require(expected_sha is None or digest.hexdigest() == expected_sha,
                          'intake_member_digest')
        raw = C.read_file(destination / 'bundle/preparation.json', MAX_METADATA)
        C.require(C.digest(raw) == anchor['preparation_sha256'], 'intake_preparation_digest')
        C.require(C.read_file(destination / 'preparation.sha256', 200) ==
                  (anchor['preparation_sha256'] + '  bundle/preparation.json\n').encode('ascii'),
                  'intake_external_digest')
        return {'extracted_files': len(files), 'extracted_bytes': total}
    except BaseException:
        shutil.rmtree(destination)
        raise


def intake(output, archive=None, download=False):
    C.require(type(download) is bool and download == (archive is None), 'intake_mode')
    output = C.no_symlink_path(output)
    C.require(not output.exists() and output.parent.is_dir(), 'intake_output_not_fresh')
    root = Path(__file__).resolve().parents[1]
    N.load_profile(root); selection = C.load_selection(root)
    output.mkdir(mode=0o700)
    metadata = None
    try:
        if download:
            archive = output / 'archive.zip'
            metadata = download_archive(archive)
        else:
            original = C.no_symlink_path(archive)
            a = N.ANCHOR
            C.hash_file(original, a['archive_size_bytes'], a['archive_sha256'], a['archive_size_bytes'])
            archive = output / 'archive.zip'
            with original.open('rb') as source, archive.open('xb') as target:
                shutil.copyfileobj(source, target, C.CHUNK_BYTES)
            C.hash_file(archive, a['archive_size_bytes'], a['archive_sha256'], a['archive_size_bytes'])
        candidate = output / 'candidate'
        extracted = extract_archive(archive, candidate, selection)
        for path in candidate.iterdir():
            path.rename(output / path.name)
        candidate.rmdir()
        if metadata is not None:
            save(output / 'original-run-metadata.json', C.encode(metadata['run']))
            save(output / 'original-artifact-metadata.json', C.encode(metadata['artifact']))
        receipt = {'record_type': 'next_reference_preparation_intake_v0',
                   'preparation_anchor': N.ANCHOR, **extracted,
                   'archive_bytes_verified': True, 'remote_metadata_verified': metadata is not None,
                   'profile_sha256': N.PROFILE_SHA256,
                   'original_runtime_check_sha256': C.digest(C.read_file(output / 'runtime-check.json')),
                   'installation_performed': False, 'model_loaded': False,
                   'inference_executed': False, **N.STATE}
        save(output / 'intake.json', C.encode(receipt))
        return receipt
    except BaseException:
        # A partial directory never carries an intake success receipt.
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--download', action='store_true')
    mode.add_argument('--archive', type=Path)
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        receipt = intake(args.output_dir, args.archive, args.download)
    except (ValueError, OSError, subprocess.SubprocessError, zipfile.BadZipFile, RuntimeError) as exc:
        code = str(exc) if isinstance(exc, C.RuntimeInputError) else type(exc).__name__
        print('next_reference_intake_failed: ' + code, file=sys.stderr)
        return 2
    print(C.encode({'status': 'PINNED_PREPARATION_INTAKEN',
                    'extracted_files': receipt['extracted_files'],
                    'inference_executed': False}).decode(), end='')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
