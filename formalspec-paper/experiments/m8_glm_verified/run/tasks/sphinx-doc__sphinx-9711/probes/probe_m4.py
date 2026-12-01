"""
Behaviour probes for the needs_extensions version comparison change.
Each probe observes; it never asserts.
"""

import types
import logging as stdlib_logging


def probe_01_semantic_0_10_vs_0_6():
    """O01: reqversion='0.6', extension.version='0.10.0'. String compare: '0.6'>'0.10.0' is True (bug). Semantic: 0.10.0>=0.6 so no error."""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError

    ext = types.SimpleNamespace(version='0.10.0')
    app = types.SimpleNamespace(extensions={'myext': ext})
    config = types.SimpleNamespace(needs_extensions={'myext': '0.6'})

    try:
        verify_needs_extensions(app, config)
        return 'no_error'
    except VersionRequirementError:
        return 'VersionRequirementError'


def probe_02_semantic_1_10_vs_1_6():
    """O01: reqversion='1.6', extension.version='1.10.0'. String compare: '1.6'>'1.10.0' is True (bug). Semantic: 1.10.0>=1.6 so no error."""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError

    ext = types.SimpleNamespace(version='1.10.0')
    app = types.SimpleNamespace(extensions={'myext': ext})
    config = types.SimpleNamespace(needs_extensions={'myext': '1.6'})

    try:
        verify_needs_extensions(app, config)
        return 'no_error'
    except VersionRequirementError:
        return 'VersionRequirementError'


def probe_03_semantic_2_0_vs_1_99():
    """O01: reqversion='1.99', extension.version='2.0'. String compare: '1.99'>'2.0' is True (bug). Semantic: 2.0>=1.99 so no error."""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError

    ext = types.SimpleNamespace(version='2.0')
    app = types.SimpleNamespace(extensions={'myext': ext})
    config = types.SimpleNamespace(needs_extensions={'myext': '1.99'})

    try:
        verify_needs_extensions(app, config)
        return 'no_error'
    except VersionRequirementError:
        return 'VersionRequirementError'


def probe_04_semantic_0_10_no_patch():
    """O01: reqversion='0.6', extension.version='0.10' (no patch). String compare: '0.6'>'0.10' is True (bug). Semantic: 0.10>=0.6 so no error."""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError

    ext = types.SimpleNamespace(version='0.10')
    app = types.SimpleNamespace(extensions={'myext': ext})
    config = types.SimpleNamespace(needs_extensions={'myext': '0.6'})

    try:
        verify_needs_extensions(app, config)
        return 'no_error'
    except VersionRequirementError:
        return 'VersionRequirementError'


def probe_05_req_more_components_equal_semantic():
    """O01: reqversion='0.6.0', extension.version='0.6'. String compare: '0.6.0'>'0.6' is True (bug). Semantic: 0.6.0==0.6 so no error."""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError

    ext = types.SimpleNamespace(version='0.6')
    app = types.SimpleNamespace(extensions={'myext': ext})
    config = types.SimpleNamespace(needs_extensions={'myext': '0.6.0'})

    try:
        verify_needs_extensions(app, config)
        return 'no_error'
    except VersionRequirementError:
        return 'VersionRequirementError'


def probe_06_unknown_version_raises():
    """O02: When extension.version is 'unknown version', VersionRequirementError should be raised regardless of reqversion."""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError

    ext = types.SimpleNamespace(version='unknown version')
    app = types.SimpleNamespace(extensions={'myext': ext})
    config = types.SimpleNamespace(needs_extensions={'myext': '0.6'})

    try:
        verify_needs_extensions(app, config)
        return 'no_error'
    except VersionRequirementError:
        return 'VersionRequirementError'


def probe_07_missing_extension_continues():
    """O03: When extension listed in needs_extensions is not loaded, function should continue without raising VersionRequirementError."""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError

    app = types.SimpleNamespace(extensions={})
    config = types.SimpleNamespace(needs_extensions={'missing_ext': '1.0'})

    try:
        verify_needs_extensions(app, config)
        return 'no_error'
    except VersionRequirementError:
        return 'VersionRequirementError'


