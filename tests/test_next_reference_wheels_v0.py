"""Small synthetic wheels exercise metadata checks; no dependency is installed.

The fixture's explicit names, versions, filenames and 39 base requirements mirror
reviewed selection data. Contents are deliberately synthetic, including a module
that would fail if imported. These are parser/graph tests, not runtime evidence.
"""

import copy
import hashlib
from itertools import product
import os
from pathlib import Path
import stat
import struct
import sys
import tempfile
import unittest
import warnings
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import check_next_reference_wheels_v0 as wheel_check


SPECS = {'attrs': {'filename': 'attrs-26.1.0-py3-none-any.whl',
           'requirements': [],
           'requires_python': '>=3.9',
           'version': '26.1.0'},
 'certifi': {'filename': 'certifi-2026.7.22-py3-none-any.whl',
             'requirements': [],
             'requires_python': '>=3.7',
             'version': '2026.7.22'},
 'charset-normalizer': {'filename': 'charset_normalizer-3.5.2-cp311-cp311-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl',
                        'requirements': [],
                        'requires_python': '>=3.7',
                        'version': '3.5.2'},
 'filelock': {'filename': 'filelock-4.0.9-py3-none-any.whl',
              'requirements': [],
              'requires_python': '>=3.10',
              'version': '4.0.9'},
 'fsspec': {'filename': 'fsspec-2026.9.0-py3-none-any.whl',
            'requirements': [],
            'requires_python': '>=3.10',
            'version': '2026.9.0'},
 'hf-xet': {'filename': 'hf_xet-1.6.0-cp38-abi3-manylinux2014_x86_64.manylinux_2_17_x86_64.whl',
            'requirements': [],
            'requires_python': '>=3.8',
            'version': '1.6.0'},
 'huggingface-hub': {'filename': 'huggingface_hub-0.36.2-py3-none-any.whl',
                     'requirements': ['filelock',
                                      'fsspec>=2023.5.0',
                                      'hf-xet<2.0.0,>=1.1.3; platform_machine == "x86_64" or '
                                      'platform_machine == "amd64" or platform_machine == "arm64" '
                                      'or platform_machine == "aarch64"',
                                      'packaging>=20.9',
                                      'pyyaml>=5.1',
                                      'requests',
                                      'tqdm>=4.42.1',
                                      'typing-extensions>=3.7.4.3'],
                     'requires_python': '>=3.8.0',
                     'version': '0.36.2'},
 'idna': {'filename': 'idna-3.20-py3-none-any.whl',
          'requirements': [],
          'requires_python': '>=3.9',
          'version': '3.20'},
 'jinja2': {'filename': 'jinja2-3.1.6-py3-none-any.whl',
            'requirements': ['MarkupSafe>=2.0'],
            'requires_python': '>=3.7',
            'version': '3.1.6'},
 'jsonschema': {'filename': 'jsonschema-4.25.1-py3-none-any.whl',
                'requirements': ['attrs>=22.2.0',
                                 'jsonschema-specifications>=2023.03.6',
                                 'referencing>=0.28.4',
                                 'rpds-py>=0.7.1'],
                'requires_python': '>=3.9',
                'version': '4.25.1'},
 'jsonschema-specifications': {'filename': 'jsonschema_specifications-2025.9.1-py3-none-any.whl',
                               'requirements': ['referencing>=0.31.0'],
                               'requires_python': '>=3.9',
                               'version': '2025.9.1'},
 'markupsafe': {'filename': 'markupsafe-3.0.4-cp311-cp311-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl',
                'requirements': [],
                'requires_python': '>=3.9',
                'version': '3.0.4'},
 'mpmath': {'filename': 'mpmath-1.3.0-py3-none-any.whl',
            'requirements': [],
            'requires_python': None,
            'version': '1.3.0'},
 'networkx': {'filename': 'networkx-3.6.1-py3-none-any.whl',
              'requirements': [],
              'requires_python': '!=3.14.1,>=3.11',
              'version': '3.6.1'},
 'numpy': {'filename': 'numpy-2.4.6-cp311-cp311-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl',
           'requirements': [],
           'requires_python': '>=3.11',
           'version': '2.4.6'},
 'packaging': {'filename': 'packaging-26.3-py3-none-any.whl',
               'requirements': [],
               'requires_python': '>=3.9',
               'version': '26.3'},
 'pyyaml': {'filename': 'pyyaml-6.0.3-cp311-cp311-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl',
            'requirements': [],
            'requires_python': '>=3.8',
            'version': '6.0.3'},
 'referencing': {'filename': 'referencing-0.37.0-py3-none-any.whl',
                 'requirements': ['attrs>=22.2.0',
                                  'rpds-py>=0.7.0',
                                  "typing-extensions>=4.4.0; python_version < '3.13'"],
                 'requires_python': '>=3.10',
                 'version': '0.37.0'},
 'regex': {'filename': 'regex-2026.9.29-cp311-cp311-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl',
           'requirements': [],
           'requires_python': '>=3.10',
           'version': '2026.9.29'},
 'requests': {'filename': 'requests-2.34.2-py3-none-any.whl',
              'requirements': ['charset_normalizer<4,>=2',
                               'idna<4,>=2.5',
                               'urllib3<3,>=1.26',
                               'certifi>=2023.5.7'],
              'requires_python': '>=3.10',
              'version': '2.34.2'},
 'rfc8785': {'filename': 'rfc8785-0.1.4-py3-none-any.whl',
             'requirements': [],
             'requires_python': '>=3.8',
             'version': '0.1.4'},
 'rpds-py': {'filename': 'rpds_py-2026.6.3-cp311-cp311-manylinux_2_17_x86_64.manylinux2014_x86_64.whl',
             'requirements': [],
             'requires_python': '>=3.11',
             'version': '2026.6.3'},
 'safetensors': {'filename': 'safetensors-0.8.0-cp310-abi3-manylinux_2_17_x86_64.manylinux2014_x86_64.whl',
                 'requirements': [],
                 'requires_python': '>=3.10',
                 'version': '0.8.0'},
 'sympy': {'filename': 'sympy-1.14.0-py3-none-any.whl',
           'requirements': ['mpmath<1.4,>=1.1.0'],
           'requires_python': '>=3.9',
           'version': '1.14.0'},
 'tokenizers': {'filename': 'tokenizers-0.22.2-cp39-abi3-manylinux_2_17_x86_64.manylinux2014_x86_64.whl',
                'requirements': ['huggingface-hub>=0.16.4,<2.0'],
                'requires_python': '>=3.9',
                'version': '0.22.2'},
 'torch': {'filename': 'torch-2.8.0+cpu-cp311-cp311-manylinux_2_28_x86_64.whl',
           'requirements': ['filelock',
                            'typing-extensions>=4.10.0',
                            'sympy>=1.13.3',
                            'networkx',
                            'jinja2',
                            'fsspec'],
           'requires_python': '>=3.9.0',
           'version': '2.8.0+cpu'},
 'tqdm': {'filename': 'tqdm-4.70.1-py3-none-any.whl',
          'requirements': [],
          'requires_python': '>=3.8',
          'version': '4.70.1'},
 'transformers': {'filename': 'transformers-4.57.6-py3-none-any.whl',
                  'requirements': ['filelock',
                                   'huggingface-hub<1.0,>=0.34.0',
                                   'numpy>=1.17',
                                   'packaging>=20.0',
                                   'pyyaml>=5.1',
                                   'regex!=2019.12.17',
                                   'requests',
                                   'tokenizers<=0.23.0,>=0.22.0',
                                   'safetensors>=0.4.3',
                                   'tqdm>=4.27'],
                  'requires_python': '>=3.9.0',
                  'version': '4.57.6'},
 'typing-extensions': {'filename': 'typing_extensions-4.16.0-py3-none-any.whl',
                       'requirements': [],
                       'requires_python': '>=3.9',
                       'version': '4.16.0'},
 'urllib3': {'filename': 'urllib3-2.8.0-py3-none-any.whl',
             'requirements': [],
             'requires_python': '>=3.10',
             'version': '2.8.0'}}



