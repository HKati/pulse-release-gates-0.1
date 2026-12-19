"""Adversarial envelope tests with explicitly synthetic payload bytes.

These tests replace only the pinned profile loader and semantic weight/wheel
helpers. Production has no alternate profile or fixture flag. Separate helper
tests cover the real Qwen tensor roster and the complete dependency graph.
"""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from contextlib import redirect_stderr, redirect_stdout


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    '_next_reference_runtime_test_subject_v0', ROOT / 'tools/check_next_reference_runtime_v0.py')
M = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = M
SPEC.loader.exec_module(M)
C = M.C


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _fake_weight(_path, expected_sha256, expected_size):
    return {'record_type': 'synthetic_weight_helper_result',
            'file_sha256': expected_sha256, 'file_size_bytes': expected_size,
            'weight_bytes_verified': True, 'model_weights_loaded': False,
            'inference_executed': False, 'runtime_qualified': False,
            'production_gate_eligible': False, 'authority_effect': 'none'}


def _fake_wheels(_path, rows):
    return {'record_type': 'synthetic_wheel_helper_result', 'wheel_count': len(rows),
            'active_dependency_edge_count': 39, 'full_wheel_sha256_verified': False,
            'native_resolution_performed': False, 'installation_performed': False,
            'inference_executed': False, 'authority_effect': 'none'}


def _pip_report(wheel_dir, rows):
    return {
        'version': '1', 'pip_version': '26.2',
        'environment': {
            'implementation_name': 'cpython', 'implementation_version': '3.11.16',
            'os_name': 'posix', 'platform_machine': 'x86_64',
            'platform_system': 'Linux', 'python_full_version': '3.11.16',
            'platform_python_implementation': 'CPython', 'python_version': '3.11',
            'sys_platform': 'linux',
        },
        'install': [
            {'metadata': {'name': row['distribution'], 'version': row['version']},
             'is_yanked': False,
             'download_info': {'url': (wheel_dir / row['filename']).as_uri(),
                               'archive_info': {'hash': 'sha256=' + row['sha256'],
                                                'hashes': {'sha256': row['sha256']}}}}
            for row in rows
        ],
    }