def probe_08_missing_extension_warns():
    """O03: When extension listed in needs_extensions is not loaded, a warning should be emitted."""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError

    captured = []

    class ListHandler(stdlib_logging.Handler):
        def emit(self, record):
            captured.append(record.getMessage())

    handler = ListHandler()
    handler.setLevel(stdlib_logging.DEBUG)
    logger = stdlib_logging.getLogger('sphinx.extension')
    logger.addHandler(handler)
    orig_level = logger.level
    logger.setLevel(stdlib_logging.DEBUG)

    try:
        app = types.SimpleNamespace(extensions={})
        config = types.SimpleNamespace(needs_extensions={'nonexistent_ext': '1.0'})
        try:
            verify_needs_extensions(app, config)
            result = ('no_error', [r for r in captured if 'nonexistent_ext' in r])
        except VersionRequirementError:
            result = ('VersionRequirementError', [r for r in captured if 'nonexistent_ext' in r])
    finally:
        logger.setLevel(orig_level)
        logger.removeHandler(handler)

    return result


def probe_09_exact_match_no_error():
    """O04: When extension.version exactly equals reqversion, no error should be raised."""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError

    ext = types.SimpleNamespace(version='0.6')
    app = types.SimpleNamespace(extensions={'myext': ext})
    config = types.SimpleNamespace(needs_extensions={'myext': '0.6'})

    try:
        verify_needs_extensions(app, config)
        return 'no_error'
    except VersionRequirementError:
        return 'VersionRequirementError'


def probe_10_higher_version_no_error():
    """O04: When extension.version is clearly higher than reqversion (no string ambiguity), no error should be raised."""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError

    ext = types.SimpleNamespace(version='1.0')
    app = types.SimpleNamespace(extensions={'myext': ext})
    config = types.SimpleNamespace(needs_extensions={'myext': '0.6'})

    try:
        verify_needs_extensions(app, config)
        return 'no_error'
    except VersionRequirementError:
        return 'VersionRequirementError'


def probe_11_bug_report_scenario():
    """O04: Exact bug report scenario - sphinx_gallery.gen_gallery required 0.6, loaded 0.10.0 should be accepted."""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError

    ext = types.SimpleNamespace(version='0.10.0')
    app = types.SimpleNamespace(extensions={'sphinx_gallery.gen_gallery': ext})
    config = types.SimpleNamespace(needs_extensions={'sphinx_gallery.gen_gallery': '0.6'})

    try:
        verify_needs_extensions(app, config)
        return 'no_error'
    except VersionRequirementError:
        return 'VersionRequirementError'


def probe_12_lower_version_raises():
    """O05: When extension.version is lower than reqversion, VersionRequirementError should be raised."""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError

    ext = types.SimpleNamespace(version='0.5')
    app = types.SimpleNamespace(extensions={'myext': ext})
    config = types.SimpleNamespace(needs_extensions={'myext': '0.6'})

    try:
        verify_needs_extensions(app, config)
        return 'no_error'
    except VersionRequirementError:
        return 'VersionRequirementError'


def probe_13_error_message_format():
    """O05: VersionRequirementError message should contain extname, reqversion, and extension.version."""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError

    ext = types.SimpleNamespace(version='0.5.0')
    app = types.SimpleNamespace(extensions={'sphinx_gallery.gen_gallery': ext})
    config = types.SimpleNamespace(needs_extensions={'sphinx_gallery.gen_gallery': '0.6'})

    try:
        verify_needs_extensions(app, config)
        return 'no_error'
    except VersionRequirementError as e:
        msg = str(e)
        return {
            'has_extname': 'sphinx_gallery.gen_gallery' in msg,
            'has_reqversion': '0.6' in msg,
            'has_loaded_version': '0.5.0' in msg,
        }


def probe_14_config_needs_extensions_default():
    """O06: needs_extensions config value should have default ({}, None, [])."""
    from sphinx.config import Config

    default, rebuild, types_ = Config.config_values['needs_extensions']
    return {'default': repr(default), 'rebuild': repr(rebuild), 'types': repr(types_)}


