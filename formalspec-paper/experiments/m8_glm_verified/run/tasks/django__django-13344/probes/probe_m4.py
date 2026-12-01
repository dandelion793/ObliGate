import asyncio


def _ensure_django():
    import django
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='probe-secret-key',
            DATABASES={},
            INSTALLED_APPS=[],
            ROOT_URLCONF='__none__',
            MIDDLEWARE=[],
        )
        django.setup()


def probe_01_convert_async_func_wrapper_type():
    """O06: convert_exception_to_response detects async coroutine functions and creates async wrapper."""
    _ensure_django()
    from django.core.handlers.exception import convert_exception_to_response

    async def async_handler(request):
        return "result"

    wrapper = convert_exception_to_response(async_handler)
    return asyncio.iscoroutinefunction(wrapper)


def probe_02_convert_sync_func_wrapper_type():
    """O06: convert_exception_to_response detects sync functions and creates sync wrapper."""
    _ensure_django()
    from django.core.handlers.exception import convert_exception_to_response

    def sync_handler(request):
        return "result"

    wrapper = convert_exception_to_response(sync_handler)
    return asyncio.iscoroutinefunction(wrapper)


def probe_03_convert_async_middleware_wrapper_type():
    """O01: convert_exception_to_response wraps async-capable MiddlewareMixin — wrapper is async when middleware_is_async=True."""
    _ensure_django()
    from django.core.handlers.exception import convert_exception_to_response
    from django.utils.deprecation import MiddlewareMixin
    from django.http import HttpResponse

    async def async_get_response(request):
        return HttpResponse("ok")

    mw = MiddlewareMixin(async_get_response)
    wrapper = convert_exception_to_response(mw)
    return asyncio.iscoroutinefunction(wrapper)


def probe_04_convert_sync_middleware_wrapper_type():
    """PRESERVE: convert_exception_to_response wraps sync-mode MiddlewareMixin as sync wrapper."""
    _ensure_django()
    from django.core.handlers.exception import convert_exception_to_response
    from django.utils.deprecation import MiddlewareMixin
    from django.http import HttpResponse

    def sync_get_response(request):
        return HttpResponse("ok")

    mw = MiddlewareMixin(sync_get_response)
    wrapper = convert_exception_to_response(mw)
    return asyncio.iscoroutinefunction(wrapper)


def probe_05_asgi_two_mw_first_response_type():
    """O02: Under ASGI with two middlewares, the first (outermost) middleware's process_response receives HttpResponse not coroutine."""
    _ensure_django()
    from django.utils.deprecation import MiddlewareMixin
    from django.http import HttpResponse
    from django.core.handlers.exception import convert_exception_to_response
    from django.core.handlers.base import BaseHandler

    observed = {}

    class FirstMiddleware(MiddlewareMixin):
        def process_response(self, request, response):
            observed['first_type'] = type(response).__name__
            observed['first_is_coroutine'] = asyncio.iscoroutine(response)
            return response

    class SecondMiddleware(MiddlewareMixin):
        def process_response(self, request, response):
            observed['second_type'] = type(response).__name__
            observed['second_is_coroutine'] = asyncio.iscoroutine(response)
            return response

    async def inner_get_response(request):
        return HttpResponse("OK")

    handler = convert_exception_to_response(inner_get_response)
    handler_is_async = True
    bh = BaseHandler()

    middleware_is_async = True
    handler = bh.adapt_method_mode(middleware_is_async, handler, handler_is_async)
    mw2 = SecondMiddleware(handler)
    handler = convert_exception_to_response(mw2)
    handler_is_async = middleware_is_async

    middleware_is_async = True
    handler = bh.adapt_method_mode(middleware_is_async, handler, handler_is_async)
    mw1 = FirstMiddleware(handler)
    handler = convert_exception_to_response(mw1)
    handler_is_async = middleware_is_async

    handler = bh.adapt_method_mode(True, handler, handler_is_async)

    async def run():
        request = type('FakeRequest', (), {})()
        await handler(request)
        return (observed.get('first_type'), observed.get('first_is_coroutine'))

    return asyncio.run(run())