def _zip_info(name, mode=stat.S_IFREG | 0o644):
    info = zipfile.ZipInfo(name, date_time=(2020, 1, 1, 0, 0, 0))
    info.create_system = 3
    info.external_attr = mode << 16
    info.compress_type = zipfile.ZIP_DEFLATED
    return info


def _pin(row, path):
    raw = path.read_bytes()
    row['size_bytes'] = len(raw)
    row['sha256'] = hashlib.sha256(raw).hexdigest()


def make_wheelhouse(parent):
    """Return (wheel_dir, rows) for 30 small independent synthetic wheel files."""
    directory = Path(parent) / 'wheelhouse'
    directory.mkdir()
    rows = []
    for name, spec in sorted(SPECS.items()):
        filename = spec['filename']
        prefix = '-'.join(filename.split('-')[:2]) + '.dist-info/'
        metadata = ['Metadata-Version: 2.4', 'Name: ' + name, 'Version: ' + spec['version']]
        if spec['requires_python']:
            metadata.append('Requires-Python: ' + spec['requires_python'])
        metadata += ['Requires-Dist: ' + requirement for requirement in spec['requirements']]
        metadata = ('\n'.join(metadata) + '\n\nSynthetic test wheel.\n').encode()
        interpreters, abis, platforms = filename[:-4].rsplit('-', 3)[-3:]
        tags = sorted('-'.join(parts) for parts in product(interpreters.split('.'),
                                                           abis.split('.'), platforms.split('.')))
        pure = 'true' if abis == 'none' and platforms == 'any' else 'false'
        wheel = ('Wheel-Version: 1.0\nRoot-Is-Purelib: ' + pure + '\n' +
                 ''.join('Tag: ' + tag + '\n' for tag in tags) + '\n').encode()
        path = directory / filename
        with zipfile.ZipFile(path, 'w') as archive:
            archive.writestr(_zip_info(prefix + 'METADATA'), metadata)
            archive.writestr(_zip_info(prefix + 'WHEEL'), wheel)
            archive.writestr(_zip_info(name.replace('-', '_') + '/__init__.py'),
                             b'raise AssertionError("selected wheel code must not execute")\n')
        row = dict(filename=filename, distribution=name, version=spec['version'],
                   size_bytes=0, sha256='',
                   url='https://files.pythonhosted.org/packages/synthetic/' + filename)
        _pin(row, path)
        rows.append(row)
    return directory, rows


