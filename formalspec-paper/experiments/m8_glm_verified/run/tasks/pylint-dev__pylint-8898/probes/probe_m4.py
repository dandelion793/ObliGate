"""Behaviour probes for the bad-names-rgxs comma handling bug fix."""


def probe_01_regexp_csv_comma_in_quantifier():
    """O01: _regexp_csv_transfomer should handle regex with comma in quantifier like foo{1,3} as a single pattern."""
    from pylint.config.argument import _regexp_csv_transfomer
    result = _regexp_csv_transfomer("foo{1,3}")
    return [p.pattern for p in result]


def probe_02_regexp_csv_comma_in_group():
    """O01: _regexp_csv_transfomer should handle regex with comma in capture group like (foo{1,3})."""
    from pylint.config.argument import _regexp_csv_transfomer
    result = _regexp_csv_transfomer("(foo{1,3})")
    return [p.pattern for p in result]


def probe_03_regexp_csv_multiple_quantifier_commas():
    """O01: _regexp_csv_transfomer should handle regex with multiple commas in quantifiers like a{1,3}b{2,4}."""
    from pylint.config.argument import _regexp_csv_transfomer
    result = _regexp_csv_transfomer("a{1,3}b{2,4}")
    return [p.pattern for p in result]


def probe_04_regexp_csv_char_class_comma():
    """O01: _regexp_csv_transfomer should handle regex with comma in character class like [a,z]."""
    from pylint.config.argument import _regexp_csv_transfomer
    result = _regexp_csv_transfomer("[a,z]")
    return [p.pattern for p in result]


def probe_05_regexp_csv_simple_two():
    """O02/O06: _regexp_csv_transfomer with two simple comma-separated regexes foo,bar should produce two patterns."""
    from pylint.config.argument import _regexp_csv_transfomer
    result = _regexp_csv_transfomer("foo,bar")
    return [p.pattern for p in result]


def probe_06_regexp_csv_single_no_comma():
    """O02: _regexp_csv_transfomer with single regex without comma should produce one pattern."""
    from pylint.config.argument import _regexp_csv_transfomer
    result = _regexp_csv_transfomer("abc")
    return [p.pattern for p in result]


def probe_07_regexp_csv_empty():
    """O02: _regexp_csv_transfomer with empty string should produce empty list."""
    from pylint.config.argument import _regexp_csv_transfomer
    result = _regexp_csv_transfomer("")
    return [p.pattern for p in result]


def probe_08_regexp_csv_mixed():
    """O01/O02: _regexp_csv_transfomer with mix of simple regex and comma-containing regex bar,foo{1,3}."""
    from pylint.config.argument import _regexp_csv_transfomer
    result = _regexp_csv_transfomer("bar,foo{1,3}")
    return [p.pattern for p in result]


def probe_09_regexp_csv_two_with_commas():
    """O01/O02: _regexp_csv_transfomer with two regexes each containing commas foo{1,3},bar{2,4}."""
    from pylint.config.argument import _regexp_csv_transfomer
    result = _regexp_csv_transfomer("foo{1,3},bar{2,4}")
    return [p.pattern for p in result]


def probe_10_regexp_paths_csv_comma():
    """O05: _regexp_paths_csv_transfomer should handle regex path containing comma in quantifier."""
    from pylint.config.argument import _regexp_paths_csv_transfomer
    result = _regexp_paths_csv_transfomer("foo{1,3}")
    return [p.pattern for p in result]


def probe_11_bad_names_rgxs_type():
    """O03: The regexp_csv type transformer (used by bad-names-rgxs) should accept regex with comma."""
    from pylint.config.argument import _TYPE_TRANSFORMERS
    transformer = _TYPE_TRANSFORMERS["regexp_csv"]
    result = transformer("(foo{1,3})")
    return [p.pattern for p in result]


def probe_12_good_names_rgxs_type():
    """O04: The regexp_csv type transformer (used by good-names-rgxs) should accept regex with comma."""
    from pylint.config.argument import _TYPE_TRANSFORMERS
    transformer = _TYPE_TRANSFORMERS["regexp_csv"]
    result = transformer("bar{1,3}")
    return [p.pattern for p in result]


def probe_13_preserve_simple_csv_regex():
    """PRESERVE: _regexp_csv_transfomer with three simple comma-separated regexes should produce three patterns."""
    from pylint.config.argument import _regexp_csv_transfomer
    result = _regexp_csv_transfomer("foo,bar,baz")
    return [p.pattern for p in result]


def probe_14_preserve_csv_transformer():
    """PRESERVE: _csv_transformer should still split simple comma-separated values correctly."""
    from pylint.config.argument import _csv_transformer
    result = _csv_transformer("a,b,c")
    return list(result)


def probe_15_preserve_splitstrip():
    """PRESERVE: _splitstrip should still split and strip comma-separated values correctly."""
    from pylint.utils.utils import _splitstrip
    return _splitstrip("a, b, c   ,  4,,")


def probe_16_preserve_check_csv_list():
    """PRESERVE: _check_csv with list input should pass through unchanged."""
    from pylint.utils.utils import _check_csv
    result = _check_csv(["x", "y", "z"])
    return list(result)


def probe_17_preserve_regex_transformer():
    """PRESERVE: _regex_transformer should still compile a single regex with comma in quantifier."""
    from pylint.config.argument import _regex_transformer
    result = _regex_transformer("foo{1,3}")
    return result.pattern


def probe_18_regexp_paths_csv_simple():
    """O05: _regexp_paths_csv_transfomer with simple comma-separated paths should still produce two patterns."""
    from pylint.config.argument import _regexp_paths_csv_transfomer
    result = _regexp_paths_csv_transfomer("foo,bar")
    return [p.pattern for p in result]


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
