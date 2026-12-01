import sys
import traceback
from io import StringIO

def probe_01_chained_from_serialization():
    """O04: xdist should serialize chained exceptions, not just final one. 
    Tests whether exception chain info survives serialization round-trip in reports.
    Uses public report serialization API that xdist relies on."""
    # Simulate what xdist does: serialize a report with chained exception info
    try:
        # Create chained exception like in test_chained_exception_with_from
        try:
            try:
                raise ValueError(11)
            except Exception as e1:
                raise ValueError(12) from e1
        except Exception as e2:
            raise ValueError(13) from e2
    except Exception as exc:
        # Get exception info - this is the public API surface
        from _pytest._code.code import ExceptionInfo
        exc_info = ExceptionInfo.from_exc_info(*sys.exc_info())
        
        # Get repr with chain=True (default)
        repr_obj = exc_info.getrepr()
        
        # Check if repr_obj has chain attribute (xdist needs to serialize this)
        # This is what the serialization logic in reports.py processes
        has_chain_attr = hasattr(repr_obj, 'chain')
        chain_length = len(repr_obj.chain) if has_chain_attr else 0
        
        return {
            'has_chain_attr': has_chain_attr,
            'chain_length': chain_length,
            'repr_type': type(repr_obj).__name__
        }

def probe_02_context_chain_serialization():
    """O06: FormattedExcinfo should distinguish __cause__ vs __context__.
    Tests whether context chains (without 'from') are captured separately from cause chains."""
    try:
        # Create context chain like in test_chained_exception_without_from
        try:
            try:
                raise ValueError(21)
            except Exception:
                raise ValueError(22)
        except Exception:
            raise ValueError(23)
    except Exception as exc:
        from _pytest._code.code import ExceptionInfo
        exc_info = ExceptionInfo.from_exc_info(*sys.exc_info())
        repr_obj = exc_info.getrepr()
        
        has_chain_attr = hasattr(repr_obj, 'chain')
        if has_chain_attr:
            # Check chain descriptions contain context-appropriate phrases
            descriptions = [item[2] for item in repr_obj.chain]
            context_phrases = [d for d in descriptions if 'During handling' in d]
            cause_phrases = [d for d in descriptions if 'direct cause' in d]
            return {
                'has_chain_attr': True,
                'context_phrases_count': len(context_phrases),
                'cause_phrases_count': len(cause_phrases),
                'all_descriptions': descriptions
            }
        else:
            return {'has_chain_attr': False}

def probe_03_chain_false_preserves_single():
    """O03: ExceptionInfo.getrepr should show only final exception when chain=False.
    PRESERVE: existing behavior for chain=False must remain unchanged."""
    try:
        try:
            try:
                raise ValueError(11)
            except Exception as e1:
                raise ValueError(12) from e1
        except Exception as e2:
            raise ValueError(13) from e2
    except Exception as exc:
        from _pytest._code.code import ExceptionInfo
        exc_info = ExceptionInfo.from_exc_info(*sys.exc_info())
        # Get repr with chain=False
        repr_obj = exc_info.getrepr(chain=False)
        
        # Should not have chain attribute when chain=False
        has_chain_attr = hasattr(repr_obj, 'chain')
        
        # Should be single exception representation
        repr_str = str(repr_obj) if hasattr(repr_obj, '__str__') else repr(repr_obj)
        
        return {
            'has_chain_attr': has_chain_attr,
            'repr_str_length': len(repr_str),
            'is_simple_repr': not has_chain_attr
        }

def probe_04_chain_true_default_behavior():
    """O01: ExceptionInfo.getrepr should include chained exceptions when chain=True (default).
    Tests default behavior matches explicit chain=True."""
    try:
        try:
            raise ValueError(1)
        except Exception as e1:
            raise ValueError(2) from e1
    except Exception as exc:
        from _pytest._code.code import ExceptionInfo
        exc_info = ExceptionInfo.from_exc_info(*sys.exc_info())
        
        # Default call (chain=True by default)
        default_repr = exc_info.getrepr()
        # Explicit chain=True
        explicit_repr = exc_info.getrepr(chain=True)
        
        # Both should have chain attribute
        default_has_chain = hasattr(default_repr, 'chain')
        explicit_has_chain = hasattr(explicit_repr, 'chain')
        
        return {
            'default_has_chain': default_has_chain,
            'explicit_has_chain': explicit_has_chain,
            'both_same_type': type(default_repr) == type(explicit_repr)
        }

