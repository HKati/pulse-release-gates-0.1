"""Offline tests of the manual family/Q4 carrier and the actual Python guard.

No artifact is downloaded, no native service is started and no model is loaded.
The workflow's context gate and repository hygiene guard are executed directly.
"""

import ast
import copy
import hashlib
from pathlib import Path
import re
import shutil
import subprocess
import sys

import pytest
import yaml


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = '.github/workflows/next_reference_family_acquisition_v0.yml'
PREPARATION_SOURCE = '55f64d11052266c64fe80bb59036f3c8e8980f16'
REPOSITORY = 'HKati/pulse-release-gates-0.1'
COMPANIONS = (
    'test_next_reference_full_archive_v0.py',
    'test_next_reference_family_metrics_v0.py',
    'test_next_reference_family_contract_v0.py',
    'test_next_reference_family_worker_v0.py',
    'test_next_reference_family_checker_v0.py',
    'test_next_reference_family_supervisor_v0.py',
    'test_next_reference_family_workflow_v0.py',
)


def workflow():
    return yaml.load((ROOT / WORKFLOW).read_bytes(), Loader=yaml.BaseLoader)


def steps():
    return workflow()['jobs']['acquire']['steps']


def context_gate():
    first = steps()[0]['run']
    prefix, program = first.split("python - <<'PY'\n", 1)
    assert prefix.strip() == 'set -euo pipefail' and program.endswith('PY\n')
    return program[:-3]


def context():
    return {
        'EXPECTED_SOURCE_SHA': 'a' * 40,
        'GITHUB_REPOSITORY': REPOSITORY,
        'GITHUB_ACTOR': 'HKati',
        'GITHUB_TRIGGERING_ACTOR': 'HKati',
        'GITHUB_REF': 'refs/heads/main',
        'GITHUB_EVENT_NAME': 'workflow_dispatch',
        'GITHUB_RUN_ATTEMPT': '1',
        'GITHUB_WORKFLOW_REF': REPOSITORY + '/' + WORKFLOW + '@refs/heads/main',
        'GITHUB_SHA': 'a' * 40,
        'GITHUB_WORKFLOW_SHA': 'a' * 40,
    }


def execute_context_gate(environment):
    return subprocess.run(
        [sys.executable, '-I', '-B', '-c', context_gate()],
        env=environment, stdin=subprocess.DEVNULL, capture_output=True,
        text=True, timeout=10,
    )


def hygiene_guard():
    document = yaml.load((ROOT / '.github/workflows/repo_hygiene.yml').read_bytes(),
                         Loader=yaml.BaseLoader)
    runs = [step['run'] for step in document['jobs']['hygiene_guardrails']['steps']
            if step.get('name') ==
            'Repo hygiene: enforce Python version sync (environment.yml vs workflows)']
    assert len(runs) == 1
    prefix, program = runs[0].split("python3 - <<'PY'\n", 1)
    assert prefix.strip() == 'set -euo pipefail' and program.endswith('PY\n')
    return program[:-3]


def run_hygiene(tmp_path, fault=None):
    """Use all current carriers so only the selected mutation can fail."""
    shutil.copytree(ROOT / '.github/workflows', tmp_path / '.github/workflows')
    (tmp_path / 'environment.yml').write_bytes((ROOT / 'environment.yml').read_bytes())
    path = tmp_path / WORKFLOW
    document = workflow()
    job = document['jobs']['acquire']
    setup = next(step for step in job['steps']
                 if step.get('uses', '').startswith('actions/setup-python@'))
    if fault == 'patch':
        setup['with']['python-version'] = '3.11.15'
    elif fault == 'floating':
        setup['with']['python-version'] = '3.11'
    elif fault == 'duplicate':
        job['steps'].append(copy.deepcopy(setup))
    elif fault == 'missing_setup':
        job['steps'].remove(setup)
    elif fault == 'wrong_job':
        document['jobs']['other'] = document['jobs'].pop('acquire')
    elif fault == 'other_job':
        document['jobs']['other'] = {'steps': [copy.deepcopy(setup)]}
    elif fault == 'dynamic':
        setup['with']['python-version'] = '${{ inputs.version }}'
    if fault not in (None, 'missing_workflow', 'symlink', 'alias'):
        path.write_text(yaml.safe_dump(document, sort_keys=False), encoding='utf-8')
    elif fault == 'missing_workflow':
        path.unlink()
    elif fault == 'symlink':
        target = tmp_path / 'reviewed-workflow.txt'
        path.rename(target)
        path.symlink_to(target)
    elif fault == 'alias':
        path.rename(path.with_name('another_family_acquisition_v0.yml'))
    return subprocess.run(
        [sys.executable, '-I', '-B', '-c', hygiene_guard()], cwd=tmp_path,
        stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=15,
    )


