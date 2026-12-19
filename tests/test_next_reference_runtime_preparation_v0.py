"""Synthetic tests for bounded I/O, immutable input bindings and publication.

All payloads are tiny local byte strings. No selected wheel is imported, no model
is loaded, and network operations use explicit in-memory response fixtures.
"""

import copy
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock
from urllib.error import URLError
from urllib.request import Request

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import prepare_next_reference_runtime_v0 as producer

C = producer.C
MODEL_NAMES = ('config.json', 'generation_config.json', 'merges.txt', 'model.safetensors',
               'tokenizer.json', 'tokenizer_config.json', 'vocab.json')


def identity(raw):
    return {'size_bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def blob_identity(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def write_fixture(root, relative, raw):
    target = root / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(raw)
    return {'path': relative, **identity(raw)}


def local_context():
    result = {key: None for key in C.CONTEXT_FIELDS}
    result.update(origin='local_preparation', repository=C.REPOSITORY,
                  workflow_path=C.WORKFLOW_PATH, python_version='3.12.16',
                  platform_system='Linux', platform_machine='x86_64')
    return result


def make_preparation_fixture(parent):
    """Create all 40 tiny payloads and independently pinned fixture sources."""
    parent = Path(parent)
    repo = parent / 'repo'
    repo.mkdir()
    model_dir, wheel_dir, provenance_dir = [parent / name for name in ('model', 'wheels', 'provenance')]
    for directory in (model_dir, wheel_dir, provenance_dir):
        directory.mkdir()
    model_rows, wheel_rows, attribution_rows = [], [], []
    for name in MODEL_NAMES:
        raw = ('synthetic model input ' + name + '\n').encode()
        (model_dir / name).write_bytes(raw)
        model_rows.append({'path': name, **identity(raw),
                           'url': 'https://huggingface.co/synthetic/model/resolve/' + '1' * 40 + '/' + name})
    for number in range(30):
        name = 'dep' + str(number).zfill(2)
        filename = name + '-1.0-py3-none-any.whl'
        raw = ('synthetic dependency input ' + name + '\n').encode()
        (wheel_dir / filename).write_bytes(raw)
        wheel_rows.append({'filename': filename, 'distribution': name, 'version': '1.0',
                           **identity(raw), 'url': 'https://files.pythonhosted.org/packages/synthetic/' + filename})
    for name in ('LICENSE', 'README.md'):
        raw = ('synthetic attribution ' + name + '\n').encode()
        (provenance_dir / name).write_bytes(raw)
        attribution_rows.append({'path': name, 'destination': 'provenance/model/' + name,
                                 **identity(raw), 'git_blob_sha1': blob_identity(raw),
                                 'url': 'https://huggingface.co/synthetic/model/resolve/' + '1' * 40 + '/' + name})
    lock_raw = ''.join(row['distribution'] + '==1.0 --hash=sha256:' + row['sha256'] + '\n'
                       for row in wheel_rows).encode()
    lock = write_fixture(repo, 'PULSE_safe_pack_v0/' + C.LOCK_NAME, b'# new synthetic lock\n' + lock_raw)
    history = []
    for relative, raw in (('history/original.lock', lock_raw),
                          ('history/preparation.json', b'{"synthetic_history":true}\n'),
                          ('history/check.json', b'{"synthetic_check":true}\n')):
        history.append({**write_fixture(repo, relative, raw), 'git_blob_sha1': blob_identity(raw)})
    model_source = {'model': {'files': [{'path': row['path'], 'size_bytes': row['size_bytes'],
                                        'sha256': row['sha256'], 'source_url': row['url']}
                                       for row in model_rows]}}
    input_ref = write_fixture(repo, 'PULSE_safe_pack_v0/profiles/synthetic_input_selection.json',
                              C.encode(model_source))
    upstream = {'inventory': [{'path': row['path'], 'size_bytes': row['size_bytes'],
                               'sha256': row['sha256'], 'git_blob_sha1': row['git_blob_sha1'],
                               'source_url': row['url']} for row in attribution_rows]}
    attribution_ref = write_fixture(repo, 'docs/synthetic_upstream_inventory.json', C.encode(upstream))
    write_fixture(repo, 'tools/synthetic_source.py', b'# explicitly synthetic fixture source\n')
    profile = {
        'record_type': 'next_reference_runtime_input_selection_v0', 'repository': C.REPOSITORY,
        'input_selection': input_ref, 'attribution_source': attribution_ref,
        'attribution_files': attribution_rows, 'model_files': model_rows, 'wheels': wheel_rows,
        'dependency_origin': {'resources': history}, 'lock': lock,
        'source_paths': sorted([C.PROFILE_REL, input_ref['path'], attribution_ref['path'], lock['path'],
                                'tools/synthetic_source.py'] + [row['path'] for row in history]),
        'limits': {'chunk_bytes': C.CHUNK_BYTES, 'max_file_bytes': C.MAX_FILE_BYTES,
                   'max_total_bytes': C.MAX_TOTAL_BYTES},
        'target': {'python_version': '3.11.16', 'platform_system': 'Linux',
                   'platform_machine': 'x86_64', 'device': 'cpu'},
    }
    profile_ref = write_fixture(repo, C.PROFILE_REL, C.encode(profile))
    return {'repo': repo, 'model': model_dir, 'wheels': wheel_dir, 'provenance': provenance_dir,
            'profile': profile, 'profile_sha256': profile_ref['sha256'], 'input_sha256': input_ref['sha256']}


class Response(io.BytesIO):
    def __init__(self, raw, url='https://files.pythonhosted.org/packages/synthetic/data', length=None):
        super().__init__(raw)
        self.url = url
        self.headers = {} if length is None else {'Content-Length': length}
        self.read_calls = []

    def geturl(self):
        return self.url

    def read(self, size=-1):
        self.read_calls.append(size)
        return super().read(size)


class BoundedTransferTests(unittest.TestCase):
    def reject(self, code, function, *args, **kwargs):
        with self.assertRaises(C.RuntimeInputError) as caught:
            function(*args, **kwargs)
        self.assertEqual(str(caught.exception), code)

    def test_stream_reads_fixed_chunks_and_verifies_complete_bytes(self):
        raw = b'x' * (2 * C.CHUNK_BYTES + 19)
        source, target = Response(raw), io.BytesIO()
        self.assertEqual(producer.stream_verified(source, target, len(raw), C.digest(raw)), identity(raw))
        self.assertEqual(target.getvalue(), raw)
        self.assertEqual(source.read_calls, [C.CHUNK_BYTES] * 4)

    def test_transfer_size_digest_and_short_write_rejections(self):
        for size in (0, True, C.MAX_FILE_BYTES + 1):
            with self.subTest(size=size):
                self.reject('transfer_size', producer.stream_verified, io.BytesIO(b'x'), io.BytesIO(), size, '0' * 64)
        self.reject('transfer_size_mismatch', producer.stream_verified, io.BytesIO(b'ab'), io.BytesIO(), 1, C.digest(b'a'))
        self.reject('transfer_size_mismatch', producer.stream_verified, io.BytesIO(b'a'), io.BytesIO(), 2, C.digest(b'ab'))
        self.reject('transfer_digest_mismatch', producer.stream_verified, io.BytesIO(b'a'), io.BytesIO(), 1, '0' * 64)
        target = mock.Mock()
        target.write.return_value = 0
        self.reject('short_write', producer.stream_verified, io.BytesIO(b'a'), target, 1, C.digest(b'a'))

    def test_oversized_and_nonbyte_chunks_are_rejected(self):
        for chunk in (b'x' * (C.CHUNK_BYTES + 1), 'text', memoryview(b'x')):
            with self.subTest(kind=type(chunk).__name__):
                source = mock.Mock()
                source.read.return_value = chunk
                self.reject('transfer_chunk', producer.stream_verified, source, io.BytesIO(),
                            C.CHUNK_BYTES + 1, '0' * 64)

    def test_download_is_one_attempt_with_bounded_verified_body(self):
        raw = b'complete pinned bytes'
        response = Response(raw, length=str(len(raw)))
        opener = mock.Mock()
        opener.open.return_value = response
        with tempfile.TemporaryDirectory() as temporary, mock.patch.object(producer, 'build_opener', return_value=opener):
            destination = Path(temporary) / 'new.bin'
            self.assertEqual(producer.download_file(response.url, destination, len(raw), C.digest(raw)), identity(raw))
            self.assertEqual(destination.read_bytes(), raw)
            self.assertEqual(opener.open.call_count, 1)
            self.assertEqual(opener.open.call_args.kwargs, {'timeout': 60})
            self.assertTrue(all(size == C.CHUNK_BYTES for size in response.read_calls))

    def test_network_failure_is_not_retried(self):
        opener = mock.Mock()
        opener.open.side_effect = URLError('synthetic unavailable')
        with tempfile.TemporaryDirectory() as temporary, mock.patch.object(producer, 'build_opener', return_value=opener):
            destination = Path(temporary) / 'new.bin'
            with self.assertRaises(URLError):
                producer.download_file('https://files.pythonhosted.org/synthetic', destination, 1, C.digest(b'x'))
            self.assertEqual(opener.open.call_count, 1)
            self.assertFalse(destination.exists())

    def test_untrusted_final_response_url_is_rejected_before_body_read(self):
        response = Response(b'x', url='https://files.pythonhosted.org.attacker.invalid/a')
        opener = mock.Mock()
        opener.open.return_value = response
        with tempfile.TemporaryDirectory() as temporary, mock.patch.object(producer, 'build_opener', return_value=opener):
            destination = Path(temporary) / 'new.bin'
            self.reject('download_url', producer.download_file, 'https://files.pythonhosted.org/a',
                        destination, 1, C.digest(b'x'))
            self.assertFalse(destination.exists())
            self.assertEqual(response.read_calls, [])

    def test_content_length_mismatch_is_rejected_before_creation(self):
        for length in ('2', '-1', 'not-an-integer', '\u0661'):
            with self.subTest(length=length), tempfile.TemporaryDirectory() as temporary:
                response = Response(b'x', length=length)
                opener = mock.Mock()
                opener.open.return_value = response
                with mock.patch.object(producer, 'build_opener', return_value=opener):
                    destination = Path(temporary) / 'new.bin'
                    self.reject('download_content_length', producer.download_file, response.url,
                                destination, 1, C.digest(b'x'))
                    self.assertFalse(destination.exists())

    def test_url_and_redirect_allowlist_reject_credentials_and_host_confusion(self):
        for url in ('http://huggingface.co/a', 'https://huggingface.co.attacker.invalid/a',
                    'https://user:pass@huggingface.co/a', 'https://files.pythonhosted.org:444/a',
                    'file:///tmp/a', 'https://fakecdn.hf.co/a', 'https://cdn.hf.co.attacker.invalid/a'):
            with self.subTest(url=url):
                self.reject('download_url', producer.allowed_url, url)
                self.reject('download_url', producer.HTTPSRedirects().redirect_request,
                            Request('https://huggingface.co/original'), None, 302, 'Found', {}, url)
        self.assertEqual(producer.allowed_url('https://signed.cdn.hf.co/object?token=synthetic'),
                         'https://signed.cdn.hf.co/object?token=synthetic')


class PreparationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.parent = Path(temporary.name)
        self.fixture = make_preparation_fixture(self.parent)
        self.repo, self.profile = self.fixture['repo'], self.fixture['profile']
        self.output = self.parent / 'published'
        for key, value in (('PROFILE_SHA256', self.fixture['profile_sha256']),
                           ('INPUT_SHA256', self.fixture['input_sha256'])):
            patcher = mock.patch.object(C, key, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        patcher = mock.patch.object(C, 'make_context', return_value=local_context())
        patcher.start()
        self.addCleanup(patcher.stop)

    def prepare(self, **kwargs):
        return producer.prepare(self.repo, self.output, model_directory=self.fixture['model'],
                                wheel_directory=self.fixture['wheels'],
                                provenance_directory=self.fixture['provenance'], **kwargs)

    def reject(self, code, function, *args, **kwargs):
        with self.assertRaises(C.RuntimeInputError) as caught:
            function(*args, **kwargs)
        self.assertEqual(str(caught.exception), code)

    def assert_no_stage(self):
        self.assertEqual(list(self.parent.glob('.qwen-runtime-inputs-*')), [])

    def repin_profile(self):
        raw = C.encode(self.profile)
        (self.repo / C.PROFILE_REL).write_bytes(raw)
        C.PROFILE_SHA256 = C.digest(raw)

    def test_fresh_bundle_has_exactly_40_payloads_and_no_runtime_claim(self):
        before = set(sys.modules)
        self.assertEqual(C.load_selection(self.repo), self.profile)
        record = self.prepare()
        self.assertEqual(len(record['files']), 40)
        self.assertEqual(record['files'], C.bundle_expected(self.profile))
        self.assertEqual(C.strict_json((self.output / 'preparation.json').read_bytes()), record)
        paths = {row['path'] for row in record['files']}
        self.assertIn('provenance/model/LICENSE', paths)
        self.assertIn('provenance/model/README.md', paths)
        for row in record['files']:
            self.assertEqual(identity((self.output / row['path']).read_bytes()),
                             {key: row[key] for key in ('sha256', 'size_bytes')})
        for row in record['source_files']:
            self.assertEqual((self.output / 'source' / row['path']).read_bytes(),
                             (self.repo / row['path']).read_bytes())
        self.assertEqual(record['context']['origin'], 'local_preparation')
        self.assertIs(record['state']['input_bytes_complete'], True)
        for key in ('installation_performed', 'model_loaded', 'inference_executed',
                    'native_runtime_qualified', 'capture_authorized', 'production_gate_eligible'):
            self.assertIs(record['state'][key], False)
        self.assertEqual(record['state']['authority_effect'], 'none')
        self.assertNotIn('torch', set(sys.modules) - before)
        self.assertNotIn('transformers', set(sys.modules) - before)
        self.assert_no_stage()

    def test_all_three_local_directories_are_required(self):
        self.reject('all_local_inputs_required', producer.prepare, self.repo, self.output,
                    model_directory=self.fixture['model'], wheel_directory=self.fixture['wheels'])
        self.assertFalse(self.output.exists())
        self.assert_no_stage()

    def test_existing_or_in_repository_output_is_rejected(self):
        self.output.mkdir()
        (self.output / 'untouched').write_bytes(b'preserve')
        self.reject('output_must_be_new', self.prepare)
        self.assertEqual((self.output / 'untouched').read_bytes(), b'preserve')
        self.output = self.repo / 'new-output'
        self.reject('output_outside_repository_required', self.prepare)
        self.assert_no_stage()

    def test_missing_and_symlinked_output_parent_is_rejected(self):
        self.output = self.parent / 'missing' / 'output'
        self.reject('output_must_be_new', self.prepare)
        alias = self.parent / 'alias'
        alias.symlink_to(self.repo, target_is_directory=True)
        self.output = alias / 'output'
        self.reject('symlink_path', self.prepare)
        self.assert_no_stage()

    def test_symlink_and_hardlink_local_payloads_are_rejected(self):
        path = self.fixture['model'] / MODEL_NAMES[0]
        real = self.parent / 'saved-input'
        path.rename(real)
        path.symlink_to(real)
        self.reject('symlink_path', self.prepare)
        path.unlink()
        os.link(real, path)
        self.reject('regular_single_link_required', self.prepare)
        self.assertFalse(self.output.exists())
        self.assert_no_stage()

    def test_bad_payload_digest_cleans_staging_and_keeps_source(self):
        path = self.fixture['wheels'] / self.profile['wheels'][0]['filename']
        raw = path.read_bytes()
        path.write_bytes(b'X' + raw[1:])
        self.reject('transfer_digest_mismatch', self.prepare)
        self.assertFalse(self.output.exists())
        self.assertEqual(path.read_bytes(), b'X' + raw[1:])
        self.assert_no_stage()

    def test_bad_attribution_bytes_are_not_published(self):
        path = self.fixture['provenance'] / 'LICENSE'
        raw = path.read_bytes()
        path.write_bytes(b'X' + raw[1:])
        self.reject('transfer_digest_mismatch', self.prepare)
        self.assertFalse(self.output.exists())
        self.assert_no_stage()

    def test_changed_source_snapshot_is_rejected_and_cleaned(self):
        original = producer.copy_file
        changed = False
        def mutate_after_copy(*args, **kwargs):
            nonlocal changed
            result = original(*args, **kwargs)
            if not changed:
                changed = True
                (self.repo / 'tools/synthetic_source.py').write_bytes(b'# source changed during staging\n')
            return result
        with mock.patch.object(producer, 'copy_file', side_effect=mutate_after_copy):
            self.reject('source_changed', self.prepare)
        self.assertFalse(self.output.exists())
        self.assert_no_stage()

    def test_changed_lock_during_payload_copy_is_rejected(self):
        original = producer.copy_file
        changed = False
        def mutate_after_copy(*args, **kwargs):
            nonlocal changed
            result = original(*args, **kwargs)
            if not changed:
                changed = True
                (self.repo / self.profile['lock']['path']).write_bytes(b'changed lock\n')
            return result
        with mock.patch.object(producer, 'copy_file', side_effect=mutate_after_copy):
            self.reject('lock_changed', self.prepare)
        self.assertFalse(self.output.exists())
        self.assert_no_stage()

    def test_output_created_during_staging_is_preserved(self):
        original = producer.copy_file
        def create_destination(*args, **kwargs):
            if not self.output.exists():
                self.output.mkdir()
                (self.output / 'sentinel').write_bytes(b'new owner')
            return original(*args, **kwargs)
        with mock.patch.object(producer, 'copy_file', side_effect=create_destination):
            self.reject('output_must_be_new', self.prepare)
        self.assertEqual((self.output / 'sentinel').read_bytes(), b'new owner')
        self.assert_no_stage()

    def test_empty_output_race_at_publication_preserves_existing_inode(self):
        original = producer.publish_new
        collided_inode = []
        def collide_immediately_before_publication(staged, output):
            output.mkdir()
            collided_inode.append(output.stat().st_ino)
            return original(staged, output)
        with mock.patch.object(producer, 'publish_new', side_effect=collide_immediately_before_publication):
            self.reject('output_must_be_new', self.prepare)
        self.assertEqual(self.output.stat().st_ino, collided_inode[0])
        self.assertEqual(list(self.output.iterdir()), [])
        self.assert_no_stage()

    def test_transfer_exception_cleans_private_stage(self):
        with mock.patch.object(producer, 'stream_verified', side_effect=OSError('synthetic write failure')):
            with self.assertRaises(OSError):
                self.prepare()
        self.assertFalse(self.output.exists())
        self.assert_no_stage()

    def test_profile_and_input_selection_are_pinned(self):
        profile_path = self.repo / C.PROFILE_REL
        profile_path.write_bytes(profile_path.read_bytes() + b' ')
        self.reject('runtime_selection_digest', C.load_selection, self.repo)
        self.repin_profile()
        path = self.repo / self.profile['input_selection']['path']
        path.write_bytes(path.read_bytes() + b' ')
        self.reject('input_selection_digest', C.load_selection, self.repo)

    def test_model_roster_cannot_drift_from_original_selection(self):
        self.profile['model_files'][0]['sha256'] = '0' * 64
        self.repin_profile()
        self.reject('model_roster_binding', C.load_selection, self.repo)

    def test_lock_hash_and_dependency_roster_are_bound(self):
        path = self.repo / self.profile['lock']['path']
        raw = path.read_bytes().replace(b'dep00==1.0', b'dep00==2.0')
        path.write_bytes(raw)
        self.reject('lock_digest', C.load_selection, self.repo)
        self.profile['lock'].update(identity(raw))
        self.repin_profile()
        self.reject('lock_wheel_binding', C.load_selection, self.repo)

    def test_historical_source_digest_and_git_blob_are_bound(self):
        self.profile['dependency_origin']['resources'][1]['git_blob_sha1'] = '0' * 40
        self.repin_profile()
        self.reject('dependency_origin_binding', C.load_selection, self.repo)

    def test_old_wheel_selection_must_match_new_lock(self):
        reference = self.profile['dependency_origin']['resources'][0]
        path = self.repo / reference['path']
        raw = path.read_bytes().replace(b'dep00==1.0', b'dep00==2.0')
        path.write_bytes(raw)
        reference.update(identity(raw), git_blob_sha1=blob_identity(raw))
        self.repin_profile()
        self.reject('historical_wheel_selection_changed', C.load_selection, self.repo)

    def test_attribution_inventory_and_destination_roster_are_bound(self):
        path = self.repo / self.profile['attribution_source']['path']
        path.write_bytes(path.read_bytes() + b' ')
        self.reject('attribution_inventory_digest', C.load_selection, self.repo)
        self.profile['attribution_source'].update(identity(path.read_bytes()))
        self.profile['attribution_files'][0]['destination'] = 'model/LICENSE'
        self.repin_profile()
        self.reject('attribution_roster_binding', C.load_selection, self.repo)

    def test_payload_count_path_and_size_limits_are_checked(self):
        profile = copy.deepcopy(self.profile)
        profile['model_files'].pop()
        self.reject('payload_roster', C.bundle_expected, profile)
        profile = copy.deepcopy(self.profile)
        profile['model_files'][0]['path'] = '../escape'
        self.reject('relative_path', C.bundle_expected, profile)
        profile = copy.deepcopy(self.profile)
        profile['model_files'][0]['size_bytes'] = C.MAX_FILE_BYTES + 1
        self.reject('payload_size', C.bundle_expected, profile)


class CommonInputTests(unittest.TestCase):
    def reject(self, code, function, *args, **kwargs):
        with self.assertRaises(C.RuntimeInputError) as caught:
            function(*args, **kwargs)
        self.assertEqual(str(caught.exception), code)

    def test_strict_json_rejects_duplicate_nonfinite_bom_and_surrogate(self):
        for raw, code in ((b'{"a":1,"a":2}', 'json_duplicate_key'),
                          (b'{"x":NaN}', 'json_nonfinite'),
                          (b'\xef\xbb\xbf{}', 'json_bytes'),
                          (b'{"x":"\\ud800"}', 'invalid_json')):
            with self.subTest(raw=raw):
                self.reject(code, C.strict_json, raw)
        self.assertEqual(C.strict_json(b'{"a":[1,true,null]}'), {'a': [1, True, None]})

    def test_path_validation_rejects_traversal_absolute_and_backslash(self):
        for value in ('../escape', '/absolute', 'folder/../escape', 'folder\\escape', 'folder//file'):
            with self.subTest(value=value):
                self.reject('relative_path', C.relative_path, value)
        self.assertEqual(C.relative_path('provenance/model/README.md'), 'provenance/model/README.md')

    def test_lock_parser_rejects_duplicate_unpinned_url_and_options(self):
        valid = b'example==1.0 --hash=sha256:' + b'a' * 64 + b'\n'
        for raw in (valid + valid, b'example>=1.0\n', b'--index-url https://example.invalid\n',
                    b'example @ https://example.invalid/a.whl\n'):
            with self.subTest(raw=raw):
                self.reject('requirement_line', C.requirement_entries, raw)
        self.assertEqual(C.requirement_entries(valid), {'example': ('1.0', 'a' * 64)})

    def test_hash_file_checks_size_hash_and_single_link(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / 'input'
            raw = b'complete file bytes'
            path.write_bytes(raw)
            self.assertEqual(C.hash_file(path, expected_size=len(raw), expected_sha256=C.digest(raw)), identity(raw))
            self.reject('file_size_mismatch', C.hash_file, path, expected_size=len(raw) + 1)
            self.reject('file_digest_mismatch', C.hash_file, path, expected_sha256='0' * 64)
            self.reject('file_size_limit', C.hash_file, path, max_bytes=1)
            os.link(path, Path(temporary) / 'second-link')
            self.reject('regular_single_link_required', C.hash_file, path)

    def test_copy_detects_source_change_after_stream(self):
        with tempfile.TemporaryDirectory() as temporary:
            source, destination = Path(temporary) / 'source', Path(temporary) / 'destination'
            raw = b'pinned bytes'
            source.write_bytes(raw)
            original = producer.stream_verified
            def change_after_read(*args, **kwargs):
                result = original(*args, **kwargs)
                source.write_bytes(b'changed data')
                return result
            with mock.patch.object(producer, 'stream_verified', side_effect=change_after_read):
                self.reject('local_input_changed', producer.copy_file, source, destination, len(raw), C.digest(raw))

    def test_atomic_publication_cannot_replace_an_existing_empty_directory(self):
        with tempfile.TemporaryDirectory() as temporary:
            staged, output = Path(temporary) / 'staged', Path(temporary) / 'output'
            staged.mkdir()
            (staged / 'payload').write_bytes(b'complete staged bytes')
            output.mkdir()
            original_inode = output.stat().st_ino
            self.reject('output_must_be_new', producer.publish_new, staged, output)
            self.assertEqual(output.stat().st_ino, original_inode)
            self.assertEqual(list(output.iterdir()), [])
            self.assertEqual((staged / 'payload').read_bytes(), b'complete staged bytes')

    def test_parent_symlink_swap_after_descriptor_read_is_rejected(self):
        for operation in ('hash_file', 'read_file', 'copy_file'):
            with self.subTest(operation=operation), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                parent, moved = root / 'source-parent', root / 'moved-parent'
                parent.mkdir()
                path = parent / 'input'
                raw = b'unchanged pinned input bytes'
                path.write_bytes(raw)
                original_fstat = os.fstat
                calls = []
                def replace_parent_after_final_fstat(descriptor):
                    result = original_fstat(descriptor)
                    calls.append(descriptor)
                    if len(calls) == 2:
                        parent.rename(moved)
                        parent.symlink_to(moved, target_is_directory=True)
                    return result
                with mock.patch.object(C.os, 'fstat', side_effect=replace_parent_after_final_fstat):
                    if operation == 'copy_file':
                        self.reject('symlink_path', producer.copy_file, path, root / 'copy',
                                    len(raw), C.digest(raw))
                    elif operation == 'hash_file':
                        self.reject('symlink_path', C.hash_file, path,
                                    expected_size=len(raw), expected_sha256=C.digest(raw))
                    else:
                        self.reject('symlink_path', C.read_file, path)
                self.assertEqual(len(calls), 2)
                self.assertTrue(parent.is_symlink())
                self.assertEqual((moved / 'input').read_bytes(), raw)

    def test_local_context_cannot_claim_github_anchors(self):
        context = local_context()
        C.validate_context(context)
        context['run_id'] = '123'
        self.reject('local_context_claim', C.validate_context, context)

    def test_native_context_requires_external_anchor_and_exact_target(self):
        context = local_context()
        context.update(origin='github_actions', source_commit='a' * 40, workflow_sha='a' * 40,
                       run_id='123', run_attempt=1, actor='HKati', triggering_actor='HKati',
                       ref='refs/heads/main', event_name='workflow_dispatch',
                       python_version='3.11.16', runner_image_os='ubuntu24', runner_image_version='synthetic')
        self.reject('context_external_anchor', C.validate_context, context)
        C.validate_context(context, 'a' * 40, '123')
        context['python_version'] = '3.12.16'
        self.reject('github_target_environment', C.validate_context, context, 'a' * 40, '123')


if __name__ == '__main__':
    unittest.main()