def probe_06_asgi_three_mw_response_types():
    """O03: Under ASGI with three middlewares, all process_response methods receive HttpResponse."""
    _ensure_django()
    from django.utils.deprecation import MiddlewareMixin
    from django.http import HttpResponse
    from django.core.handlers.exception import convert_exception_to_response
    from django.core.handlers.base import BaseHandler

    observed = {}

    class FirstMiddleware(MiddlewareMixin):
        def process_response(self, request, response):
            observed['first_type'] = type(response).__name__
            return response

    class SecondMiddleware(MiddlewareMixin):
        def process_response(self, request, response):
            observed['second_type'] = type(response).__name__
            return response

    class ThirdMiddleware(MiddlewareMixin):
        def process_response(self, request, response):
            observed['third_type'] = type(response).__name__
            return response

    async def inner_get_response(request):
        return HttpResponse("OK")

    handler = convert_exception_to_response(inner_get_response)
    handler_is_async = True
    bh = BaseHandler()

    for MW_cls in [ThirdMiddleware, SecondMiddleware, FirstMiddleware]:
        middleware_is_async = True
        handler = bh.adapt_method_mode(middleware_is_async, handler, handler_is_async)
        mw = MW_cls(handler)
        handler = convert_exception_to_response(mw)
        handler_is_async = middleware_is_async

    handler = bh.adapt_method_mode(True, handler, handler_is_async)

    async def run():
        request = type('FakeRequest', (), {})()
        await handler(request)
        return dict(observed)

    return asyncio.run(run())


def probe_07_handler_is_async_after_convert():
    """O04: After convert_exception_to_response wraps an async-capable MiddlewareMixin, actual async state of handler."""
    _ensure_django()
    from django.utils.deprecation import MiddlewareMixin
    from django.http import HttpResponse
    from django.core.handlers.exception import convert_exception_to_response

    async def async_get_response(request):
        return HttpResponse("ok")

    handler = convert_exception_to_response(async_get_response)
    mw = MiddlewareMixin(handler)
    new_handler = convert_exception_to_response(mw)
    actual_is_async = asyncio.iscoroutinefunction(new_handler)
    return actual_is_async


def probe_08_wsgi_two_mw_response_types():
    """O05: Under WSGI with two middlewares, all process_response methods receive HttpResponse."""
    _ensure_django()
    from django.utils.deprecation import MiddlewareMixin
    from django.http import HttpResponse
    from django.core.handlers.exception import convert_exception_to_response
    from django.core.handlers.base import BaseHandler

    observed = {}

    class FirstMiddleware(MiddlewareMixin):
        def process_response(self, request, response):
            observed['first_type'] = type(response).__name__
            return response

    class SecondMiddleware(MiddlewareMixin):
        def process_response(self, request, response):
            observed['second_type'] = type(response).__name__
            return response

    def inner_get_response(request):
        return HttpResponse("OK")

    handler = convert_exception_to_response(inner_get_response)
    handler_is_async = False
    bh = BaseHandler()

    middleware_is_async = False
    handler = bh.adapt_method_mode(middleware_is_async, handler, handler_is_async)
    mw2 = SecondMiddleware(handler)
    handler = convert_exception_to_response(mw2)
    handler_is_async = middleware_is_async

    middleware_is_async = False
    handler = bh.adapt_method_mode(middleware_is_async, handler, handler_is_async)
    mw1 = FirstMiddleware(handler)
    handler = convert_exception_to_response(mw1)
    handler_is_async = middleware_is_async

    handler = bh.adapt_method_mode(False, handler, handler_is_async)

    request = type('FakeRequest', (), {})()
    handler(request)
    return dict(observed)


def probe_09_acall_awaits_get_response():
    """O07: MiddlewareMixin.__acall__ awaits self.get_response before passing result to process_response."""
    _ensure_django()
    from django.utils.deprecation import MiddlewareMixin
    from django.http import HttpResponse

    observed = {}

    class TestMiddleware(MiddlewareMixin):
        def process_response(self, request, response):
            observed['response_type'] = type(response).__name__
            observed['is_coroutine'] = asyncio.iscoroutine(response)
            return response

    async def async_get_response(request):
        return HttpResponse("OK")

    mw = TestMiddleware(async_get_response)

    async def run():
        request = type('FakeRequest', (), {})()
        await mw(request)
        return (observed.get('response_type'), observed.get('is_coroutine'))

    return asyncio.run(run())


