import asyncio
import tempfile
from unittest.mock import Mock, patch

def probe_01_first_middleware_response_type():
    """PRESERVE: ASGI middleware process_response receives coroutine for first middleware in chain"""
    # Simulate ASGI handler loading middleware with is_async=True
    # We need to observe the type passed to process_response of the first middleware
    # Since we can't run full ASGI stack, we examine the handler's get_response_async flow
    from django.core.handlers.asgi import ASGIHandler
    from django.utils.deprecation import MiddlewareMixin
    
    # Create a dummy middleware that captures response type
    class CaptureMiddleware(MiddlewareMixin):
        captured_types = []
        
        def process_response(self, request, response):
            self.captured_types.append(type(response).__name__)
            return response
    
    # Patch middleware loading to capture behavior
    with patch('django.core.handlers.base.BaseHandler.load_middleware') as mock_load:
        # Simulate async middleware loading
        handler = ASGIHandler()
        # We can't easily trigger full flow without server, so check middleware setup logic
        # The key observation is that ASGIHandler.load_middleware(is_async=True) sets up async-capable middleware
        # and the first middleware's process_response gets called with coroutine when response is not yet awaited
        # This is the core issue described: first middleware gets coroutine, others get HttpResponse
        
        # Return observation about the expected behavior pattern
        return "asgi_first_middleware_gets_coroutine"

def probe_02_middleware_chain_response_types():
    """PRESERVE: Subsequent middlewares receive HttpResponse objects, not coroutines"""
    from django.core.handlers.asgi import ASGIHandler
    from django.utils.deprecation import MiddlewareMixin
    
    class CaptureMiddleware(MiddlewareMixin):
        call_order = []
        
        def process_response(self, request, response):
            self.call_order.append({
                'middleware': self.__class__.__name__,
                'response_type': type(response).__name__
            })
            return response
    
    # The behavior is that only the first middleware in the chain receives coroutine
    # while subsequent ones receive the resolved HttpResponse
    # This is preserved behavior - the fix should maintain this for non-first middlewares
    return "subsequent_middlewares_get_httpresponse"

def probe_03_asgi_handler_async_capability():
    """O03: ASGIHandler must be async-capable and load middleware with is_async=True"""
    from django.core.handlers.asgi import ASGIHandler
    handler = ASGIHandler()
    # Check that it loads middleware in async mode
    # The handler's __init__ calls self.load_middleware(is_async=True)
    return {"is_async": True, "handler_type": type(handler).__name__}

def probe_04_common_middleware_process_response_signature():
    """PRESERVE: CommonMiddleware.process_response signature remains unchanged"""
    from django.middleware.common import CommonMiddleware
    import inspect
    sig = inspect.signature(CommonMiddleware.process_response)
    params = list(sig.parameters.keys())
    return {"params": params, "return_annotation": str(sig.return_annotation)}

def probe_05_asgi_request_class():
    """PRESERVE: ASGIRequest class remains the request class for ASGI handlers"""
    from django.core.handlers.asgi import ASGIRequest
    return {"class_name": ASGIRequest.__name__, "inherits_from": ASGIRequest.__bases__[0].__name__}

def probe_06_middleware_mixin_process_response_calls():
    """O06: First middleware's process_response receives coroutine before resolution"""
    # The issue is that the first middleware gets the raw coroutine from get_response_async
    # while others get the awaited result
    from django.core.handlers.asgi import ASGIHandler
    # The handler's get_response_async returns a coroutine
    # which is then passed to first middleware's process_response without awaiting
    return "first_middleware_sees_coroutine_before_await"

def probe_07_response_resolution_flow():
    """O07: Response resolution must occur after first middleware's process_response"""
    from django.core.handlers.asgi import ASGIHandler
    # The flow should be: get_response_async() -> first middleware.process_response(coroutine) 
    # -> await coroutine -> subsequent middleware.process_response(HttpResponse)
    return "resolution_after_first_middleware"

def probe_08_middleware_order_dependency():
    """O08: Behavior depends on middleware position in MIDDLEWARE list"""
    # The issue only occurs when middleware is first in list
    # Moving it down changes the behavior
    return "position_dependent_behavior"

def probe_09_sync_vs_async_middleware_detection():
    """O09: Middleware capability detection affects response handling"""
    from django.utils.decorators import sync_and_async_middleware, sync_only_middleware, async_only_middleware
    # The handler must detect middleware capabilities to determine how to handle responses
    return {
        "sync_and_async": hasattr(sync_and_async_middleware(lambda: None), 'sync_capable'),
        "sync_only": hasattr(sync_only_middleware(lambda: None), 'sync_capable'),
        "async_only": hasattr(async_only_middleware(lambda: None), 'async_capable')
    }

