#!/usr/bin/env python3
"""Prepare exact Qwen model and CPU wheel bytes, without installation/inference.

Every transfer has one attempt and a fixed one-MiB buffer. Publication occurs
only after complete file and source checks. A separate program checks the bundle.
"""
from __future__ import annotations

import argparse
import ctypes
import errno
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

_spec = importlib.util.spec_from_file_location('next_reference_runtime_io_v0',
    Path(__file__).with_name('next_reference_runtime_io_v0.py'))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)


def allowed_url(value):
    parsed = urlparse(value)
    host = parsed.hostname or ''
    allowed = host in {'huggingface.co', 'cdn-lfs.huggingface.co',
                       'cas-bridge.xethub.hf.co', 'files.pythonhosted.org',
                       'download.pytorch.org', 'download-r2.pytorch.org'} or host.endswith('.cdn.hf.co')
    C.require(parsed.scheme == 'https' and allowed and parsed.username is None and
              parsed.password is None and parsed.port in (None, 443), 'download_url')
    return value


class HTTPSRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        allowed_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def stream_verified(source, target, expected_size, expected_sha256):
    """Consume no more than one bounded chunk at a time; return only identities."""
    C.require(type(expected_size) is int and 0 < expected_size <= C.MAX_FILE_BYTES, 'transfer_size')
    count, hasher = 0, hashlib.sha256()
    while True:
        chunk = source.read(C.CHUNK_BYTES)
        if not chunk:
            break
        C.require(type(chunk) is bytes and len(chunk) <= C.CHUNK_BYTES, 'transfer_chunk')
        count += len(chunk)
        C.require(count <= expected_size, 'transfer_size_mismatch')
        C.require(target.write(chunk) == len(chunk), 'short_write')
        hasher.update(chunk)
    C.require(count == expected_size, 'transfer_size_mismatch')
    C.require(hasher.hexdigest() == expected_sha256, 'transfer_digest_mismatch')
    return {'size_bytes': count, 'sha256': hasher.hexdigest()}


def download_file(url, destination, expected_size, expected_sha256):
    allowed_url(url)
    request = Request(url, headers={'User-Agent': 'PULSEmech-Qwen-runtime-preparation-v0',
                                    'Accept-Encoding': 'identity'})
    opener = build_opener(HTTPSRedirects())
    with opener.open(request, timeout=60) as response:
        allowed_url(response.geturl())
        length = response.headers.get('Content-Length')
        C.require(length is None or (length.isascii() and length.isdigit() and int(length) == expected_size),
                  'download_content_length')
        with Path(destination).open('xb') as target:
            result = stream_verified(response, target, expected_size, expected_sha256)
            target.flush()
            os.fsync(target.fileno())
    return result


def copy_file(source, destination, expected_size, expected_sha256):
    source, before = C._regular(source, C.MAX_FILE_BYTES)
    C.require(before.st_size == expected_size, 'local_input_size')
    flags = os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_BINARY', 0)
    with os.fdopen(os.open(source, flags), 'rb') as origin:
        C.require(C._identity(os.fstat(origin.fileno())) == C._identity(before), 'local_input_replaced')
        with Path(destination).open('xb') as target:
            result = stream_verified(origin, target, expected_size, expected_sha256)
            target.flush()
            os.fsync(target.fileno())
        after = os.fstat(origin.fileno())
    C.require(C._identity(before) == C._identity(after) ==
              C._identity(C.no_symlink_path(source).lstat()), 'local_input_changed')
    return result


def _write_new(path, raw):
    with Path(path).open('xb') as stream:
        C.require(stream.write(raw) == len(raw), 'short_write')
        stream.flush()
        os.fsync(stream.fileno())


def publish_new(staged, output):
    """Publish atomically without replacing even an empty raced destination.

    The selected host is Linux. Refuse publication if its no-replace rename API
    is unavailable; a pre-check followed by ordinary rename is insufficient.
    """
    library = ctypes.CDLL(None, use_errno=True)
    rename = getattr(library, 'renameat2', None)
    C.require(rename is not None, 'atomic_publication_unavailable')
    rename.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int,
                       ctypes.c_char_p, ctypes.c_uint]
    rename.restype = ctypes.c_int
    # AT_FDCWD=-100 and RENAME_NOREPLACE=1 are fixed Linux ABI constants.
    result = rename(-100, os.fsencode(staged), -100, os.fsencode(output), 1)
    if result != 0:
        code = ctypes.get_errno()
        if code in (errno.EEXIST, errno.ENOTEMPTY):
            raise C.RuntimeInputError('output_must_be_new')
        raise OSError(code, os.strerror(code))


