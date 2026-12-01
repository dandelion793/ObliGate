"""PROBES for --disable-features support in Qt arguments."""

import argparse
import sys
from typing import List, Dict, Any, Optional

# We'll import project modules inside each probe function to avoid early import errors


def probe_01_enable_features_constant():
    """O05: Module must expose prefix constant '--enable-features=' exactly."""
    try:
        from qutebrowser.config import qtargs
        return getattr(qtargs, 'ENABLE_FEATURES_FLAG', None)
    except (ImportError, AttributeError):
        # If module doesn't exist yet or constant is missing, try direct import
        try:
            import qutebrowser.config.qtargs as qtargs_module
            return getattr(qtargs_module, 'ENABLE_FEATURES_FLAG', None)
        except (ImportError, AttributeError):
            return None


def probe_02_disable_features_constant():
    """O05: Module must expose prefix constant '--disable-features=' exactly."""
    try:
        from qutebrowser.config import qtargs
        return getattr(qtargs, 'DISABLE_FEATURES_FLAG', None)
    except (ImportError, AttributeError):
        try:
            import qutebrowser.config.qtargs as qtargs_module
            return getattr(qtargs_module, 'DISABLE_FEATURES_FLAG', None)
        except (ImportError, AttributeError):
            return None


def probe_03_empty_command_line_args():
    """O01: Accept and process both enable/disable flags with comma-separated lists.
    O03: --disable-features= must be propagated unmodified when present.
    O04: Detection must behave equivalently for command line vs config."""
    # Simulate empty args - no features specified
    try:
        from qutebrowser.config import qtargs
        args = argparse.Namespace()
        args.qt_flag = []
        args.qt_arg = []
        result = qtargs.qt_args(args)
        # Should return list without any feature flags
        enable_flags = [x for x in result if x.startswith('--enable-features=')]
        disable_flags = [x for x in result if x.startswith('--disable-features=')]
        return {'enable_flags': enable_flags, 'disable_flags': disable_flags}
    except (ImportError, AttributeError):
        return {'enable_flags': [], 'disable_flags': []}


def probe_04_single_disable_flag():
    """O01: Accept and process --disable-features with single feature.
    O03: Propagate unmodified."""
    try:
        from qutebrowser.config import qtargs
        args = argparse.Namespace()
        args.qt_flag = []
        args.qt_arg = ['--disable-features=SomeFeature']
        result = qtargs.qt_args(args)
        disable_flags = [x for x in result if x.startswith('--disable-features=')]
        return {'disable_flags': disable_flags}
    except (ImportError, AttributeError):
        return {'disable_flags': []}


def probe_05_comma_separated_disable():
    """O01: Accept comma-separated lists in --disable-features."""
    try:
        from qutebrowser.config import qtargs
        args = argparse.Namespace()
        args.qt_flag = []
        args.qt_arg = ['--disable-features=FeatureA,FeatureB,FeatureC']
        result = qtargs.qt_args(args)
        disable_flags = [x for x in result if x.startswith('--disable-features=')]
        return {'disable_flags': disable_flags}
    except (ImportError, AttributeError):
        return {'disable_flags': []}


def probe_06_single_enable_flag():
    """O01: Accept and process --enable-features with single feature.
    O02: Exactly one --enable-features= entry when features to enable."""
    try:
        from qutebrowser.config import qtargs
        args = argparse.Namespace()
        args.qt_flag = []
        args.qt_arg = ['--enable-features=SomeFeature']
        result = qtargs.qt_args(args)
        enable_flags = [x for x in result if x.startswith('--enable-features=')]
        return {'enable_flags': enable_flags}
    except (ImportError, AttributeError):
        return {'enable_flags': []}


def probe_07_comma_separated_enable():
    """O01: Accept comma-separated lists in --enable-features.
    O02: Combine into single comma-separated string."""
    try:
        from qutebrowser.config import qtargs
        args = argparse.Namespace()
        args.qt_flag = []
        args.qt_arg = ['--enable-features=FeatureA,FeatureB']
        result = qtargs.qt_args(args)
        enable_flags = [x for x in result if x.startswith('--enable-features=')]
        return {'enable_flags': enable_flags}
    except (ImportError, AttributeError):
        return {'enable_flags': []}


