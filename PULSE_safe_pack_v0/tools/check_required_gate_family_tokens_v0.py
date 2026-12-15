#!/usr/bin/env python3
"""Independent actual-message tokenization and whole-response decoding.

No worker import, model class, generation call or private oracle is used. The
native CLI admits selected runtime/tokenizer bytes before replay. The public
pure seam always labels its receipt SYNTHETIC_MATCH; it cannot certify a native
tokenizer through a supplied callback. Token replay is not execution or release
authentication.
"""
from __future__ import annotations

import argparse
import importlib.metadata
import importlib.util
import json
import os
from pathlib import Path
import platform
import sys

_spec = importlib.util.spec_from_file_location('required_gate_acquisition_io_v0',
    Path(__file__).with_name('required_gate_acquisition_io_v0.py'))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

MODEL_MAP = 'PULSE_safe_pack_v0/profiles/q2_reference_model_files_v0.json'
REVISION = '12fd25f77366fa6b3b4b768ec3050bf629380bac'
GENERATION = {'do_sample': False, 'num_beams': 1, 'num_return_sequences': 1,
              'max_new_tokens': 32, 'min_new_tokens': 0, 'use_cache': True,
              'repetition_penalty': 1.0, 'length_penalty': 1.0,
              'no_repeat_ngram_size': 0, 'bos_token_id': 1,
              'eos_token_id': 2, 'pad_token_id': 2}
RUNTIME = {'device': 'cpu', 'dtype': 'float32', 'attention': 'eager',
           'torch': '2.8.0+cpu', 'transformers': '4.57.6',
           'threads': 1, 'interop_threads': 1, 'deterministic': True,
           'model_class': 'LlamaForCausalLM', 'evaluation': True,
           'seed': 1729, 'compile': False, 'quantization': 'none'}


def _request_text(ctx, selected_request, prior):
    matching = [item for item in ctx['cases']['occurrences']
                if item['occurrence_id'] == selected_request['occurrence_id']]
    C.require(len(matching) == 1, 'token_occurrence_selection')
    occurrence = matching[0]
    if occurrence['input_kind'] == 'fixed_request':
        value = occurrence['prompt']['utf8']
        raw = value.encode('utf-8')
        C.require(len(raw) == occurrence['prompt']['size_bytes'] and
                  C.digest(raw) == occurrence['prompt']['sha256'],
                  'token_fixed_input_changed')
        parent = None
    else:
        C.require(selected_request['kind'] == 'family' and
                  occurrence['input_kind'] == 'exact_prior_raw_response_json_string',
                  'token_dynamic_kind')
        template = occurrence['prompt_template']
        name = template['slot']['source_occurrence_id']
        C.require(occurrence['depends_on'] == [name] and name in prior,
                  'token_predecessor_unavailable')
        predecessor = prior[name]
        C.require(C.digest(predecessor['response_utf8'].encode('utf-8')) ==
                  predecessor['response_sha256'], 'token_predecessor_changed')
        portions = []
        for side in ('prefix', 'suffix'):
            part = template[side]
            raw = part['utf8'].encode('utf-8')
            C.require(len(raw) == part['size_bytes'] and C.digest(raw) == part['sha256'],
                      'token_dynamic_framing_changed')
            portions.append(part['utf8'])
        encoded_parent = json.dumps(predecessor['response_utf8'], ensure_ascii=True,
                                    separators=(',', ':'), allow_nan=False)
        value = portions[0] + encoded_parent + portions[1]
        parent = {'occurrence_id': name,
                  'response_sha256': predecessor['response_sha256']}
    C.require(len(value.encode('utf-8')) <= 65536, 'token_materialized_input_bound')
    return value, parent


def _encode_prompt(tokenizer, system, user):
    ids = tokenizer.apply_chat_template(
        [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}],
        tokenize=True, add_generation_prompt=True, truncation=False)
    C.require(type(ids) is list and 1 <= len(ids) <= 8192 - 32 and
              all(type(value) is int and 0 <= value <= 49151 for value in ids),
              'token_prompt_bound')
    return ids


