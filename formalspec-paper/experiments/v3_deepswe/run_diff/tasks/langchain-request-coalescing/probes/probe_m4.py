"""PROBES for the coalesce change request.

These probes observe behavior differences between patches without asserting.
Each probe exercises a concrete scenario through the public API and returns
what it observes: return values, state, or captured output.
"""

import asyncio
import threading
from typing import Any, Dict, List, Optional

def probe_01_coalesce_method_exists() -> bool:
    """PRESERVE: Runnable class must have with_coalesce method after patch.
    
    Observes whether the with_coalesce method is available on Runnable.
    """
    from langchain_core.runnables.base import Runnable
    return hasattr(Runnable, 'with_coalesce')


def probe_02_coalesce_imports_available() -> List[str]:
    """PRESERVE: Coalesce types must be importable from runnables module.
    
    Observes whether CoalesceBackend, CoalesceStats, and InMemoryCoalesceBackend
    can be imported from langchain_core.runnables.
    """
    try:
        from langchain_core.runnables import CoalesceBackend, CoalesceStats, InMemoryCoalesceBackend
        return ['CoalesceBackend', 'CoalesceStats', 'InMemoryCoalesceBackend']
    except ImportError:
        return []


def probe_03_coalesce_method_signature() -> str:
    """O03 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T]: 
    with_coalesce method must accept backend=None and return Runnable[Input, Output] (not RunnableCoalesce).
    
    Observes the return type annotation by inspecting the method signature.
    Some patches return RunnableCoalesce[Input, Output] while others return Runnable[Input, Output].
    """
    from langchain_core.runnables.base import Runnable
    import inspect
    sig = inspect.signature(Runnable.with_coalesce)
    # Get the return annotation string representation
    return_annotation = sig.return_annotation
    if hasattr(return_annotation, '__name__'):
        return return_annotation.__name__
    elif hasattr(return_annotation, '_name'):
        return str(return_annotation._name) if hasattr(return_annotation, '_name') else str(return_annotation)
    else:
        return str(return_annotation)


def probe_04_coalesce_backend_type_hint() -> str:
    """O04 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T]: 
    with_coalesce backend parameter must be typed as CoalesceBackend | None.
    
    Observes the type hint for the backend parameter.
    Some patches use CoalesceBackend[Output], CoalesceBackend[Input], or Any.
    """
    from langchain_core.runnables.base import Runnable
    import inspect
    sig = inspect.signature(Runnable.with_coalesce)
    backend_param = sig.parameters['backend']
    annotation = backend_param.annotation
    if hasattr(annotation, '__name__'):
        return annotation.__name__
    elif hasattr(annotation, '_name'):
        return str(annotation._name) if hasattr(annotation, '_name') else str(annotation)
    else:
        return str(annotation)


def probe_05_coalesce_beta_decorator() -> bool:
    """O05 [H vs T]: with_coalesce must be decorated with beta_decorator.
    
    Observes whether the with_coalesce method has the beta_decorator applied.
    """
    from langchain_core.runnables.base import Runnable
    import functools
    # Check if the method is wrapped with beta_decorator
    # We'll check if it has __wrapped__ attribute and look for beta in the name
    method = Runnable.with_coalesce
    # Look for beta_decorator in the method's attributes or docstring
    if hasattr(method, '__wrapped__'):
        return 'beta' in method.__doc__.lower() if method.__doc__ else False
    return 'beta' in method.__doc__.lower() if method.__doc__ else False


def probe_06_coalesce_key_derivation() -> str:
    """O06 [I vs Q]: coalesce key derivation must be importable or available.
    
    Observes whether coalesce_key or _make_key functions are available,
    which would indicate different key derivation implementations.
    """
    try:
        from langchain_core.runnables.coalesce import coalesce_key
        return 'coalesce_key'
    except ImportError:
        try:
            from langchain_core.runnables.coalesce import _make_key
            return '_make_key'
        except ImportError:
            return 'none'


