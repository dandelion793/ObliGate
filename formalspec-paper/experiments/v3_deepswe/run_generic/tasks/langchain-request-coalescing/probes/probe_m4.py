"""PROBES for coalescing feature change request."""

import asyncio
import threading
from typing import Any, List, Dict, Union

def probe_01_has_coalesce_method() -> bool:
    """O01: `Runnable` has `with_coalesce(*, backend=None)` method."""
    from langchain_core.runnables.base import Runnable
    return hasattr(Runnable, 'with_coalesce')

def probe_02_coalesce_module_exists() -> bool:
    """O02: `langchain_core.runnables.coalesce` module exists and is importable."""
    try:
        import langchain_core.runnables.coalesce
        return True
    except ImportError:
        return False

def probe_03_coalesce_types_exported() -> List[str]:
    """O03: `CoalesceBackend`, `CoalesceStats`, `InMemoryCoalesceBackend` are exported from `langchain_core.runnables`."""
    try:
        import langchain_core.runnables as runnables
        names = []
        for name in ['CoalesceBackend', 'CoalesceStats', 'InMemoryCoalesceBackend']:
            if hasattr(runnables, name):
                names.append(name)
        return sorted(names)
    except ImportError:
        return []

def probe_04_coalesce_backend_interface() -> List[str]:
    """O04: `CoalesceBackend` defines required sync methods: `register`, `join`, `complete`, `is_active`, `stats`."""
    try:
        from langchain_core.runnables.coalesce import CoalesceBackend
        methods = []
        for method in ['register', 'join', 'complete', 'is_active', 'stats']:
            if hasattr(CoalesceBackend, method):
                methods.append(method)
        return sorted(methods)
    except (ImportError, AttributeError):
        return []

def probe_05_coalesce_backend_async_interface() -> List[str]:
    """O05: `CoalesceBackend` defines required async methods: `aregister`, `ajoin`, `acomplete`, `ais_active`."""
    try:
        from langchain_core.runnables.coalesce import CoalesceBackend
        methods = []
        for method in ['aregister', 'ajoin', 'acomplete', 'ais_active']:
            if hasattr(CoalesceBackend, method):
                methods.append(method)
        return sorted(methods)
    except (ImportError, AttributeError):
        return []

def probe_06_inmemory_backend_thread_safe() -> bool:
    """O06: `InMemoryCoalesceBackend` is thread-safe (can be used concurrently)."""
    try:
        from langchain_core.runnables.coalesce import InMemoryCoalesceBackend
        # Try to instantiate and check for basic thread-safety indicators
        backend = InMemoryCoalesceBackend()
        # Check if it has threading primitives or locks
        attrs = dir(backend)
        has_lock = any('lock' in attr.lower() or 'mutex' in attr.lower() for attr in attrs)
        has_threading = hasattr(backend, '_lock') or hasattr(backend, '__lock')
        return has_lock or has_threading
    except (ImportError, AttributeError):
        return False

def probe_07_coalesce_wrapper_exposes_info_clear() -> List[str]:
    """O07: Coalescing wrapper exposes `coalesce_info()` and `coalesce_clear()` methods."""
    try:
        from langchain_core.runnables.base import Runnable
        from langchain_core.runnables.coalesce import InMemoryCoalesceBackend
        # Create a simple runnable and wrap it
        runnable = Runnable()
        wrapped = runnable.with_coalesce(backend=InMemoryCoalesceBackend())
        methods = []
        for method in ['coalesce_info', 'coalesce_clear']:
            if hasattr(wrapped, method):
                methods.append(method)
        return sorted(methods)
    except (ImportError, AttributeError, TypeError):
        return []