def probe_15_none_needs_extensions():
    """PRESERVE: When config.needs_extensions is None, verify_needs_extensions should return without error."""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError

    app = types.SimpleNamespace(extensions={'myext': types.SimpleNamespace(version='1.0')})
    config = types.SimpleNamespace(needs_extensions=None)

    try:
        verify_needs_extensions(app, config)
        return 'no_error'
    except VersionRequirementError:
        return 'VersionRequirementError'


def probe_16_empty_needs_extensions():
    """PRESERVE: When config.needs_extensions is empty dict, verify_needs_extensions should return without error."""
    from sphinx.extension import verify_needs_extensions
    from sphinx.errors import VersionRequirementError

    app = types.SimpleNamespace(extensions={'myext': types.SimpleNamespace(version='1.0')})
    config = types.SimpleNamespace(needs_extensions={})

    try:
        verify_needs_extensions(app, config)
        return 'no_error'
    except VersionRequirementError:
        return 'VersionRequirementError'


def probe_17_extension_class_attrs():
    """PRESERVE: Extension class should expose name, module, version, parallel_read_safe, parallel_write_safe."""
    from sphinx.extension import Extension

    ext = Extension('test_ext', module='fake_module', version='1.2.3',
                    parallel_read_safe=True, parallel_write_safe=False)
    return {
        'name': ext.name,
        'module': ext.module,
        'version': ext.version,
        'parallel_read_safe': ext.parallel_read_safe,
        'parallel_write_safe': ext.parallel_write_safe,
    }


def probe_18_extension_default_version():
    """PRESERVE: Extension class default version should be 'unknown version' when version kwarg is not provided."""
    from sphinx.extension import Extension

    ext = Extension('test_ext', module='fake_module')
    return ext.version


def probe_19_version_requirement_error():
    """PRESERVE: VersionRequirementError should be a SphinxError subclass with category 'Sphinx version error'."""
    from sphinx.errors import VersionRequirementError, SphinxError

    return {
        'is_sphinx_error_subclass': issubclass(VersionRequirementError, SphinxError),
        'category': VersionRequirementError.category,
    }


# ---- harness (appended by m4/probes.py) ----
if __name__ == "__main__":
    import json as _json, re as _re, signal as _signal, sys as _sys

    def _canon(x, depth=0):
        if depth > 6:
            return "<deep>"
        if isinstance(x, dict):
            return {str(k): _canon(v, depth + 1) for k, v in sorted(x.items(), key=lambda kv: repr(kv[0]))}
        if isinstance(x, (set, frozenset)):
            return sorted((_canon(v, depth + 1) for v in x), key=repr)
        if isinstance(x, (list, tuple)):
            return [_canon(v, depth + 1) for v in x]
        if isinstance(x, (str, int, float, bool)) or x is None:
            return x
        return type(x).__name__ + ":" + repr(x)

    def _norm(s):
        s = _re.sub(r"0x[0-9a-fA-F]+", "0x?", s)
        return _re.sub(r"/tmp/[^\s'\"]+", "/tmp/?", s)[:2000]

    def _alarm(*_):
        raise TimeoutError("probe timeout")
    _signal.signal(_signal.SIGALRM, _alarm)
    _names = sorted(n for n, f in list(globals().items()) if n.startswith("probe_") and callable(f))
    for _n in _names:
        _f = globals()[_n]
        _tag = ((_f.__doc__ or "").strip().split(":", 1)[0] or "?")[:12]
        _signal.alarm(20)
        try:
            _out = "RET " + _norm(_json.dumps(_canon(_f()), sort_keys=True, default=repr))
        except BaseException as _e:
            _out = "EXC " + type(_e).__name__ + ": " + _norm(str(_e))[:300]
        finally:
            _signal.alarm(0)
        _sys.__stdout__.write("@@PROBE " + _json.dumps({"id": _n, "tag": _tag, "out": _out}) + "\n")
        _sys.__stdout__.flush()