def probe_10_asgi_process_response_order():
    """O03: Under ASGI, process_response is called in correct order (inner first, outer last)."""
    _ensure_django()
    from django.utils.deprecation import MiddlewareMixin
    from django.http import HttpResponse
    from django.core.handlers.exception import convert_exception_to_response
    from django.core.handlers.base import BaseHandler

    observed = []

    class FirstMiddleware(MiddlewareMixin):
        def process_response(self, request, response):
            observed.append('first')
            return response

    class SecondMiddleware(MiddlewareMixin):
        def process_response(self, request, response):
            observed.append('second')
            return response

    async def inner_get_response(request):
        return HttpResponse("OK")

    handler = convert_exception_to_response(inner_get_response)
    handler_is_async = True
    bh = BaseHandler()

    middleware_is_async = True
    handler = bh.adapt_method_mode(middleware_is_async, handler, handler_is_async)
    mw2 = SecondMiddleware(handler)
    handler = convert_exception_to_response(mw2)
    handler_is_async = middleware_is_async

    middleware_is_async = True
    handler = bh.adapt_method_mode(middleware_is_async, handler, handler_is_async)
    mw1 = FirstMiddleware(handler)
    handler = convert_exception_to_response(mw1)
    handler_is_async = middleware_is_async

    handler = bh.adapt_method_mode(True, handler, handler_is_async)

    async def run():
        request = type('FakeRequest', (), {})()
        await handler(request)
        return list(observed)

    return asyncio.run(run())


def probe_11_wsgi_chain_result_type():
    """PRESERVE: WSGI middleware chain returns HttpResponse."""
    _ensure_django()
    from django.utils.deprecation import MiddlewareMixin
    from django.http import HttpResponse
    from django.core.handlers.exception import convert_exception_to_response
    from django.core.handlers.base import BaseHandler

    class SimpleMiddleware(MiddlewareMixin):
        def process_response(self, request, response):
            return response

    def inner_get_response(request):
        return HttpResponse("OK")

    handler = convert_exception_to_response(inner_get_response)
    handler_is_async = False
    bh = BaseHandler()
    middleware_is_async = False
    handler = bh.adapt_method_mode(middleware_is_async, handler, handler_is_async)
    mw = SimpleMiddleware(handler)
    handler = convert_exception_to_response(mw)
    handler_is_async = middleware_is_async
    handler = bh.adapt_method_mode(False, handler, handler_is_async)

    request = type('FakeRequest', (), {})()
    result = handler(request)
    return type(result).__name__


def probe_12_convert_sync_wrapper_call_result():
    """PRESERVE: convert_exception_to_response sync wrapper calls get_response synchronously and returns result."""
    _ensure_django()
    from django.core.handlers.exception import convert_exception_to_response
    from django.http import HttpResponse

    def sync_get_response(request):
        return HttpResponse("sync_result")

    wrapper = convert_exception_to_response(sync_get_response)
    request = type('FakeRequest', (), {})()
    result = wrapper(request)
    return type(result).__name__


def probe_13_convert_async_wrapper_call_result():
    """PRESERVE: convert_exception_to_response async wrapper awaits get_response and returns result."""
    _ensure_django()
    from django.core.handlers.exception import convert_exception_to_response
    from django.http import HttpResponse

    async def async_get_response(request):
        return HttpResponse("async_result")

    wrapper = convert_exception_to_response(async_get_response)

    async def run():
        request = type('FakeRequest', (), {})()
        result = await wrapper(request)
        return type(result).__name__

    return asyncio.run(run())