def test_family_carrier_is_manual_read_only_and_bounded():
    document = workflow()
    assert document['name'] == 'Next reference family and Q4 acquisition v0'
    assert set(document['on']) == {'workflow_dispatch'}
    inputs = document['on']['workflow_dispatch']['inputs']
    assert set(inputs) == {'source_commit'}
    assert inputs['source_commit']['type'] == 'string'
    assert inputs['source_commit']['required'] == 'true'
    assert document['permissions'] == {'contents': 'read', 'actions': 'read'}
    assert document['concurrency'] == {
        'group': 'next-reference-family-acquisition-v0',
        'cancel-in-progress': 'false',
    }
    assert set(document['jobs']) == {'acquire'}
    job = document['jobs']['acquire']
    assert job['runs-on'] == 'ubuntu-24.04'
    assert job['timeout-minutes'] == '210'
    assert job['env'] == {
        'EXPECTED_SOURCE_SHA': '${{ inputs.source_commit }}',
        'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONNOUSERSITE': '1',
    }
    assert job['steps'][0]['run'].startswith('set -euo pipefail\n')
    text = (ROOT / WORKFLOW).read_text(encoding='utf-8')
    for forbidden in ('contents: write', 'actions: write', 'id-token:',
                      'pull_request', 'workflow_call:', 'workflow_run:',
                      'git push', 'gh pr', 'secrets.', 'continue-on-error:'):
        assert forbidden not in text


def test_original_preparation_and_current_control_have_separate_exact_checkouts():
    selected = steps()
    checkouts = [(index, step) for index, step in enumerate(selected)
                 if step.get('uses', '').startswith('actions/checkout@')]
    assert len(checkouts) == 2
    assert checkouts[0][0] == 1 and checkouts[1][0] == 2
    assert checkouts[0][1]['with'] == {
        'ref': '${{ inputs.source_commit }}', 'fetch-depth': '1',
        'persist-credentials': 'false',
    }
    assert checkouts[1][1]['with'] == {
        'ref': PREPARATION_SOURCE, 'path': 'preparation-source',
        'fetch-depth': '1', 'persist-credentials': 'false',
    }
    setups = [(index, step) for index, step in enumerate(selected)
              if step.get('uses', '').startswith('actions/setup-python@')]
    assert len(setups) == 1 and setups[0][0] == 3
    assert setups[0][1]['with'] == {'python-version': '3.11.16'}
    for step in selected:
        if 'uses' in step:
            assert re.fullmatch(r'[^@]+@[0-9a-f]{40}', step['uses'])


def test_only_intake_receives_the_actions_read_token():
    selected = steps()
    token_steps = [step for step in selected if 'GH_TOKEN' in step.get('env', {})]
    assert len(token_steps) == 1
    intake = token_steps[0]
    assert intake == selected[4]
    assert intake['env'] == {'GH_TOKEN': '${{ github.token }}'}
    assert 'python -I tools/intake_next_reference_preparation_v0.py' in intake['run']
    assert '--download' in intake['run']
    assert '--output-dir "$task_dir"' in intake['run']
    assert 'next-reference-family-input-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT' in intake['run']
    assert all('${{ github.token }}' not in str(step) for step in selected if step != intake)


def test_family_supervisor_receives_observed_context_and_explicit_roots():
    native = next(step for step in steps() if step.get('id') == 'acquire')
    assert native == steps()[5]
    assert 'env' not in native
    script = native['run']
    match = re.search(r'sudo --preserve-env=([^\s\\]+)', script)
    assert match is not None
    assert set(match.group(1).split(',')) == {
        'GITHUB_REPOSITORY', 'GITHUB_ACTOR', 'GITHUB_TRIGGERING_ACTOR',
        'GITHUB_REF', 'GITHUB_EVENT_NAME', 'GITHUB_RUN_ATTEMPT',
        'GITHUB_WORKFLOW_REF', 'GITHUB_SHA', 'GITHUB_WORKFLOW_SHA',
        'GITHUB_RUN_ID', 'ImageOS', 'ImageVersion',
    }
    assert 'sudo -E' not in script and 'GH_TOKEN' not in script
    assert "python_path=\"$(python -I -c 'import sys; print(sys.executable)')\"" in script
    for argument in (
        '"$python_path" -I -B tools/acquire_next_reference_family_v0.py',
        '--repo-root "$GITHUB_WORKSPACE"',
        '--preparation-source-root "$GITHUB_WORKSPACE/preparation-source"',
        '--input-dir "$task_dir"', '--output-dir "$result_dir"',
        '--expected-source-sha "$EXPECTED_SOURCE_SHA"', '--confirm-fresh-workload',
    ):
        assert argument in script
    assert 'next-reference-family-results-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT' in script


