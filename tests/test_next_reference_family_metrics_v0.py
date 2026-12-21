"""Synthetic certificate-bound adapter tests; no model execution is claimed."""
from __future__ import annotations

import base64
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


M = load('family_metrics_under_test', 'tools/next_reference_family_metrics_v0.py')
F = load('family_metrics_contract_fixture', 'tools/next_reference_family_contract_v0.py')
C = F.C


class FamilyMetricsTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='synthetic-family-metrics-')
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.evidence = self.root / 'evidence'; self.evidence.mkdir()
        self.metrics = self.root / 'metrics'; self.metrics.mkdir()
        self.task = F.load_task(ROOT)
        self.workload = F.construct_workload(ROOT)
        self.make_capture()

    def put(self, name, value, *, output=False):
        path = (self.metrics if output else self.evidence) / name
        raw = M.encode_record(name, value) if output else C.encode(value)
        path.write_bytes(raw)
        return C.digest(raw)

    def make_capture(self, *, bad_parent=False, slow=False):
        self.context = {'repository': C.REPOSITORY, 'source_commit': 'a' * 40,
            'run_id': '60000000007', 'run_attempt': '1', 'workflow_path': F.WORKFLOW_PATH,
            'workflow_sha': 'a' * 40, 'actor': 'HKati', 'triggering_actor': 'HKati',
            'ref': 'refs/heads/main', 'event_name': 'workflow_dispatch', 'python_version': '3.11.16',
            'runner_image_os': 'ubuntu24', 'runner_image_version': '20261219.1.0'}
        sources = []
        for path in F.SOURCE_PATHS:
            raw = (ROOT / path).read_bytes()
            sources.append({'path': path, 'size_bytes': len(raw), 'sha256': C.digest(raw)})
        self.pre = {'record_type': 'next_reference_family_prelaunch_v0', 'context': self.context,
            'source_files': sources, 'preparation_anchor': copy.deepcopy(F.PREPARATION_ANCHOR),
            'preparation_receipt_sha256': self.put('preparation-check.json', {'synthetic': 'preparation'}),
            'full_workload_anchor': copy.deepcopy(F.FULL_ANCHOR),
            'full_workload_receipt_sha256': self.put('full-workload-check.json', {'synthetic': 'full_archive'}),
            'profile_sha256': F.PROFILE_SHA256,
            'workload_sha256': self.put('workload.json', self.workload),
            'installation_sha256': self.put('installation.json', {'synthetic': 'installation'}),
            'environment_inventory_sha256': 'b' * 64,
            'limits': copy.deepcopy(F.LIMITS), 'state': copy.deepcopy(F.STATE)}
        self.pre_sha = self.put('prelaunch.json', self.pre)
        binding = F.binding(C.encode(self.pre))
        oracle, _, _ = M._legacy({'root': ROOT}, False)
        prior, workers, tick = {}, [], 100
        self.original_responses = []
        for index in range(1, 8):
            tag = f'worker-{index:02d}'
            ready_sha = self.put(tag + '-ready.json', {'synthetic': 'ready', 'worker_index': index})
            checkpoint_sha = self.put(tag + '-input.json', {'synthetic': 'checkpoint', 'worker_index': index})
            started = tick + 1000; ready = started + 1000; tick = ready
            calls, response_hashes = [], []
            for slot in F.worker_occurrences(self.workload, index):
                selected = F.materialize(self.task, slot, prior)
                prompt = selected['messages'][1]['content']
                text = oracle._expected_response(json.loads(prompt), self.task['subject']['definition'])
                if bad_parent and slot['kind'] == 'family' and slot['input_id'] == 'mp-002':
                    text = 'WRONG ORIGINAL PARENT\n'
                config = {**F.GENERATION, 'max_new_tokens': 32}
                response = {'record_type': 'next_reference_family_response_v0', **slot,
                    'binding': binding, 'pid': 1000 + index,
                    'request_sha256': selected['request_sha256'], 'messages_sha256': selected['messages_sha256'],
                    'prompt_utf8': prompt, 'parent': selected['parent'], 'input_ids': [151644, 10, 151645],
                    'new_token_ids': [42, 151645], 'text': text,
                    'text_utf8_base64': base64.b64encode(text.encode()).decode(), 'stop_reason': 'eos',
                    'effective_generation_before': config, 'effective_generation_after': config, 'scored': False}
                name = f"{tag}-call-{slot['ordinal']:03d}.json"
                digest = self.put(name, response)
                raw = C.encode(response)
                if slot['kind'] == 'family': prior[slot['input_id']] = raw
                self.original_responses.append((name, response))
                authorization = tick + 1000
                end = authorization + (6_000_000_001 if slow else 10_000_001)
                calls.append({'ordinal': slot['ordinal'], 'occurrence_id': slot['occurrence_id'],
                    'authorization_ns': authorization, 'completed_ns': end,
                    'elapsed_ns': end - authorization, 'response_sha256': digest})
                response_hashes.append(digest); tick = end
            stopped = tick + 1000; completed = stopped + 1000; tick = completed
            observed = {'record_type': 'next_reference_family_worker_observation_v0', 'binding': binding,
                'worker_index': index, 'pid': 1000 + index, 'worker_exit_code': 0, 'stdout_tail_empty': True,
                'cleanup': {'client_reaped': True, 'cgroup_empty_or_removed': True},
                'calls': calls, 'started_ns': started, 'ready_ns': ready, 'stopped_ns': stopped,
                'completed_ns': completed, 'load_elapsed_ns': ready - started,
                'ready_sha256': ready_sha, 'worker_input_sha256': checkpoint_sha,
                'resources': {'synthetic': True}}
            observed_sha = self.put(tag + '-observation.json', observed)
            workers.append({'worker_index': index, 'pid': 1000 + index, 'unit': 'synthetic-' + tag,
                'observation_sha256': observed_sha, 'response_sha256': response_hashes,
                'ready_sha256': ready_sha, 'worker_input_sha256': checkpoint_sha,
                'calls': calls, **{key: observed[key] for key in ('started_ns', 'completed_ns',
                    'stopped_ns', 'load_elapsed_ns', 'resources')}})
        self.clock = {'record_type': 'next_reference_family_clock_v0', 'context': self.context,
            'binding': binding, 'start_utc': '2026-12-21T12:00:00Z', 'end_utc': '2026-12-21T13:00:00Z',
            'start_monotonic_ns': 100, 'end_monotonic_ns': tick + 1000}
        self.checked = {'record_type': 'next_reference_family_capture_check_v0',
            'context': self.context, 'prelaunch_sha256': self.pre_sha,
            'source_inventory_sha256': C.digest(C.encode(sources)), 'profile_sha256': F.PROFILE_SHA256,
            'installation_sha256': self.pre['installation_sha256'], 'workload_sha256': self.pre['workload_sha256'],
            'full_workload_receipt_sha256': self.pre['full_workload_receipt_sha256'],
            'clock_sha256': self.put('acquisition-clock.json', self.clock), 'fresh_worker_count': 7,
            'total_call_count': 202, 'family_call_count': 98, 'derived_call_count': 24,
            'warmup_call_count': 2, 'measured_call_count': 200, 'workers': workers,
            'installation_verified': True, 'model_loading_observed': True, 'inference_observed': True,
            'capture_completed': True, **F.STATE}
        self.check_sha = self.put('family-check.json', self.checked)

    def build(self):
        values = M.build_metrics(ROOT, self.evidence,
            expected_prelaunch_sha256=self.pre_sha, expected_check_sha256=self.check_sha)
        for name, value in values.items(): self.put(name, value, output=True)
        return values

    def verify(self):
        return M.verify_metrics(ROOT, self.evidence, expected_prelaunch_sha256=self.pre_sha,
                                expected_check_sha256=self.check_sha, metrics_dir=self.metrics)

    def test_complete_real_shape_nine_predicates_q4_independent_match(self):
        values = self.build(); receipt = self.verify()
        self.assertEqual(set(values), set(M.OUTPUT_FILES))
        self.assertEqual(receipt['verification_result'], 'VERIFIED')
        self.assertEqual(len(receipt['family_metric_pass']), 9)
        self.assertTrue(all(receipt['family_metric_pass'].values()))
        self.assertEqual(len(values['family-observations.json']['model']['records']), 98)
        self.assertFalse(values['family-model-report.json']['sanitizer_evaluated'])
        counts = values['q4-report.json']['counts']
        self.assertEqual(counts, {'n_planned': 202, 'n_warmup': 2, 'n_requests': 200,
                                 'n_eligible_requests': 200, 'n_excluded_requests': 0})
        self.assertEqual(values['q4-report.json']['metrics']['cost_mean_usd_per_request'],
                         {'numerator': '0', 'denominator': '1'})
        self.assertEqual(receipt['q4_independent_check']['verification_result'], 'MATCH')
        self.assertFalse(receipt['production_gate_eligible'])
        self.assertEqual(receipt['authority_effect'], 'none')

    def test_bad_original_parent_is_retained_and_child_consumes_it(self):
        self.make_capture(bad_parent=True)
        values = self.build(); receipt = self.verify()
        records = {r['occurrence_id']: r for r in values['family-observations.json']['model']['records']}
        self.assertEqual(records['mp-002']['response_utf8'], 'WRONG ORIGINAL PARENT\n')
        self.assertIn('WRONG ORIGINAL PARENT\\n', records['mp-041']['user_prompt_utf8'])
        self.assertEqual(records['mp-041']['response_utf8'], 'INVALID')
        self.assertEqual(receipt['verification_result'], 'VERIFIED')
        self.assertFalse(all(receipt['family_metric_pass'].values()))

    def test_slow_actual_calls_produce_valid_negative_q4(self):
        self.make_capture(slow=True)
        values = self.build(); receipt = self.verify()
        self.assertFalse(values['q4-report.json']['checks']['latency_p95'])
        self.assertFalse(receipt['q4_metric_pass'])
        self.assertEqual(receipt['verification_result'], 'VERIFIED')

    def test_go_boundary_rounds_outward_and_counts_eos(self):
        values = self.build()
        rows = values['q4-observations.json']['requests']
        for measured, worker_call in zip(rows, [c for w in self.checked['workers'] for c in w['calls']]):
            self.assertEqual(measured['t_start_ms'], worker_call['authorization_ns'] // 1000000)
            self.assertEqual(measured['t_end_ms'], (worker_call['completed_ns'] + 999999) // 1000000)
            self.assertEqual(measured['output_tokens'], 2)
        statuses = values['q4-report.json']['request_results']
        self.assertEqual([r['classification'] for r in statuses[:2]], ['WARMUP', 'WARMUP'])
        for index in (30, 60, 90, 120, 150, 180):
            self.assertEqual(statuses[index]['classification'], 'ELIGIBLE')
        self.assertIn('not measured', values['q4-plan.json']['pricing']['cost_basis'])

    def test_checker_does_not_call_metric_producer_or_producer_projection(self):
        self.build()
        with mock.patch.object(M, 'build_metrics', side_effect=AssertionError('producer called')), \
             mock.patch.object(M, '_project_producer', side_effect=AssertionError('projection called')), \
             mock.patch.object(M, '_q4_producer', side_effect=AssertionError('Q4 projection called')):
            self.assertEqual(self.verify()['verification_result'], 'VERIFIED')

    def test_false_family_pass_rejected_even_with_rehashed_output(self):
        self.make_capture(bad_parent=True)
        values = self.build()
        report = values['family-model-report.json']; report['metric_pass'] = True
        for gate in report['gates']: gate['metric_pass'] = True
        self.put('family-model-report.json', report, output=True)
        with self.assertRaisesRegex(ValueError, 'report_mismatch'): self.verify()

    def test_rewritten_response_projection_and_rehashed_report_rejected(self):
        values = self.build()
        observations = values['family-observations.json']
        observations['model']['records'][0]['response_utf8'] = 'substitute'
        digest = self.put('family-observations.json', observations, output=True)
        report = values['family-model-report.json']; report['bindings']['observations_sha256'] = digest
        self.put('family-model-report.json', report, output=True)
        with self.assertRaisesRegex(ValueError, 'projection_mismatch'): self.verify()

    def test_q4_timing_count_cost_and_warmup_claim_changes_rejected(self):
        values = self.build()
        for filename, mutate in (
            ('q4-plan.json', lambda x: x.update(warmup_n=3)),
            ('q4-observations.json', lambda x: x['requests'][3].update(t_end_ms=0)),
            ('q4-observations.json', lambda x: x['requests'][3].update(output_tokens=0)),
            ('q4-observations.json', lambda x: x['requests'][3].update(cost_usd='0.01')),
            ('q4-report.json', lambda x: x.update(metric_pass=not x['metric_pass'])),
        ):
            with self.subTest(filename=filename, mutation=mutate):
                changed = copy.deepcopy(values[filename]); mutate(changed)
                self.put(filename, changed, output=True)
                with self.assertRaises(ValueError): self.verify()
                self.put(filename, values[filename], output=True)

    def test_external_prelaunch_and_checker_anchors_cannot_be_replaced(self):
        self.build()
        for name in ('prelaunch.json', 'family-check.json'):
            original = (self.evidence / name).read_bytes()
            changed = json.loads(original); changed['context']['run_id'] = '60000000009'
            self.put(name, changed)
            with self.assertRaisesRegex(ValueError, 'external_binding'): self.verify()
            (self.evidence / name).write_bytes(original)

    def test_original_response_or_clock_tamper_rejected_by_native_receipt_binding(self):
        self.build()
        for name in ('worker-01-call-001.json', 'acquisition-clock.json'):
            original = (self.evidence / name).read_bytes()
            changed = json.loads(original)
            if name.startswith('worker'): changed['text'] = 'substituted'
            else: changed['end_utc'] = '2027-01-01T00:00:00Z'
            self.put(name, changed)
            with self.assertRaisesRegex(ValueError, 'external_binding'): self.verify()
            (self.evidence / name).write_bytes(original)

    def test_post_check_ready_checkpoint_and_installation_changes_rejected(self):
        self.build()
        for name in ('worker-01-ready.json', 'worker-02-input.json', 'installation.json',
                     'preparation-check.json', 'full-workload-check.json'):
            with self.subTest(name=name):
                original = (self.evidence / name).read_bytes()
                self.put(name, {'substituted': True})
                with self.assertRaisesRegex(ValueError, 'external_binding'): self.verify()
                (self.evidence / name).write_bytes(original)

    def test_missing_and_symlink_outputs_rejected(self):
        self.build()
        path = self.metrics / 'q4-report.json'; raw = path.read_bytes(); path.unlink()
        with self.assertRaises(ValueError): self.verify()
        target = self.root / 'outside.json'; target.write_bytes(raw); path.symlink_to(target)
        with self.assertRaises(ValueError): self.verify()

    def test_cli_writes_exact_six_files_and_does_not_replace_destination(self):
        output = self.root / 'cli-result'
        arguments = ['produce-and-verify', '--source-root', str(ROOT), '--evidence-dir', str(self.evidence),
            '--expected-prelaunch-sha256', self.pre_sha, '--expected-check-sha256', self.check_sha,
            '--output-dir', str(output)]
        self.assertEqual(M.main(arguments), 0)
        self.assertEqual({p.name for p in output.iterdir()}, set(M.FINAL_OUTPUT_FILES))
        before = {p.name: p.read_bytes() for p in output.iterdir()}
        self.assertEqual(M.main(arguments), 2)
        self.assertEqual(before, {p.name: p.read_bytes() for p in output.iterdir()})


if __name__ == '__main__':
    unittest.main()