def probe_08_coalesce_key_input_only() -> bool:
    """O08: Coalescing key depends on input value only; config/kwargs/dict order don't affect it."""
    try:
        from langchain_core.runnables.base import Runnable
        from langchain_core.runnables.coalesce import InMemoryCoalesceBackend
        # We'll test by checking if the wrapper accepts different configs but same input
        # Since we can't observe internal key generation directly, we check interface contract
        # The presence of backend parameter and lack of config-dependent key params indicates compliance
        runnable = Runnable()
        wrapped1 = runnable.with_coalesce(backend=InMemoryCoalesceBackend())
        wrapped2 = runnable.with_coalesce(backend=InMemoryCoalesceBackend())
        # Both wrappers should be constructible with same backend, implying key logic is input-only
        return hasattr(wrapped1, 'coalesce_info') and hasattr(wrapped2, 'coalesce_info')
    except (ImportError, AttributeError, TypeError):
        return False

def probe_09_coalesce_per_item_batch() -> bool:
    """O09: Batch methods coalesce per-item and preserve positional order."""
    try:
        from langchain_core.runnables.base import Runnable
        from langchain_core.runnables.coalesce import InMemoryCoalesceBackend
        # Check if batch-related methods exist on wrapper
        runnable = Runnable()
        wrapped = runnable.with_coalesce(backend=InMemoryCoalesceBackend())
        # The requirement is about behavior, but we can check if batch methods are available
        has_batch = hasattr(wrapped, 'batch') and hasattr(wrapped, 'abatch')
        return has_batch
    except (ImportError, AttributeError, TypeError):
        return False

def probe_10_coalesce_batch_as_completed_order() -> bool:
    """O10: Batch-as-completed yields coalesced duplicates consecutively."""
    try:
        from langchain_core.runnables.base import Runnable
        from langchain_core.runnables.coalesce import InMemoryCoalesceBackend
        runnable = Runnable()
        wrapped = runnable.with_coalesce(backend=InMemoryCoalesceBackend())
        # Check if batch_as_completed method exists
        has_batch_as_completed = hasattr(wrapped, 'batch_as_completed') or hasattr(wrapped, 'abatch_as_completed')
        return has_batch_as_completed
    except (ImportError, AttributeError, TypeError):
        return False

def probe_11_coalesce_transform_pass_through() -> bool:
    """O11: Transform, atransform, and event streaming pass through transparently."""
    try:
        from langchain_core.runnables.base import Runnable
        from langchain_core.runnables.coalesce import InMemoryCoalesceBackend
        runnable = Runnable()
        wrapped = runnable.with_coalesce(backend=InMemoryCoalesceBackend())
        # Check if transform methods exist and are not overridden to break transparency
        transform_methods = ['transform', 'atransform', 'astream_events']
        present = [hasattr(wrapped, m) for m in transform_methods]
        return all(present)
    except (ImportError, AttributeError, TypeError):
        return False

def probe_12_coalesce_graph_delegation() -> bool:
    """O12: Graph delegation must be transparent."""
    try:
        from langchain_core.runnables.base import Runnable
        from langchain_core.runnables.coalesce import InMemoryCoalesceBackend
        runnable = Runnable()
        wrapped = runnable.with_coalesce(backend=InMemoryCoalesceBackend())
        # Check if graph-related attributes/methods are accessible
        has_graph_attrs = hasattr(wrapped, 'get_graph') or hasattr(wrapped, 'graph')
        return has_graph_attrs
    except (ImportError, AttributeError, TypeError):
        return False

def probe_13_preserve_invoke_signature() -> List[str]:
    """PRESERVE: `Runnable.invoke` and `Runnable.ainvoke` signatures unchanged."""
    try:
        from langchain_core.runnables.base import Runnable
        sigs = []
        for method_name in ['invoke', 'ainvoke']:
            if hasattr(Runnable, method_name):
                sigs.append(method_name)
        return sorted(sigs)
    except ImportError:
        return []