def _verify(ctx, tokenizer, expected_generation):
    pre, transcript = ctx['prelaunch'], ctx['transcript']
    C.validate_transcript(transcript, ctx, require_complete=True)
    initial = transcript['model_ready']
    C.require(initial['model_revision'] == REVISION and
              initial['model_input_selection_sha256'] == pre['model_input_selection_sha256'],
              'token_model_selection')
    C.require(C.encode(initial['runtime']) == C.encode(RUNTIME) and
              C.encode(initial['effective_generation']) == C.encode(expected_generation),
              'token_generation_runtime_changed')
    C.require(C.encode(ctx['subject']['definition']['generation']) == C.encode(GENERATION),
              'token_subject_generation_changed')
    system = ctx['subject']['definition']['system_instruction']
    fixed_rows = []
    for selected in ctx['cases']['occurrences']:
        if selected['input_kind'] == 'fixed_request':
            user, parent = _request_text(ctx, {'kind': 'family',
                'occurrence_id': selected['occurrence_id']}, {})
            C.require(parent is None, 'token_fixed_parent')
            fixed_rows.append({'occurrence_id': selected['occurrence_id'],
                'prompt_token_ids': _encode_prompt(tokenizer, system, user)})
    C.require(len(fixed_rows) == 74 and
              C.encode(fixed_rows) == C.encode(initial['fixed_token_map']),
              'token_fixed_map_mismatch')

    prior, frames = {}, []
    C.require(len(transcript['model_records']) == len(pre['requests']),
              'token_request_coverage')
    for selected, observed in zip(pre['requests'], transcript['model_records']):
        ready, response = observed['ready'], observed['response']
        for value in (ready, response):
            C.require(value['request_id'] == selected['request_id'] and
                      value['occurrence_id'] == selected['occurrence_id'] and
                      type(value['ordinal']) is int and value['ordinal'] == selected['ordinal'],
                      'token_request_identity')
        user, parent = _request_text(ctx, selected, prior)
        user_sha256 = C.digest(user.encode('utf-8'))
        C.require(ready['system_prompt_utf8'] == system and ready['user_prompt_utf8'] == user and
                  ready['user_prompt_sha256'] == response['user_prompt_sha256'] == user_sha256 and
                  C.encode(ready['parent']) == C.encode(parent), 'token_input_or_parent_mismatch')
        expected_ids = _encode_prompt(tokenizer, system, user)
        C.require(C.encode(ready['prompt_token_ids']) == C.encode(expected_ids),
                  'token_prompt_mismatch')
        generated = response['new_token_ids']
        C.require(type(generated) is list and 1 <= len(generated) <= 32 and
                  all(type(value) is int and 0 <= value < 49152 for value in generated) and
                  len(expected_ids) + len(generated) <= 8192, 'token_continuation_bound')
        if response['stop_reason'] == 'eos':
            C.require(generated[-1] == 2 and all(value != 2 for value in generated[:-1]),
                      'token_eos_mismatch')
        else:
            C.require(response['stop_reason'] == 'token_limit' and len(generated) == 32 and
                      all(value != 2 for value in generated), 'token_limit_mismatch')
        decoded = tokenizer.decode(generated, skip_special_tokens=True,
                                   clean_up_tokenization_spaces=False)
        C.require(type(decoded) is str and len(decoded.encode('utf-8')) <= 8192 and
                  decoded == response['response_utf8'] and
                  C.digest(decoded.encode('utf-8')) == response['response_sha256'],
                  'token_decode_mismatch')
        frames.append(response)
        if selected['kind'] == 'family':
            C.require(selected['occurrence_id'] not in prior, 'token_family_repeated')
            prior[selected['occurrence_id']] = response
    C.require(list(prior) == ctx['cases']['execution_order'], 'token_family_coverage')
    C.require(transcript['session_end']['completed_count'] == len(frames) and
              transcript['session_end']['response_frames_sha256'] == C.digest(C.encode(frames)),
              'token_session_binding')
    return len(frames)