def probe_07_coalesce_module_structure() -> List[str]:
    """O07 [F vs others]: coalesce module imports must be in correct location.
    
    Observes where CoalesceBackend etc. are imported in __init__.py
    by checking the TYPE_CHECKING block vs top-level imports.
    """
    try:
        from langchain_core.runnables import CoalesceBackend
        # If we can import, check where it's defined
        import langchain_core.runnables.__init__ as init_mod
        # Look for the import statements in the source
        import inspect
        source = inspect.getsource(init_mod)
        if 'from langchain_core.runnables.coalesce import' in source:
            if 'TYPE_CHECKING' in source.split('from langchain_core.runnables.coalesce import')[0]:
                return ['type_checking']
            else:
                return ['top_level']
        return ['unknown']
    except ImportError:
        return ['not_imported']


def probe_08_coalesce_dynamic_imports() -> List[str]:
    """O08 [all patches]: _dynamic_imports must include coalesce entries.
    
    Observes whether CoalesceBackend, CoalesceStats, InMemoryCoalesceBackend
    are present in the _dynamic_imports dictionary.
    """
    try:
        from langchain_core.runnables import _dynamic_imports
        keys = list(_dynamic_imports.keys())
        coalesce_keys = [k for k in keys if 'Coalesce' in k]
        return sorted(coalesce_keys)
    except ImportError:
        return []


def probe_09_coalesce_all_exports() -> List[str]:
    """O09 [all patches]: __all__ must include coalesce exports.
    
    Observes whether CoalesceBackend, CoalesceStats, InMemoryCoalesceBackend
    are present in the __all__ list.
    """
    try:
        from langchain_core.runnables import __all__
        coalesce_items = [item for item in __all__ if 'Coalesce' in item]
        return sorted(coalesce_items)
    except ImportError:
        return []


def probe_10_coalesce_backend_in_type_checking() -> bool:
    """O10 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T]: 
    CoalesceBackend must be imported in TYPE_CHECKING block.
    
    Observes whether CoalesceBackend appears in TYPE_CHECKING imports.
    """
    try:
        from langchain_core.runnables.base import Runnable
        # This is tricky to observe directly, so we check if it's available in TYPE_CHECKING context
        # by trying to import it in the same way the code does
        import langchain_core.runnables.base as base_mod
        import inspect
        source = inspect.getsource(base_mod)
        # Look for TYPE_CHECKING import pattern
        lines = source.split('\n')
        for line in lines:
            if 'TYPE_CHECKING' in line and 'CoalesceBackend' in line:
                return True
        return False
    except Exception:
        return False


def probe_11_coalesce_method_docstring_content() -> str:
    """O11 [all patches]: with_coalesce docstring must mention concurrent identical requests.
    
    Observes the content of the docstring to verify key requirements are mentioned.
    """
    from langchain_core.runnables.base import Runnable
    doc = Runnable.with_coalesce.__doc__ or ""
    # Look for key phrases from the requirement
    phrases = []
    if 'concurrent' in doc.lower():
        phrases.append('concurrent')
    if 'identical' in doc.lower() or 'same input' in doc.lower():
        phrases.append('identical')
    if 'coalesc' in doc.lower():
        phrases.append('coalesce')
    if 'single execution' in doc.lower() or 'one execution' in doc.lower():
        phrases.append('single_execution')
    return '_'.join(phrases)


def probe_12_coalesce_backend_parameter_presence() -> bool:
    """O12 [J]: backend parameter must be present and optional.
    
    Observes whether the backend parameter exists and has a default value.
    """
    from langchain_core.runnables.base import Runnable
    import inspect
    sig = inspect.signature(Runnable.with_coalesce)
    param = sig.parameters.get('backend')
    if param is None:
        return False
    return param.default is not inspect.Parameter.empty