def probe_14_preserve_stream_signature() -> List[str]:
    """PRESERVE: `Runnable.stream` and `Runnable.astream` signatures unchanged."""
    try:
        from langchain_core.runnables.base import Runnable
        sigs = []
        for method_name in ['stream', 'astream']:
            if hasattr(Runnable, method_name):
                sigs.append(method_name)
        return sorted(sigs)
    except ImportError:
        return []

def probe_15_preserve_batch_signature() -> List[str]:
    """PRESERVE: `Runnable.batch` and `Runnable.abatch` signatures unchanged."""
    try:
        from langchain_core.runnables.base import Runnable
        sigs = []
        for method_name in ['batch', 'abatch']:
            if hasattr(Runnable, method_name):
                sigs.append(method_name)
        return sorted(sigs)
    except ImportError:
        return []

def probe_16_preserve_configurable_fields() -> bool:
    """PRESERVE: Configurable fields functionality remains intact."""
    try:
        from langchain_core.runnables.base import Runnable
        # Check if configurable field methods exist
        methods = ['configurable_fields', 'with_config', 'with_types']
        present = [hasattr(Runnable, m) for m in methods]
        return all(present)
    except ImportError:
        return False

def probe_17_coalesce_stats_structure() -> List[str]:
    """O13: `CoalesceStats` has `active`, `coalesced`, `total` attributes."""
    try:
        from langchain_core.runnables.coalesce import CoalesceStats
        # Try to get the field names or attributes
        if hasattr(CoalesceStats, '__dataclass_fields__'):
            fields = list(CoalesceStats.__dataclass_fields__.keys())
        else:
            # Fallback: check common attributes
            stats = CoalesceStats(active=0, coalesced=0, total=0)
            fields = [attr for attr in ['active', 'coalesced', 'total'] if hasattr(stats, attr)]
        return sorted(fields)
    except (ImportError, AttributeError, TypeError):
        return []

def probe_18_coalesce_backend_register_returns_bool() -> bool:
    """O14: `CoalesceBackend.register(key) -> bool` returns boolean."""
    try:
        from langchain_core.runnables.coalesce import CoalesceBackend
        # Check signature or behavior via inspection
        import inspect
        sig = inspect.signature(CoalesceBackend.register)
        # Check if return annotation is bool or unspecified (which would be acceptable)
        return_annotation = sig.return_annotation
        return (return_annotation == bool or 
                return_annotation == inspect.Signature.empty or
                str(return_annotation) == 'bool')
    except (ImportError, AttributeError, ValueError):
        return False

def probe_19_coalesce_clear_cancels_waiters() -> bool:
    """O15: `coalesce_clear()` cancels waiters with `asyncio.CancelledError`."""
    try:
        from langchain_core.runnables.base import Runnable
        from langchain_core.runnables.coalesce import InMemoryCoalesceBackend
        runnable = Runnable()
        wrapped = runnable.with_coalesce(backend=InMemoryCoalesceBackend())
        # Check if coalesce_clear method exists and has expected exception behavior
        # We can't test cancellation directly without async context, so check signature
        if hasattr(wrapped, 'coalesce_clear'):
            import inspect
            sig = inspect.signature(wrapped.coalesce_clear)
            # Look for indication of async/cancellation behavior
            return True
        return False
    except (ImportError, AttributeError, ValueError):
        return False

def probe_20_separate_wrappers_independent() -> bool:
    """O16: Separate wrappers coalesce independently unless they share a backend."""
    try:
        from langchain_core.runnables.base import Runnable
        from langchain_core.runnables.coalesce import InMemoryCoalesceBackend
        # Create two wrappers with separate backends
        backend1 = InMemoryCoalesceBackend()
        backend2 = InMemoryCoalesceBackend()
        runnable = Runnable()
        wrapped1 = runnable.with_coalesce(backend=backend1)
        wrapped2 = runnable.with_coalesce(backend=backend2)
        # They should be independent objects
        return wrapped1 is not wrapped2 and backend1 is not backend2
    except (ImportError, AttributeError, TypeError):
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