def test_failure_upload_is_always_limited_to_the_bounded_result_directory():
    uploads = [step for step in steps()
               if step.get('uses', '').startswith('actions/upload-artifact@')]
    assert len(uploads) == 1
    upload = uploads[0]
    assert upload == steps()[-1] and upload['if'] == 'always()'
    assert upload['with'] == {
        'name': 'next-reference-family-acquisition-${{ github.run_id }}-${{ github.run_attempt }}',
        'path': '${{ runner.temp }}/next-reference-family-results-${{ github.run_id }}-${{ github.run_attempt }}/',
        'if-no-files-found': 'warn', 'include-hidden-files': 'true',
        'compression-level': '6', 'overwrite': 'false', 'retention-days': '30',
    }


def test_all_embedded_shell_and_python_parse_without_execution():
    for step in steps():
        if 'run' not in step:
            continue
        result = subprocess.run(['bash', '-n'], input=step['run'], text=True,
                                capture_output=True, timeout=10)
        assert result.returncode == 0, step['name'] + ': ' + result.stderr
    compile(context_gate(), '<full-workload-context-gate>', 'exec')


def test_actual_context_gate_accepts_exact_owner_main_first_attempt():
    result = execute_context_gate(context())
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize(('key', 'value', 'error'), [
    ('EXPECTED_SOURCE_SHA', '', 'source_commit_format'),
    ('EXPECTED_SOURCE_SHA', 'a' * 39, 'source_commit_format'),
    ('EXPECTED_SOURCE_SHA', 'A' * 40, 'source_commit_format'),
    ('EXPECTED_SOURCE_SHA', 'a' * 40 + '\n', 'source_commit_format'),
    ('EXPECTED_SOURCE_SHA', ' ' + 'a' * 40, 'source_commit_format'),
    ('GITHUB_REPOSITORY', 'another/repository', 'workflow_context_mismatch'),
    ('GITHUB_ACTOR', 'somebody', 'workflow_context_mismatch'),
    ('GITHUB_TRIGGERING_ACTOR', 'somebody', 'workflow_context_mismatch'),
    ('GITHUB_REF', 'refs/heads/topic', 'workflow_context_mismatch'),
    ('GITHUB_REF', 'refs/pull/1/merge', 'workflow_context_mismatch'),
    ('GITHUB_EVENT_NAME', 'pull_request', 'workflow_context_mismatch'),
    ('GITHUB_EVENT_NAME', 'push', 'workflow_context_mismatch'),
    ('GITHUB_RUN_ATTEMPT', '2', 'workflow_context_mismatch'),
    ('GITHUB_RUN_ATTEMPT', '01', 'workflow_context_mismatch'),
    ('GITHUB_WORKFLOW_REF', REPOSITORY + '/other.yml@refs/heads/main', 'workflow_context_mismatch'),
    ('GITHUB_SHA', 'b' * 40, 'workflow_source_mismatch'),
    ('GITHUB_WORKFLOW_SHA', 'b' * 40, 'workflow_source_mismatch'),
])
def test_actual_context_gate_rejects_different_identity_before_checkout(key, value, error):
    environment = context()
    environment[key] = value
    result = execute_context_gate(environment)
    assert result.returncode == 1
    assert result.stderr.strip() == error and not result.stdout


@pytest.mark.parametrize('key', tuple(context()))
def test_actual_context_gate_rejects_absent_context(key):
    environment = context()
    del environment[key]
    result = execute_context_gate(environment)
    assert result.returncode == 1 and 'Traceback' not in result.stderr


def test_actual_hygiene_guard_accepts_complete_current_repository(tmp_path):
    result = run_hygiene(tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize('fault', [
    'patch', 'floating', 'duplicate', 'missing_setup', 'wrong_job',
    'other_job', 'dynamic', 'missing_workflow', 'symlink', 'alias',
])
def test_actual_hygiene_guard_rejects_family_acquisition_pin_or_scope_changes(tmp_path, fault):
    result = run_hygiene(tmp_path, fault)
    assert result.returncode == 1, result.stdout + result.stderr
    assert WORKFLOW in result.stdout and '::error' in result.stdout
    assert 'Traceback' not in result.stderr


def test_seven_family_companions_are_registered_once_without_manifest_migration():
    tree = ast.parse((ROOT / 'tests/test_required_gate_suite_contract_v0.py').read_text())
    assignments = [node for node in ast.walk(tree) if isinstance(node, ast.Assign)
                   and any(isinstance(target, ast.Name) and target.id == 'acquisition_tests'
                           for target in node.targets)]
    assert len(assignments) == 1
    names = ast.literal_eval(assignments[0].value)
    for name in COMPANIONS:
        assert names.count(name) == 1
    for path, digest in {
        'ci/tools-tests.list': '4ca6ae37463948b0f825b09f6ccb45b19eb5b6e825315e6550e45fdfb3d9b3e2',
        'ci/pytest-tests.list': '88a7c157b7ecdd0bb73561ead8c08b122402cbaa7d07eb3eafcd8e5e97cfb38a',
    }.items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest


if __name__ == '__main__':
    raise SystemExit(pytest.main([__file__]))