def probe_05_chain_parameter_preserved_in_serialization():
    """O05: xdist serialization should preserve chain parameter value.
    Tests whether chain=True/False setting survives report serialization."""
    try:
        raise ValueError("test")
    except Exception as exc:
        from _pytest._code.code import ExceptionInfo
        exc_info = ExceptionInfo.from_exc_info(*sys.exc_info())
        
        # Get repr with chain=False
        repr_false = exc_info.getrepr(chain=False)
        # Get repr with chain=True  
        repr_true = exc_info.getrepr(chain=True)
        
        # Serialize both through report mechanism (what xdist does)
        from _pytest.reports import BaseReport
        # Create minimal report-like structure
        class MockReport:
            def __init__(self, longrepr):
                self.longrepr = longrepr
                self.sections = []
        
        report_false = MockReport(repr_false)
        report_true = MockReport(repr_true)
        
        # Serialize - this is what patches modify
        serialized_false = BaseReport._to_json(report_false)
        serialized_true = BaseReport._to_json(report_true)
        
        # Check if chain setting is preserved in serialized form
        false_has_chain = 'chain' in serialized_false.get('longrepr', {})
        true_has_chain = 'chain' in serialized_true.get('longrepr', {})
        
        return {
            'false_has_chain_in_serialized': false_has_chain,
            'true_has_chain_in_serialized': true_has_chain,
            'serialized_false_keys': list(serialized_false.keys()),
            'serialized_true_keys': list(serialized_true.keys())
        }

def probe_06_empty_chain_handling():
    """O02: FormattedExcinfo should format chained exceptions with appropriate messages.
    Tests edge case: exception with no chaining (single exception)."""
    try:
        raise ValueError("simple")
    except Exception as exc:
        from _pytest._code.code import ExceptionInfo
        exc_info = ExceptionInfo.from_exc_info(*sys.exc_info())
        repr_obj = exc_info.getrepr(chain=True)
        
        has_chain_attr = hasattr(repr_obj, 'chain')
        chain_length = len(repr_obj.chain) if has_chain_attr else 0
        
        return {
            'has_chain_attr': has_chain_attr,
            'chain_length': chain_length,
            'repr_type': type(repr_obj).__name__
        }

def probe_07_deep_chain_serialization():
    """O04 [A vs B vs C vs D]: Different patches handle deep chains differently.
    Tests 3-level chain to see which patches preserve all levels."""
    try:
        try:
            try:
                raise ValueError(1)
            except Exception as e1:
                raise ValueError(2) from e1
        except Exception as e2:
            raise ValueError(3) from e2
    except Exception as exc:
        from _pytest._code.code import ExceptionInfo
        exc_info = ExceptionInfo.from_exc_info(*sys.exc_info())
        repr_obj = exc_info.getrepr(chain=True)
        
        has_chain_attr = hasattr(repr_obj, 'chain')
        if has_chain_attr:
            chain_len = len(repr_obj.chain)
            # Should be 2 intermediate + 1 final = 3 total representations
            # But chain attribute contains intermediates only (final is separate)
            return {
                'chain_length': chain_len,
                'has_chain_attr': True,
                'total_representations': chain_len + 1
            }
        else:
            return {'chain_length': 0, 'has_chain_attr': False}

def probe_08_chain_message_content():
    """O02 [A vs B vs C vs D]: Patches differ in chain message formatting.
    Tests whether chain descriptions contain expected English phrases."""
    try:
        try:
            try:
                raise ValueError(11)
            except Exception as e1:
                raise ValueError(12) from e1
        except Exception as e2:
            raise ValueError(13) from e2
    except Exception as exc:
        from _pytest._code.code import ExceptionInfo
        exc_info = ExceptionInfo.from_exc_info(*sys.exc_info())
        repr_obj = exc_info.getrepr(chain=True)
        
        if hasattr(repr_obj, 'chain'):
            descriptions = [item[2] for item in repr_obj.chain]
            direct_cause_count = sum(1 for d in descriptions if 'direct cause' in d)
            handling_count = sum(1 for d in descriptions if 'During handling' in d)
            
            return {
                'descriptions': descriptions,
                'direct_cause_count': direct_cause_count,
                'handling_count': handling_count,
                'all_phrases': [d for d in descriptions]
            }
        else:
            return {'descriptions': []}

def probe_09_mixed_chain_types():
    """O06 [A vs B vs C vs D]: Patches differ in handling mixed __cause__ and __context__.
    Creates exception with both explicit 'from' and implicit context."""
    try:
        try:
            try:
                raise ValueError(1)
            except Exception as e1:
                # This creates __cause__
                raise ValueError(2) from e1
        except Exception as e2:
            # This creates __context__ (no 'from')
            raise ValueError(3)
    except Exception as exc:
        from _pytest._code.code import ExceptionInfo
        exc_info = ExceptionInfo.from_exc_info(*sys.exc_info())
        repr_obj = exc_info.getrepr(chain=True)
        
        has_chain_attr = hasattr(repr_obj, 'chain')
        if has_chain_attr:
            descriptions = [item[2] for item in repr_obj.chain]
            return {
                'chain_length': len(repr_obj.chain),
                'descriptions': descriptions,
                'has_direct_cause': any('direct cause' in d for d in descriptions),
                'has_during_handling': any('During handling' in d for d in descriptions)
            }
        else:
            return {'chain_length': 0}

