"""The Linux build bundles what the Linux app needs and nothing Windows-only.

Before this branch existed, ``python setup.py bdist_app`` failed on Linux
because no ``Analysis()`` was defined for the platform. The Linux branch must
carry the DJI Thermal SDK's shared libraries (``DjiThermalParserService``
preloads ``libexif`` and the Micro* libraries from that folder) and must not
carry the Windows Autel DLL or ``exiftool.exe``.
"""

import ast
import os

import pytest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
SPEC_PATH = os.path.join(REPO_ROOT, 'app.spec')


def _linux_analysis_keywords():
    """Keyword nodes of the Analysis() call under the ``Linux`` platform test."""
    with open(SPEC_PATH, encoding='utf-8') as handle:
        tree = ast.parse(handle.read(), filename=SPEC_PATH)
    for node in ast.walk(tree):
        if (isinstance(node, ast.If) and isinstance(node.test, ast.Compare)
                and any(isinstance(c, ast.Constant) and c.value == 'Linux' for c in node.test.comparators)):
            for call in ast.walk(node):
                if isinstance(call, ast.Call) and getattr(call.func, 'id', None) == 'Analysis':
                    return {kw.arg: kw.value for kw in call.keywords}
    pytest.fail("app.spec has no Analysis() for platform.system() == 'Linux'")


def _literal_entries(keyword):
    value = _linux_analysis_keywords()[keyword]
    return [ast.literal_eval(t) for t in ast.walk(value) if isinstance(t, ast.Tuple)]


def _references(value, name):
    return any(isinstance(node, ast.Name) and node.id == name for node in ast.walk(value))


def test_the_dji_linux_libraries_keep_their_folder_layout():
    sdk = ('app/external/dji_thermal_sdk_v1.7_20241205/linux',
           'external/dji_thermal_sdk_v1.7_20241205/linux')
    assert sdk in _literal_entries('binaries')


def test_windows_only_payloads_are_not_bundled():
    sources = [source for source, _ in _literal_entries('binaries')]
    assert not any('autel' in source.lower() for source in sources)
    assert not any(source.lower().endswith('exiftool.exe') for source in sources)


def test_exiftool_is_bundled_when_the_build_tree_has_it():
    keywords = _linux_analysis_keywords()
    assert _references(keywords['binaries'], 'exiftool_binaries')
    assert _references(keywords['datas'], 'exiftool_datas')


def test_data_files_match_the_windows_bundle():
    datas = dict(_literal_entries('datas'))
    for source in (
        'app/algorithms.conf',
        'app/drones.csv',
        'app/xmp.csv',
        'app/video.csv',
        'app/colors.pkl',
        'colors.csv',
        'app/resources/geoid/us_nga_egm96_15.tif',
        'resources/vendor/leaflet',
        'app/algorithms/models/AIPersonDetector/ai_person_model_V3_640.onnx',
        'app/algorithms/models/AIPersonDetector/ai_person_model_V3_1024.onnx',
    ):
        assert source in datas
    # ColorListService reads these from the bundle root.
    assert datas['app/colors.pkl'] == '.'
    assert datas['colors.csv'] == '.'
