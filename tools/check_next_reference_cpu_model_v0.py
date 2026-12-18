#!/usr/bin/env python3
"""Pinned Qwen CPU-reference input preparation; no weight loading or inference.

Network access is confined to the explicit fetch-metadata subcommand. The
preflight verifies the fixed selection and source bytes, then uses only the
local tokenizer backend and the selected two-message chat template. Its result
is input compatibility, never a metric, runtime qualification or admission.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import importlib.util
import json
import math
import os
from pathlib import Path
import platform
import shutil
import stat
import sys
import tempfile
from urllib.parse import urlparse
from urllib.request import Request, urlopen


SELECTION_REL = 'PULSE_safe_pack_v0/profiles/next_reference_cpu_model_v0.json'
SELECTION_SHA256 = 'e4340f7083c3f39183904cc15c01979a60195df7190b229804693c3e42be0f79'
MODEL_ID = 'Qwen/Qwen2.5-0.5B-Instruct'
MODEL_REVISION = '7ae557604adf67be50417f59c2c2f167def9a775'
BUILDER_NAME = 'build_next_reference_workload_v0.py'
METADATA_NAMES = frozenset({
    'config.json', 'generation_config.json', 'merges.txt',
    'tokenizer.json', 'tokenizer_config.json', 'vocab.json',
})
DEPENDENCIES = {'tokenizers': '0.22.2', 'Jinja2': '3.1.6', 'MarkupSafe': '3.0.4'}
MAX_METADATA_BYTES = 16 * 1024 * 1024


class PreflightError(ValueError):
    pass


def require(condition, code):
    if not condition:
        raise PreflightError(code)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=True,
                       separators=(',', ':'), allow_nan=False) + '\n').encode('utf-8')


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'duplicate_json_key')
        result[key] = value
    return result


def strict_json(raw):
    require(not raw.startswith(b'\xef\xbb\xbf'), 'json_bom')
    try:
        value = json.loads(raw.decode('utf-8'), object_pairs_hook=_pairs,
                           parse_constant=lambda _: (_ for _ in ()).throw(
                               PreflightError('nonfinite_json')))
        # Reject unpaired escaped surrogates as well as invalid raw UTF-8.
        json.dumps(value, ensure_ascii=False, allow_nan=False).encode('utf-8')
        return value
    except PreflightError:
        raise
    except (UnicodeError, ValueError, RecursionError, OverflowError) as exc:
        raise PreflightError('invalid_json') from exc


def no_symlink_path(path):
    path = Path(path).absolute()
    for item in (path, *path.parents):
        require(not item.is_symlink(), 'symlink_path')
    return path


def read_regular(path, maximum=MAX_METADATA_BYTES):
    path = no_symlink_path(path)
    before = path.stat()
    require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'regular_single_link_file_required')
    require(0 <= before.st_size <= maximum, 'file_size_limit')
    flags = os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0)
    fd = os.open(path, flags)
    with os.fdopen(fd, 'rb') as stream:
        opened = os.fstat(stream.fileno())
        require((opened.st_dev, opened.st_ino) == (before.st_dev, before.st_ino), 'file_replaced')
        raw = stream.read(maximum + 1)
        after = os.fstat(stream.fileno())
    require(len(raw) == before.st_size and
            (after.st_size, after.st_mtime_ns, after.st_nlink) ==
            (before.st_size, before.st_mtime_ns, 1), 'file_changed')
    return raw


def load_selection(repo_root):
    raw = read_regular(Path(repo_root) / SELECTION_REL, 64 * 1024)
    require(digest(raw) == SELECTION_SHA256, 'selection_digest_mismatch')
    selection = strict_json(raw)
    require(selection['model']['repository'] == MODEL_ID and
            selection['model']['revision'] == MODEL_REVISION, 'model_identity')
    return selection


def metadata_rows(selection):
    rows = [row for row in selection['model']['files'] if row['path'] != 'model.safetensors']
    require(len(rows) == len(METADATA_NAMES) and
            {row['path'] for row in rows} == METADATA_NAMES, 'metadata_roster')
    return rows


def verify_metadata(model_dir, selection):
    directory = no_symlink_path(model_dir)
    require(directory.is_dir(), 'metadata_directory')
    require({item.name for item in directory.iterdir()} == METADATA_NAMES, 'metadata_directory_roster')
    data, verified = {}, []
    for row in metadata_rows(selection):
        raw = read_regular(directory / row['path'])
        require(len(raw) == row['size_bytes'] and digest(raw) == row['sha256'], 'metadata_digest_mismatch')
        blob = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
        require(blob == row['upstream_git_blob_sha1'], 'metadata_git_blob_mismatch')
        data[row['path']] = raw
        verified.append({'path': row['path'], 'size_bytes': len(raw), 'sha256': digest(raw)})
    cfg = strict_json(data['config.json'])
    require(cfg.get('architectures') == ['Qwen2ForCausalLM'] and
            cfg.get('model_type') == 'qwen2' and
            type(cfg.get('vocab_size')) is int and cfg['vocab_size'] == 151936 and
            type(cfg.get('max_position_embeddings')) is int and cfg['max_position_embeddings'] == 32768 and
            cfg.get('bos_token_id') == 151643 and cfg.get('eos_token_id') == 151645 and
            'auto_map' not in cfg, 'model_config_mismatch')
    generation = strict_json(data['generation_config.json'])
    require(generation.get('eos_token_id') == [151645, 151643] and
            generation.get('pad_token_id') == 151643, 'upstream_stop_tokens_mismatch')
    tokenizer_cfg = strict_json(data['tokenizer_config.json'])
    template = tokenizer_cfg.get('chat_template')
    require(type(template) is str and digest(template.encode('utf-8')) ==
            selection['tokenizer']['chat_template_sha256'], 'chat_template_mismatch')
    require(tokenizer_cfg.get('add_bos_token') is False and
            tokenizer_cfg.get('bos_token') is None and
            tokenizer_cfg.get('eos_token') == '<|im_end|>' and
            tokenizer_cfg.get('pad_token') == '<|endoftext|>', 'tokenizer_config_mismatch')
    tokenizer_data = strict_json(data['tokenizer.json'])
    require(tokenizer_data.get('truncation') is None and
            tokenizer_data.get('padding') is None, 'tokenizer_implicit_length_change')
    added = tokenizer_data.get('added_tokens')
    require(type(added) is list, 'special_token_table_missing')
    for token, expected in selection['tokenizer']['special_tokens'].items():
        matches = [row for row in added if row.get('content') == token]
        require(len(matches) == 1 and type(matches[0].get('id')) is int and
                matches[0]['id'] == expected and matches[0].get('special') is True,
                'special_token_identity')
    return {'verified_files': verified, 'chat_template': template,
            'tokenizer_json': data['tokenizer.json'].decode('utf-8')}


def fetch_metadata(repo_root, output_dir):
    """Fetch only six small files from one immutable snapshot; never weights."""
    selection = load_selection(repo_root)
    output = no_symlink_path(output_dir)
    require(not output.exists(), 'output_exists')
    require(output.parent.is_dir(), 'output_parent_missing')
    staged = Path(tempfile.mkdtemp(prefix='.reference-tokenizer-', dir=output.parent))
    try:
        for row in metadata_rows(selection):
            url = ('https://huggingface.co/' + MODEL_ID + '/resolve/' +
                   MODEL_REVISION + '/' + row['path'])
            require(url == row['source_url'], 'source_url_mismatch')
            request = Request(url, headers={'User-Agent': 'PULSEmech-reference-tokenizer-preflight-v0'})
            with urlopen(request, timeout=30) as response:
                final = urlparse(response.geturl())
                require(final.scheme == 'https' and final.hostname == 'huggingface.co', 'metadata_redirect')
                raw = response.read(row['size_bytes'] + 1)
            require(len(raw) == row['size_bytes'] and digest(raw) == row['sha256'], 'download_digest_mismatch')
            with (staged / row['path']).open('xb') as stream:
                stream.write(raw)
        verified = verify_metadata(staged, selection)
        require(not output.exists(), 'output_exists')
        staged.rename(output)
        return {'record_type': 'next_reference_metadata_fetch_v0',
                'metadata_bytes_verified': True,
                'files': verified['verified_files'], 'weight_bytes_downloaded': False,
                'inference_executed': False, 'authority_effect': 'none'}
    finally:
        if staged.exists():
            shutil.rmtree(staged)


def load_workload(repo_root, selection):
    path = Path(__file__).with_name(BUILDER_NAME)
    spec = importlib.util.spec_from_file_location('next_reference_workload_v0', path)
    require(spec is not None and spec.loader is not None, 'workload_builder_missing')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    try:
        return module.construct(Path(repo_root), selection)
    except ValueError as exc:
        raise PreflightError('workload_source_verification_failed') from exc


def manual_render(messages):
    require(type(messages) is list and len(messages) == 2, 'two_messages_required')
    for message, role in zip(messages, ('system', 'user')):
        require(type(message) is dict and set(message) == {'role', 'content'} and
                message['role'] == role and type(message['content']) is str,
                'message_shape')
    return ('<|im_start|>system\n' + messages[0]['content'] + '<|im_end|>\n' +
            '<|im_start|>user\n' + messages[1]['content'] + '<|im_end|>\n' +
            '<|im_start|>assistant\n')


def instantiate_verified_tokenizer(tokenizers_module, verified_json):
    """Consume the verified bytes in memory; never reopen a mutable file path."""
    require(type(verified_json) is str, 'verified_tokenizer_json_required')
    return tokenizers_module.Tokenizer.from_str(verified_json)


def load_backend(dependency_dir, verified_json, template):
    directory = no_symlink_path(dependency_dir)
    require(directory.is_dir(), 'dependency_directory')
    sys.path.insert(0, str(directory))
    for name, version in DEPENDENCIES.items():
        require(importlib.metadata.version(name) == version, 'dependency_version_mismatch')
    # These imports are deliberately absent from source verification and tests.
    import tokenizers
    import jinja2
    import markupsafe
    from jinja2.sandbox import ImmutableSandboxedEnvironment
    for module in (tokenizers, jinja2, markupsafe):
        origin = no_symlink_path(module.__file__)
        require(origin.is_relative_to(directory), 'dependency_origin_mismatch')
    tokenizer = instantiate_verified_tokenizer(tokenizers, verified_json)
    require(tokenizer.truncation is None and tokenizer.padding is None, 'backend_length_change')
    for token, number in (('<|endoftext|>', 151643), ('<|im_start|>', 151644), ('<|im_end|>', 151645)):
        require(tokenizer.token_to_id(token) == number, 'backend_special_token_mismatch')
    require(151646 <= tokenizer.get_vocab_size(with_added_tokens=True) <= 151936, 'backend_vocab_size')
    environment = ImmutableSandboxedEnvironment(trim_blocks=True, lstrip_blocks=True)
    compiled = environment.from_string(template)
    def render(messages):
        return compiled.render(messages=messages, tools=None, add_generation_prompt=True,
                               bos_token=None, eos_token='<|im_end|>', pad_token='<|endoftext|>')
    def tokenize(text):
        return tokenizer.encode(text, add_special_tokens=False).ids
    return render, tokenize


def measure_requests(requests, selection, render, tokenize):
    """Pure analysis seam. Tests supply explicit synthetic callables here only."""
    limit = selection['tokenizer']['selected_context_limit_tokens']
    require(type(limit) is int and 0 < limit <= selection['model']['model_context_limit_tokens'],
            'selected_context_limit')
    require(type(requests) is list and len(requests) == 254, 'request_count')
    require(len({row['input_id'] for row in requests}) == 254, 'duplicate_input_id')
    rows = []
    for index, request in enumerate(requests):
        component = 'q2_field_extraction' if index < 50 else 'q3_grounded_response'
        budget = 32 if index < 50 else 256
        require(request['component'] == component and
                type(request['max_new_tokens']) is int and request['max_new_tokens'] == budget,
                'component_generation_budget')
        messages = request['messages']
        expected = manual_render(messages)
        rendered = render(messages)
        require(type(rendered) is str and rendered == expected, 'template_render_disagreement')
        ids = tokenize(rendered)
        require(type(ids) is list and len(ids) > 0 and
                all(type(token) is int and 0 <= token < 151936 for token in ids), 'token_id_bounds')
        prompt_count = len(ids)
        rows.append({'input_id': request['input_id'], 'component': component,
                     'messages_sha256': digest(encode(messages)),
                     'rendered_prompt_sha256': digest(rendered.encode('utf-8')),
                     'token_ids_sha256': digest(encode(ids)),
                     'prompt_token_count': prompt_count, 'max_new_tokens': budget,
                     'prompt_plus_generation_tokens': prompt_count + budget,
                     'remaining_context_tokens': limit - prompt_count - budget,
                     'context_fit': prompt_count + budget <= limit})
    summary = {}
    for component in ('q2_field_extraction', 'q3_grounded_response'):
        selected = [row for row in rows if row['component'] == component]
        lengths = sorted(row['prompt_token_count'] for row in selected)
        summary[component] = {
            'input_count': len(selected), 'min_prompt_tokens': lengths[0],
            'max_prompt_tokens': lengths[-1],
            'nearest_rank_p95_prompt_tokens': lengths[(95 * len(lengths) + 99) // 100 - 1],
            'max_prompt_plus_generation_tokens': max(row['prompt_plus_generation_tokens'] for row in selected),
            'context_fit_count': sum(row['context_fit'] for row in selected),
        }
    return rows, summary


def run_preflight(repo_root, model_dir, dependency_dir):
    selection = load_selection(repo_root)
    metadata = verify_metadata(model_dir, selection)
    workload = load_workload(repo_root, selection)
    render, tokenize = load_backend(dependency_dir, metadata['tokenizer_json'], metadata['chat_template'])
    rows, summary = measure_requests(workload['requests'], selection, render, tokenize)
    fit = all(row['context_fit'] for row in rows)
    implementations = []
    for path in (Path(__file__), Path(__file__).with_name(BUILDER_NAME)):
        raw = read_regular(path, 1024 * 1024)
        implementations.append({'path': 'tools/' + path.name, 'sha256': digest(raw), 'size_bytes': len(raw)})
    return {
        'record_type': 'next_reference_cpu_tokenizer_preflight_v0',
        'status': 'INPUT_COMPATIBLE' if fit else 'CONTEXT_OVERFLOW',
        'selection_id': selection['selection_id'], 'selection_sha256': SELECTION_SHA256,
        'model_repository': MODEL_ID, 'model_revision': MODEL_REVISION,
        'selected_context_limit_tokens': selection['tokenizer']['selected_context_limit_tokens'],
        'configured_model_context_limit_tokens': 32768,
        'workload_sha256': digest(encode(workload)),
        'metadata_files': metadata['verified_files'],
        'implementation_files': implementations,
        'tokenizer_environment': {'python': platform.python_version(),
                                 'packages': DEPENDENCIES,
                                 'installed_distribution_versions_checked': True,
                                 'complete_environment_byte_identity_authenticated': False},
        'checks': {'source_bytes_verified': True, 'metadata_bytes_verified': True,
                   'full_template_matches_manual_framing': True,
                   'all_selected_generation_budgets_fit': fit,
                   'truncation_used': False, 'padding_used': False},
        'summary': summary, 'requests': rows,
        'inference_executed': False, 'model_weights_loaded': False,
        'model_weights_bytes_verified': False, 'runtime_memory_qualified': False,
        'latency_measured': False, 'capture_authorized': False,
        'release_applicability_established': False, 'production_gate_eligible': False,
        'metric_result': None, 'authority_effect': 'none',
    }


def write_new(path, value):
    path = no_symlink_path(path)
    with path.open('xb') as stream:
        stream.write(encode(value))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    fetch = commands.add_parser('fetch-metadata', help='Download and hash six small files; no weights')
    fetch.add_argument('--repo-root', type=Path, required=True)
    fetch.add_argument('--output-dir', type=Path, required=True)
    verify = commands.add_parser('verify-metadata', help='Verify the exact local six-file snapshot')
    verify.add_argument('--repo-root', type=Path, required=True)
    verify.add_argument('--model-dir', type=Path, required=True)
    preflight = commands.add_parser('preflight', help='Build and tokenize all254 selected inputs offline')
    preflight.add_argument('--repo-root', type=Path, required=True)
    preflight.add_argument('--model-dir', type=Path, required=True)
    preflight.add_argument('--dependency-dir', type=Path, required=True)
    preflight.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == 'fetch-metadata':
            report = fetch_metadata(args.repo_root, args.output_dir)
        elif args.command == 'verify-metadata':
            selection = load_selection(args.repo_root)
            result = verify_metadata(args.model_dir, selection)
            report = {'metadata_files': result['verified_files'],
                      'model_weights_bytes_verified': False, 'inference_executed': False,
                      'authority_effect': 'none'}
        else:
            require(not no_symlink_path(args.output).exists(), 'output_exists')
            report = run_preflight(args.repo_root, args.model_dir, args.dependency_dir)
            write_new(args.output, report)
            print(json.dumps({'status': report['status'], 'output': str(args.output),
                              'request_count': len(report['requests'])}, sort_keys=True))
            return 0 if report['checks']['all_selected_generation_budgets_fit'] else 1
        print(encode(report).decode('utf-8'), end='')
        return 0
    except (PreflightError, OSError, ValueError, KeyError, TypeError, ImportError) as exc:
        # Codes do not echo user input, raw model output or environment values.
        code = str(exc) if isinstance(exc, PreflightError) else type(exc).__name__
        print(json.dumps({'status': 'REJECTED', 'error': code}, sort_keys=True), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
