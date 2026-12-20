#!/usr/bin/env python3
"""Independent checks of the bounded Qwen native qualification.

No producer, model worker, or supervisor is imported. Installed payloads are
compared with the selected wheel ZIP members. The explicit native probe check
imports the installed tokenizer and GenerationConfig, never a causal model.
External source/run/digest anchors remain required for the native entry points.
"""
from __future__ import annotations

import argparse
import base64
import configparser
import csv
import hashlib
import importlib.util
import io
import os
from pathlib import Path, PurePosixPath
import platform
import re
import stat
import sys
import urllib.parse
import zipfile


def sibling(filename, name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    if spec is None or spec.loader is None:
        raise ValueError('independent_checker_module_missing')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


N = sibling('next_reference_native_contract_v0.py', '_next_native_check_contract_v0')
C = N.C
MAX_JSON = 16 * 1024 * 1024
MAX_FILE = 1024 * 1024 * 1024
MAX_ENVIRONMENT = 4 * 1024**3
SITE = 'lib/python3.11/site-packages/'
VOCAB_SIZE = 151936
EXPECTED_RUNTIME = {
    'python': '3.11.16', 'torch': '2.8.0+cpu', 'transformers': '4.57.6',
    'device': 'cpu', 'dtype': 'float32', 'attention_implementation': 'eager',
    'deterministic_algorithms': True, 'intraop_threads': 1, 'interop_threads': 1,
    'seed_per_call': 1729, 'compile': False, 'quantization': 'none',
}
EXPECTED_MODEL = {'class': 'Qwen2ForCausalLM', 'vocab_size': VOCAB_SIZE,
                  'parameter_count': 494032768, 'tied_embeddings': True}
EXPECTED_TOKENIZER = {
    'class': 'Qwen2TokenizerFast', 'bos_token_id': None,
    'eos_token_id': 151645, 'pad_token_id': 151643,
    'chat_template_sha256': 'cd8e9439f0570856fd70470bf8889ebd8b5d1107207f67a5efb46e342330527f',
}


def check(condition, code):
    C.require(condition, code)


def fields(value, names, code):
    check(type(value) is dict and set(value) == set(names.split()), code)


def same(actual, expected, code):
    check(C.encode(actual) == C.encode(expected), code)


def integer(value, minimum=0, maximum=None):
    return type(value) is int and value >= minimum and (maximum is None or value <= maximum)


def fixed_digest(raw, expected, code):
    check(type(expected) is str and re.fullmatch(r'[0-9a-f]{64}', expected) is not None, code)
    check(C.digest(raw) == expected, code)


def record(path):
    raw = C.read_file(path, MAX_JSON)
    value = C.strict_json(raw)
    check(raw == C.encode(value), 'noncanonical_native_record')
    return value, raw


def normalized(name):
    check(type(name) is str and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*', name),
          'distribution_name')
    return re.sub(r'[-_.]+', '-', name).lower()


def relative(name):
    return PurePosixPath(C.relative_path(name))


def selected_inputs(bundle):
    """The external preparation hash, not candidate wheel metadata, selects bytes."""
    raw = C.read_file(bundle / 'preparation.json', MAX_JSON)
    fixed_digest(raw, N.ANCHOR['preparation_sha256'], 'installation_preparation_not_fixed')
    preparation = C.strict_json(raw)
    check(raw == C.encode(preparation), 'preparation_noncanonical')
    selection = C.load_selection(bundle / 'source')
    check(preparation.get('record_type') == 'next_reference_runtime_preparation_v0'
          and preparation.get('selection_sha256') == C.PROFILE_SHA256,
          'preparation_selection_binding')
    C.validate_context(preparation.get('context'), N.ANCHOR['source_commit'], N.ANCHOR['run_id'])
    same(preparation.get('files'), C.bundle_expected(selection), 'preparation_payload_binding')
    rows = [{'name': normalized(r['distribution']), 'version': r['version'],
             'path': 'wheelhouse/' + r['filename'], 'size_bytes': r['size_bytes'],
             'sha256': r['sha256']} for r in selection['wheels']]
    check(len(rows) == len({r['name'] for r in rows}) == 30, 'selected_wheel_roster')
    return selection, rows, preparation


def frozen_owner(info):
    check(info.st_uid == info.st_gid == 0, 'environment_not_frozen')


def tree_inventory(root):
    root = C.no_symlink_path(root)
    check(root.is_dir(), 'environment_directory')
    root_info = root.lstat()
    frozen_owner(root_info)
    check(not root_info.st_mode & 0o022, 'environment_root_writable')
    rows = []; total = 0; pending = [root]; entries_seen = 0
    while pending:
        directory = pending.pop()
        with os.scandir(directory) as entries:
            for entry in entries:
                entries_seen += 1
                check(entries_seen <= 150000, 'environment_inventory_bound')
                path = Path(entry.path); name = path.relative_to(root).as_posix()
                info = entry.stat(follow_symlinks=False)
                frozen_owner(info)
                if stat.S_ISLNK(info.st_mode):
                    check(name == 'lib64' and os.readlink(path) == 'lib', 'environment_symlink')
                    rows.append({'path': name, 'symlink': 'lib'})
                elif stat.S_ISDIR(info.st_mode):
                    check(not info.st_mode & 0o022, 'environment_directory_writable')
                    pending.append(path)
                else:
                    check(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
                          'environment_special_or_hardlinked_file')
                    check(not info.st_mode & 0o022, 'environment_file_writable')
                    check(not name.endswith(('.pyc', '.pyo')), 'compiled_python_cache_forbidden')
                    hashed = C.hash_file(path, max_bytes=MAX_FILE)
                    total += hashed['size_bytes']
                    check(total <= MAX_ENVIRONMENT and len(rows) < 100000,
                          'environment_inventory_bound')
                    rows.append({'path': name, 'size': hashed['size_bytes'],
                                 'sha256': hashed['sha256'], 'mode': stat.S_IMODE(info.st_mode)})
    return sorted(rows, key=lambda row: row['path'])


def frozen_bootstrap_inventory(raw):
    rows = C.strict_json(raw)
    check(type(rows) is list and 0 < len(rows) <= 100000, 'bootstrap_inventory_shape')
    result = {}
    for row in rows:
        check(type(row) is dict and type(row.get('path')) is str, 'bootstrap_inventory_row')
        name = row['path']; relative(name)
        check(name not in result, 'duplicate_bootstrap_path')
        if 'symlink' in row:
            fields(row, 'path symlink', 'bootstrap_inventory_row')
            check(name == 'lib64' and row['symlink'] == 'lib', 'bootstrap_inventory_symlink')
            result[name] = dict(row)
        else:
            fields(row, 'path size sha256 mode', 'bootstrap_inventory_row')
            check(integer(row['size'], 0, MAX_FILE)
                  and type(row['sha256']) is str and re.fullmatch(r'[0-9a-f]{64}', row['sha256'])
                  and integer(row['mode'], 0, 0o7777), 'bootstrap_inventory_value')
            result[name] = {**row, 'mode': row['mode'] & ~0o022}
    return result


def installed_path(member, distribution):
    parts = relative(member).parts
    if len(parts) >= 3 and parts[0].endswith('.data'):
        kind = parts[1]; tail = '/'.join(parts[2:])
        prefixes = {'purelib': SITE, 'platlib': SITE, 'scripts': 'bin/', 'data': '',
                    'headers': 'include/site/python3.11/' + distribution + '/'}
        check(kind in prefixes, 'unsupported_wheel_data_scheme')
        return prefixes[kind] + tail, kind == 'scripts'
    return SITE + member, False


def member_digest(archive, info):
    hasher = hashlib.sha256(); count = 0
    with archive.open(info) as stream:
        while chunk := stream.read(1024 * 1024):
            count += len(chunk)
            check(count <= info.file_size <= MAX_FILE, 'wheel_member_size')
            hasher.update(chunk)
    check(count == info.file_size, 'wheel_member_truncated')
    return count, hasher.hexdigest()


def local_wheel_url(value, expected):
    check(type(value) is str, 'nonlocal_installation')
    url = urllib.parse.urlsplit(value)
    check(url.scheme == 'file' and not url.netloc and not url.query and not url.fragment
          and Path(urllib.parse.unquote(url.path)) == expected, 'nonlocal_installation')


def verify_installation(venv, bundle, bootstrap, pip_report, *,
                        expected_bootstrap_sha256=None, expected_pip_report_sha256=None):
    """Verify exact installed bytes with independently fixed wheel membership.

    Generated pip launchers are hashed and identified separately; the worker
    never executes them. They cannot introduce extra imported payload files.
    The supervisor supplies external bootstrap/report hashes on the CLI.
    """
    venv, bundle = C.no_symlink_path(venv), C.no_symlink_path(bundle)
    _selection, wheels, _preparation = selected_inputs(bundle)
    bootstrap_raw = C.read_file(bootstrap, MAX_JSON)
    report_raw = C.read_file(pip_report, MAX_JSON)
    if expected_bootstrap_sha256 is not None:
        fixed_digest(bootstrap_raw, expected_bootstrap_sha256, 'bootstrap_external_binding')
    if expected_pip_report_sha256 is not None:
        fixed_digest(report_raw, expected_pip_report_sha256, 'pip_report_external_binding')
    report = C.strict_json(report_raw)
    check(type(report) is dict and report.get('version') == '1'
          and type(report.get('install')) is list and len(report['install']) == len(wheels),
          'installation_report_closure')
    by_name = {r['name']: r for r in wheels}; downloads = {}
    for item in report['install']:
        check(type(item) is dict and type(item.get('metadata')) is dict
              and type(item.get('download_info')) is dict, 'installation_report_item')
        name = normalized(item['metadata'].get('name')); version = item['metadata'].get('version')
        check(name in by_name and name not in downloads and version == by_name[name]['version'],
              'installed_distribution_substitution')
        row = by_name[name]; download = item['download_info']
        local_wheel_url(download.get('url'), bundle / row['path'])
        check(type(download.get('archive_info')) is dict
              and download['archive_info'].get('hashes') == {'sha256': row['sha256']},
              'install_report_wheel_hash')
        check(item.get('is_yanked', False) is False, 'yanked_installation')
        downloads[name] = version
    same(downloads, {r['name']: r['version'] for r in wheels}, 'incomplete_installed_closure')
    actual_rows = tree_inventory(venv)
    actual = {row['path']: row for row in actual_rows}
    before = frozen_bootstrap_inventory(bootstrap_raw)
    wheel_owned = {}; generated = {}; launchers = {}; distributions = {}; records = {}
    for row in wheels:
        wheel_path = bundle / row['path']
        C.hash_file(wheel_path, max_bytes=MAX_FILE, expected_size=row['size_bytes'],
                    expected_sha256=row['sha256'])
        with zipfile.ZipFile(wheel_path) as archive:
            infos = archive.infolist()
            check(0 < len(infos) <= 50000 and len({i.filename for i in infos}) == len(infos),
                  'wheel_members')
            for info in infos:
                if info.is_dir():
                    relative(info.filename.rstrip('/')); continue
                relative(info.filename)
                check(stat.S_IFMT(info.external_attr >> 16) in (0, stat.S_IFREG)
                      and not info.flag_bits & 1, 'wheel_special_file')
                check(integer(info.file_size, 0, MAX_FILE), 'wheel_member_size')
                member = info.filename
                dst, script = installed_path(member, row['name'])
                if member.endswith('.dist-info/RECORD'):
                    check(row['name'] not in records, 'multiple_wheel_records')
                    records[row['name']] = dst; generated[dst] = row['name']; continue
                check(dst not in wheel_owned, 'wheel_payload_collision')
                size, digest = member_digest(archive, info)
                if script:
                    check(info.file_size <= MAX_JSON, 'wheel_script_size')
                    raw = archive.read(info)
                    if raw.startswith((b'#!python\n', b'#!pythonw\n')):
                        raw = ('#!' + str(venv / 'bin/python') + '\n').encode() + raw.split(b'\n', 1)[1]
                        size, digest = len(raw), C.digest(raw)
                check(dst in actual and actual[dst].get('sha256') == digest
                      and actual[dst].get('size') == size, 'installed_payload_mismatch')
                wheel_owned[dst] = row['name']
                if member.endswith('.dist-info/METADATA'):
                    check(row['name'] not in distributions, 'multiple_distribution_metadata')
                    dist_dir = dst.rsplit('/', 1)[0]
                    generated.update({dist_dir + '/' + suffix: row['name']
                                      for suffix in ('INSTALLER', 'REQUESTED', 'direct_url.json')})
                    distributions[row['name']] = {'version': row['version'], 'metadata': dst}
                if member.endswith('.dist-info/entry_points.txt'):
                    check(info.file_size <= MAX_JSON, 'entrypoint_file_size')
                    ep = configparser.ConfigParser(interpolation=None); ep.optionxform = str
                    ep.read_string(archive.read(info).decode('utf-8'))
                    for section in ('console_scripts', 'gui_scripts'):
                        for name in ep[section] if ep.has_section(section) else ():
                            check(re.fullmatch(r'[A-Za-z0-9_.-]+', name), 'entrypoint_name')
                            target = 'bin/' + name
                            check(target not in launchers, 'launcher_collision')
                            launchers[target] = row['name']
    check(set(records) == set(distributions) == set(by_name), 'distribution_metadata_missing')
    check(not (set(wheel_owned) & set(generated)) and not (set(launchers) & set(wheel_owned)),
          'generated_payload_collision')
    for name in records.values():
        check(name in actual, 'installed_record_missing')
    for value in distributions.values():
        check(value['metadata'].rsplit('/', 1)[0] + '/INSTALLER' in actual, 'installer_metadata_missing')
    for name in launchers:
        check(name in actual, 'entrypoint_launcher_missing')
    allowed_bootstrap = set()
    for name, row in before.items():
        if name in wheel_owned or name in generated or name in launchers:
            continue
        same(actual.get(name), row, 'bootstrap_runtime_changed')
        allowed_bootstrap.add(name)
    allowed = set(wheel_owned) | set(generated) | set(launchers) | allowed_bootstrap
    check(set(actual) <= allowed, 'unowned_installed_file')
    for name, owner in generated.items():
        if name not in actual:
            continue
        raw = C.read_file(venv / name, MAX_JSON)
        if name.endswith('/INSTALLER'):
            check(raw == b'pip\n', 'installer_metadata')
        elif name.endswith('/REQUESTED'):
            check(raw == b'', 'requested_metadata')
        elif name.endswith('/direct_url.json'):
            value = C.strict_json(raw)
            check(type(value) is dict, 'installed_direct_url')
            local_wheel_url(value.get('url'), bundle / by_name[owner]['path'])
            archive_info = value.get('archive_info')
            check(type(archive_info) is dict
                  and archive_info.get('hashes') == {'sha256': by_name[owner]['sha256']},
                  'installed_direct_url_hash')
        elif name.endswith('/RECORD'):
            seen = set()
            for rec in csv.reader(io.StringIO(raw.decode('utf-8'))):
                check(len(rec) == 3 and rec[0] and '\\' not in rec[0], 'installed_record_shape')
                p = (venv / SITE / rec[0]).resolve()
                check(p.is_relative_to(venv), 'installed_record_escape')
                rel = p.relative_to(venv).as_posix()
                check(rel not in seen, 'installed_record_duplicate'); seen.add(rel)
                check(rel in actual and rel in allowed, 'installed_record_unknown_file')
                check(wheel_owned.get(rel, generated.get(rel, launchers.get(rel))) == owner,
                      'installed_record_foreign_file')
                data = actual[rel]
                check('sha256' in data, 'installed_record_link')
                if rec[1]:
                    expected = 'sha256=' + base64.urlsafe_b64encode(bytes.fromhex(data['sha256'])).rstrip(b'=').decode()
                    check(rec[1] == expected and rec[2] == str(data['size']), 'installed_record_digest')
                else:
                    check(rel == name and rec[2] == '', 'unhashed_installed_record')
            expected_members = {p for mapping in (wheel_owned, generated, launchers)
                                for p, distribution in mapping.items()
                                if distribution == owner and p in actual}
            check(seen == expected_members, 'installed_record_incomplete')
    config = C.read_file(venv / 'pyvenv.cfg', MAX_JSON).decode('utf-8')
    check('include-system-site-packages = false' in config.splitlines(), 'system_site_packages_enabled')
    return {'record_type': 'next_reference_native_installation_check_v0',
            'preparation_sha256': N.ANCHOR['preparation_sha256'],
            'runtime_input_selection_sha256': C.PROFILE_SHA256,
            'distributions': distributions, 'wheel_payload_file_count': len(wheel_owned),
            'generated_non_worker_launchers': sorted(launchers),
            'bootstrap_inventory_sha256': C.digest(bootstrap_raw),
            'pip_report_sha256': C.digest(report_raw), 'inventory': actual_rows,
            'authority_effect': 'none', 'production_gate_eligible': False}


def native_target():
    check(platform.python_implementation() == 'CPython' and platform.python_version() == '3.11.16',
          'native_python_required')
    check(platform.system() == 'Linux' and platform.machine() == 'x86_64', 'native_machine_required')
    osr = platform.freedesktop_os_release()
    check(osr.get('ID') == 'ubuntu' and osr.get('VERSION_ID') == '24.04', 'native_ubuntu_required')


def verify_run_mount(value, unit):
    # This unchanged independent parser is part of the externally pinned control
    # source closure. It imports no supervisor/producer and makes no execution.
    path = Path(__file__).resolve().parents[1] / 'PULSE_safe_pack_v0/tools/check_q2_reference_qualification_v0.py'
    spec = importlib.util.spec_from_file_location('_next_native_mount_checker_v0', path)
    check(spec is not None and spec.loader is not None, 'mount_checker_missing')
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    helper.verify_run_mount(value, unit)


def duration_microseconds(value):
    check(type(value) is str and bool(value), 'systemd_duration_shape')
    scales = {'h': 3600000000, 'min': 60000000, 's': 1000000, 'ms': 1000, 'us': 1}
    total = 0
    for token in value.split():
        match = re.fullmatch(r'([0-9]+)(h|min|s|ms|us)', token)
        check(match is not None, 'systemd_duration_shape')
        total += int(match[1]) * scales[match[2]]
    return total


def verify_sandbox_observation(value, stage):
    names = ('stage unit pid host_netns child_netns uid no_new_privs capabilities '
             'ipv4_blocked ipv6_blocked memory_max memory_swap_max pids_max cpu_max '
             'properties run_mount')
    if stage == 'captureworker':
        names += ' capture_runtime_seconds'
    fields(value, names, 'sandbox_fields')
    check(value['stage'] == stage and integer(value['pid'], 1), 'sandbox_stage')
    check(type(value['unit']) is str
          and re.fullmatch(r'pulse-q2-[a-f0-9]{24}-[a-z]+\.service', value['unit'])
          and value['unit'].endswith('-' + stage + '.service'), 'sandbox_unit')
    check(all(type(value[k]) is str and re.fullmatch(r'net:\[[0-9]+\]', value[k])
              for k in ('host_netns', 'child_netns'))
          and value['host_netns'] != value['child_netns'], 'network_namespace_not_separate')
    same({k: value[k] for k in ('uid', 'no_new_privs', 'capabilities', 'ipv4_blocked', 'ipv6_blocked')},
         {'uid': 65534, 'no_new_privs': True, 'capabilities': '0000000000000000',
          'ipv4_blocked': True, 'ipv6_blocked': True}, 'sandbox_privilege_or_network')
    same({k: value[k] for k in ('memory_max', 'memory_swap_max', 'pids_max', 'cpu_max')},
         {'memory_max': '4294967296', 'memory_swap_max': '0', 'pids_max': '64',
          'cpu_max': '100000 100000'}, 'cgroup_limits')
    props = value['properties']
    fields(props, 'PrivateNetwork NoNewPrivileges ProtectSystem ProtectHome KillMode SendSIGKILL '
                  'User Group CapabilityBoundingSet RestrictAddressFamilies RuntimeMaxUSec',
           'sandbox_property_scope')
    expected = {'PrivateNetwork': 'yes', 'NoNewPrivileges': 'yes', 'ProtectSystem': 'strict',
                'ProtectHome': 'yes', 'KillMode': 'control-group', 'SendSIGKILL': 'yes',
                'User': '65534', 'Group': '65534', 'CapabilityBoundingSet': '',
                'RestrictAddressFamilies': 'AF_UNIX'}
    same({k: props[k] for k in expected}, expected, 'service_property_mismatch')
    if stage == 'captureworker':
        seconds = value['capture_runtime_seconds']
        check(integer(seconds, 1, N.LIMITS['worker_service_seconds']), 'service_runtime_limit')
    else:
        seconds = {'installer': N.LIMITS['installer_seconds'],
                   'installcheck': N.LIMITS['installation_check_seconds'],
                   'decodecheck': N.LIMITS['decode_check_seconds']}.get(stage)
        check(seconds is not None, 'sandbox_stage')
    check(duration_microseconds(props['RuntimeMaxUSec']) == seconds * 1000000, 'service_runtime_limit')
    verify_run_mount(value['run_mount'], value['unit'])


def validate_ready(value, binding, index, pid, generations):
    fields(value, 'record_type binding worker_index pid runtime model tokenizer effective_generation scored',
           'ready_fields')
    check(value['record_type'] == 'next_reference_native_ready_v0'
          and integer(value['worker_index'], 1, 2) and value['worker_index'] == index
          and integer(value['pid'], 1) and value['pid'] == pid and value['scored'] is False,
          'ready_occurrence')
    same(value['binding'], binding, 'ready_binding')
    same(value['runtime'], EXPECTED_RUNTIME, 'ready_runtime')
    same(value['model'], EXPECTED_MODEL, 'ready_model')
    same(value['tokenizer'], EXPECTED_TOKENIZER, 'ready_tokenizer')
    same(value['effective_generation'], generations, 'ready_generation')


def validate_response(value, probe, expected_input, decode, generation, binding, index, pid):
    fields(value, 'record_type binding worker_index pid probe_id input_id max_new_tokens input_ids '
                  'new_token_ids text text_utf8_base64 stop_reason effective_generation_before '
                  'effective_generation_after scored', 'response_fields')
    check(value['record_type'] == 'next_reference_native_probe_response_v0'
          and integer(value['worker_index'], 1, 2) and value['worker_index'] == index
          and integer(value['pid'], 1) and value['pid'] == pid and value['scored'] is False,
          'response_occurrence')
    same(value['binding'], binding, 'response_binding')
    check(value['probe_id'] == probe['probe_id'] and value['input_id'] == probe['input_id']
          and type(value['max_new_tokens']) is int
          and value['max_new_tokens'] == probe['max_new_tokens'], 'response_probe')
    for name, maximum in (('input_ids', N.LIMITS['selected_context_tokens']),
                          ('new_token_ids', probe['max_new_tokens'])):
        ids = value[name]
        check(type(ids) is list and 1 <= len(ids) <= maximum
              and all(integer(token, 0, VOCAB_SIZE - 1) for token in ids), 'invalid_token_inventory')
    same(value['input_ids'], expected_input, 'input_tokens_changed')
    check(len(expected_input) + probe['max_new_tokens'] <= N.LIMITS['selected_context_tokens'],
          'context_limit_exceeded')
    ids = value['new_token_ids']; stops = {151645, 151643}
    if ids[-1] in stops:
        check(not any(token in stops for token in ids[:-1]) and value['stop_reason'] == 'eos',
              'eos_record_mismatch')
    else:
        check(len(ids) == probe['max_new_tokens'] and not any(token in stops for token in ids)
              and value['stop_reason'] == 'token_limit', 'incomplete_generation')
    check(type(value['text']) is str, 'response_text_type')
    check(value['text_utf8_base64'] == base64.b64encode(value['text'].encode('utf-8')).decode('ascii'),
          'original_text_bytes')
    check(decode(ids) == value['text'], 'independent_decoding_mismatch')
    same(value['effective_generation_before'], generation, 'effective_generation_before')
    same(value['effective_generation_after'], generation, 'effective_generation_changed')


def validate_cleanup(value, unit):
    fields(value, 'unit properties cgroup_empty_or_removed client_reaped', 'cleanup_fields')
    check(value['unit'] == unit and value['cgroup_empty_or_removed'] is True
          and value['client_reaped'] is True, 'cleanup_incomplete')
    props = value['properties']
    fields(props, 'LoadState ActiveState ControlGroup', 'cleanup_property_fields')
    check(props['LoadState'] in ('loaded', 'not-found') and props['ActiveState'] == 'inactive'
          and props['ControlGroup'] in ('', '/system.slice/' + unit), 'cleanup_not_inactive')


def validate_resources(value):
    fields(value, 'memory_peak_bytes memory_events cpu_stat', 'resource_fields')
    check(integer(value['memory_peak_bytes'], 1, N.LIMITS['memory_bytes']), 'memory_peak_bound')
    events = value['memory_events']; cpu = value['cpu_stat']
    for item in (events, cpu):
        # Preserve Linux names such as core_sched.force_idle_usec.
        check(type(item) is dict and 1 <= len(item) <= 64
              and all(type(k) is str and re.fullmatch(r'[a-z_]+(?:\.[a-z_]+)*', k)
                      and integer(v, 0) for k, v in item.items()), 'cgroup_counter_shape')
    check({'low', 'high', 'max', 'oom', 'oom_kill', 'oom_group_kill'} <= set(events),
          'memory_counter_missing')
    check(events['oom'] == events['oom_kill'] == events['oom_group_kill'] == 0, 'memory_oom_observed')
    check({'usage_usec', 'user_usec', 'system_usec', 'nr_periods', 'nr_throttled', 'throttled_usec'} <= set(cpu),
          'cpu_counter_missing')
    check(cpu['usage_usec'] > 0, 'cpu_usage_missing')


def validate_worker_observation(value, index, ready_raw, response_raws, probes):
    fields(value, 'record_type worker_index sandbox load_elapsed_ns calls ready_sha256 resources '
                  'cleanup worker_exit_code', 'worker_observation_fields')
    check(value['record_type'] == 'next_reference_native_worker_observation_v0'
          and integer(value['worker_index'], 1, 2) and value['worker_index'] == index,
          'worker_observation_identity')
    check(type(value['worker_exit_code']) is int and value['worker_exit_code'] == 0,
          'worker_exit_failure')
    verify_sandbox_observation(value['sandbox'], 'captureworker')
    check(integer(value['load_elapsed_ns'], 1, N.LIMITS['model_load_seconds'] * 10**9),
          'model_load_deadline')
    fixed_digest(ready_raw, value['ready_sha256'], 'ready_observation_binding')
    calls = value['calls']; check(type(calls) is list and len(calls) == 2, 'observed_call_count')
    prior = 0
    for call, raw, probe in zip(calls, response_raws, probes):
        fields(call, 'probe_id authorization_ns completed_ns elapsed_ns response_sha256', 'call_observation_fields')
        check(call['probe_id'] == probe['probe_id'], 'observed_call_order')
        check(integer(call['authorization_ns'], 1) and integer(call['completed_ns'], 1)
              and call['authorization_ns'] > prior and call['completed_ns'] > call['authorization_ns'],
              'external_call_clock')
        check(integer(call['elapsed_ns'], 1, N.LIMITS['probe_seconds'][probe['probe_id']] * 10**9)
              and call['elapsed_ns'] == call['completed_ns'] - call['authorization_ns'],
              'external_call_deadline')
        fixed_digest(raw, call['response_sha256'], 'response_observation_binding')
        prior = call['completed_ns']
    validate_resources(value['resources'])
    validate_cleanup(value['cleanup'], value['sandbox']['unit'])
    return value['sandbox']['pid']


def check_source_snapshot(source_root, rows, expected_digest):
    expected_paths = sorted(N.SOURCE_PATHS)
    check(type(rows) is list and [row.get('path') for row in rows] == expected_paths,
          'native_source_roster')
    actual = []
    for row in rows:
        fields(row, 'path size_bytes sha256', 'native_source_fields')
        check(integer(row['size_bytes'], 0, C.MAX_SOURCE_BYTES), 'native_source_size')
        hashed = C.hash_file(source_root / row['path'], max_bytes=C.MAX_SOURCE_BYTES)
        actual.append({'path': row['path'], **hashed})
    same(actual, rows, 'native_source_bytes')
    fixed_digest(C.encode(actual), expected_digest, 'native_source_external_anchor')


def verify_bundle_bytes(bundle):
    selection, _wheels, preparation = selected_inputs(bundle)
    source_rows = C.source_inventory(bundle / 'source', selection)
    same(preparation['source_files'], source_rows, 'original_source_bytes')
    payload_rows = C.bundle_expected(selection)
    expected = {'preparation.json'} | {row['path'] for row in payload_rows}
    expected.update('source/' + row['path'] for row in source_rows)
    helper = sibling('check_next_reference_runtime_v0.py', '_next_native_prepared_checker_v0')
    helper._tree(bundle, expected)
    helper._verify_bytes(bundle, source_rows, payload_rows, N.ANCHOR['preparation_sha256'], selection['limits'])


def verify_preparation_receipt(path, expected_digest):
    value, raw = record(path)
    fixed_digest(raw, expected_digest, 'preparation_receipt_external_binding')
    check(type(value) is dict and value.get('record_type') == 'next_reference_runtime_check_v0'
          and value.get('check_mode') == 'metadata_only'
          and value.get('preparation_sha256') == N.ANCHOR['preparation_sha256']
          and value.get('selection_sha256') == C.PROFILE_SHA256
          and value.get('input_selection_sha256') == C.INPUT_SHA256,
          'preparation_receipt_identity')
    C.validate_context(value.get('context'), N.ANCHOR['source_commit'], N.ANCHOR['run_id'])
    check(value.get('source_commit_bound') is True
          and value.get('full_wheel_sha256_verified') is True
          and value.get('native_dependency_resolution_checked') is False
          and value.get('native_dependency_resolution') is None, 'preparation_receipt_scope')
    same(value.get('state'), C.STATE, 'preparation_receipt_state')


def independent_tokenizer(bundle):
    # Called only after byte verification and isolated-runtime checks.
    import transformers
    from transformers import AutoTokenizer, GenerationConfig
    check(transformers.__version__ == '4.57.6', 'checker_transformers_version')
    tokenizer = AutoTokenizer.from_pretrained(str(bundle / 'model'), local_files_only=True,
                                             trust_remote_code=False, use_fast=True)
    observed = {'class': type(tokenizer).__name__, 'bos_token_id': tokenizer.bos_token_id,
                'eos_token_id': tokenizer.eos_token_id, 'pad_token_id': tokenizer.pad_token_id,
                'chat_template_sha256': C.digest(tokenizer.chat_template.encode('utf-8'))}
    same(observed, EXPECTED_TOKENIZER, 'checker_tokenizer_identity')
    return tokenizer, GenerationConfig


def verify_probes(source_root, preparation_source_root, bundle, venv, prelaunch, probes,
                  installation, evidence_dir, *, expected_prelaunch_sha256,
                  expected_source_sha, expected_run_id, expected_source_inventory_sha256):
    native_target()
    source_root = C.no_symlink_path(source_root); bundle = C.no_symlink_path(bundle)
    venv = C.no_symlink_path(venv); evidence_dir = C.no_symlink_path(evidence_dir)
    check(sys.flags.isolated and sys.prefix != sys.base_prefix
          and Path(sys.prefix).resolve() == venv.resolve(), 'checker_not_in_verified_venv')
    check(C.no_symlink_path(preparation_source_root) == bundle / 'source', 'preparation_source_location')
    pre, pre_raw = record(prelaunch)
    fixed_digest(pre_raw, expected_prelaunch_sha256, 'prelaunch_external_anchor')
    N.validate_prelaunch(pre)
    check(type(expected_source_sha) is str and re.fullmatch(r'[a-f0-9]{40}', expected_source_sha)
          and pre['context']['source_commit'] == pre['context']['workflow_sha'] == expected_source_sha,
          'native_source_commit_anchor')
    check(type(expected_run_id) is str and re.fullmatch(r'[1-9][0-9]*', expected_run_id)
          and pre['context']['run_id'] == expected_run_id, 'native_run_anchor')
    N.load_profile(source_root)
    check_source_snapshot(source_root, pre['source_files'], expected_source_inventory_sha256)
    verify_bundle_bytes(bundle)
    verify_preparation_receipt(evidence_dir / 'preparation-check.json', pre['preparation_receipt_sha256'])
    probe_set, probes_raw = record(probes)
    fixed_digest(probes_raw, pre['probes_sha256'], 'prelaunch_probe_binding')
    N.validate_probes(probe_set)
    same(probe_set, N.construct_probes(preparation_source_root), 'independent_probe_reconstruction')
    installed, installed_raw = record(installation)
    fixed_digest(installed_raw, pre['installation_sha256'], 'prelaunch_installation_binding')
    same(verify_installation(venv, bundle, evidence_dir / 'bootstrap.json', evidence_dir / 'pip-report.json',
                             expected_bootstrap_sha256=installed.get('bootstrap_inventory_sha256'),
                             expected_pip_report_sha256=installed.get('pip_report_sha256')),
         installed, 'installation_changed_after_probes')
    fixed_digest(C.encode(installed['inventory']), pre['environment_inventory_sha256'], 'environment_inventory_binding')
    stage_observations = {}
    for stage in ('installer', 'installcheck'):
        observed, _raw = record(evidence_dir / (stage + '-sandbox.json'))
        verify_sandbox_observation(observed, stage); stage_observations[stage] = observed
        cleanup, _raw = record(evidence_dir / (stage + '-cleanup.json'))
        validate_cleanup(cleanup, observed['unit'])
    tokenizer, generation_class = independent_tokenizer(bundle)
    generations = {}; tokens = {}
    for probe in probe_set['probes']:
        generation = generation_class(**{**N.GENERATION, 'max_new_tokens': probe['max_new_tokens']})
        generations[probe['probe_id']] = generation.to_dict()
        rendered = tokenizer.apply_chat_template(probe['messages'], tokenize=False,
                                                  add_generation_prompt=True, tools=None)
        tokenized = tokenizer(rendered, add_special_tokens=False, truncation=False, padding=False)
        ids = tokenized['input_ids']
        check(type(ids) is list and ids and all(integer(i, 0, VOCAB_SIZE - 1) for i in ids),
              'checker_input_tokens')
        check(len(ids) + probe['max_new_tokens'] <= N.LIMITS['selected_context_tokens'], 'checker_context_limit')
        tokens[probe['probe_id']] = ids
    binding = {'prelaunch_sha256': expected_prelaunch_sha256, 'profile_sha256': N.PROFILE_SHA256,
               'probes_sha256': pre['probes_sha256'], 'installation_sha256': pre['installation_sha256']}
    workers = []; responses_by_worker = []; pids = set(); units = set()
    for index in (1, 2):
        prefix = 'worker-' + str(index)
        ready, ready_raw = record(evidence_dir / (prefix + '-ready.json'))
        response_pairs = [record(evidence_dir / (prefix + '-response-' + str(i) + '.json')) for i in (1, 2)]
        observed, observed_raw = record(evidence_dir / (prefix + '-observation.json'))
        pid = validate_worker_observation(observed, index, ready_raw,
                                           [r[1] for r in response_pairs], probe_set['probes'])
        check(pid not in pids and observed['sandbox']['unit'] not in units, 'fresh_worker_identity_reused')
        pids.add(pid); units.add(observed['sandbox']['unit'])
        validate_ready(ready, binding, index, pid, generations)
        worker_responses = []
        for probe, (response, raw) in zip(probe_set['probes'], response_pairs):
            validate_response(response, probe, tokens[probe['probe_id']],
                              lambda ids: tokenizer.decode(ids, skip_special_tokens=True,
                                                           clean_up_tokenization_spaces=False),
                              generations[probe['probe_id']], binding, index, pid)
            worker_responses.append(response)
        responses_by_worker.append(worker_responses)
        workers.append({'worker_index': index, 'pid': pid, 'ready_sha256': C.digest(ready_raw),
                        'observation_sha256': C.digest(observed_raw),
                        'response_sha256': [C.digest(raw) for _value, raw in response_pairs],
                        'load_elapsed_ns': observed['load_elapsed_ns'],
                        'calls': observed['calls'], 'resources': observed['resources']})
    repeat_fields = ('input_ids', 'new_token_ids', 'text', 'text_utf8_base64', 'stop_reason',
                     'effective_generation_before', 'effective_generation_after')
    agreement = all(C.encode({k: a[k] for k in repeat_fields}) == C.encode({k: b[k] for k in repeat_fields})
                    for a, b in zip(*responses_by_worker))
    # Recheck the control source snapshot after the tokenizer has executed.
    # Inputs and the verified venv remain root-owned/read-only to this service;
    # no model is imported and isolated -B Python disables new bytecode caches.
    check_source_snapshot(source_root, pre['source_files'], expected_source_inventory_sha256)
    return {'record_type': 'next_reference_native_qualification_check_v0',
            'scope': 'two_fresh_processes_four_unscored_bounded_probes',
            'context': pre['context'], 'prelaunch_sha256': expected_prelaunch_sha256,
            'source_inventory_sha256': expected_source_inventory_sha256,
            'profile_sha256': N.PROFILE_SHA256, 'preparation_anchor': N.ANCHOR,
            'installation_sha256': pre['installation_sha256'], 'probes_sha256': pre['probes_sha256'],
            'fresh_worker_count': 2, 'unscored_call_count': 4, 'scored_call_count': 0,
            'observed_repeatability': agreement, 'workers': workers,
            'installation_verified': True, 'model_loading_observed': True,
            'inference_observed': True, 'native_runtime_qualified': True,
            **N.STATE}


def write_result(path, value, forbidden):
    path = C.no_symlink_path(path)
    check(path.parent.is_dir() and not path.exists(), 'checker_output_exists_or_parent_missing')
    for root in forbidden:
        root = C.no_symlink_path(root)
        check(path != root and root not in path.parents, 'checker_output_inside_input')
    with path.open('xb') as stream:
        stream.write(C.encode(value))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    install = sub.add_parser('verify-installation')
    for key in ('venv', 'bundle', 'bootstrap', 'pip-report', 'output',
                'expected-bootstrap-sha256', 'expected-pip-report-sha256'):
        install.add_argument('--' + key, required=True)
    native = sub.add_parser('verify-probes')
    for key in ('source-root', 'preparation-source-root', 'bundle', 'venv', 'prelaunch', 'probes',
                'installation', 'evidence-dir', 'output', 'expected-prelaunch-sha256',
                'expected-source-sha', 'expected-run-id', 'expected-source-inventory-sha256'):
        native.add_argument('--' + key, required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == 'verify-installation':
            native_target()
            check(sys.flags.isolated, 'isolated_checker_required')
            result = verify_installation(Path(args.venv), Path(args.bundle), Path(args.bootstrap),
                                         Path(args.pip_report),
                                         expected_bootstrap_sha256=args.expected_bootstrap_sha256,
                                         expected_pip_report_sha256=args.expected_pip_report_sha256)
        else:
            result = verify_probes(Path(args.source_root), Path(args.preparation_source_root),
                                   Path(args.bundle), Path(args.venv), Path(args.prelaunch),
                                   Path(args.probes), Path(args.installation), Path(args.evidence_dir),
                                   expected_prelaunch_sha256=args.expected_prelaunch_sha256,
                                   expected_source_sha=args.expected_source_sha,
                                   expected_run_id=args.expected_run_id,
                                   expected_source_inventory_sha256=args.expected_source_inventory_sha256)
        write_result(Path(args.output), result, (Path(args.venv), Path(args.bundle)))
    except (ValueError, OSError, KeyError, TypeError, zipfile.BadZipFile,
            configparser.Error, csv.Error) as exc:
        code = str(exc) if isinstance(exc, C.RuntimeInputError) else type(exc).__name__
        print('next_reference_native_check_failed: ' + code, file=sys.stderr)
        return 2
    print('next_reference_native_check_ok')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