def probe_10_chain_attribute_presence():
    """O01 [A vs B vs C vs D]: Patches differ in whether chain attribute is set.
    Tests basic presence of chain attribute on ExceptionChainRepr vs regular ReprExceptionInfo."""
    try:
        raise ValueError("test")
    except Exception as exc:
        from _pytest._code.code import ExceptionInfo
        exc_info = ExceptionInfo.from_exc_info(*sys.exc_info())
        
        # chain=True should produce ExceptionChainRepr (if patch implements it)
        chain_true_repr = exc_info.getrepr(chain=True)
        chain_false_repr = exc_info.getrepr(chain=False)
        
        return {
            'chain_true_type': type(chain_true_repr).__name__,
            'chain_false_type': type(chain_false_repr).__name__,
            'chain_true_has_chain_attr': hasattr(chain_true_repr, 'chain'),
            'chain_false_has_chain_attr': hasattr(chain_false_repr, 'chain')
        }

def probe_11_serialization_roundtrip():
    """O04 [A vs B vs C vs D]: Patches differ in serialization roundtrip fidelity.
    Tests whether serialized+deserialized chain matches original."""
    try:
        try:
            raise ValueError(1)
        except Exception as e1:
            raise ValueError(2) from e1
    except Exception as exc:
        from _pytest._code.code import ExceptionInfo
        exc_info = ExceptionInfo.from_exc_info(*sys.exc_info())
        original_repr = exc_info.getrepr(chain=True)
        
        # Serialize
        from _pytest.reports import BaseReport
        class MockReport:
            def __init__(self, longrepr):
                self.longrepr = longrepr
                self.sections = []
        
        serialized = BaseReport._to_json(MockReport(original_repr))
        
        # Check what's in serialized form
        longrepr_data = serialized.get('longrepr', {})
        has_chain_in_serialized = 'chain' in longrepr_data
        
        return {
            'original_has_chain': hasattr(original_repr, 'chain'),
            'serialized_has_chain': has_chain_in_serialized,
            'serialized_keys': list(longrepr_data.keys()) if isinstance(longrepr_data, dict) else []
        }

def probe_12_chain_false_serialization():
    """O03 [A vs B vs C vs D]: Patches differ in handling chain=False serialization.
    Tests whether chain=False produces different serialized output than chain=True."""
    try:
        raise ValueError("test")
    except Exception as exc:
        from _pytest._code.code import ExceptionInfo
        exc_info = ExceptionInfo.from_exc_info(*sys.exc_info())
        
        repr_false = exc_info.getrepr(chain=False)
        repr_true = exc_info.getrepr(chain=True)
        
        from _pytest.reports import BaseReport
        class MockReport:
            def __init__(self, longrepr):
                self.longrepr = longrepr
                self.sections = []
        
        serialized_false = BaseReport._to_json(MockReport(repr_false))
        serialized_true = BaseReport._to_json(MockReport(repr_true))
        
        false_longrepr = serialized_false.get('longrepr', {})
        true_longrepr = serialized_true.get('longrepr', {})
        
        return {
            'false_has_chain': 'chain' in false_longrepr,
            'true_has_chain': 'chain' in true_longrepr,
            'false_keys': list(false_longrepr.keys()),
            'true_keys': list(true_longrepr.keys())
        }

def probe_13_no_chain_module_import():
    """PRESERVE: ExceptionChainRepr import should not break existing code.
    Tests that importing ExceptionInfo doesn't require ExceptionChainRepr to exist."""
    # This tests that unchanged code still works without new classes
    from _pytest._code.code import ExceptionInfo
    return {'exception_info_imported': True}

def probe_14_repr_crash_intact():
    """PRESERVE: reprcrash should remain accessible in all cases.
    Tests that crash information is preserved regardless of chain settings."""
    try:
        raise ValueError("crash test")
    except Exception as exc:
        from _pytest._code.code import ExceptionInfo
        exc_info = ExceptionInfo.from_exc_info(*sys.exc_info())
        
        repr_obj = exc_info.getrepr()
        
        # reprcrash should always be present
        has_reprcrash = hasattr(repr_obj, 'reprcrash')
        crash_type = type(repr_obj.reprcrash).__name__ if has_reprcrash else None
        
        return {
            'has_reprcrash': has_reprcrash,
            'crash_type': crash_type,
            'crash_attrs': list(repr_obj.reprcrash.__dict__.keys()) if has_reprcrash else []
        }

def probe_15_repr_traceback_intact():
    """PRESERVE: reprtraceback should remain accessible in all cases.
    Tests that traceback information is preserved regardless of chain settings."""
    try:
        raise ValueError("traceback test")
    except Exception as exc:
        from _pytest._code.code import ExceptionInfo
        exc_info = ExceptionInfo.from_exc_info(*sys.exc_info())
        
        repr_obj = exc_info.getrepr()
        
        has_reprtraceback = hasattr(repr_obj, 'reprtraceback')
        tb_entries_count = len(repr_obj.reprtraceback.reprentries) if has_reprtraceback else 0
        
        return {
            'has_reprtraceback': has_reprtraceback,
            'tb_entries_count': tb_entries_count,
            'tb_type': type(repr_obj.reprtraceback).__name__ if has_reprtraceback else None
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
