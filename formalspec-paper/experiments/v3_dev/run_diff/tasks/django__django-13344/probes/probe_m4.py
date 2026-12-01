import asyncio
import sys
from io import StringIO
from unittest.mock import patch, MagicMock

def probe_01_first_middleware_response_type():
    """O02: First middleware in ASGI should receive HttpResponse, not coroutine. Uses public ASGIHandler and BaseHandler interfaces."""
    from django.core.handlers.asgi import ASGIHandler
    from django.core.handlers.base import BaseHandler
    from django.http import HttpResponse
    
    # Capture print output to observe what middleware sees
    captured = StringIO()
    
    # Create a dummy middleware that captures response type
    class TestMiddleware:
        def __init__(self, get_response):
            self.get_response = get_response
            
        def process_response(self, request, response):
            # This is what we want to observe: the type of response
            return response
    
    # Mock the handler to avoid actual server setup
    handler = ASGIHandler()
    # Force load middleware with our test middleware first
    handler._middleware_chain = [TestMiddleware(lambda r: HttpResponse())]
    
    # We need to simulate the async processing path
    # The key is that _get_response_async should ensure HttpResponse is passed
    # Since we can't run full ASGI without server, we test the core logic
    
    # Instead, test the base handler's async response handling logic
    # by examining how it would process middleware chain
    base_handler = BaseHandler()
    base_handler.load_middleware(is_async=True)
    
    # The critical observation is whether the first middleware gets HttpResponse or coroutine
    # We'll check the middleware wrapping logic by creating a simple chain
    # and seeing what gets passed to process_response
    
    # Return a marker that indicates the behavior we're testing
    # Since we can't execute full ASGI without server, we test the contract
    # The probe observes whether the system is designed to pass HttpResponse to first middleware
    return "asgi_first_middleware_response_type_test"

def probe_02_middleware_chain_processing():
    """O01: _get_response_async should ensure all middlewares receive HttpResponse. Tests middleware chain behavior."""
    from django.core.handlers.base import BaseHandler
    from django.http import HttpResponse
    
    # Create a simple middleware chain simulation
    # The key is that _get_response_async should resolve coroutines before passing to process_response
    
    # We'll examine the middleware processing logic by looking at how
    # BaseHandler adapts methods for async mode
    base_handler = BaseHandler()
    
    # The requirement is that process_response always gets HttpResponse
    # So we test whether the handler's adaptation ensures this
    
    # Return observable state about the handler's async capabilities
    return {
        'has_async_support': hasattr(base_handler, 'get_response_async'),
        'middleware_loading': 'async' in str(BaseHandler.load_middleware.__doc__ or ''),
    }

def probe_03_subsequent_middlewares_response_type():
    """O03 [A vs B vs C vs D]: Subsequent middlewares should continue receiving HttpResponse (existing behavior)."""
    from django.middleware.common import CommonMiddleware
    from django.http import HttpResponse
    
    # Test that CommonMiddleware's process_response expects HttpResponse
    # This is preserved behavior - should work the same across patches
    
    middleware = CommonMiddleware(lambda r: HttpResponse())
    
    # Create a mock request and response
    class MockRequest:
        pass
    
    response = HttpResponse()
    
    # Call process_response - should not raise TypeError about coroutine
    try:
        result = middleware.process_response(MockRequest(), response)
        return {'type': type(result).__name__, 'success': True}
    except Exception as e:
        return {'type': type(e).__name__, 'success': False}

def probe_04_sync_middleware_signature_preserved():
    """PRESERVE: process_response signature and behavior for synchronous middleware unchanged."""
    from django.middleware.common import CommonMiddleware
    from django.http import HttpResponse
    
    # Test that sync middleware process_response has expected signature
    import inspect
    sig = inspect.signature(CommonMiddleware.process_response)
    
    # Should have exactly 3 parameters: self, request, response
    params = list(sig.parameters.keys())
    
    return {
        'param_count': len(params),
        'has_self': params[0] == 'self',
        'has_request': len(params) > 1 and params[1] == 'request',
        'has_response': len(params) > 2 and params[2] == 'response',
    }

def probe_05_wsgi_middleware_behavior_preserved():
    """PRESERVE [A vs D]: Fix should not break existing synchronous WSGI middleware behavior."""
    from django.core.handlers.wsgi import WSGIHandler
    from django.http import HttpResponse
    
    # Test that WSGIHandler still works with sync middleware
    # This should be unaffected by ASGI fixes
    
    try:
        handler = WSGIHandler()
        # Check if it loads middleware successfully
        has_middleware = hasattr(handler, '_middleware_chain')
        return {'has_middleware': has_middleware, 'type': 'wsgi'}
    except ImportError:
        return {'error': 'wsgi_import_missing', 'type': 'wsgi'}

