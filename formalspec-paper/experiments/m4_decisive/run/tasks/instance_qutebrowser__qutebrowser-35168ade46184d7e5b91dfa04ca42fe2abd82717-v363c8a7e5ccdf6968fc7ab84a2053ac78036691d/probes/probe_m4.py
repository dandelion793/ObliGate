"""PROBES for the configuration dependency analysis change request."""

import sys
import textwrap
from typing import FrozenSet, Set


def probe_01_template_config_variables_exists():
    """O01: Check that template_config_variables function exists in jinja module."""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        return callable(template_config_variables)
    except ImportError:
        return False
    except AttributeError:
        return False


def probe_02_ensure_has_opt_exists():
    """O04: Check that ensure_has_opt method exists in config module."""
    try:
        from qutebrowser.config.config import Config
        # Check if Config class has ensure_has_opt as a method
        return hasattr(Config, 'ensure_has_opt') and callable(getattr(Config, 'ensure_has_opt'))
    except ImportError:
        return False
    except AttributeError:
        return False


def probe_03_simple_attribute_access():
    """O03: Extract simple attribute access like conf.backend."""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        result = template_config_variables("body { color: {{ conf.backend }}; }")
        return sorted(list(result))
    except ImportError:
        return None


def probe_04_nested_dict_access():
    """O03: Extract nested dictionary access like conf.aliases['a'].propname."""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        result = template_config_variables("div { prop: {{ conf.aliases['a'].propname }}; }")
        return sorted(list(result))
    except ImportError:
        return None


def probe_05_expression_usage():
    """O03: Extract variables used within expressions like conf.auto_save.interval + conf.hints.min_chars."""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        result = template_config_variables("div { margin: {{ conf.auto_save.interval + conf.hints.min_chars }}; }")
        return sorted(list(result))
    except ImportError:
        return None


def probe_06_multiple_references():
    """O02: Extract all unique keys from multiple references."""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        template = textwrap.dedent("""
            body { color: {{ conf.backend }}; }
            div { prop: {{ conf.aliases['a'].propname }}; }
            span { margin: {{ conf.auto_save.interval + conf.hints.min_chars }}; }
            p { font: {{ conf.backend }}; }
        """)
        result = template_config_variables(template)
        return sorted(list(result))
    except ImportError:
        return None


def probe_07_no_conf_prefix_ignored():
    """O05: Ignore references not prefixed with conf., e.g., notconf.a.b.c."""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        result = template_config_variables("div { prop: {{ notconf.a.b.c }}; }")
        return sorted(list(result))
    except ImportError:
        return None


def probe_08_mixed_prefixes():
    """O05: Ignore non-conf prefixes while extracting conf ones."""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        template = "div { a: {{ conf.backend }}, b: {{ notconf.x.y }}, c: {{ conf.hints.min_chars }}; }"
        result = template_config_variables(template)
        return sorted(list(result))
    except ImportError:
        return None


def probe_09_empty_template():
    """O02: Handle empty template string."""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        result = template_config_variables("")
        return sorted(list(result))
    except ImportError:
        return None


def probe_10_whitespace_only_template():
    """O02: Handle whitespace-only template string."""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        result = template_config_variables("   \n\t  ")
        return sorted(list(result))
    except ImportError:
        return None


def probe_11_invalid_config_option():
    """O04: Raise NoOptionError when referenced option doesn't exist."""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        # This should raise configexc.NoOptionError for a non-existent option
        template_config_variables("div { prop: {{ conf.nonexistent.option }}; }")
        return "no_exception"
    except ImportError:
        return "import_error"
    except Exception as e:
        return e.__class__.__name__


def probe_12_valid_config_option():
    """O04: No exception when referenced option exists (assuming 'backend' exists)."""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        # Assuming 'backend' is a real config option
        result = template_config_variables("div { prop: {{ conf.backend }}; }")
        return "no_exception" if isinstance(result, frozenset) else "wrong_type"
    except ImportError:
        return "import_error"
    except Exception as e:
        return e.__class__.__name__


def probe_13_return_type_frozenset():
    """O06: Function must return FrozenSet[str]."""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        result = template_config_variables("div { prop: {{ conf.backend }}; }")
        return type(result).__name__ == "frozenset" and all(isinstance(x, str) for x in result)
    except ImportError:
        return False


def probe_14_ensure_has_opt_signature():
    """PRESERVE: Check that ensure_has_opt has expected signature (name: str) -> None."""
    try:
        from qutebrowser.config.config import Config
        import inspect
        sig = inspect.signature(Config.ensure_has_opt)
        params = list(sig.parameters.keys())
        return len(params) == 2 and params[0] == 'self' and params[1] == 'name'
    except ImportError:
        return False
    except AttributeError:
        return False


def probe_15_template_config_variables_signature():
    """PRESERVE: Check that template_config_variables has expected signature (template: str) -> FrozenSet[str]."""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        import inspect
        sig = inspect.signature(template_config_variables)
        params = list(sig.parameters.keys())
        return len(params) == 1 and params[0] == 'template'
    except ImportError:
        return False
    except AttributeError:
        return False


def probe_16_no_side_effects_on_unchanged_code():
    """PRESERVE: Ensure existing jinja.render function still works without changes."""
    try:
        from qutebrowser.utils.jinja import render
        # Try to see if render exists and is callable (without actually rendering)
        return callable(render)
    except ImportError:
        return False


def probe_17_config_get_opt_still_exists():
    """PRESERVE: Ensure existing config.get_opt method still exists and works."""
    try:
        from qutebrowser.config.config import Config
        # Just check existence, not call it
        return hasattr(Config, 'get_opt')
    except ImportError:
        return False


def probe_18_nooptionerror_importable():
    """PRESERVE: Ensure NoOptionError is still importable from configexc."""
    try:
        from qutebrowser.config.configexc import NoOptionError
        return issubclass(NoOptionError, Exception)
    except ImportError:
        return False


def probe_19_nested_bracket_access():
    """O03: Extract nested bracket access like conf.aliases['a']['b'].prop."""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        result = template_config_variables("div { prop: {{ conf.aliases['a']['b'].prop }}; }")
        return sorted(list(result))
    except ImportError:
        return None


def probe_20_mixed_dot_and_bracket():
    """O03: Extract mixed dot and bracket access like conf.aliases['a'].prop['x']."""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        result = template_config_variables("div { prop: {{ conf.aliases['a'].prop['x'] }}; }")
        return sorted(list(result))
    except ImportError:
        return None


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
