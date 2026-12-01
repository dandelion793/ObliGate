import asyncio
import json
from typing import Any, Dict, List, Optional, Union

# PRESERVE probes for existing behavior that must remain unchanged
def probe_01_preserve_execute_exists():
    """PRESERVE: execute method still exists and works on non-incremental queries"""
    try:
        from gql.client import Client
        from gql.transport.aiohttp_websockets import AIOHTTPWebsocketsTransport
        from gql import gql
        # We can't create real transport without network, but we can check if the method exists
        # and verify signature by inspecting the class
        return hasattr(Client, 'execute') and callable(getattr(Client, 'execute'))
    except ImportError:
        return False

def probe_02_preserve_client_init():
    """PRESERVE: Client constructor signature unchanged"""
    try:
        from gql.client import Client
        import inspect
        sig = inspect.signature(Client.__init__)
        # Should have url parameter in transport, not incremental-specific params
        return 'url' in str(sig)
    except ImportError:
        return False

def probe_03_preserve_websocket_transports():
    """PRESERVE: WebSocket transports still exist and are importable"""
    try:
        from gql.transport.aiohttp_websockets import AIOHTTPWebsocketsTransport
        from gql.transport.websockets import WebsocketsTransport
        return (AIOHTTPWebsocketsTransport is not None and 
                WebsocketsTransport is not None)
    except ImportError:
        return False

def probe_04_preserve_dsl_module():
    """PRESERVE: DSL module exists and has basic functionality"""
    try:
        from gql.dsl import DSLQuery
        return hasattr(DSLQuery, 'select')
    except ImportError:
        return False

# Probes for incremental delivery functionality differences between patches
def probe_05_execute_incremental_async_exists():
    """O03 [A vs C vs E vs I vs O vs P vs R]: execute_incremental_async method exists on Client"""
    try:
        from gql.client import Client
        return hasattr(Client, 'execute_incremental_async') and callable(getattr(Client, 'execute_incremental_async'))
    except ImportError:
        return False

def probe_06_execute_incremental_sync_exists():
    """O03 [C vs H vs L vs P vs R]: execute_incremental sync method exists on Client"""
    try:
        from gql.client import Client
        return hasattr(Client, 'execute_incremental') and callable(getattr(Client, 'execute_incremental'))
    except ImportError:
        return False

def probe_07_async_session_execute_incremental_exists():
    """O03 [J vs Q vs O]: execute_incremental method exists on AsyncClientSession"""
    try:
        from gql.client import AsyncClientSession
        return hasattr(AsyncClientSession, 'execute_incremental') and callable(getattr(AsyncClientSession, 'execute_incremental'))
    except ImportError:
        return False

def probe_08_incremental_result_importable():
    """O03 [A vs C vs E vs I vs K vs N vs O vs P vs R]: IncrementalResult or similar is importable"""
    try:
        # Try various possible import paths from patches
        from gql import IncrementalResult
        return True
    except ImportError:
        try:
            from gql.incremental import IncrementalResult
            return True
        except ImportError:
            try:
                from gql.utilities.incremental_delivery import IncrementalDeliveryResult
                return True
            except ImportError:
                try:
                    from gql.utilities.incremental_result import IncrementalResult
                    return True
                except ImportError:
                    try:
                        from gql.incremental import ExecutionResultIncremental
                        return True
                    except ImportError:
                        return False

def probe_09_dsl_defer_method_exists():
    """O03 [A vs B vs D vs F vs G vs M vs N]: DSLFragment.defer() method exists"""
    try:
        from gql.dsl import DSLFragment
        return hasattr(DSLFragment, 'defer') and callable(getattr(DSLFragment, 'defer'))
    except ImportError:
        return False

def probe_10_dsl_stream_method_exists():
    """O03 [A vs B vs D vs F vs G vs M vs N]: DSLField.stream() method exists"""
    try:
        from gql.dsl import DSLField
        return hasattr(DSLField, 'stream') and callable(getattr(DSLField, 'stream'))
    except ImportError:
        return False

def probe_11_transport_supports_incremental():
    """O03 [A vs B vs D vs F vs G vs M vs N]: Transport classes have execute_incremental method"""
    try:
        from gql.transport.aiohttp_websockets import AIOHTTPWebsocketsTransport
        from gql.transport.websockets import WebsocketsTransport
        t1_has = hasattr(AIOHTTPWebsocketsTransport, 'execute_incremental') or hasattr(AIOHTTPWebsocketsTransport, '_execute_incremental')
        t2_has = hasattr(WebsocketsTransport, 'execute_incremental') or hasattr(WebsocketsTransport, '_execute_incremental')
        return t1_has or t2_has
    except ImportError:
        return False