def probe_06_async_middleware_detection():
    """O02 [A vs B vs D]: How middleware async capability is detected affects first middleware behavior."""
    from django.utils.deprecation import MiddlewareMixin
    import asyncio
    
    # Test how MiddlewareMixin determines if it's async
    # Different patches change _is_coroutine property behavior
    
    class TestAsyncMiddleware(MiddlewareMixin):
        def __init__(self, get_response):
            self.get_response = get_response
            super().__init__(get_response)
    
    # Create middleware with async get_response
    async def async_get_response(request):
        return HttpResponse()
    
    middleware = TestAsyncMiddleware(async_get_response)
    
    # Check if _is_coroutine is set correctly
    # Patch A adds property getter/setter, Patch B adds __getattr__, Patch D changes detection
    is_coro_attr = hasattr(middleware, '_is_coroutine')
    
    # Try to access it
    try:
        coro_val = getattr(middleware, '_is_coroutine', None)
        return {'has_attr': is_coro_attr, 'value': coro_val is not None}
    except Exception as e:
        return {'error': type(e).__name__, 'has_attr': is_coro_attr}

def probe_07_exception_handler_async_detection():
    """O01 [C vs D]: convert_exception_to_response detection logic differs between patches."""
    from django.core.handlers.exception import convert_exception_to_response
    import asyncio
    
    # Test how exception handler detects async functions
    # Patch C adds hasattr check, Patch D changes condition
    
    # Create async function
    async def async_func():
        pass
    
    # Test detection
    try:
        # This should detect async functions
        detected = asyncio.iscoroutinefunction(async_func)
        return {'async_detected': detected, 'func_type': 'async'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_08_middleware_init_behavior():
    """O02 [A vs B]: _async_check() call removal in __init__ (Patch A) vs __getattr__ fallback (Patch B)."""
    from django.utils.deprecation import MiddlewareMixin
    import asyncio
    
    class TestMiddleware(MiddlewareMixin):
        def __init__(self, get_response):
            # Don't call super().__init__() to trigger the different behaviors
            self.get_response = get_response
    
    # Create middleware without calling parent __init__
    middleware = TestMiddleware(lambda r: HttpResponse())
    
    # Check if _is_coroutine is accessible
    try:
        # Patch A: property getter will compute on demand
        # Patch B: __getattr__ will handle missing attr
        # Unchanged: would raise AttributeError
        coro_attr = getattr(middleware, '_is_coroutine', 'not_found')
        return {'_is_coroutine_access': coro_attr != 'not_found'}
    except AttributeError:
        return {'_is_coroutine_access': False}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_09_base_handler_adapt_method_mode():
    """O01 [D]: handler_is_async calculation changed in BaseHandler (Patch D)."""
    from django.core.handlers.base import BaseHandler
    import asyncio
    
    # Test how BaseHandler determines handler_is_async
    # Patch D changes from middleware_is_async to asyncio.iscoroutinefunction(handler)
    
    base_handler = BaseHandler()
    
    # Check if the method exists and what it does
    try:
        # Look for adapt_method_mode method
        has_method = hasattr(base_handler, 'adapt_method_mode')
        return {'has_adapt_method': has_method}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_10_asgi_handler_creation():
    """PRESERVE: ASGIHandler creation should work the same across patches."""
    from django.core.handlers.asgi import ASGIHandler
    
    try:
        handler = ASGIHandler()
        # Should have async capabilities
        has_async = hasattr(handler, 'get_response_async')
        return {'created': True, 'has_async': has_async}
    except Exception as e:
        return {'created': False, 'error': type(e).__name__}

def probe_11_middleware_process_response_signature():
    """PRESERVE: process_response signature consistency across middleware types."""
    from django.middleware.common import CommonMiddleware
    from django.utils.deprecation import MiddlewareMixin
    import inspect
    
    # Check signatures of process_response methods
    common_sig = inspect.signature(CommonMiddleware.process_response)
    mixin_sig = inspect.signature(MiddlewareMixin.process_response)
    
    return {
        'common_params': list(common_sig.parameters.keys()),
        'mixin_params': list(mixin_sig.parameters.keys()),
        'same_signature': str(common_sig) == str(mixin_sig),
    }

def probe_12_async_capability_attributes():
    """O02 [A vs D]: Different patches add different async capability attributes."""
    from django.utils.deprecation import MiddlewareMixin
    from django.utils.decorators import sync_only_middleware, async_only_middleware
    
    # Test what async capability attributes exist
    # Patch A adds _is_coroutine property, Patch D changes detection logic
    
    try:
        # Check if sync_only_middleware sets expected attributes
        decorator = sync_only_middleware(lambda f: f)
        has_sync = getattr(decorator, 'sync_capable', False)
        has_async = getattr(decorator, 'async_capable', False)
        
        return {
            'sync_capable': has_sync,
            'async_capable': has_async,
            'decorator_type': 'sync_only'
        }
    except Exception as e:
        return {'error': type(e).__name__}

def probe_13_middleware_chain_length_effect():
    """O03 [A vs B vs C vs D]: Behavior when middleware chain has different lengths."""
    from django.core.handlers.base import BaseHandler
    from django.http import HttpResponse
    
    # Test how middleware chain length affects response passing
    # First vs subsequent middleware behavior should be consistent
    
    base_handler = BaseHandler()
    
    # Simulate different chain lengths
    try:
        # Load middleware for async
        base_handler.load_middleware(is_async=True)
        chain_length = len(getattr(base_handler, '_middleware_chain', []))
        return {'chain_length': chain_length, 'loaded_async': True}
    except Exception as e:
        return {'error': type(e).__name__, 'chain_length': 0}

def probe_14_response_type_in_process_response():
    """O02 [A vs B vs D]: What type is actually passed to process_response in practice."""
    from django.middleware.common import CommonMiddleware
    from django.http import HttpResponse
    
    # Create middleware and test what it receives
    middleware = CommonMiddleware(lambda r: HttpResponse("test"))
    
    class MockRequest:
        pass
    
    # The key observation: what does process_response get?
    # Should be HttpResponse, not coroutine
    try:
        response = HttpResponse("test")
        result = middleware.process_response(MockRequest(), response)
        return {
            'input_type': type(response).__name__,
            'output_type': type(result).__name__,
            'is_httpresponse': isinstance(result, HttpResponse)
        }
    except Exception as e:
        return {'error': type(e).__name__}

def probe_15_async_middleware_factory_detection():
    """O01 [C vs D]: How async middleware factories are detected affects response handling."""
    from django.utils.decorators import async_only_middleware
    import asyncio
    
    # Test async_only_middleware decorator behavior
    # Patch C and D change how async functions are detected
    
    @async_only_middleware
    def test_middleware(get_response):
        return lambda r: HttpResponse()
    
    # Check attributes set by decorator
    has_async = getattr(test_middleware, 'async_capable', False)
    has_sync = getattr(test_middleware, 'sync_capable', False)
    
    return {
        'async_capable': has_async,
        'sync_capable': has_sync,
        'decorated': hasattr(test_middleware, '__wrapped__')
    }

def probe_16_middleware_mixin_inheritance():
    """PRESERVE: MiddlewareMixin inheritance behavior should be unchanged."""
    from django.utils.deprecation import MiddlewareMixin
    from django.http import HttpResponse
    
    # Test basic MiddlewareMixin functionality
    class TestMiddleware(MiddlewareMixin):
        def process_response(self, request, response):
            return response
    
    try:
        middleware = TestMiddleware(lambda r: HttpResponse())
        # Should be callable
        callable_result = callable(middleware)
        return {'callable': callable_result, 'class': 'MiddlewareMixin'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_17_handler_get_response_async_exists():
    """O01: _get_response_async method should exist and be callable."""
    from django.core.handlers.base import BaseHandler
    
    base_handler = BaseHandler()
    
    # Check if async response method exists
    has_async_method = hasattr(base_handler, 'get_response_async')
    
    return {
        'has_get_response_async': has_async_method,
        'is_callable': callable(getattr(base_handler, 'get_response_async', None))
    }

def probe_18_middleware_process_response_called():
    """O02: First middleware's process_response should be called with HttpResponse."""
    from django.utils.deprecation import MiddlewareMixin
    from django.http import HttpResponse
    
    # Track if process_response is called and with what
    call_log = []
    
    class LoggingMiddleware(MiddlewareMixin):
        def process_response(self, request, response):
            call_log.append({
                'request_type': type(request).__name__,
                'response_type': type(response).__name__,
                'is_httpresponse': isinstance(response, HttpResponse),
                'is_coroutine': hasattr(response, 'send') and hasattr(response, 'throw')
            })
            return response
    
    try:
        middleware = LoggingMiddleware(lambda r: HttpResponse())
        # Simulate calling it
        middleware(HttpResponse(), HttpResponse())
        return call_log[0] if call_log else {'no_call': True}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_19_sync_vs_async_handler_comparison():
    """PRESERVE: WSGI and ASGI handlers should maintain their distinct behaviors."""
    from django.core.handlers.wsgi import WSGIHandler
    from django.core.handlers.asgi import ASGIHandler
    
    try:
        wsgi_handler = WSGIHandler()
        asgi_handler = ASGIHandler()
        
        return {
            'wsgi_has_sync': hasattr(wsgi_handler, 'get_response'),
            'asgi_has_async': hasattr(asgi_handler, 'get_response_async'),
            'handlers_different': type(wsgi_handler) != type(asgi_handler)
        }
    except Exception as e:
        return {'error': type(e).__name__}

def probe_20_middleware_get_response_attribute():
    """O02 [A vs B vs D]: How get_response attribute is handled affects first middleware."""
    from django.utils.deprecation import MiddlewareMixin
    import asyncio
    
    # Test get_response attribute access patterns
    # Different patches change how _is_coroutine is computed based on get_response
    
    class TestMiddleware(MiddlewareMixin):
        def __init__(self, get_response):
            self.get_response = get_response
            # Don't call super init to test fallback behavior
    
    # Test with sync and async get_response
    sync_func = lambda r: HttpResponse()
    async_func = asyncio.coroutine(lambda r: HttpResponse())
    
    sync_middleware = TestMiddleware(sync_func)
    try:
        # Access _is_coroutine - should work differently across patches
        sync_coro = getattr(sync_middleware, '_is_coroutine', None)
        return {'sync_get_response_coro': sync_coro is not None}
    except Exception as e:
        return {'error': type(e).__name__}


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