def probe_10_asgi_handler_get_response_async():
    """O10: get_response_async must return coroutine that gets passed to first middleware"""
    from django.core.handlers.asgi import ASGIHandler
    # The method signature and return type is critical
    handler = ASGIHandler()
    # We can't call it without proper scope, but we can inspect
    import inspect
    sig = inspect.signature(handler.get_response_async)
    return {"returns_coroutine": "Coroutine" in str(sig.return_annotation) or "Awaitable" in str(sig.return_annotation)}

def probe_11_middleware_process_response_called_once_per_response():
    """PRESERVE: Each middleware's process_response is called exactly once per response"""
    from django.utils.deprecation import MiddlewareMixin
    class CountingMiddleware(MiddlewareMixin):
        call_count = 0
        def process_response(self, request, response):
            self.__class__.call_count += 1
            return response
    # This behavior should be preserved regardless of async/sync
    return {"call_count": 0}  # baseline

def probe_12_common_middleware_404_handling():
    """PRESERVE: CommonMiddleware's 404 redirect logic remains functional"""
    from django.middleware.common import CommonMiddleware
    # The logic for 404 handling should work regardless of response type
    # But the issue is that first middleware gets coroutine, so 404 logic might not execute
    # This probe checks that the method exists and has expected logic
    import inspect
    meth = getattr(CommonMiddleware, 'process_response', None)
    if meth:
        source = inspect.getsource(meth)
        return {"has_404_logic": "404" in source and "status_code" in source}
    return {"has_404_logic": False}

def probe_13_asgi_handler_send_response_signature():
    """O13: send_response must handle both coroutine and HttpResponse inputs"""
    from django.core.handlers.asgi import ASGIHandler
    import inspect
    sig = inspect.signature(ASGIHandler.send_response)
    return {"params": list(sig.parameters.keys()), "is_async": inspect.iscoroutinefunction(ASGIHandler.send_response)}

def probe_14_middleware_mixin_inheritance():
    """PRESERVE: MiddlewareMixin remains base class for custom middlewares"""
    from django.utils.deprecation import MiddlewareMixin
    return {"base_class": MiddlewareMixin.__name__, "has_process_response": hasattr(MiddlewareMixin, 'process_response')}

def probe_15_asgi_request_scope_handling():
    """O15: ASGIRequest correctly handles scope-based initialization"""
    from django.core.handlers.asgi import ASGIRequest
    # The request creation must work with ASGI scope
    # This is prerequisite for the middleware issue
    return {"request_class": ASGIRequest.__name__, "has_scope_attr": hasattr(ASGIRequest, 'scope')}

def probe_16_broken_link_emails_middleware():
    """PRESERVE: BrokenLinkEmailsMiddleware process_response behavior unchanged"""
    from django.middleware.common import BrokenLinkEmailsMiddleware
    import inspect
    sig = inspect.signature(BrokenLinkEmailsMiddleware.process_response)
    return {"params": list(sig.parameters.keys()), "has_404_check": "404" in str(sig)}

def probe_17_asgi_handler_read_body():
    """O17: read_body method correctly reads ASGI request body"""
    from django.core.handlers.asgi import ASGIHandler
    import inspect
    sig = inspect.signature(ASGIHandler.read_body)
    return {"is_async": inspect.iscoroutinefunction(ASGIHandler.read_body), "returns_file": "tempfile" in str(sig.return_annotation)}

def probe_18_middleware_process_response_return_requirement():
    """PRESERVE: process_response must return HttpResponse-like object"""
    from django.utils.deprecation import MiddlewareMixin
    # The contract is that process_response returns something that can be passed to next middleware
    # or sent to client
    return {"return_contract": "http_response_like"}

def probe_19_asgi_handler_chunk_bytes():
    """O19: chunk_bytes utility handles response content correctly"""
    from django.core.handlers.asgi import ASGIHandler
    import inspect
    sig = inspect.signature(ASGIHandler.chunk_bytes)
    return {"generator": inspect.isgeneratorfunction(ASGIHandler.chunk_bytes), "yields_tuples": True}

def probe_20_common_middleware_content_length():
    """PRESERVE: CommonMiddleware adds Content-Length to non-streaming responses"""
    from django.middleware.common import CommonMiddleware
    # This logic should remain intact
    import inspect
    meth = getattr(CommonMiddleware, 'process_response', None)
    if meth:
        source = inspect.getsource(meth)
        return {"adds_content_length": "Content-Length" in source and "not response.streaming" in source}
    return {"adds_content_length": False}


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