def prepare(repo_root, output_dir, origin='local_preparation', expected_source_sha=None,
            model_directory=None, wheel_directory=None, provenance_directory=None):
    root = C.no_symlink_path(repo_root)
    output = C.no_symlink_path(output_dir)
    C.require(not output.exists() and output.parent.is_dir(), 'output_must_be_new')
    C.require(not output.is_relative_to(root), 'output_outside_repository_required')
    C.require((model_directory is None) == (wheel_directory is None) == (provenance_directory is None),
              'all_local_inputs_required')
    selected = C.load_selection(root)
    context = C.make_context(origin, expected_source_sha)
    sources = C.source_inventory(root, selected)
    expected = C.bundle_expected(selected)
    if origin == 'github_actions':
        C.verify_source_commit(root, sources, expected_source_sha)
    C.require(sum(row['size_bytes'] for row in expected + sources) < C.MAX_TOTAL_BYTES, 'bundle_total_limit')
    staged = Path(tempfile.mkdtemp(prefix='.qwen-runtime-inputs-', dir=output.parent))
    try:
        (staged / 'model').mkdir()
        (staged / 'wheelhouse').mkdir()
        files = []
        for namespace, rows in (('model', selected['model_files']), ('wheelhouse', selected['wheels'])):
            for row in rows:
                name = row['path'] if namespace == 'model' else row['filename']
                C.require(C.relative_path(name) == Path(name).name, 'payload_filename')
                relative = namespace + '/' + name
                if model_directory is None:
                    result = download_file(row['url'], staged / relative, row['size_bytes'], row['sha256'])
                else:
                    local = Path(model_directory if namespace == 'model' else wheel_directory) / name
                    result = copy_file(local, staged / relative, row['size_bytes'], row['sha256'])
                files.append({'path': relative, **result})
        for row in selected['attribution_files']:
            C.require(C.relative_path(row['path']) == Path(row['path']).name, 'attribution_filename')
            relative = C.relative_path(row['destination'])
            target = staged / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            if provenance_directory is None:
                result = download_file(row['url'], target, row['size_bytes'], row['sha256'])
            else:
                result = copy_file(Path(provenance_directory) / row['path'], target,
                                   row['size_bytes'], row['sha256'])
            files.append({'path': relative, **result})
        lock_ref = selected['lock']
        raw = C.read_file(root / lock_ref['path'], 65536)
        C.require(len(raw) == lock_ref['size_bytes'] and C.digest(raw) == lock_ref['sha256'], 'lock_changed')
        _write_new(staged / C.LOCK_NAME, raw)
        files.append({'path': C.LOCK_NAME, 'size_bytes': len(raw), 'sha256': C.digest(raw)})
        files.sort(key=lambda row: row['path'])
        C.require(files == expected, 'prepared_file_roster')
        for row in sources:
            raw = C.read_file(root / row['path'], C.MAX_SOURCE_BYTES)
            C.require(len(raw) == row['size_bytes'] and C.digest(raw) == row['sha256'], 'source_changed')
            target = staged / 'source' / row['path']
            target.parent.mkdir(parents=True, exist_ok=True)
            _write_new(target, raw)
        C.require(C.source_inventory(root, selected) == sources, 'source_changed')
        if origin == 'github_actions':
            C.verify_source_commit(root, sources, expected_source_sha)
        record = {'record_type': 'next_reference_runtime_preparation_v0',
                  'context': context, 'selection_sha256': C.PROFILE_SHA256,
                  'input_selection_sha256': C.INPUT_SHA256,
                  'target': selected['target'], 'source_files': sources,
                  'files': files, 'state': dict(C.STATE)}
        raw = C.encode(record)
        C.require(sum(row['size_bytes'] for row in files + sources) + len(raw) <= C.MAX_TOTAL_BYTES,
                  'bundle_total_limit')
        _write_new(staged / 'preparation.json', raw)
        C.require(not output.exists(), 'output_must_be_new')
        publish_new(staged, output)
        return record
    finally:
        if staged.exists():
            shutil.rmtree(staged)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo-root', type=Path, required=True)
    parser.add_argument('--output-dir', type=Path, required=True)
    parser.add_argument('--origin', choices=('local_preparation', 'github_actions'), default='local_preparation')
    parser.add_argument('--expected-source-sha')
    parser.add_argument('--model-directory', type=Path,
                        help='Optional verified local source; requires wheel and provenance directories')
    parser.add_argument('--wheel-directory', type=Path)
    parser.add_argument('--provenance-directory', type=Path)
    args = parser.parse_args(argv)
    try:
        result = prepare(args.repo_root, args.output_dir, args.origin, args.expected_source_sha,
                         args.model_directory, args.wheel_directory, args.provenance_directory)
        print(json.dumps({'status': 'PREPARED_FOR_SEPARATE_CHECK',
                          'preparation_sha256': C.digest(C.encode(result)),
                          'payload_files': len(result['files']),
                          'source_files': len(result['source_files']),
                          'installation_performed': False, 'inference_executed': False}, sort_keys=True))
        return 0
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        code = str(exc) if isinstance(exc, C.RuntimeInputError) else type(exc).__name__
        print(json.dumps({'status': 'REJECTED', 'error': code}, sort_keys=True), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