def probe_14_adapt_method_mode_correct_vs_incorrect():
    """O04: adapt_method_mode behavior differs when handler_is_async matches actual state vs when it does not."""
    _ensure_django()
    from django.core.handlers.base import BaseHandler
    from django.core.handlers.exception import convert_exception_to_response
    from django.utils.deprecation import MiddlewareMixin
    from django.http import HttpResponse

    async def async_get_response(request):
        return HttpResponse("ok")

    handler = convert_exception_to_response(async_get_response)
    mw = MiddlewareMixin(handler)
    new_handler = convert_exception_to_response(mw)
    actual_is_async = asyncio.iscoroutinefunction(new_handler)

    bh = BaseHandler()
    adapted_with_actual = bh.adapt_method_mode(True, new_handler, actual_is_async)
    adapted_with_true = bh.adapt_method_mode(True, new_handler, True)

    return {
        'actual_is_async': actual_is_async,
        'adapted_with_actual_is_async': asyncio.iscoroutinefunction(adapted_with_actual),
        'adapted_with_forced_true': asyncio.iscoroutinefunction(adapted_with_true),
    }


def probe_15_asgi_single_mw_response_type():
    """O02: Single middleware under ASGI receives HttpResponse in process_response (edge case — no inner middleware)."""
    _ensure_django()
    from django.utils.deprecation import MiddlewareMixin
    from django.http import HttpResponse
    from django.core.handlers.exception import convert_exception_to_response
    from django.core.handlers.base import BaseHandler

    observed = {}

    class SingleMiddleware(MiddlewareMixin):
        def process_response(self, request, response):
            observed['response_type'] = type(response).__name__
            observed['is_coroutine'] = asyncio.iscoroutine(response)
            return response

    async def inner_get_response(request):
        return HttpResponse("OK")

    handler = convert_exception_to_response(inner_get_response)
    handler_is_async = True
    bh = BaseHandler()
    middleware_is_async = True
    handler = bh.adapt_method_mode(middleware_is_async, handler, handler_is_async)
    mw = SingleMiddleware(handler)
    handler = convert_exception_to_response(mw)
    handler_is_async = middleware_is_async
    handler = bh.adapt_method_mode(True, handler, handler_is_async)

    async def run():
        request = type('FakeRequest', (), {})()
        await handler(request)
        return (observed.get('response_type'), observed.get('is_coroutine'))

    return asyncio.run(run())


def probe_16_final_handler_type_after_chain():
    """O04: Final handler type after building ASGI middleware chain reflects correct async state."""
    _ensure_django()
    from django.utils.deprecation import MiddlewareMixin
    from django.http import HttpResponse
    from django.core.handlers.exception import convert_exception_to_response
    from django.core.handlers.base import BaseHandler

    class SimpleMiddleware(MiddlewareMixin):
        def process_response(self, request, response):
            return response

    async def inner_get_response(request):
        return HttpResponse("OK")

    handler = convert_exception_to_response(inner_get_response)
    handler_is_async = True
    bh = BaseHandler()

    middleware_is_async = True
    handler = bh.adapt_method_mode(middleware_is_async, handler, handler_is_async)
    mw2 = SimpleMiddleware(handler)
    handler = convert_exception_to_response(mw2)
    handler_is_async = middleware_is_async

    middleware_is_async = True
    handler = bh.adapt_method_mode(middleware_is_async, handler, handler_is_async)
    mw1 = SimpleMiddleware(handler)
    handler = convert_exception_to_response(mw1)
    handler_is_async = middleware_is_async

    handler = bh.adapt_method_mode(True, handler, handler_is_async)
    return asyncio.iscoroutinefunction(handler)


def probe_17_middleware_sync_call_preserved():
    """PRESERVE: MiddlewareMixin.__call__ with sync get_response calls process_response with HttpResponse."""
    _ensure_django()
    from django.utils.deprecation import MiddlewareMixin
    from django.http import HttpResponse

    observed = {}

    class TestMiddleware(MiddlewareMixin):
        def process_response(self, request, response):
            observed['response_type'] = type(response).__name__
            return response

    def sync_get_response(request):
        return HttpResponse("OK")

    mw = TestMiddleware(sync_get_response)
    request = type('FakeRequest', (), {})()
    result = mw(request)
    return (observed.get('response_type'), type(result).__name__)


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