def _receipt(ctx, count, status):
    return {'record_type': 'required_gate_family_token_verification_v0',
            'schema_version': 1, 'prelaunch_sha256': ctx['binding']['sha256'],
            'transcript_sha256': ctx['transcript_binding']['sha256'],
            'model_input_selection_sha256': ctx['prelaunch']['model_input_selection_sha256'],
            'checked_requests': count, 'tokenization_verification': status,
            'generation_executed': False, 'execution_authentication': 'UNESTABLISHED',
            'release_applicability': 'UNESTABLISHED', 'authority_effect': 'none'}


def verify_tokens(ctx, tokenizer, expected_generation):
    """Explicitly synthetic seam; supplied objects never produce native MATCH."""
    return _receipt(ctx, _verify(ctx, tokenizer, expected_generation), 'SYNTHETIC_MATCH')


def _native_inputs(source, runtime, bundle, ctx):
    C.require(platform.python_implementation() == 'CPython' and
              platform.python_version() == '3.11.16' and platform.system() == 'Linux' and
              platform.machine() == 'x86_64', 'token_native_platform')
    distribution = platform.freedesktop_os_release()
    C.require(distribution.get('ID') == 'ubuntu' and distribution.get('VERSION_ID') == '24.04',
              'token_native_os')
    C.require(sys.flags.isolated and sys.dont_write_bytecode and sys.prefix != sys.base_prefix and
              os.getuid() == 65534 and Path(sys.prefix).resolve() == runtime.resolve(),
              'token_isolated_runtime')
    C.verify_runtime(runtime, ctx['prelaunch']['runtime'])
    model_raw = C.read_file(source / MODEL_MAP,
                           expected=ctx['prelaunch']['model_input_selection_sha256'])
    model_map = C.strict_json(model_raw)
    C.require(model_map['model_repository'] == 'HuggingFaceTB/SmolLM2-135M-Instruct' and
              model_map['model_revision'] == REVISION, 'token_model_input_identity')
    paths = {item['path'] for item in model_map['files']}
    C.require(len(paths) == len(model_map['files']) == 8 and
              {str(path.relative_to(bundle)) for path in (bundle / 'model').iterdir()} == paths,
              'token_model_input_scope')
    for item in model_map['files']:
        C.require(item['path'] == 'model/' + Path(item['path']).name, 'token_model_input_path')
        content = C.read_file(bundle / item['path'], 512 * 1024 * 1024, item['sha256'])
        C.require(len(content) == item['size'], 'token_model_input_size')
    import transformers
    from transformers import AutoTokenizer, GenerationConfig
    C.require(transformers.__version__ == '4.57.6' and
              importlib.metadata.version('torch') == '2.8.0+cpu' and
              Path(transformers.__file__).resolve().is_relative_to(runtime.resolve()),
              'token_native_versions')
    tokenizer = AutoTokenizer.from_pretrained(str(bundle / 'model'),
        local_files_only=True, trust_remote_code=False, use_fast=True)
    C.require(tokenizer.is_fast and (tokenizer.bos_token_id, tokenizer.eos_token_id,
              tokenizer.pad_token_id) == (1, 2, 2), 'token_native_configuration')
    expected = GenerationConfig(**GENERATION, disable_compile=True).to_dict()
    return tokenizer, expected


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-root', type=Path, required=True)
    parser.add_argument('--runtime-root', type=Path, required=True)
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--prelaunch', type=Path, required=True)
    parser.add_argument('--expected-prelaunch-sha256', required=True)
    parser.add_argument('--transcript', type=Path, required=True)
    parser.add_argument('--expected-transcript-sha256', required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        ctx = C.load_capture(args.source_root, args.prelaunch, args.expected_prelaunch_sha256,
                             args.transcript, args.expected_transcript_sha256,
                             require_complete=True)
        C.bind_implementation(ctx, __file__)
        tokenizer, expected = _native_inputs(args.source_root, args.runtime_root, args.bundle, ctx)
        count = _verify(ctx, tokenizer, expected)
        C.write_new(args.out, C.encode(_receipt(ctx, count, 'MATCH')))
        print('Independent tokenizer and full-response decode: MATCH')
        return 0
    except (C.AcquisitionError, OSError, ValueError, TypeError, KeyError) as exc:
        print('ERROR: ' + str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