class RuntimeBundleFixture(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='synthetic-next-runtime-')
        self.addCleanup(self.temporary.cleanup)
        self.parent = Path(self.temporary.name)
        self.repository = self.parent / 'reviewed-source'
        self.bundle = self.parent / 'bundle'
        self.repository.mkdir()
        self.bundle.mkdir()
        self.selection = json.loads((ROOT / C.PROFILE_REL).read_bytes())
        payload = {}
        for row in self.selection['model_files']:
            path = 'model/' + row['path']
            data = ('SYNTHETIC MODEL FIXTURE: ' + path + '\n').encode()
            row.update(sha256=_sha(data), size_bytes=len(data))
            payload[path] = data
        for row in self.selection['wheels']:
            path = 'wheelhouse/' + row['filename']
            data = ('SYNTHETIC WHEEL FIXTURE: ' + path + '\n').encode()
            row.update(sha256=_sha(data), size_bytes=len(data))
            payload[path] = data
        for row in self.selection.get('attribution_files', []):
            path = row['destination']
            data = ('SYNTHETIC ATTRIBUTION FIXTURE: ' + path + '\n').encode()
            row.update(sha256=_sha(data), size_bytes=len(data))
            payload[path] = data
        lock_data = b'# synthetic lock; the production loader is explicitly replaced\n'
        self.selection['lock'].update(sha256=_sha(lock_data), size_bytes=len(lock_data))
        payload[C.LOCK_NAME] = lock_data
        for relative in self.selection['source_paths']:
            data = ('SYNTHETIC REVIEWED SOURCE: ' + relative + '\n').encode()
            for base in (self.repository, self.bundle / 'source'):
                path = base / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
        for relative, data in payload.items():
            path = self.bundle / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        self.source_rows = C.source_inventory(self.repository, self.selection)
        self.payload_rows = C.bundle_expected(self.selection)
        self.preparation = {
            'record_type': 'next_reference_runtime_preparation_v0',
            'context': C.make_context('local_preparation'),
            'selection_sha256': C.PROFILE_SHA256,
            'input_selection_sha256': self.selection['input_selection']['sha256'],
            'target': copy.deepcopy(self.selection['target']),
            'source_files': copy.deepcopy(self.source_rows),
            'files': copy.deepcopy(self.payload_rows), 'state': dict(C.STATE),
        }
        self.refresh()
        self.profile_patch = mock.patch.object(C, 'load_selection', return_value=self.selection)
        self.weight_patch = mock.patch.object(M, 'verify_selected_weight', side_effect=_fake_weight)
        self.wheel_patch = mock.patch.object(M, 'inspect_selected_wheels', side_effect=_fake_wheels)
        self.load_selection = self.profile_patch.start()
        self.weight = self.weight_patch.start()
        self.wheels = self.wheel_patch.start()
        self.addCleanup(self.profile_patch.stop)
        self.addCleanup(self.weight_patch.stop)
        self.addCleanup(self.wheel_patch.stop)

    def refresh(self):
        raw = C.encode(self.preparation)
        (self.bundle / 'preparation.json').write_bytes(raw)
        self.preparation_sha256 = _sha(raw)

    def check(self, **kwargs):
        return M.check(self.bundle, self.repository, self.preparation_sha256, **kwargs)

    def rejects(self, code, **kwargs):
        with self.assertRaisesRegex(C.RuntimeInputError, '^' + code + '$'):
            self.check(**kwargs)

    def test_complete_metadata_check_preserves_all_authority_boundaries(self):
        with mock.patch.object(M, 'resolve_native_dependencies') as resolver:
            receipt = self.check()
        resolver.assert_not_called()
        self.weight.assert_called_once()
        self.wheels.assert_called_once()
        self.assertEqual(receipt['state'], C.STATE)
        self.assertEqual(receipt['check_mode'], 'metadata_only')
        self.assertFalse(receipt['native_dependency_resolution_checked'])
        self.assertFalse(receipt['source_commit_bound'])
        self.assertIsNone(receipt['native_dependency_resolution'])
        self.assertTrue(receipt['full_wheel_sha256_verified'])
        self.assertEqual(receipt['payload_files_verified'], len(self.payload_rows))
        self.assertEqual(receipt['source_files_verified'], len(self.source_rows))
        self.assertEqual(receipt['bundle_files_verified'],
                         1 + len(self.payload_rows) + len(self.source_rows))

    def test_external_preparation_anchor_is_required(self):
        for bad in (None, '', 'f' * 63, 'F' * 64, 1):
            with self.subTest(value=bad):
                with self.assertRaisesRegex(C.RuntimeInputError, '^expected_preparation_digest$'):
                    M.check(self.bundle, self.repository, bad)
        with self.assertRaisesRegex(C.RuntimeInputError, '^preparation_digest_mismatch$'):
            M.check(self.bundle, self.repository, '0' * 64)

    def test_changed_payload_fails_before_semantic_helpers(self):
        path = self.bundle / 'model/config.json'
        raw = path.read_bytes()
        path.write_bytes(b'X' + raw[1:])
        self.rejects('file_digest_mismatch')
        self.weight.assert_not_called()
        self.wheels.assert_not_called()

    def test_coherently_rehashed_payload_is_not_authoritative(self):
        path = self.bundle / 'model/config.json'
        raw = path.read_bytes()
        path.write_bytes(b'X' + raw[1:])
        for row in self.preparation['files']:
            if row['path'] == 'model/config.json':
                row['sha256'] = _sha(path.read_bytes())
        self.refresh()
        self.rejects('preparation_payload_binding')

    def test_coherently_rehashed_source_is_not_authoritative(self):
        row = self.preparation['source_files'][0]
        path = self.bundle / 'source' / row['path']
        path.write_bytes(b'substituted source\n')
        row.update(sha256=_sha(path.read_bytes()), size_bytes=path.stat().st_size)
        self.refresh()
        self.rejects('preparation_source_binding')

    def test_manifest_selection_target_and_closed_fields(self):
        for field, value, code in (
            ('selection_sha256', '0' * 64, 'preparation_selection_binding'),
            ('input_selection_sha256', '0' * 64, 'preparation_selection_binding'),
            ('target', {'python': '3.12.16'}, 'preparation_target'),
            ('record_type', 'another_record', 'preparation_record_type'),
        ):
            with self.subTest(field=field):
                original = self.preparation[field]
                self.preparation[field] = value
                self.refresh()
                self.rejects(code)
                self.preparation[field] = original
        self.preparation['extra'] = False
        self.refresh()
        self.rejects('preparation_fields')

    def test_state_rejects_runtime_claims_and_boolean_integer_substitution(self):
        for field, value in (('native_runtime_qualified', True),
                             ('input_bytes_complete', 1), ('authority_effect', 'admit')):
            with self.subTest(field=field):
                self.preparation['state'] = dict(C.STATE)
                self.preparation['state'][field] = value
                self.refresh()
                self.rejects('preparation_state')

    def test_manifest_order_and_duplicate_rows_are_rejected(self):
        original = self.preparation['files']
        for rows in (list(reversed(original)), original + original[:1]):
            self.preparation['files'] = rows
            self.refresh()
            self.rejects('preparation_payload_binding')

    def test_preparation_json_must_be_canonical(self):
        raw = json.dumps(self.preparation, indent=2).encode()
        (self.bundle / 'preparation.json').write_bytes(raw)
        self.preparation_sha256 = _sha(raw)
        self.rejects('preparation_canonical')

    def test_preparation_json_rejects_duplicate_keys(self):
        raw = C.encode(self.preparation)
        raw = b'{"record_type":"duplicate",' + raw[1:]
        (self.bundle / 'preparation.json').write_bytes(raw)
        self.preparation_sha256 = _sha(raw)
        self.rejects('json_duplicate_key')

    def test_extra_file_is_rejected(self):
        (self.bundle / 'unexpected.txt').write_bytes(b'extra')
        self.rejects('bundle_extra_file')

    def test_extra_empty_directory_is_rejected(self):
        (self.bundle / 'unexpected-directory').mkdir()
        self.rejects('bundle_extra_directory')

    def test_missing_payload_is_rejected(self):
        (self.bundle / 'model/config.json').unlink()
        self.rejects('bundle_tree_mismatch')

    def test_upstream_attribution_is_required(self):
        attribution = self.selection['attribution_files'][0]
        (self.bundle / attribution['destination']).unlink()
        self.rejects('bundle_tree_mismatch')

    def test_upstream_attribution_bytes_are_independently_verified(self):
        attribution = self.selection['attribution_files'][0]
        path = self.bundle / attribution['destination']
        raw = path.read_bytes()
        path.write_bytes(b'X' + raw[1:])
        self.rejects('file_digest_mismatch')

    def test_symbolic_link_is_rejected(self):
        path = self.bundle / 'model/config.json'
        data = path.read_bytes()
        path.unlink()
        target = self.parent / 'external.json'
        target.write_bytes(data)
        path.symlink_to(target)
        self.rejects('bundle_symlink')

    def test_hard_link_is_rejected(self):
        os.link(self.bundle / 'model/config.json', self.parent / 'external-hard-link')
        self.rejects('bundle_regular_single_link_required')

    def test_linked_bundle_parent_is_rejected(self):
        alias = self.parent / 'alias'
        alias.symlink_to(self.bundle, target_is_directory=True)
        with self.assertRaisesRegex(C.RuntimeInputError, '^symlink_path$'):
            M.check(alias, self.repository, self.preparation_sha256)

    def test_total_bundle_budget_includes_sources_and_manifest(self):
        self.selection['limits']['max_total_bytes'] = sum(row['size_bytes'] for row in self.payload_rows)
        self.rejects('bundle_total_limit')

    def test_local_preparation_cannot_claim_github_anchors(self):
        self.rejects('local_context_claim', expected_source_sha='a' * 40, expected_run_id='1234')
        self.preparation['context']['source_commit'] = 'a' * 40
        self.refresh()
        self.rejects('local_context_claim')

    def github_context(self):
        self.preparation['context'].update(
            origin='github_actions', source_commit='a' * 40, workflow_sha='a' * 40,
            run_id='1234', run_attempt=1, actor='HKati', triggering_actor='HKati',
            ref='refs/heads/main', event_name='workflow_dispatch',
            python_version='3.11.16', runner_image_os='ubuntu24',
            runner_image_version='20261201.1.0',
        )
        self.refresh()

    def test_github_context_requires_external_source_and_run(self):
        self.github_context()
        self.rejects('context_external_anchor')
        self.rejects('github_context_binding', expected_source_sha='b' * 40, expected_run_id='1234')
        self.rejects('github_context_binding', expected_source_sha='a' * 40, expected_run_id='5678')

    def test_github_source_commit_is_checked_before_and_after_helpers(self):
        self.github_context()
        with mock.patch.object(C, 'verify_source_commit') as verify:
            receipt = self.check(expected_source_sha='a' * 40, expected_run_id='1234')
        self.assertTrue(receipt['source_commit_bound'])
        self.assertEqual(verify.call_count, 2)
        verify.assert_called_with(self.repository, self.source_rows, 'a' * 40)

    def test_git_source_rejection_cannot_be_bypassed_by_manifest(self):
        self.github_context()
        with mock.patch.object(C, 'verify_source_commit',
                               side_effect=C.RuntimeInputError('source_git_binding')):
            self.rejects('source_git_binding', expected_source_sha='a' * 40, expected_run_id='1234')
        self.weight.assert_not_called()

    def test_weight_helper_cannot_issue_runtime_authority(self):
        result = _fake_weight(None, 'unused', 1)
        weight_row = next(row for row in self.selection['model_files'] if row['path'] == 'model.safetensors')
        result.update(file_sha256=weight_row['sha256'], file_size_bytes=weight_row['size_bytes'],
                      runtime_qualified=True)
        self.weight.side_effect = None
        self.weight.return_value = result
        self.rejects('weight_check_authority')

    def test_real_weight_helper_rejects_tiny_hash_matching_fixture(self):
        self.weight_patch.stop()
        with self.assertRaises(C.RuntimeInputError):
            self.check()
        self.wheels.assert_not_called()

    def test_runtime_state_remains_false_after_native_resolution(self):
        resolution = M._validate_pip_report(_pip_report(self.bundle / 'wheelhouse', self.selection['wheels']),
                                            self.bundle / 'wheelhouse', self.selection['wheels'])
        with mock.patch.object(M, 'resolve_native_dependencies', return_value=resolution) as resolver:
            receipt = self.check(resolve_native=True)
        resolver.assert_called_once()
        self.assertTrue(receipt['native_dependency_resolution_checked'])
        self.assertFalse(receipt['state']['native_runtime_qualified'])
        self.assertFalse(receipt['state']['installation_performed'])
        self.assertEqual(receipt['check_mode'], 'native_dependency_resolution')

    def test_payload_mutation_during_resolution_is_detected(self):
        def mutate(_root, _selection):
            path = self.bundle / 'model/config.json'
            raw = path.read_bytes()
            path.write_bytes(b'X' + raw[1:])
            return {}
        with mock.patch.object(M, 'resolve_native_dependencies', side_effect=mutate):
            self.rejects('file_digest_mismatch', resolve_native=True)

    def test_source_mutation_during_semantic_check_is_detected(self):
        def mutate(path, rows):
            source = self.repository / self.source_rows[0]['path']
            source.write_bytes(b'changed source\n')
            return _fake_wheels(path, rows)
        self.wheels.side_effect = mutate
        self.rejects('source_changed_during_check')

    def test_fresh_receipt_cannot_be_written_inside_bundle_or_overwritten(self):
        receipt = self.check()
        with self.assertRaisesRegex(C.RuntimeInputError, '^receipt_inside_bundle$'):
            M.write_receipt(self.bundle / 'check.json', receipt, self.bundle)
        output = self.parent / 'check.json'
        M.write_receipt(output, receipt, self.bundle)
        before = output.read_bytes()
        self.assertEqual(before, C.encode(receipt))
        with self.assertRaisesRegex(C.RuntimeInputError, '^receipt_already_exists$'):
            M.write_receipt(output, {'replacement': True}, self.bundle)
        self.assertEqual(output.read_bytes(), before)

    def test_cli_writes_only_successful_fresh_receipt(self):
        output = self.parent / 'cli-check.json'
        arguments = ['--input-dir', str(self.bundle), '--repo-root', str(self.repository),
                     '--expected-preparation-sha256', self.preparation_sha256,
                     '--metadata-only', '--output', str(output)]
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(M.main(arguments), 0)
            self.assertEqual(M.main(arguments), 2)
        self.assertEqual(json.loads(output.read_bytes())['state'], C.STATE)

    def test_cli_requires_explicit_resolution_mode(self):
        with redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as exc:
                M.main(['--input-dir', str(self.bundle), '--repo-root', str(self.repository),
                        '--expected-preparation-sha256', self.preparation_sha256,
                        '--output', str(self.parent / 'check.json')])
        self.assertEqual(exc.exception.code, 2)


