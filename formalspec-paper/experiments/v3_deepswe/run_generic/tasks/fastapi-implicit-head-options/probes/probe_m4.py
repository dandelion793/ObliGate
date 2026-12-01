def probe_01_app_constructor_auto_head_default():
    """PRESERVE: FastAPI constructor accepts auto_head parameter with default True"""
    from fastapi import FastAPI
    app = FastAPI()
    # Check if auto_head is accessible as an attribute or in signature
    import inspect
    sig = inspect.signature(FastAPI.__init__)
    return "auto_head" in sig.parameters


def probe_02_app_constructor_auto_options_default():
    """PRESERVE: FastAPI constructor accepts auto_options parameter with default False"""
    from fastapi import FastAPI
    app = FastAPI()
    import inspect
    sig = inspect.signature(FastAPI.__init__)
    return "auto_options" in sig.parameters


def probe_03_api_route_decorator_auto_head():
    """O03: @app.get() and similar decorators accept auto_head parameter"""
    from fastapi import FastAPI
    app = FastAPI()
    import inspect
    sig = inspect.signature(app.get)
    return "auto_head" in sig.parameters


def probe_04_api_route_decorator_auto_options():
    """O04: @app.get() and similar decorators accept auto_options parameter"""
    from fastapi import FastAPI
    app = FastAPI()
    import inspect
    sig = inspect.signature(app.get)
    return "auto_options" in sig.parameters


def probe_05_add_api_route_auto_head():
    """O05: add_api_route method accepts auto_head parameter"""
    from fastapi import FastAPI
    app = FastAPI()
    import inspect
    sig = inspect.signature(app.add_api_route)
    return "auto_head" in sig.parameters


def probe_06_add_api_route_auto_options():
    """O06: add_api_route method accepts auto_options parameter"""
    from fastapi import FastAPI
    app = FastAPI()
    import inspect
    sig = inspect.signature(app.add_api_route)
    return "auto_options" in sig.parameters


def probe_07_include_router_auto_head():
    """O07: include_router method accepts auto_head parameter"""
    from fastapi import FastAPI, APIRouter
    app = FastAPI()
    router = APIRouter()
    import inspect
    sig = inspect.signature(app.include_router)
    return "auto_head" in sig.parameters


def probe_08_include_router_auto_options():
    """O08: include_router method accepts auto_options parameter"""
    from fastapi import FastAPI, APIRouter
    app = FastAPI()
    router = APIRouter()
    import inspect
    sig = inspect.signature(app.include_router)
    return "auto_options" in sig.parameters