def probe_08_both_enable_and_disable():
    """O01: Simultaneously accept both enable and disable flags.
    O03: Keep disable flag separate from enable flag."""
    try:
        from qutebrowser.config import qtargs
        args = argparse.Namespace()
        args.qt_flag = []
        args.qt_arg = ['--enable-features=FeatureA', '--disable-features=FeatureB']
        result = qtargs.qt_args(args)
        enable_flags = [x for x in result if x.startswith('--enable-features=')]
        disable_flags = [x for x in result if x.startswith('--disable-features=')]
        return {'enable_flags': enable_flags, 'disable_flags': disable_flags}
    except (ImportError, AttributeError):
        return {'enable_flags': [], 'disable_flags': []}


def probe_09_mixed_comma_lists():
    """O01: Handle comma-separated lists for both enable and disable.
    O03: Keep separate flags."""
    try:
        from qutebrowser.config import qtargs
        args = argparse.Namespace()
        args.qt_flag = []
        args.qt_arg = ['--enable-features=A,B', '--disable-features=C,D']
        result = qtargs.qt_args(args)
        enable_flags = [x for x in result if x.startswith('--enable-features=')]
        disable_flags = [x for x in result if x.startswith('--disable-features=')]
        return {'enable_flags': enable_flags, 'disable_flags': disable_flags}
    except (ImportError, AttributeError):
        return {'enable_flags': [], 'disable_flags': []}


def probe_10_duplicate_flags():
    """O02: Exactly one --enable-features= entry even with duplicates.
    O03: Each --disable-features= appears separately."""
    try:
        from qutebrowser.config import qtargs
        args = argparse.Namespace()
        args.qt_flag = []
        args.qt_arg = ['--enable-features=A', '--enable-features=B', '--disable-features=C', '--disable-features=D']
        result = qtargs.qt_args(args)
        enable_flags = [x for x in result if x.startswith('--enable-features=')]
        disable_flags = [x for x in result if x.startswith('--disable-features=')]
        return {'enable_flags': enable_flags, 'disable_flags': disable_flags}
    except (ImportError, AttributeError):
        return {'enable_flags': [], 'disable_flags': []}


def probe_11_config_vs_cli_equivalence():
    """O04: Detection and merging must behave equivalently for command line vs config.
    This probe tests the equivalence by checking if config-based features would produce same result
    as CLI-based ones in a minimal scenario."""
    try:
        # Try to access config machinery that would handle features
        from qutebrowser.config import config
        # We can't easily set config values in probe, so check if relevant config option exists
        # Look for any feature-related config option that might be used for enable/disable
        # Since the requirement mentions configuration-injected ones like OverlayScrollbar,
        # check if such options exist in config data
        from qutebrowser.config import configdata
        # Check if DATA is initialized and contains relevant keys
        if hasattr(configdata, 'DATA') and configdata.DATA:
            # Look for content-related options that might affect features
            content_options = [k for k in configdata.DATA.keys() if k.startswith('content.')]
            return {'content_options_count': len(content_options)}
        else:
            return {'content_options_count': 0}
    except (ImportError, AttributeError):
        return {'content_options_count': 0}


def probe_12_no_feature_flags():
    """PRESERVE: Existing behavior - no feature flags should produce no feature arguments."""
    try:
        from qutebrowser.config import qtargs
        args = argparse.Namespace()
        args.qt_flag = []
        args.qt_arg = []
        result = qtargs.qt_args(args)
        feature_flags = [x for x in result if x.startswith('--enable-features=') or x.startswith('--disable-features=')]
        return {'feature_flags': feature_flags}
    except (ImportError, AttributeError):
        return {'feature_flags': []}


def probe_13_existing_qt_flags_preserved():
    """PRESERVE: Existing Qt flags (not feature-related) should still appear."""
    try:
        from qutebrowser.config import qtargs
        args = argparse.Namespace()
        args.qt_flag = ['--single-process']
        args.qt_arg = []
        result = qtargs.qt_args(args)
        qt_flags = [x for x in result if x == '--single-process']
        return {'qt_flags': qt_flags}
    except (ImportError, AttributeError):
        return {'qt_flags': []}