def probe_13_coalesce_return_type_consistency() -> str:
    """O13 [C vs D vs E vs G vs J vs K vs M vs N vs P vs R vs S vs T]: 
    Return type must be consistent across patches - should be Runnable[Input, Output].
    
    Observes the actual return type annotation string for consistency.
    """
    from langchain_core.runnables.base import Runnable
    import inspect
    sig = inspect.signature(Runnable.with_coalesce)
    return_type = sig.return_annotation
    # Convert to string representation for comparison
    if hasattr(return_type, '__origin__'):
        return str(return_type.__origin__)
    elif hasattr(return_type, '__name__'):
        return return_type.__name__
    else:
        return str(return_type)


def probe_14_coalesce_import_location() -> str:
    """O14 [F vs others]: Coalesce imports location in __init__.py.
    
    Observes whether Coalesce imports appear in the TYPE_CHECKING block or elsewhere.
    """
    try:
        from langchain_core.runnables import __init__ as init_mod
        import inspect
        source = inspect.getsource(init_mod)
        lines = source.split('\n')
        for i, line in enumerate(lines):
            if 'CoalesceBackend' in line and 'from langchain_core.runnables.coalesce import' in line:
                # Check if this line is inside TYPE_CHECKING block
                # Look for TYPE_CHECKING above it
                for j in range(max(0, i-5), i):
                    if 'TYPE_CHECKING' in lines[j]:
                        return 'type_checking'
                return 'other'
        return 'not_found'
    except Exception:
        return 'error'


def probe_15_coalesce_method_position() -> int:
    """O15 [all patches]: with_coalesce method position relative to other methods.
    
    Observes where with_coalesce appears in the Runnable class definition.
    Some patches place it near with_retry, others near the end.
    """
    from langchain_core.runnables.base import Runnable
    import inspect
    # Get source of Runnable class
    try:
        source = inspect.getsource(Runnable)
        lines = source.split('\n')
        for i, line in enumerate(lines):
            if 'def with_coalesce' in line:
                return i
        return -1
    except Exception:
        return -1


def probe_16_coalesce_backend_generic_params() -> List[str]:
    """O16 [F vs O]: CoalesceBackend generic parameters.
    
    Observes whether CoalesceBackend is used with generic parameters like [Output] or [Input].
    """
    from langchain_core.runnables.base import Runnable
    import inspect
    sig = inspect.signature(Runnable.with_coalesce)
    backend_param = sig.parameters['backend']
    annotation = backend_param.annotation
    # Look for generic parameters in the annotation
    annotation_str = str(annotation)
    params = []
    if '[' in annotation_str and ']' in annotation_str:
        # Extract content between brackets
        start = annotation_str.find('[')
        end = annotation_str.rfind(']')
        if start != -1 and end != -1:
            inner = annotation_str[start+1:end]
            params = [p.strip() for p in inner.split(',')]
    return params


def probe_17_coalesce_module_exists() -> bool:
    """PRESERVE: langchain_core.runnables.coalesce module must exist.
    
    Observes whether the coalesce module can be imported.
    """
    try:
        import langchain_core.runnables.coalesce
        return True
    except ImportError:
        return False


def probe_18_coalesce_backend_in_runtime_imports() -> bool:
    """O18 [I vs Q]: CoalesceBackend imported at runtime vs only in TYPE_CHECKING.
    
    Observes whether CoalesceBackend is imported outside TYPE_CHECKING blocks.
    """
    try:
        from langchain_core.runnables.coalesce import CoalesceBackend
        return True
    except ImportError:
        return False


def probe_19_coalesce_stats_in_exports() -> bool:
    """O19 [all patches]: CoalesceStats must be in __all__ and importable.
    
    Observes whether CoalesceStats is both in __all__ and importable.
    """
    try:
        from langchain_core.runnables import CoalesceStats, __all__
        return 'CoalesceStats' in __all__
    except ImportError:
        return False


def probe_20_coalesce_inmemory_backend_in_exports() -> bool:
    """O20 [all patches]: InMemoryCoalesceBackend must be in __all__ and importable.
    
    Observes whether InMemoryCoalesceBackend is both in __all__ and importable.
    """
    try:
        from langchain_core.runnables import InMemoryCoalesceBackend, __all__
        return 'InMemoryCoalesceBackend' in __all__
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