def rewrite_fixture_wheel(directory, rows, name, metadata_transform=None,
                          wheel_transform=None, extra_members=()):
    """Change synthetic content and repin its local row; never touches real wheels."""
    row = next(row for row in rows if row['distribution'] == name)
    path = directory / row['filename']
    with zipfile.ZipFile(path) as archive:
        members = [(info, archive.read(info)) for info in archive.infolist()]
    with zipfile.ZipFile(path, 'w') as archive:
        for info, raw in members:
            if info.filename.endswith('.dist-info/METADATA') and metadata_transform:
                raw = metadata_transform(raw.decode()).encode()
            if info.filename.endswith('.dist-info/WHEEL') and wheel_transform:
                raw = wheel_transform(raw.decode()).encode()
            archive.writestr(info, raw)
        for info, raw in extra_members:
            archive.writestr(info, raw)
    _pin(row, path)


class WheelMetadataTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.directory, self.rows = make_wheelhouse(self.temporary.name)

    def reject(self, code):
        with self.assertRaises(wheel_check.WheelError) as caught:
            wheel_check.inspect_wheels(self.directory, self.rows)
        self.assertEqual(caught.exception.code, code)

    def alter_metadata(self, name, transform):
        rewrite_fixture_wheel(self.directory, self.rows, name, metadata_transform=transform)

    def replace_metadata(self, name, before, after):
        self.alter_metadata(name, lambda raw: raw.replace(before, after))

    def append_requirement(self, requirement, name='torch'):
        self.replace_metadata(name, '\n\n', '\nRequires-Dist: ' + requirement + '\n\n')

    def test_complete_target_graph_is_deterministic_without_imports(self):
        imported_before = set(sys.modules)
        report = wheel_check.inspect_wheels(self.directory, self.rows)
        self.assertEqual(report, wheel_check.inspect_wheels(self.directory, list(reversed(self.rows))))
        self.assertEqual(report['wheel_count'], 30)
        self.assertEqual(report['active_dependency_edge_count'], 39)
        self.assertEqual(report['target']['python_full_version'], '3.11.16')
        self.assertEqual(report['roots'], {'torch': '2.8.0+cpu', 'transformers': '4.57.6',
                                          'jsonschema': '4.25.1', 'rfc8785': '0.1.4'})
        self.assertTrue(report['metadata_analysis_only'])
        for field in ('full_wheel_sha256_verified', 'native_resolution_performed',
                      'installation_performed', 'selected_wheel_code_imported', 'inference_executed'):
            self.assertIs(report[field], False)
        self.assertEqual(report['authority_effect'], 'none')
        self.assertNotIn('torch', set(sys.modules) - imported_before)
        self.assertNotIn('transformers', set(sys.modules) - imported_before)

    def test_full_wheel_digest_is_explicitly_outside_this_function(self):
        self.rows[0]['sha256'] = '0' * 64
        report = wheel_check.inspect_wheels(self.directory, self.rows)
        self.assertIs(report['full_wheel_sha256_verified'], False)

    def test_missing_and_unexpected_directory_members(self):
        (self.directory / 'unexpected.whl').write_bytes(b'extra')
        self.reject('wheel_directory_roster')
        (self.directory / 'unexpected.whl').unlink()
        (self.directory / self.rows[0]['filename']).unlink()
        self.reject('wheel_directory_roster')

    def test_duplicate_selected_distribution(self):
        self.rows[-1] = copy.deepcopy(self.rows[0])
        self.reject('wheel_duplicate_selection')

    def test_row_shape_and_size_types_are_strict(self):
        self.rows[0]['size_bytes'] = True
        self.reject('wheel_size_limit')
        self.rows[0]['size_bytes'] = 1
        self.rows[0]['extra'] = 'not allowed'
        self.reject('wheel_row_fields')

    def test_expected_file_size_is_enforced(self):
        self.rows[0]['size_bytes'] += 1
        self.reject('wheel_file_size')

    def test_bad_metadata_identity_and_duplicate_identity(self):
        self.replace_metadata('attrs', 'Name: attrs', 'Name: not-attrs')
        self.reject('wheel_metadata_identity')
        self.replace_metadata('attrs', 'Name: not-attrs', 'Name: attrs\nName: attrs')
        self.reject('wheel_metadata_header_count')

    def test_root_version_is_fixed(self):
        row = next(row for row in self.rows if row['distribution'] == 'torch')
        row['version'] = '2.8.0'
        row['filename'] = row['filename'].replace('2.8.0+cpu', '2.8.0')
        row['url'] = 'https://files.pythonhosted.org/packages/synthetic/' + row['filename']
        self.reject('wheel_root_version')

    def test_cpython_full_version_constraint(self):
        self.replace_metadata('attrs', 'Requires-Python: >=3.9', 'Requires-Python: >=3.11.17')
        self.reject('wheel_requires_python')

    def test_marker_uses_explicit_target_not_host(self):
        self.replace_metadata('referencing', "python_version < '3.13'", "python_version < '3.12'")
        report = wheel_check.inspect_wheels(self.directory, self.rows)
        self.assertTrue(any(edge['from'] == 'referencing' and edge['to'] == 'typing-extensions'
                            for edge in report['active_dependencies']))

    def test_unbound_host_marker_is_rejected(self):
        self.append_requirement('filelock; platform_release == "unbound"')
        self.reject('wheel_unbound_marker')

    def test_dependency_version_and_missing_dependency(self):
        self.replace_metadata('transformers', 'tokenizers<=0.23.0,>=0.22.0', 'tokenizers>=999')
        self.reject('wheel_dependency_version')
        self.replace_metadata('transformers', 'tokenizers>=999', 'unselected-package>=1')
        self.reject('wheel_missing_dependency')

    def test_required_extras_are_traversed(self):
        self.replace_metadata('torch', 'Requires-Dist: filelock\n', 'Requires-Dist: filelock[proof]\n')
        self.reject('wheel_missing_extra')
        self.replace_metadata('filelock', '\n\n', '\nProvides-Extra: proof\n'
                              'Requires-Dist: unselected-package; extra == "proof"\n\n')
        self.reject('wheel_missing_dependency')

    def test_inactive_optional_gpu_and_duplicate_requirements_are_allowed(self):
        for unused in ('nvidia-cublas-cu12; extra == "cuda"', 'torchvision; extra == "vision"',
                       'torchvision; extra == "vision"'):
            self.append_requirement(unused)
        report = wheel_check.inspect_wheels(self.directory, self.rows)
        self.assertEqual(report['active_dependency_edge_count'], 39)

    def test_active_gpu_and_duplicate_requirements_are_rejected(self):
        self.append_requirement('nvidia-cublas-cu12')
        self.reject('wheel_gpu_dependency')
        self.replace_metadata('torch', 'Requires-Dist: nvidia-cublas-cu12\n',
                              'Requires-Dist: filelock\n')
        self.reject('wheel_duplicate_active_requirement')

    def test_even_inactive_direct_url_dependency_is_rejected(self):
        self.append_requirement('unselected @ https://example.invalid/a.whl ; extra == "test"')
        self.reject('wheel_url_dependency')

    def test_unused_selected_wheel_is_rejected(self):
        self.replace_metadata('transformers', 'Requires-Dist: numpy>=1.17\n', '')
        self.reject('wheel_unused_selection')

    def test_extra_active_edge_is_rejected(self):
        self.append_requirement('attrs')
        self.reject('wheel_dependency_edge_count')

    def test_source_url_must_match_local_filename_and_allowed_host(self):
        self.rows[0]['url'] = 'https://example.invalid/' + self.rows[0]['filename']
        self.reject('wheel_source_url')
        self.rows[0]['url'] = 'https://files.pythonhosted.org/not-the-wheel.whl'
        self.reject('wheel_source_url')

    def test_wheel_tag_header_must_match_filename(self):
        rewrite_fixture_wheel(self.directory, self.rows, 'torch',
                              wheel_transform=lambda raw: raw.replace('cp311-cp311', 'cp312-cp312'))
        self.reject('wheel_tag_identity')

    def test_incompatible_filename_tag_is_rejected(self):
        row = next(row for row in self.rows if row['distribution'] == 'torch')
        row['filename'] = row['filename'].replace('cp311-cp311', 'cp312-cp312')
        row['url'] = 'https://files.pythonhosted.org/packages/synthetic/' + row['filename']
        self.reject('wheel_target_tag')

    def test_symlink_and_hardlink_wheel_files_are_rejected(self):
        row = self.rows[0]
        path = self.directory / row['filename']
        real = Path(self.temporary.name) / 'saved.whl'
        path.rename(real)
        path.symlink_to(real)
        self.reject('wheel_symlink_path')
        path.unlink()
        os.link(real, path)
        self.reject('wheel_regular_single_link')

    def test_symlinked_wheelhouse_parent_is_rejected(self):
        link = Path(self.temporary.name) / 'shortcut'
        link.symlink_to(self.directory, target_is_directory=True)
        self.directory = link
        self.reject('wheel_symlink_path')

    def test_zip_traversal_and_link_members_are_rejected(self):
        rewrite_fixture_wheel(self.directory, self.rows, 'attrs',
                              extra_members=[(_zip_info('../escape'), b'unsafe')])
        self.reject('wheel_zip_member_path')

    def test_zip_symlink_member_is_rejected(self):
        rewrite_fixture_wheel(self.directory, self.rows, 'attrs',
                              extra_members=[(_zip_info('link', stat.S_IFLNK | 0o777), b'target')])
        self.reject('wheel_zip_member_type')

    def test_duplicate_zip_member_is_rejected(self):
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', UserWarning)
            rewrite_fixture_wheel(self.directory, self.rows, 'attrs',
                                  extra_members=[(_zip_info('attrs/__init__.py'), b'duplicate')])
        self.reject('wheel_zip_duplicate_member')

    def test_extra_dist_info_metadata_is_rejected(self):
        rewrite_fixture_wheel(self.directory, self.rows, 'attrs',
                              extra_members=[(_zip_info('other-1.dist-info/METADATA'), b'Name: other\n')])
        self.reject('wheel_dist_info_identity')

    def test_metadata_size_is_bounded_before_decompression(self):
        self.alter_metadata('attrs', lambda raw: raw + 'X' * (512 * 1024))
        self.reject('wheel_metadata_size')

    def test_central_directory_size_is_bounded_before_parsing(self):
        row = self.rows[0]
        path = self.directory / row['filename']
        raw = bytearray(path.read_bytes())
        offset = raw.rfind(b'PK\x05\x06')
        struct.pack_into('<L', raw, offset + 12, 9 * 1024 * 1024)
        path.write_bytes(raw)
        _pin(row, path)
        self.reject('wheel_zip_directory_size')

    def test_central_directory_member_count_cannot_underreport(self):
        row = self.rows[0]
        path = self.directory / row['filename']
        raw = bytearray(path.read_bytes())
        offset = raw.rfind(b'PK\x05\x06')
        struct.pack_into('<HH', raw, offset + 8, 1, 1)
        path.write_bytes(raw)
        _pin(row, path)
        self.reject('wheel_zip_directory_count')

    def test_zip_member_count_is_bounded_before_parsing(self):
        row = self.rows[0]
        path = self.directory / row['filename']
        raw = bytearray(path.read_bytes())
        offset = raw.rfind(b'PK\x05\x06')
        struct.pack_into('<HH', raw, offset + 8, 20001, 20001)
        path.write_bytes(raw)
        _pin(row, path)
        self.reject('wheel_zip_directory_count')


if __name__ == '__main__':
    unittest.main()