def probe_14_empty_disable_value():
    """O01: Handle edge case --disable-features= with empty value."""
    try:
        from qutebrowser.config import qtargs
        args = argparse.Namespace()
        args.qt_flag = []
        args.qt_arg = ['--disable-features=']
        result = qtargs.qt_args(args)
        disable_flags = [x for x in result if x.startswith('--disable-features=')]
        return {'disable_flags': disable_flags}
    except (ImportError, AttributeError):
        return {'disable_flags': []}


def probe_15_enable_with_overlay_injection():
    """O02: Combine user-provided values with configuration-injected ones (e.g., OverlayScrollbar).
    This probes the expected behavior by checking if overlay-related config exists."""
    try:
        from qutebrowser.config import configdata
        # Check if overlay scrollbar related options exist in config data
        overlay_options = [k for k in configdata.DATA.keys() if 'overlay' in k.lower() or 'scrollbar' in k.lower()]
        return {'overlay_options': overlay_options}
    except (ImportError, AttributeError):
        return {'overlay_options': []}


def probe_16_malformed_disable_flag():
    """O01: Handle malformed --disable-features without = sign."""
    try:
        from qutebrowser.config import qtargs
        args = argparse.Namespace()
        args.qt_flag = []
        args.qt_arg = ['--disable-features']  # missing =
        result = qtargs.qt_args(args)
        disable_flags = [x for x in result if x.startswith('--disable-features=')]
        return {'disable_flags': disable_flags}
    except (ImportError, AttributeError):
        return {'disable_flags': []}


def probe_17_mixed_case_flags():
    """O01: Case-insensitive recognition of feature flags."""
    try:
        from qutebrowser.config import qtargs
        args = argparse.Namespace()
        args.qt_flag = []
        args.qt_arg = ['--ENABLE-FEATURES=A', '--DISABLE-FEATURES=B']
        result = qtargs.qt_args(args)
        enable_flags = [x for x in result if x.startswith('--enable-features=')]
        disable_flags = [x for x in result if x.startswith('--disable-features=')]
        return {'enable_flags': enable_flags, 'disable_flags': disable_flags}
    except (ImportError, AttributeError):
        return {'enable_flags': [], 'disable_flags': []}


def probe_18_whitespace_in_lists():
    """O01: Handle whitespace around commas in comma-separated lists."""
    try:
        from qutebrowser.config import qtargs
        args = argparse.Namespace()
        args.qt_flag = []
        args.qt_arg = ['--enable-features=A, B , C', '--disable-features= X , Y']
        result = qtargs.qt_args(args)
        enable_flags = [x for x in result if x.startswith('--enable-features=')]
        disable_flags = [x for x in result if x.startswith('--disable-features=')]
        return {'enable_flags': enable_flags, 'disable_flags': disable_flags}
    except (ImportError, AttributeError):
        return {'enable_flags': [], 'disable_flags': []}


def probe_19_config_based_disable():
    """O03: --disable-features= from configuration must be propagated unmodified.
    Check if config system has mechanism to store such values."""
    try:
        from qutebrowser.config import config
        # Check if config has a way to store qt arguments
        # Look for qt-related config options
        qt_options = [k for k in config.data.keys() if 'qt' in k.lower()]
        return {'qt_options': qt_options}
    except (ImportError, AttributeError):
        return {'qt_options': []}


def probe_20_combined_enable_disable_with_config():
    """O04: Same semantic outcome whether source is command line or configuration.
    This probe checks if both sources are handled by the same code path by testing structure."""
    try:
        from qutebrowser.config import qtargs
        # Check if qtargs module has functions that handle both sources
        import inspect
        func_names = [name for name, obj in inspect.getmembers(qtargs) if inspect.isfunction(obj)]
        has_parse_func = any('parse' in name.lower() or 'feature' in name.lower() for name in func_names)
        return {'has_feature_parsing': has_parse_func, 'function_count': len(func_names)}
    except (ImportError, AttributeError):
        return {'has_feature_parsing': False, 'function_count': 0}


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
