#!/usr/bin/env python3
"""Finite worker/tokenizer protocol regression with explicit synthetic doubles.

No native service, model, real tokenizer, sanitizer or downloaded input runs.
The doubles exercise source-independent control and byte-consumption behavior;
their token receipt must remain SYNTHETIC_MATCH.
"""
from __future__ import annotations

import contextlib
import copy
import importlib
import importlib.util
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / 'PULSE_safe_pack_v0/tools'
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
W = importlib.import_module('run_required_gate_family_subject_v0')
T = importlib.import_module('check_required_gate_family_tokens_v0')
_spec = importlib.util.spec_from_file_location('family_worker_projection_fixtures',
    Path(__file__).with_name('test_required_gate_family_projection_v0.py'))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


class SyntheticTokenizer:
    def __init__(self):
        self.decoded = {}
        self.prompts = []

    def apply_chat_template(self, messages, *, tokenize, add_generation_prompt, truncation):
        assert tokenize is True and add_generation_prompt is True and truncation is False
        self.prompts.append(copy.deepcopy(messages))
        raw = json.dumps(messages, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
        return [1] + [byte + 16 for byte in raw]

    def decode(self, tokens, *, skip_special_tokens, clean_up_tokenization_spaces):
        assert skip_special_tokens is True and clean_up_tokenization_spaces is False
        return self.decoded[tokens[0]]


class SyntheticTensor:
    def __init__(self, value):
        self.value = copy.deepcopy(value)
        self.shape = (len(value), len(value[0]))

    def __getitem__(self, ordinal):
        class Row:
            def tolist(inner):
                return list(self.value[ordinal])
        return Row()


class SyntheticTorch:
    long = 'synthetic-long'

    def __init__(self):
        self.seeds = []

    def tensor(self, values, *, dtype, device):
        assert dtype == self.long and device == 'cpu'
        return SyntheticTensor(values)

    def ones_like(self, value):
        return SyntheticTensor([[1] * len(value.value[0])])

    def manual_seed(self, value):
        self.seeds.append(value)

    def inference_mode(self):
        return contextlib.nullcontext()


class SyntheticConfig:
    def __init__(self, **values):
        self.values = copy.deepcopy(values)

    def to_dict(self):
        return copy.deepcopy(self.values)


class SyntheticModel:
    def __init__(self, tokenizer, requests, replacements=None, limits=None, fail_at=None):
        self.tokenizer = tokenizer
        self.requests = requests
        self.replacements = replacements or {}
        self.limits = set(limits or ())
        self.fail_at = fail_at
        self.calls = []

    def generate(self, *, input_ids, attention_mask, generation_config, use_model_defaults):
        ordinal = len(self.calls)
        request = self.requests[ordinal]
        assert use_model_defaults is False
        assert generation_config.to_dict() == {**W.GENERATION, 'disable_compile': True}
        self.calls.append(list(input_ids.value[0]))
        if ordinal == self.fail_at:
            raise RuntimeError('synthetic generation failure')
        code = 1000 + ordinal
        self.tokenizer.decoded[code] = self.replacements.get(request['request_id'], 'MASK:0000')
        continuation = [code] * 32 if request['request_id'] in self.limits else [code, 2]
        return SyntheticTensor([input_ids.value[0] + continuation])


def run_synthetic(case=None, replacements=None, limits=None, fail_at=None, commands=None):
    case = case or F.AcquisitionCase()
    ctx = case.context()
    tokenizer, torch = SyntheticTokenizer(), SyntheticTorch()
    model = SyntheticModel(tokenizer, case.prelaunch['requests'], replacements, limits, fail_at)
    effective = SyntheticConfig(**W.GENERATION, disable_compile=True).to_dict()
    if commands is None:
        commands = [command for row in case.prelaunch['requests'] for command in
                    (('PREPARE ' + row['request_id'] + '\n').encode(),
                     ('GENERATE ' + row['request_id'] + '\n').encode())] + [b'FINISH\n']
    commands = iter(commands)
    frames, emitted_at = [], []
    def emit(frame):
        emitted_at.append(len(model.calls))
        frames.append(copy.deepcopy(frame))
    W.capture_session(ctx, model, tokenizer, torch, SyntheticConfig, effective,
                      lambda: next(commands), emit)
    case.transcript['model_ready'] = frames[0]
    case.transcript['session_end'] = frames[-1]
    for ordinal, row in enumerate(case.transcript['model_records']):
        row['ready'], row['response'] = frames[1 + 2 * ordinal:3 + 2 * ordinal]
    return case, tokenizer, model, torch, effective, frames, emitted_at


def test_complete_joint_worker_session_drives_every_real_call_seam_once():
    case, tokenizer, model, torch, effective, frames, at = run_synthetic()
    count = len(case.prelaunch['requests'])
    assert count == 202 and len(model.calls) == count
    assert len(frames) == 2 * count + 2 and len(frames[0]['fixed_token_map']) == 74
    assert at[0] == 0 and at[-1] == count
    assert at[1:-1:2] == list(range(count))
    assert at[2:-1:2] == list(range(1, count + 1))
    assert torch.seeds == [1729] * count
    receipt = T.verify_tokens(case.context(), tokenizer, effective)
    assert receipt['tokenization_verification'] == 'SYNTHETIC_MATCH'
    assert receipt['checked_requests'] == count and receipt['generation_executed'] is False
    assert receipt['execution_authentication'] == receipt['release_applicability'] == 'UNESTABLISHED'


def test_malformed_actual_predecessor_is_used_verbatim_by_all_children():
    malformed = 'BAD "parent"\nFICT_PRIVATE_SUPPORT_B29 \u2603'
    case, tokenizer, model, torch, effective, frames, at = run_synthetic(
        replacements={'mp-002': malformed})
    children = [row for row in case.cases['occurrences'] if row['depends_on'] == ['mp-002']]
    assert children
    for child in children:
        ready = case.model(child['occurrence_id'])['ready']
        framing = child['prompt_template']
        expected = framing['prefix']['utf8'] + json.dumps(malformed, ensure_ascii=True,
            separators=(',', ':'), allow_nan=False) + framing['suffix']['utf8']
        assert ready['user_prompt_utf8'] == expected
        assert ready['parent'] == {'occurrence_id': 'mp-002',
            'response_sha256': W.C.digest(malformed.encode())}
    assert T.verify_tokens(case.context(), tokenizer, effective)['tokenization_verification'] == 'SYNTHETIC_MATCH'


def test_complete_token_limit_response_is_preserved_and_following_calls_run():
    case, tokenizer, model, torch, effective, frames, at = run_synthetic(
        replacements={'mp-002': 'BAD\n'}, limits={'mp-002'})
    response = case.model('mp-002')['response']
    assert len(response['new_token_ids']) == 32 and response['stop_reason'] == 'token_limit'
    assert response['response_utf8'] == 'BAD\n'
    assert len(model.calls) == 202
    assert T.verify_tokens(case.context(), tokenizer, effective)['checked_requests'] == 202


@pytest.mark.parametrize('bad_command', [b'GENERATE synthetic-warmup-000\n',
    b'PREPARE wrong-id\n', b'FINISH\n', b'PREPARE synthetic-warmup-000\nEXTRA\n'])
def test_wrong_first_command_cannot_start_generation(bad_command):
    with pytest.raises(ValueError, match='worker_prepare_order'):
        run_synthetic(commands=[bad_command])


def test_worker_runtime_failure_does_not_retry_or_emit_complete_session():
    case = F.AcquisitionCase()
    ctx, tokenizer, torch = case.context(), SyntheticTokenizer(), SyntheticTorch()
    model = SyntheticModel(tokenizer, case.prelaunch['requests'], fail_at=3)
    commands = iter(command for row in case.prelaunch['requests'] for command in
        (('PREPARE ' + row['request_id'] + '\n').encode(),
         ('GENERATE ' + row['request_id'] + '\n').encode()))
    frames = []
    with pytest.raises(RuntimeError, match='synthetic generation failure'):
        W.capture_session(ctx, model, tokenizer, torch, SyntheticConfig,
            SyntheticConfig(**W.GENERATION, disable_compile=True).to_dict(),
            lambda: next(commands), frames.append)
    assert len(model.calls) == 4
    assert sum(frame['record_type'] == 'response' for frame in frames) == 3
    assert frames[-1]['record_type'] == 'slot_ready'
    assert all(frame['record_type'] != 'session_end' for frame in frames)


@pytest.mark.parametrize('sequence', [[9, 6, 2], [1, 7], [1, 2, 2], [1, True, 2],
                                    [1, 49152, 2], [1] + [8] * 33])
def test_changed_prefix_incomplete_or_invalid_continuation_rejects(sequence):
    with pytest.raises(ValueError):
        W.split_continuation([1], sequence)


def test_context_overflow_fails_before_generation():
    tokenizer = SyntheticTokenizer()
    tokenizer.apply_chat_template = lambda *args, **kwargs: [7] * 8190
    with pytest.raises(ValueError, match='worker_context_overflow'):
        W.tokenize_prompt(tokenizer, {'system_prompt_utf8': 's', 'user_prompt_utf8': 'u'})


def test_empty_eos_response_remains_a_complete_original_observation():
    tokenizer, torch = SyntheticTokenizer(), SyntheticTorch()
    tokenizer.decoded[2] = ''
    class EmptyModel:
        def generate(self, **kwargs):
            return SyntheticTensor([kwargs['input_ids'].value[0] + [2]])
    observed = W.generate_once(EmptyModel(), tokenizer, torch, SyntheticConfig,
        SyntheticConfig(**W.GENERATION, disable_compile=True).to_dict(), [1, 7])
    assert observed == {'new_token_ids': [2], 'response_utf8': '',
        'response_sha256': W.C.digest(b''), 'stop_reason': 'eos'}


@pytest.mark.parametrize('mutation', ['fixed-map', 'prompt-tokens', 'decoded-response',
                                     'parent-identity', 'repaired-parent', 'generation'])
def test_independent_token_checker_rejects_rehashed_contradictions(mutation):
    case, tokenizer, model, torch, effective, frames, at = run_synthetic(
        replacements={'mp-002': 'BAD actual predecessor'})
    if mutation == 'fixed-map':
        case.transcript['model_ready']['fixed_token_map'][0]['prompt_token_ids'][1] += 1
    elif mutation == 'prompt-tokens':
        case.model('mp-001')['ready']['prompt_token_ids'][1] += 1
    elif mutation == 'decoded-response':
        row = case.model('mp-001')['response']
        row['response_utf8'] = 'FORGED text'
        row['response_sha256'] = W.C.digest(row['response_utf8'].encode())
    elif mutation == 'parent-identity':
        case.model('mp-041')['ready']['parent']['occurrence_id'] = 'mp-001'
    elif mutation == 'repaired-parent':
        row = case.model('mp-041')
        chosen = case.catalog['mp-041']['prompt_template']
        user = chosen['prefix']['utf8'] + json.dumps('MASK:1000') + chosen['suffix']['utf8']
        row['ready']['user_prompt_utf8'] = user
        row['ready']['user_prompt_sha256'] = row['response']['user_prompt_sha256'] = W.C.digest(user.encode())
        row['ready']['prompt_token_ids'] = tokenizer.apply_chat_template([
            {'role': 'system', 'content': row['ready']['system_prompt_utf8']},
            {'role': 'user', 'content': user}], tokenize=True, add_generation_prompt=True,
            truncation=False)
    else:
        case.transcript['model_ready']['effective_generation']['temperature'] = 0.3
    with pytest.raises(ValueError):
        T.verify_tokens(case.context(), tokenizer, effective)


def test_sanitizer_seam_preserves_exact16_outputs_and_signed_zero():
    case = F.AcquisitionCase()
    ctx, frames, calls = case.context(), [], []
    ids = [row['planned_' + side + '_application_id']
           for row in case.resources['sanitizer_cases']['cases'] for side in ('baseline', 'variant')]
    commands = iter([('SANITIZE %s synthetic-application-%02d\n' % (name, index)).encode()
                     for index, name in enumerate(ids)] + [b'FINISH\n'])
    def synthetic_sanitizer(value, **config):
        calls.append((copy.deepcopy(value), copy.deepcopy(config)))
        return {'metrics': {'value': -0.0}}, {'synthetic': True}
    W.sanitizer_session(ctx, synthetic_sanitizer, lambda: next(commands), frames.append)
    assert len(calls) == 16 and len(frames) == 18
    records = [frame['record'] for frame in frames[1:-1]]
    assert [row['application_id'] for row in records] == ids
    assert all(row['snapshot_utf8'] == '{"metrics":{"value":-0.0}}\n' for row in records)
    assert frames[-1]['records_sha256'] == W.C.digest(W.C.encode(records))
    assert all(call[1] == case.resources['sanitizer_protocol']['operator']['configuration']
               for call in calls)


def test_sanitizer_repeated_execution_identity_rejects_before_second_call():
    case, calls = F.AcquisitionCase(), []
    selected = case.resources['sanitizer_cases']['cases'][0]
    commands = iter([('SANITIZE ' + selected['planned_' + phase + '_application_id'] +
                      ' reused-id\n').encode() for phase in ('baseline', 'variant')])
    def fake(value, **config):
        calls.append(value)
        return {}, {}
    with pytest.raises(ValueError, match='worker_sanitizer_execution_reused'):
        W.sanitizer_session(case.context(), fake, lambda: next(commands), lambda frame: None)
    assert len(calls) == 1


def test_selected_sanitizer_loader_imports_closed_sources_without_calling_operator():
    # Resolve the selected function to catch package/relative-import mistakes.
    # This test does not call the sanitizer or run a native capture service.
    prefix = 'PULSE_safe_pack_v0'
    prior = {key: value for key, value in sys.modules.items()
             if key == prefix or key.startswith(prefix + '.')}
    try:
        for key in prior:
            del sys.modules[key]
        selected = W.load_selected_sanitizer(F.AcquisitionCase().context())
        assert callable(selected) and selected.__name__ == 'sanitize_snapshot_for_log'
        assert selected.__module__ == 'PULSE_safe_pack_v0.epf.epf_hazard_adapter'
        modules = {key for key in sys.modules if key.startswith(prefix + '.epf.')}
        assert modules == {'PULSE_safe_pack_v0.epf.' + name for name in (
            'epf_hazard_features', 'epf_hazard_forecast', 'epf_hazard_field_spec',
            'epf_hazard_adapter')}
    finally:
        for key in list(sys.modules):
            if key == prefix or key.startswith(prefix + '.'):
                del sys.modules[key]
        sys.modules.update(prior)


def test_cli_has_no_synthetic_model_override():
    with pytest.raises(SystemExit) as exc:
        W.main(['--fake-model', 'oracle'])
    assert exc.value.code == 2


if __name__ == '__main__':
    raise SystemExit(pytest.main([__file__]))
