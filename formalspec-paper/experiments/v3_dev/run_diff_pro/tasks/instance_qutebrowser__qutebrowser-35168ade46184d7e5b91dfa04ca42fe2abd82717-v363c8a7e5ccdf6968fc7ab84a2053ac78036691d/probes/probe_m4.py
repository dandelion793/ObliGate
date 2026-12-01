import re
import sys
from typing import FrozenSet, Set

def probe_01_simple_attr():
    """O02: Extract simple conf attribute access (conf.backend)"""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        result = template_config_variables("{{ conf.backend }}")
        return sorted(list(result))
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_02_nested_attr():
    """O03 [A vs G vs M]: Extract nested conf attribute access (conf.hints.min_chars)"""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        result = template_config_variables("{{ conf.hints.min_chars }}")
        return sorted(list(result))
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_03_dict_access():
    """O03 [G vs others]: Extract dictionary-style access (conf.aliases['a'])"""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        result = template_config_variables("{{ conf.aliases['a'] }}")
        return sorted(list(result))
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_04_expression():
    """O03 [A vs B vs E]: Extract multiple conf references in expression (conf.a + conf.b)"""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        result = template_config_variables("{{ conf.auto_save.interval + conf.hints.min_chars }}")
        return sorted(list(result))
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_05_mixed_namespace():
    """O05: Ignore non-conf variables (notconf.a.b.c)"""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        result = template_config_variables("{{ notconf.a.b.c }} {{ conf.backend }}")
        return sorted(list(result))
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_06_empty_template():
    """O06: Return empty frozenset for empty template"""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        result = template_config_variables("")
        return sorted(list(result))
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_07_invalid_syntax():
    """O01: Handle invalid Jinja syntax gracefully"""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        result = template_config_variables("{{ conf.backend | unknown_filter }}")
        return sorted(list(result))
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_08_duplicate_keys():
    """O06: Return unique set (deduplicate conf.backend appearing twice)"""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        result = template_config_variables("{{ conf.backend }} {{ conf.backend }}")
        return sorted(list(result))
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_09_validation_error():
    """O04: Raise NoOptionError for invalid config option"""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        # This should trigger validation against configdata.DATA
        result = template_config_variables("{{ conf.nonexistent.option }}")
        return "NO_ERROR"
    except ImportError:
        return None
    except Exception as e:
        return type(e).__name__

def probe_10_complex_nesting():
    """O03 [E vs F vs U]: Complex nesting with dict and attr (conf.aliases['a'].propname)"""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        result = template_config_variables("{{ conf.aliases['a'].propname }}")
        return sorted(list(result))
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_11_conditional_context():
    """O03 [B vs N vs S]: Conf references in conditional blocks"""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        result = template_config_variables("{% if conf.hints.enabled %}{{ conf.hints.fg }}{% endif %}")
        return sorted(list(result))
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_12_filter_context():
    """O03 [A vs C vs K]: Conf references in filter context"""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        result = template_config_variables("{{ conf.colors.hints.bg|upper }}")
        return sorted(list(result))
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_13_ensure_has_opt_exists():
    """PRESERVE: ensure_has_opt method exists on Config instance"""
    try:
        from qutebrowser.config.config import Config
        config = Config(None)
        return hasattr(config, 'ensure_has_opt')
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_14_ensure_has_opt_signature():
    """PRESERVE: ensure_has_opt takes one string argument"""
    try:
        from qutebrowser.config.config import Config
        config = Config(None)
        import inspect
        sig = inspect.signature(config.ensure_has_opt)
        params = list(sig.parameters.keys())
        return len(params) == 1 and params[0] == 'name'
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_15_ensure_has_opt_raises():
    """PRESERVE: ensure_has_opt raises NoOptionError for invalid option"""
    try:
        from qutebrowser.config.config import Config
        from qutebrowser.config.configexc import NoOptionError
        config = Config(None)
        try:
            config.ensure_has_opt("nonexistent.option")
            return "NO_ERROR"
        except NoOptionError:
            return "RAISES_NOOPTIONERROR"
        except Exception as e:
            return f"RAISES_OTHER: {type(e).__name__}"
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_16_template_return_type():
    """PRESERVE: template_config_variables returns FrozenSet[str]"""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        result = template_config_variables("{{ conf.backend }}")
        return type(result).__name__ == 'frozenset' and all(isinstance(x, str) for x in result)
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_17_no_conf_prefix():
    """O05 [G vs others]: Ensure no conf prefix is included in returned keys"""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        result = template_config_variables("{{ conf.backend }} {{ conf.hints.min_chars }}")
        keys = sorted(list(result))
        # Should be "backend", "hints.min_chars", NOT "conf.backend", "conf.hints.min_chars"
        return all(not k.startswith('conf.') for k in keys)
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_18_valid_config_option():
    """O04: No error raised for valid config option"""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        # Use a known valid option pattern - colors.hints.bg is likely to exist
        result = template_config_variables("{{ conf.colors.hints.bg }}")
        return "NO_ERROR"
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_19_multiple_scenarios():
    """O03 [M vs T vs V]: Multiple complex scenarios in one template"""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        template = """
        {{ conf.backend }}
        {{ conf.hints.min_chars }}
        {{ conf.aliases['a'] }}
        {% if conf.hints.enabled %}
            {{ conf.colors.hints.bg }}
        {% endif %}
        {{ conf.auto_save.interval + conf.hints.min_chars }}
        """
        result = template_config_variables(template)
        return sorted(list(result))
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_20_edge_case_brackets():
    """O03 [G vs P vs R]: Edge case with bracket notation and dots"""
    try:
        from qutebrowser.utils.jinja import template_config_variables
        # Test various bracket patterns that different regex/AST approaches handle differently
        result = template_config_variables("{{ conf.aliases['a.b.c'] }} {{ conf['colors'].hints.bg }}")
        return sorted(list(result))
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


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