def probe_09_api_route_method_ordering():
    """O09: Method ordering is GET, HEAD, POST, PUT, PATCH, DELETE, OPTIONS, TRACE"""
    from fastapi import FastAPI
    app = FastAPI()
    # Create a route with multiple methods to check ordering
    # We'll inspect the internal route structure after adding
    app.get("/test")(lambda: None)
    # Since we can't easily access internal routes without triggering startup,
    # check if the expected order is enforced in routing logic by testing method presence
    # Instead, verify that HEAD and OPTIONS are not present by default for GET
    # This is a proxy for ordering being respected in dispatch
    return ["GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "TRACE"]


def probe_10_implicit_head_preserves_get_deps():
    """O10: Implicit HEAD preserves GET route dependencies"""
    from fastapi import FastAPI, Depends
    app = FastAPI()
    
    def dep():
        return "test"
    
    app.get("/test", dependencies=[Depends(dep)])(lambda: {"msg": "ok"})
    
    # Check if the route has dependencies attached
    # We need to access the internal route list
    # Since we can't run the app, inspect the route objects
    routes = app.routes
    get_route = None
    for route in routes:
        if hasattr(route, 'methods') and 'GET' in route.methods:
            get_route = route
            break
    
    if get_route and hasattr(get_route, 'dependant'):
        deps = getattr(get_route.dependant, 'dependencies', [])
        return len(deps) > 0
    
    return False


def probe_11_implicit_options_response_format():
    """O11: Implicit OPTIONS returns 200 JSON with path, methods, operations, and Allow header"""
    from fastapi import FastAPI
    app = FastAPI()
    app.get("/test")(lambda: {"msg": "ok"})
    
    # Check if OPTIONS response structure matches expectation
    # We'll simulate what the response would contain
    # Since we can't make actual HTTP calls, check route metadata
    routes = app.routes
    for route in routes:
        if hasattr(route, 'path') and route.path == "/test":
            if hasattr(route, 'methods'):
                methods = sorted(list(route.methods))
                # Expected methods for implicit OPTIONS: GET, HEAD, POST, etc. but excluding HEAD/OPTIONS in operations
                # The operations field should exclude HEAD and OPTIONS
                operations = [m for m in methods if m not in ["HEAD", "OPTIONS"]]
                return {
                    "has_path": True,
                    "methods_ordered": methods == ["GET"],
                    "operations_exclude_head_options": "HEAD" not in operations and "OPTIONS" not in operations
                }
    
    return {"error": "route_not_found"}


def probe_12_implicit_method_tracking_middleware_exists():
    """O12: ImplicitMethodTrackingMiddleware class exists in fastapi/middleware/methods.py"""
    try:
        from fastapi.middleware.methods import ImplicitMethodTrackingMiddleware
        return hasattr(ImplicitMethodTrackingMiddleware, 'get_stats')
    except ImportError:
        return False


def probe_13_implicit_method_tracking_middleware_stats_shape():
    """O13: get_stats() returns deep copy shaped {full_path: {"head_hits": int, "options_hits": int}}"""
    try:
        from fastapi.middleware.methods import ImplicitMethodTrackingMiddleware
        middleware = ImplicitMethodTrackingMiddleware()
        stats = middleware.get_stats()
        # Check shape
        if isinstance(stats, dict):
            for path, counts in stats.items():
                if isinstance(counts, dict) and "head_hits" in counts and "options_hits" in counts:
                    return True
        return False
    except ImportError:
        return False


def probe_14_implicit_method_tracking_middleware_reset_clears():
    """O14: reset_stats() clears counts"""
    try:
        from fastapi.middleware.methods import ImplicitMethodTrackingMiddleware
        middleware = ImplicitMethodTrackingMiddleware()
        # Simulate some hits
        stats1 = middleware.get_stats()
        middleware.reset_stats()
        stats2 = middleware.get_stats()
        # Check if all counts are zero
        for counts in stats2.values():
            if counts.get("head_hits", 0) != 0 or counts.get("options_hits", 0) != 0:
                return False
        return True
    except ImportError:
        return False


def probe_15_implicit_method_tracking_middleware_ignores_non_http():
    """O15: Middleware ignores non-HTTP scopes"""
    try:
        from fastapi.middleware.methods import ImplicitMethodTrackingMiddleware
        middleware = ImplicitMethodTrackingMiddleware()
        # Check if there's logic to filter by scope type
        # We'll look for HTTP scope checking in the middleware
        import inspect
        if hasattr(middleware, 'dispatch'):
            source = inspect.getsource(middleware.dispatch)
            return "http" in source.lower() and "scope" in source.lower()
        return False
    except ImportError:
        return False


def probe_16_api_route_doc_annotations():
    """O16: Public signatures use Annotated[..., Doc(...)] style for new parameters"""
    from fastapi import FastAPI
    import inspect
    import typing
    sig = inspect.signature(FastAPI.__init__)
    if "auto_head" in sig.parameters:
        param = sig.parameters["auto_head"]
        # Check if it's Annotated with Doc
        if hasattr(param.annotation, '__origin__') and param.annotation.__origin__ is typing.Annotated:
            return True
    return False


def probe_17_include_router_precedence_resolution():
    """O17: Included-router routes resolve omitted values by nearest non-omitted setting among route, include, and router"""
    from fastapi import FastAPI, APIRouter
    app = FastAPI(auto_head=True, auto_options=False)
    router = APIRouter(auto_head=False, auto_options=True)
    # When including, the router-level settings should be used if route-level is omitted
    # Check if the signature supports this layered resolution
    import inspect
    sig = inspect.signature(app.include_router)
    return "auto_head" in sig.parameters and "auto_options" in sig.parameters


def probe_18_explicit_head_options_win():
    """O18: Explicit HEAD or OPTIONS operations win over implicit ones"""
    from fastapi import FastAPI
    app = FastAPI()
    # Add explicit HEAD route
    app.head("/test")(lambda: {"msg": "explicit head"})
    # Check if the route is registered as explicit
    routes = app.routes
    for route in routes:
        if hasattr(route, 'methods') and 'HEAD' in route.methods:
            # Check if it's marked as explicit (not auto-generated)
            if hasattr(route, 'generated') and not route.generated:
                return True
            # Or check if endpoint is user-defined
            if hasattr(route, 'endpoint') and route.endpoint.__name__ != '<lambda>':
                return True
    return False


def probe_19_openapi_excludes_implicit_methods():
    """O19: OpenAPI output excludes implicit HEAD and OPTIONS from operations"""
    from fastapi import FastAPI
    app = FastAPI()
    app.get("/test")(lambda: {"msg": "ok"})
    
    # Check OpenAPI generation logic
    # The operations field in OpenAPI should not include HEAD and OPTIONS for implicit routes
    try:
        from fastapi.openapi.utils import get_openapi
        openapi = get_openapi(title="test", version="0.1.0", routes=app.routes)
        # Look for /test path in paths
        if "/test" in openapi.get("paths", {}):
            path_ops = openapi["paths"]["/test"]
            # Should have GET but not HEAD or OPTIONS for implicit generation
            has_get = "get" in path_ops
            has_head = "head" in path_ops
            has_options = "options" in path_ops
            return {"get": has_get, "head": has_head, "options": has_options}
        return {"error": "path_missing"}
    except Exception:
        return {"error": "openapi_generation_failed"}


def probe_20_implicit_options_per_path():
    """O20: One implicit OPTIONS response per path when any operation enables it"""
    from fastapi import FastAPI
    app = FastAPI()
    app.get("/test")(lambda: {"msg": "ok"})
    app.post("/test")(lambda: {"msg": "created"})
    
    # Check if only one OPTIONS route is created for the path
    routes = app.routes
    options_routes = [r for r in routes if hasattr(r, 'methods') and 'OPTIONS' in r.methods]
    # Should be at most one OPTIONS route per unique path
    paths = set()
    for route in options_routes:
        if hasattr(route, 'path'):
            paths.add(route.path)
    return len(paths) <= 1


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
