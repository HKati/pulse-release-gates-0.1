"""Preserved Qwen family acquisition and actual-source offline replay checks.

These tests never load the model or repeat native tokenizer/installation checks.
The two-process control executes the existing metric CLI on the verified
original response and timing records and compares every output byte.
"""
from __future__ import annotations

import base64
import copy
import importlib.util
import io
import json
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import warnings
import zipfile


ROOT = Path(__file__).resolve().parents[1]
HELPER_PATH = ROOT / 'tools/check_next_reference_family_archive_v0.py'
METRICS_PATH = ROOT / 'tools/next_reference_family_metrics_v0.py'


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


A = load('_family_archive_under_test_v0', HELPER_PATH)
C, M = A.C, A.M


class FamilyArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = ROOT / A.FAMILY_ARCHIVE_PATH
        cls.raw = cls.path.read_bytes()
        cls.payloads = A._read_archive(cls.raw)
        # All copies used below start from the independently accepted original.
        cls.receipt = A.verify_archive(cls.path, ROOT)
        cls.pre = C.strict_json(cls.payloads['prelaunch.json'])

    def materialize(self, root):
        evidence = root / 'evidence'
        for name, raw in self.payloads.items():
            path = evidence / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
        return evidence, evidence / 'source'

    def metric_copies(self, root):
        output = root / 'metrics'
        output.mkdir()
        for name in M.FINAL_OUTPUT_FILES:
            (output / name).write_bytes(self.payloads[name])
        return output

    def verify_metrics(self, evidence, source, metrics):
        return M.verify_metrics(
            source, evidence,
            expected_prelaunch_sha256=C.digest(self.payloads['prelaunch.json']),
            expected_check_sha256=C.digest(self.payloads['family-check.json']),
            metrics_dir=metrics,
        )

    def cli(self, archive, output, source=ROOT):
        return subprocess.run(
            [sys.executable, '-B', str(HELPER_PATH), '--archive', str(archive),
             '--source-root', str(source), '--output', str(output)],
            cwd=ROOT, capture_output=True, timeout=120,
        )

    def repack(self, *, rename=None, symlink=None, compact=False, payload_overrides=None):
        stream = io.BytesIO()
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', UserWarning)
            with zipfile.ZipFile(stream, 'w') as archive:
                for name, raw in self.payloads.items():
                    if compact:
                        raw = b'Explicit structural ZIP fixture\n'
                    if payload_overrides and name in payload_overrides:
                        raw = payload_overrides[name]
                    selected = rename.get(name, name) if rename else name
                    info = zipfile.ZipInfo(selected)
                    info.create_system = 3
                    info.external_attr = (stat.S_IFREG | 0o644) << 16
                    if name == symlink:
                        info.external_attr = (stat.S_IFLNK | 0o777) << 16
                        raw = b'../outside'
                    archive.writestr(info, raw, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        return stream.getvalue()

    def test_complete_original_preserves_negative_metric_outcomes(self):
        result = self.receipt
        self.assertEqual(result['verification_result'], 'VERIFIED')
        for name in ('archive_byte_binding_verified', 'preserved_report_bindings_verified',
                     'source_bytes_verified', 'workload_reconstructed', 'offline_metrics_verified'):
            self.assertTrue(result[name], name)
        for name, expected in (
            ('archive_member_count', 346), ('evidence_entry_count', 345),
            ('source_file_count', 77), ('fresh_worker_count', 7),
            ('total_call_count', 202), ('family_call_count', 98),
            ('derived_call_count', 24), ('warmup_call_count', 2),
            ('measured_call_count', 200),
        ):
            self.assertEqual(result[name], expected, name)
        original_family = C.strict_json(self.payloads['family-model-report.json'])
        expected_gates = {row['gate_id']: row['metric_pass'] for row in original_family['gates']}
        self.assertEqual(result['family_metric_pass'], expected_gates)
        self.assertEqual(len(expected_gates), 9)
        self.assertFalse(any(expected_gates.values()))
        self.assertFalse(original_family['sanitizer_evaluated'])
        self.assertEqual(sum(row['response_conforms'] for row in original_family['occurrences']), 30)
        responses = [C.strict_json(raw) for name, raw in self.payloads.items()
                     if name.startswith('worker-') and '-call-' in name]
        self.assertEqual(len(responses), 202)
        self.assertTrue(all(row['stop_reason'] == 'eos' for row in responses))
        self.assertEqual(sum(len(C.strict_json(self.payloads[f'worker-{i:02d}-input.json'])['parents'])
                             for i in range(1, 8)), 8)
        original_q4 = C.strict_json(self.payloads['q4-report.json'])
        self.assertEqual(result['q4_counts'], original_q4['counts'])
        self.assertEqual(result['q4_metrics'], original_q4['metrics'])
        self.assertFalse(result['q4_metric_pass'])
        self.assertEqual(result['q4_counts']['n_eligible_requests'], 200)
        self.assertEqual(result['q4_counts']['n_excluded_requests'], 0)
        self.assertEqual(result['q4_metrics']['latency_p95_ms'], 3970)
        self.assertEqual(result['q4_metrics']['cost_mean_usd_per_request'],
                         {'numerator': '0', 'denominator': '1'})
        for name in ('native_execution_repeated', 'native_tokenization_repeated',
                     'native_decoding_repeated', 'installed_environment_reverified',
                     'capture_authorized', 'production_gate_eligible'):
            self.assertFalse(result[name], name)
        self.assertIsNone(result['metric_result'])
        self.assertEqual(result['release_applicability'], 'UNESTABLISHED')
        self.assertEqual(result['authority_effect'], 'none')
        docs = ROOT / 'docs/compute/next_reference_family_v0'
        self.assertEqual((docs / 'family-archive-check.json').read_bytes(), C.encode(result))
        observed = C.strict_json((docs / 'family-acquisition-observed.json').read_bytes())
        self.assertEqual(observed['archive_inventory']['sha256'], C.digest(self.raw))
        self.assertEqual(observed['archive_inventory']['size_bytes'], len(self.raw))
        self.assertEqual(observed['metric_observations']['family_gates'], [
            {'gate_id': row['gate_id'], 'metric_pass': row['metric_pass'],
             'case_count': len(row['cases']),
             'passing_case_count': sum(case['metric_pass'] for case in row['cases']),
             'required_occurrence_count': len(row['required_occurrence_ids'])}
            for row in original_family['gates']])
        for key in ('q4_counts', 'q4_metrics', 'q4_metric_pass'):
            self.assertEqual(observed['metric_observations'][key], result[key])
        replay_raw = (docs / observed['local_metric_replay']['path']).read_bytes()
        self.assertEqual(C.digest(replay_raw), observed['local_metric_replay']['sha256'])
        replay = C.strict_json(replay_raw)
        self.assertEqual(replay['family_metric_pass'], expected_gates)
        self.assertEqual(replay['q4_metric_pass'], result['q4_metric_pass'])
        self.assertEqual(len(replay['processes']), 2)
        self.assertNotEqual(replay['processes'][0]['pid'], replay['processes'][1]['pid'])
        expected_outputs = {name: {'size_bytes': len(self.payloads[name]),
                                  'sha256': C.digest(self.payloads[name])}
                            for name in M.FINAL_OUTPUT_FILES}
        for process in replay['processes']:
            self.assertEqual(process['exit_code'], 0)
            self.assertEqual(process['output_bindings'], expected_outputs)

    def test_verification_leaves_original_archive_and_selected_source_bytes_unchanged(self):
        before = {row['path']: (ROOT / row['path']).read_bytes() for row in self.pre['source_files']}
        self.assertEqual(A.verify_archive(self.path, ROOT), self.receipt)
        self.assertEqual(self.path.read_bytes(), self.raw)
        self.assertEqual({name: (ROOT / name).read_bytes() for name in before}, before)

    def test_stale_outer_identity_and_repacked_original_are_rejected(self):
        modified = bytearray(self.raw)
        modified[100] ^= 1
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'changed.zip'
            for raw in (bytes(modified), self.raw[:-1], self.raw + b'x', self.repack()):
                with self.subTest(length=len(raw)):
                    path.write_bytes(raw)
                    with self.assertRaises(ValueError):
                        A.verify_archive(path, ROOT)

    def test_archive_symlink_and_symlinked_parent_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            direct = root / 'archive.zip'
            direct.symlink_to(self.path)
            parent = root / 'parent'
            parent.symlink_to(self.path.parent, target_is_directory=True)
            for path in (direct, parent / self.path.name):
                with self.subTest(path=path), self.assertRaises(ValueError):
                    A.verify_archive(path, ROOT)

    def test_duplicate_traversal_absolute_and_symlink_archive_members_are_rejected(self):
        names = list(self.payloads)
        # Small payloads keep this parser test below the original outer size
        # bound, so each rejection exercises member safety rather than size.
        self.assertEqual(len(A._read_archive(self.repack(compact=True))), len(self.payloads))
        bad_archives = (
            (self.repack(rename={names[-1]: names[0]}, compact=True), 'roster'),
            (self.repack(rename={names[-1]: '../escape.json'}, compact=True), 'relative_path'),
            (self.repack(rename={names[-1]: '/outside.json'}, compact=True), 'relative_path'),
            (self.repack(symlink=names[-1], compact=True), 'member'),
        )
        for raw, reason in bad_archives:
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                A._read_archive(raw)

    def test_larger_outer_archive_does_not_expand_frozen_member_or_source_boundaries(self):
        self.assertEqual(C.MAX_SOURCE_BYTES, 4194304)
        self.assertGreater(len(self.raw), C.MAX_SOURCE_BYTES)
        self.assertNotIn(str(HELPER_PATH.relative_to(ROOT)), A.F.SOURCE_PATHS)
        self.assertNotIn(A.FAMILY_ARCHIVE_PATH, A.F.SOURCE_PATHS)
        name = 'worker-01-call-001.json'
        at_limit = self.repack(compact=True, payload_overrides={name: b'x' * C.MAX_SOURCE_BYTES})
        self.assertEqual(len(A._read_archive(at_limit)[name]), C.MAX_SOURCE_BYTES)
        over_limit = self.repack(compact=True,
                                 payload_overrides={name: b'x' * (C.MAX_SOURCE_BYTES + 1)})
        with self.assertRaisesRegex(ValueError, 'member'):
            A._read_archive(over_limit)

    def test_missing_extra_and_changed_evidence_are_rejected(self):
        missing, extra, changed = (dict(self.payloads) for _ in range(3))
        del missing['worker-01-call-001.json']
        extra['unselected.json'] = b'{}\n'
        value = C.strict_json(changed['worker-01-call-001.json'])
        value['text'] = 'substituted complete response'
        value['text_utf8_base64'] = base64.b64encode(value['text'].encode()).decode()
        changed['worker-01-call-001.json'] = C.encode(value)
        for payloads in (missing, extra, changed):
            with self.subTest(count=len(payloads)), self.assertRaises(ValueError):
                A._review(payloads, ROOT)

    def test_rebound_run_and_parent_checkpoint_are_rejected(self):
        for name in ('family-acquisition.json', 'family-check.json', 'prelaunch.json',
                     'worker-02-input.json'):
            payloads = dict(self.payloads)
            value = C.strict_json(payloads[name])
            if name.endswith('-input.json'):
                parent = value['parents'][0]
                parent['response']['text'] = 'invented predecessor'
                parent['response']['text_utf8_base64'] = base64.b64encode(
                    parent['response']['text'].encode()).decode()
                parent['response_record_sha256'] = C.digest(C.encode(parent['response']))
            else:
                value['context']['run_id'] = '51045287531'
            payloads[name] = C.encode(value)
            with self.subTest(name=name), self.assertRaises(ValueError):
                A._review(payloads, ROOT)

    def test_self_consistent_parent_transfer_cannot_replace_the_actual_predecessor(self):
        # Exercise the reconstruction seam beyond the immutable outer anchors.
        # Only the transferred copy changes; the earlier original remains exact.
        payloads = dict(self.payloads)
        checkpoint = C.strict_json(payloads['worker-02-input.json'])
        parent = checkpoint['parents'][0]
        parent['response']['text'] = 'invented predecessor'
        parent['response']['text_utf8_base64'] = base64.b64encode(
            parent['response']['text'].encode()).decode()
        parent['response_record_sha256'] = C.digest(C.encode(parent['response']))
        payloads['worker-02-input.json'] = C.encode(checkpoint)
        checkpoint_sha = C.digest(payloads['worker-02-input.json'])
        ready = C.strict_json(payloads['worker-02-ready.json'])
        ready['worker_input_sha256'] = checkpoint_sha
        payloads['worker-02-ready.json'] = C.encode(ready)
        ready_sha = C.digest(payloads['worker-02-ready.json'])
        observed = C.strict_json(payloads['worker-02-observation.json'])
        observed['worker_input_sha256'] = checkpoint_sha
        observed['ready_sha256'] = ready_sha
        payloads['worker-02-observation.json'] = C.encode(observed)
        checked = C.strict_json(payloads['family-check.json'])
        checked['workers'][1].update(worker_input_sha256=checkpoint_sha,
                                    ready_sha256=ready_sha,
                                    observation_sha256=C.digest(payloads['worker-02-observation.json']))
        with self.assertRaisesRegex(ValueError, 'checkpoint'):
            A._review_capture(payloads, copy.deepcopy(self.pre),
                              C.strict_json(payloads['family-acquisition.json']), checked, ROOT)

    def test_rehashed_failed_worker_cannot_be_accepted_as_complete_capture(self):
        payloads = dict(self.payloads)
        observed = C.strict_json(payloads['worker-02-observation.json'])
        observed['worker_exit_code'] = 1
        payloads['worker-02-observation.json'] = C.encode(observed)
        checked = C.strict_json(payloads['family-check.json'])
        checked['workers'][1]['observation_sha256'] = C.digest(payloads['worker-02-observation.json'])
        with self.assertRaisesRegex(ValueError, 'exit'):
            A._review_capture(payloads, copy.deepcopy(self.pre),
                              C.strict_json(payloads['family-acquisition.json']), checked, ROOT)

    def test_changed_or_symlinked_current_source_is_rejected(self):
        selected = 'tools/next_reference_family_metrics_v0.py'
        with tempfile.TemporaryDirectory() as tmp:
            _evidence, source = self.materialize(Path(tmp))
            path = source / selected
            original = path.read_bytes()
            path.write_bytes(original + b'\n# substituted source\n')
            with self.assertRaises(ValueError):
                A.verify_archive(self.path, source)
            path.unlink()
            path.symlink_to(ROOT / selected)
            with self.assertRaises(ValueError):
                A.verify_archive(self.path, source)

    def test_recorded_runtime_modes_and_original_raw_hashes_cannot_be_substituted(self):
        for scenario, reason in (
            ('original_mode', 'original_runtime_scope'),
            ('metadata_mode', 'runtime_check_relation'),
            ('pip_bytes', 'installation_binding'),
            ('bootstrap_bytes', 'installation_binding'),
            ('installed_inventory', 'installation_binding'),
            ('selected_wheel_hash', 'prepared_wheel_binding'),
        ):
            payloads, pre = dict(self.payloads), copy.deepcopy(self.pre)
            if scenario == 'original_mode':
                value = C.strict_json(payloads['original-runtime-check.json'])
                value['check_mode'] = 'metadata_only'
                payloads['original-runtime-check.json'] = C.encode(value)
            elif scenario == 'metadata_mode':
                value = C.strict_json(payloads['preparation-check.json'])
                value['check_mode'] = 'native_dependency_resolution'
                payloads['preparation-check.json'] = C.encode(value)
                pre['preparation_receipt_sha256'] = C.digest(payloads['preparation-check.json'])
            elif scenario == 'pip_bytes':
                payloads['pip-report.json'] += b'\n'
            elif scenario == 'bootstrap_bytes':
                value = C.strict_json(payloads['bootstrap.json'])
                value[0]['sha256'] = '0' * 64
                payloads['bootstrap.json'] = C.encode(value)
            elif scenario == 'installed_inventory':
                value = C.strict_json(payloads['installation.json'])
                value['inventory'][0]['sha256'] = '0' * 64
                payloads['installation.json'] = C.encode(value)
                pre['installation_sha256'] = C.digest(payloads['installation.json'])
            else:
                value = C.strict_json(payloads['original-runtime-check.json'])
                value['native_dependency_resolution']['wheels'][0]['sha256'] = '0' * 64
                payloads['original-runtime-check.json'] = C.encode(value)
            with self.subTest(scenario=scenario), self.assertRaisesRegex(ValueError, reason):
                A._review_runtime(payloads, pre)

    def test_rehashed_false_family_pass_is_independently_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            evidence, source = self.materialize(root)
            metrics = self.metric_copies(root)
            report = C.strict_json(self.payloads['family-model-report.json'])
            report['metric_pass'] = True
            for gate in report['gates']:
                gate['metric_pass'] = True
                for case in gate['cases']:
                    case['metric_pass'] = True
                    case['checks'] = dict.fromkeys(case['checks'], True)
            raw = M.encode_record('family-model-report.json', report)
            (metrics / 'family-model-report.json').write_bytes(raw)
            # A matching submitted receipt cannot authenticate forged arithmetic.
            claimed = C.strict_json(self.payloads['metrics-check.json'])
            claimed['family_metric_pass'] = dict.fromkeys(claimed['family_metric_pass'], True)
            claimed['family_report_sha256'] = C.digest(raw)
            claimed['output_bindings']['family-model-report.json'] = {
                'sha256': C.digest(raw), 'size_bytes': len(raw)}
            (metrics / 'metrics-check.json').write_bytes(M.encode_record('metrics-check.json', claimed))
            self.assertEqual(claimed['family_report_sha256'], C.digest(
                (metrics / 'family-model-report.json').read_bytes()))
            with self.assertRaisesRegex(ValueError, 'report_mismatch'):
                self.verify_metrics(evidence, source, metrics)

    def test_archive_verification_never_imports_or_calls_metric_producers(self):
        original_loader = importlib.util.spec_from_file_location
        forbidden = {'build_required_gate_family_report_v0.py', 'build_q4_request_report_v0.py',
                     'run_next_reference_family_subject_v0.py', 'acquire_next_reference_family_v0.py'}

        def guarded_loader(name, location, *args, **kwargs):
            self.assertNotIn(Path(location).name, forbidden)
            return original_loader(name, location, *args, **kwargs)

        with mock.patch.object(importlib.util, 'spec_from_file_location', side_effect=guarded_loader), \
             mock.patch.object(M, 'build_metrics', side_effect=AssertionError('metric producer called')), \
             mock.patch.object(M, '_project_producer', side_effect=AssertionError('family producer called')), \
             mock.patch.object(M, '_q4_producer', side_effect=AssertionError('Q4 producer called')):
            self.assertEqual(A.verify_archive(self.path, ROOT), self.receipt)

    def test_cli_writes_exact_receipt_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'receipt.json'
            completed = self.cli(self.path, output)
            self.assertEqual(completed.returncode, 0, completed.stderr.decode())
            expected = C.encode(self.receipt)
            self.assertEqual(output.read_bytes(), expected)
            repeated = self.cli(self.path, output)
            self.assertNotEqual(repeated.returncode, 0)
            self.assertEqual(output.read_bytes(), expected)

    def test_cli_failure_creates_no_accepted_receipt_and_does_not_follow_output_symlinks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            broken = root / 'broken.zip'
            broken.write_bytes(self.raw[:-1])
            output = root / 'receipt.json'
            self.assertNotEqual(self.cli(broken, output).returncode, 0)
            self.assertFalse(output.exists())
            protected = root / 'protected.json'
            protected.write_bytes(b'original destination\n')
            output.symlink_to(protected)
            self.assertNotEqual(self.cli(self.path, output).returncode, 0)
            self.assertEqual(protected.read_bytes(), b'original destination\n')
            self.assertTrue(output.is_symlink())

    def test_two_fresh_metric_cli_processes_reproduce_all_six_original_outputs(self):
        with tempfile.TemporaryDirectory(prefix='actual-family-metric-replays-') as tmp:
            root = Path(tmp)
            evidence, source = self.materialize(root)
            with mock.patch.object(sys, 'dont_write_bytecode', True):
                self.assertEqual(A.verify_archive(self.path, source), self.receipt)
            baseline = {name: (evidence / name).read_bytes() for name in self.payloads}
            processes, outputs = [], []
            try:
                for index in (1, 2):
                    output = root / f'replay-{index}'
                    outputs.append(output)
                    processes.append(subprocess.Popen(
                        [sys.executable, '-B', str(METRICS_PATH), 'produce-and-verify',
                         '--source-root', str(source), '--evidence-dir', str(evidence),
                         '--expected-prelaunch-sha256', C.digest(self.payloads['prelaunch.json']),
                         '--expected-check-sha256', C.digest(self.payloads['family-check.json']),
                         '--output-dir', str(output)],
                        cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    ))
                self.assertNotEqual(processes[0].pid, processes[1].pid)
                for process in processes:
                    stdout, stderr = process.communicate(timeout=120)
                    self.assertEqual(process.returncode, 0, stderr.decode())
                    self.assertEqual(json.loads(stdout)['verification_result'], 'VERIFIED')
                self.assertEqual(len(M.FINAL_OUTPUT_FILES), 6)
                for output in outputs:
                    self.assertEqual(sorted(path.name for path in output.iterdir()),
                                     sorted(M.FINAL_OUTPUT_FILES))
                for name in M.FINAL_OUTPUT_FILES:
                    first, second = ((output / name).read_bytes() for output in outputs)
                    self.assertEqual(first, second, name)
                    self.assertEqual(first, self.payloads[name], name)
                self.assertEqual({name: (evidence / name).read_bytes() for name in baseline}, baseline)
                self.assertEqual(sorted(str(path.relative_to(evidence)) for path in evidence.rglob('*')
                                        if path.is_file()), sorted(self.payloads))
                self.assertEqual(self.path.read_bytes(), self.raw)
            finally:
                for process in processes:
                    if process.poll() is None:
                        process.kill()
                    process.communicate()


if __name__ == '__main__':
    unittest.main()