def probe_12_incremental_delivery_docs_exist():
    """O03 [A vs B vs D vs F vs G vs M vs N]: Incremental delivery documentation files exist"""
    try:
        # Check if docs modules are importable (simulating doc build)
        import os
        import sys
        # We'll check by trying to import doc-related modules that appear in patches
        # Since we can't access filesystem directly, we'll test importability of doc-related names
        from gql import __doc__  # Basic check
        # Look for incremental-related strings in docstrings
        doc_str = str(__doc__) if __doc__ else ""
        return 'incremental' in doc_str.lower() or 'defer' in doc_str.lower() or 'stream' in doc_str.lower()
    except ImportError:
        return False

def probe_13_client_has_incremental_methods():
    """O03 [C vs E vs I vs O vs P vs R]: Client has both async and sync incremental methods"""
    try:
        from gql.client import Client
        has_async = hasattr(Client, 'execute_incremental_async') and callable(getattr(Client, 'execute_incremental_async'))
        has_sync = hasattr(Client, 'execute_incremental') and callable(getattr(Client, 'execute_incremental'))
        return has_async and has_sync
    except ImportError:
        return False

def probe_14_incremental_result_attributes():
    """O03 [K vs O vs others]: IncrementalResult has expected attributes (data, has_next, errors, extensions)"""
    try:
        # Try to get IncrementalResult class and check its expected attributes
        from gql import IncrementalResult
        # Check if it's a dataclass or has expected attributes
        attrs = ['data', 'has_next', 'errors', 'extensions']
        return all(hasattr(IncrementalResult, attr) for attr in attrs)
    except ImportError:
        try:
            from gql.incremental import IncrementalResult
            attrs = ['data', 'has_next', 'errors', 'extensions']
            return all(hasattr(IncrementalResult, attr) for attr in attrs)
        except ImportError:
            return False

def probe_15_websocket_protocol_support():
    """O03 [A vs B vs D vs F vs G vs M vs N]: WebSocket protocol classes support incremental payloads"""
    try:
        from gql.transport.websockets_protocol import WebsocketsProtocolTransportBase
        # Check if parsing methods handle incremental payload types
        methods = ['_parse_answer_graphqlws', '_parse_answer_apollo']
        return any(hasattr(WebsocketsProtocolTransportBase, m) for m in methods)
    except ImportError:
        return False

def probe_16_http_multipart_support():
    """O03 [A vs B vs D vs F vs G vs M vs N]: HTTP multipart transport supports deferSpec header"""
    try:
        from gql.transport.aiohttp import AIOHTTPTransport
        # Check if transport accepts deferSpec parameter or has related methods
        return hasattr(AIOHTTPTransport, '__init__')  # Basic existence
    except ImportError:
        try:
            from gql.transport.aiohttp_websockets import AIOHTTPWebsocketsTransport
            return hasattr(AIOHTTPWebsocketsTransport, '__init__')
        except ImportError:
            return False

def probe_17_incremental_execution_result_import():
    """O03 [J vs Q vs I]: IncrementalExecutionResult is importable from expected locations"""
    try:
        from gql.client import AsyncClientSession
        # Check if the type annotation is resolvable
        import inspect
        sig = inspect.signature(AsyncClientSession.execute_incremental)
        # This is heuristic - check if signature mentions incremental result
        return 'Incremental' in str(sig) or 'incremental' in str(sig).lower()
    except ImportError:
        return False

def probe_18_dsl_fragment_spread_defer():
    """O03 [A vs B vs D vs F vs G vs M vs N]: DSLFragmentSpread.defer() method exists"""
    try:
        from gql.dsl import DSLFragmentSpread
        return hasattr(DSLFragmentSpread, 'defer') and callable(getattr(DSLFragmentSpread, 'defer'))
    except ImportError:
        return False

def probe_19_incremental_result_is_dataclass():
    """O03 [K vs others]: IncrementalResult is implemented as a dataclass with proper fields"""
    try:
        from gql.utilities.incremental_delivery import IncrementalDeliveryResult
        import dataclasses
        return dataclasses.is_dataclass(IncrementalDeliveryResult)
    except ImportError:
        try:
            from gql.incremental import IncrementalResult
            import dataclasses
            return dataclasses.is_dataclass(IncrementalResult)
        except ImportError:
            return False

def probe_20_client_execute_incremental_signature():
    """O03 [C vs H vs L vs P vs R]: execute_incremental sync method has correct signature with request parameter"""
    try:
        from gql.client import Client
        import inspect
        sig = inspect.signature(Client.execute_incremental)
        params = list(sig.parameters.keys())
        return 'request' in params and len(params) >= 1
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
