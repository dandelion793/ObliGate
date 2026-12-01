def probe_01_validated_module_exists():
    """PRESERVE: returns.validated module should be importable if Validated is implemented."""
    try:
        import returns.validated
        return hasattr(returns.validated, 'Validated')
    except ImportError:
        return False


def probe_02_validated_interfaces_module_exists():
    """PRESERVE: returns.interfaces.specific.validated module should be importable."""
    try:
        import returns.interfaces.specific.validated
        return hasattr(returns.interfaces.specific.validated, 'ValidatedLikeN')
    except ImportError:
        return False


def probe_03_result_to_validated_converter_exists():
    """O03: result_to_validated converter must exist in returns.converters."""
    try:
        from returns.converters import result_to_validated
        return callable(result_to_validated)
    except ImportError:
        return False


def probe_04_validated_to_result_converter_exists():
    """O04: validated_to_result converter must exist in returns.converters."""
    try:
        from returns.converters import validated_to_result
        return callable(validated_to_result)
    except ImportError:
        return False


def probe_05_bind_validated_pointfree_exists():
    """O05: bind_validated must be exported from returns.pointfree."""
    try:
        from returns.pointfree import bind_validated
        return callable(bind_validated)
    except ImportError:
        return False


def probe_06_validated_decorator_exists():
    """O06: validated decorator must exist in returns.validated."""
    try:
        from returns.validated import validated
        return callable(validated)
    except ImportError:
        return False


def probe_07_validated_combine_method_exists():
    """O07: Validated.combine classmethod must exist."""
    try:
        from returns.validated import Validated
        return hasattr(Validated, 'combine')
    except ImportError:
        return False


def probe_08_validated_combine_n_method_exists():
    """O08: Validated.combine_n classmethod must exist."""
    try:
        from returns.validated import Validated
        return hasattr(Validated, 'combine_n')
    except ImportError:
        return False


def probe_09_validated_from_result_classmethod():
    """O09: Validated.from_result classmethod must exist and convert Result."""
    try:
        from returns.result import Success, Failure
        from returns.validated import Validated
        valid = Validated.from_result(Success(42))
        invalid = Validated.from_result(Failure("err"))
        return {
            'valid_type': type(valid).__name__,
            'invalid_type': type(invalid).__name__,
            'valid_value': getattr(valid, '_inner_value', None),
            'invalid_errors': getattr(invalid, '_errors', None),
        }
    except (ImportError, AttributeError):
        return None


def probe_10_invalid_errors_tuple_immutable():
    """O10: Invalid must store errors as an immutable tuple."""
    try:
        from returns.validated import Invalid
        err = Invalid(('a', 'b'))
        errors = getattr(err, '_errors', None)
        return isinstance(errors, tuple) and not hasattr(errors, '__setitem__')
    except ImportError:
        return False


def probe_11_invalid_from_failure_wraps_single_error():
    """O11: Invalid.from_failure must wrap single error in 1-tuple."""
    try:
        from returns.validated import Invalid
        err = Invalid.from_failure('single')
        errors = getattr(err, '_errors', None)
        return isinstance(errors, tuple) and len(errors) == 1 and errors[0] == 'single'
    except ImportError:
        return False


def probe_12_invalid_apply_concatenates_errors():
    """O12: Invalid.apply must concatenate errors left-to-right."""
    try:
        from returns.validated import Invalid
        left = Invalid(('e1',))
        right = Invalid(('e2', 'e3'))
        result = left.apply(right)
        errors = getattr(result, '_errors', None)
        return errors == ('e1', 'e2', 'e3')
    except ImportError:
        return False


def probe_13_validated_swap_behavior():
    """O13: swap must turn Valid(x) → Invalid((x,)) and Invalid(errs) → Valid(errs)."""
    try:
        from returns.validated import Valid, Invalid
        v = Valid(42)
        i = Invalid(('err',))
        v_swapped = v.swap()
        i_swapped = i.swap()
        v_swapped_type = type(v_swapped).__name__
        i_swapped_type = type(i_swapped).__name__
        v_swapped_errors = getattr(v_swapped, '_errors', None)
        i_swapped_value = getattr(i_swapped, '_inner_value', None)
        return {
            'v_swapped_type': v_swapped_type,
            'i_swapped_type': i_swapped_type,
            'v_swapped_errors': v_swapped_errors,
            'i_swapped_value': i_swapped_value,
        }
    except ImportError:
        return None


def probe_14_validated_alt_maps_each_error():
    """O14: Invalid.alt must apply function to each error element."""
    try:
        from returns.validated import Invalid
        err = Invalid(('a', 'b'))
        mapped = err.alt(str.upper)
        errors = getattr(mapped, '_errors', None)
        return errors == ('A', 'B')
    except ImportError:
        return False


def probe_15_validated_pattern_matching():
    """O15: Valid and Invalid must support structural pattern matching via __match_args__."""
    try:
        from returns.validated import Valid, Invalid
        v = Valid(42)
        i = Invalid(('err',))
        return {
            'valid_match_args': getattr(v, '__match_args__', None),
            'invalid_match_args': getattr(i, '__match_args__', None),
        }
    except ImportError:
        return None


def probe_16_validated_from_validated_returns_same():
    """O16: from_validated classmethod must return same instance."""
    try:
        from returns.validated import Valid, Invalid, Validated
        v = Valid(42)
        i = Invalid(('err',))
        return {
            'valid_identity': Validated.from_validated(v) is v,
            'invalid_identity': Validated.from_validated(i) is i,
        }
    except ImportError:
        return None


def probe_17_validated_equality():
    """PRESERVE: Validated containers must support equality comparison."""
    try:
        from returns.validated import Valid, Invalid
        return {
            'valid_eq': Valid(1) == Valid(1),
            'invalid_eq': Invalid(('a',)) == Invalid(('a',)),
            'valid_neq': Valid(1) != Valid(2),
            'invalid_neq': Invalid(('a',)) != Invalid(('b',)),
        }
    except ImportError:
        return None


def probe_18_validated_repr():
    """PRESERVE: Validated containers must have meaningful repr."""
    try:
        from returns.validated import Valid, Invalid
        return {
            'valid_repr': repr(Valid(42)),
            'invalid_repr': repr(Invalid(('err',))),
        }
    except ImportError:
        return None


def probe_19_hypothesis_strategy_registration():
    """O19: ValidatedLikeN must be registered in hypothesis strategy generation."""
    try:
        from returns.contrib.hypothesis.containers import strategy_from_container
        # This probes whether the import path exists and doesn't crash
        # Actual strategy behavior requires hypothesis, but existence is observable
        return hasattr(strategy_from_container, '__call__')
    except ImportError:
        return False


def probe_20_pointfree_bind_validated_exported():
    """O20: bind_validated must be exported from returns.pointfree.__init__."""
    try:
        import returns.pointfree
        return hasattr(returns.pointfree, 'bind_validated')
    except ImportError:
        return False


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