class NativeResolutionContractTests(unittest.TestCase):
    def setUp(self):
        self.selection = json.loads((ROOT / C.PROFILE_REL).read_bytes())
        self.wheel_dir = Path('/synthetic-bundle/wheelhouse')
        self.report = _pip_report(self.wheel_dir, self.selection['wheels'])

    def validate(self):
        return M._validate_pip_report(self.report, self.wheel_dir, self.selection['wheels'])

    def test_complete_local_hash_bound_resolution(self):
        result = self.validate()
        self.assertEqual(result['wheel_count'], 30)
        self.assertTrue(result['offline'])
        self.assertTrue(result['hashes_required'])
        self.assertFalse(result['installation_performed'])
        self.assertFalse(result['native_runtime_qualified'])

    def test_resolution_rejects_missing_extra_and_duplicate_wheels(self):
        original = self.report['install']
        for rows, code in ((original[:-1], 'pip_install_roster'),
                            (original + original[:1], 'pip_install_roster'),
                            (original[:-1] + original[:1], 'pip_install_identity')):
            self.report['install'] = rows
            with self.subTest(code=code):
                with self.assertRaisesRegex(C.RuntimeInputError, '^' + code + '$'):
                    self.validate()

    def test_resolution_rejects_wrong_package_and_version(self):
        for key, value, code in (('name', 'substituted-package', 'pip_install_identity'),
                                 ('version', '9999', 'pip_install_version')):
            item = self.report['install'][0]['metadata']
            original = item[key]
            item[key] = value
            with self.subTest(key=key):
                with self.assertRaisesRegex(C.RuntimeInputError, '^' + code + '$'):
                    self.validate()
            item[key] = original

    def test_resolution_rejects_remote_aliased_and_substituted_wheel_paths(self):
        download = self.report['install'][0]['download_info']
        original = download['url']
        for value in ('https://example.test/a.whl', original + '?download=1',
                      original + '#fragment', original.replace('file:///', 'file://localhost/'),
                      original.replace('/wheelhouse/', '/another-wheelhouse/')):
            with self.subTest(value=value):
                download['url'] = value
                with self.assertRaisesRegex(C.RuntimeInputError, '^pip_local_wheel_url$'):
                    self.validate()

    def test_resolution_rejects_wrong_archive_digest(self):
        archive = self.report['install'][0]['download_info']['archive_info']
        archive['hashes']['sha256'] = '0' * 64
        with self.assertRaisesRegex(C.RuntimeInputError, '^pip_archive_hash$'):
            self.validate()

    def test_resolution_rejects_wrong_legacy_digest(self):
        self.report['install'][0]['download_info']['archive_info']['hash'] = 'sha256=' + '0' * 64
        with self.assertRaisesRegex(C.RuntimeInputError, '^pip_archive_hash$'):
            self.validate()

    def test_resolution_rejects_cross_target_environment(self):
        self.report['environment']['python_full_version'] = '3.12.16'
        with self.assertRaisesRegex(C.RuntimeInputError, '^pip_report_environment$'):
            self.validate()

    def test_native_target_cannot_silently_use_another_python(self):
        with mock.patch.object(M.platform, 'python_version', return_value='3.11.15'):
            with self.assertRaisesRegex(C.RuntimeInputError, '^native_python_platform$'):
                M._native_environment()

    def test_native_target_cannot_silently_use_another_os(self):
        with mock.patch.object(M.platform, 'python_version', return_value='3.11.16'), \
             mock.patch.object(M.platform, 'system', return_value='Linux'), \
             mock.patch.object(M.platform, 'machine', return_value='x86_64'), \
             mock.patch.object(M.platform, 'python_implementation', return_value='CPython'), \
             mock.patch.object(M.platform, 'freedesktop_os_release',
                               return_value={'ID': 'ubuntu', 'VERSION_ID': '22.04'}):
            with self.assertRaisesRegex(C.RuntimeInputError, '^native_os_release$'):
                M._native_environment()

    def test_pip_runs_isolated_offline_hash_enforced_dry_run(self):
        root = self.wheel_dir.parent
        calls = []
        def fake_run(command, **kwargs):
            calls.append((command, kwargs))
            report_path = Path(command[command.index('--report') + 1])
            report_path.write_bytes(C.encode(self.report))
            return subprocess.CompletedProcess(command, 0)
        with mock.patch.object(M, '_native_environment', return_value={'python': '3.11.16'}), \
             mock.patch.object(M.subprocess, 'run', side_effect=fake_run):
            result = M.resolve_native_dependencies(root, self.selection)
        self.assertEqual(result['wheel_count'], 30)
        command, kwargs = calls[0]
        for required in ('-I', '--isolated', '--no-index', '--require-hashes', '--dry-run',
                         '--ignore-installed', '--only-binary=:all:', '--no-cache-dir'):
            self.assertIn(required, command)
        for forbidden in ('--platform', '--python-version', '--target', '--prefix', '--user'):
            self.assertNotIn(forbidden, command)
        self.assertEqual(kwargs['env']['PIP_CONFIG_FILE'], os.devnull)
        self.assertIs(kwargs['stdin'], subprocess.DEVNULL)
        self.assertEqual(command[command.index('--find-links') + 1], str(self.wheel_dir))

    def test_pip_nonzero_and_timeout_fail_closed(self):
        with mock.patch.object(M, '_native_environment', return_value={}), \
             mock.patch.object(M.subprocess, 'run', return_value=subprocess.CompletedProcess([], 1)):
            with self.assertRaisesRegex(C.RuntimeInputError, '^pip_resolution_failed$'):
                M.resolve_native_dependencies(self.wheel_dir.parent, self.selection)
        with mock.patch.object(M, '_native_environment', return_value={}), \
             mock.patch.object(M.subprocess, 'run', side_effect=subprocess.TimeoutExpired([], 180)):
            with self.assertRaisesRegex(C.RuntimeInputError, '^pip_resolution_timeout$'):
                M.resolve_native_dependencies(self.wheel_dir.parent, self.selection)


if __name__ == '__main__':
    unittest.main()
