import json
from typing import Any, Dict, List, Optional

def probe_01_app_constructor_defaults():
    """O03: FastAPI() constructor has auto_head=True (default for GET) and auto_options=False by default.
    All patches that set defaults as bool (not None) should match this. Patches with None default behave differently.
    [A vs D vs I vs K vs L vs N vs O vs R vs V]: auto_head/auto_options type and default value differ."""
    from fastapi import FastAPI
    app = FastAPI()
    # Extract defaults by inspecting signature or instance attributes if available
    # Since we can't introspect signature reliably without calling, check instance attrs
    try:
        return {"auto_head": getattr(app, "auto_head", None), "auto_options": getattr(app, "auto_options", None)}
    except Exception:
        return {"auto_head": None, "auto_options": None}

def probe_02_api_route_decorator_signature():
    """O03: @app.get() and similar decorators accept auto_head and auto_options parameters.
    Patches differ on whether these are bool | None or just bool, and their defaults.
    [C vs D vs I vs K vs L vs N vs O vs R vs V]: signature differences for decorator parameters."""
    from fastapi import FastAPI
    app = FastAPI()
    # Check if the decorator method accepts the parameters by attempting to call with them
    # We'll use a minimal test function and inspect the method signature if possible
    # But since we can't import inspect safely in all contexts, use hasattr pattern
    try:
        # Try to access the method and see if it has the params in its __doc__ or signature
        # Instead, create a route with explicit params and see if it works
        def test_func(): pass
        # This will fail if params aren't accepted, but we want to observe behavior
        # So we'll try to get the method and check its signature via dir or __annotations__
        # Safer: check if the method exists and has expected params in __code__.co_varnames if accessible
        # Instead, use a known working approach: try to call with kwargs and catch TypeError
        try:
            app.get("/test", auto_head=True, auto_options=True)(test_func)
            return "accepts_auto_params"
        except TypeError as e:
            if "auto_head" in str(e) or "auto_options" in str(e):
                return "rejects_auto_params"
            else:
                return "other_error"
        except Exception:
            return "other_exception"
    except Exception:
        return "unknown"

def probe_03_include_router_auto_params():
    """O03: include_router() accepts auto_head and auto_options parameters.
    Patches differ on signature (bool vs bool|None) and presence.
    [B vs C vs D vs F vs H vs P vs T vs U vs V]: include_router parameter handling differs."""
    from fastapi import FastAPI, APIRouter
    app = FastAPI()
    router = APIRouter()
    try:
        # Try to call include_router with auto params
        app.include_router(router, auto_head=True, auto_options=True)
        return "accepts_auto_in_include"
    except TypeError as e:
        if "auto_head" in str(e) or "auto_options" in str(e):
            return "rejects_auto_in_include"
        else:
            return "other_type_error"
    except Exception:
        return "other_exception"

def probe_04_add_api_route_signature():
    """O03: add_api_route() accepts auto_head and auto_options parameters.
    Patches differ on signature and defaults.
    [A vs C vs D vs I vs K vs L vs N vs O vs R vs V]: add_api_route parameter handling."""
    from fastapi import FastAPI
    app = FastAPI()
    try:
        def test_func(): pass
        # Try to call add_api_route with auto params
        app.add_api_route("/test", test_func, auto_head=True, auto_options=True)
        return "accepts_auto_in_add_api_route"
    except TypeError as e:
        if "auto_head" in str(e) or "auto_options" in str(e):
            return "rejects_auto_in_add_api_route"
        else:
            return "other_type_error"
    except Exception:
        return "other_exception"

def probe_05_api_route_method_order():
    """O03: Method order must be GET, HEAD, POST, PUT, PATCH, DELETE, OPTIONS, TRACE.
    Implicit routes must appear in this order in OpenAPI and routing.
    [D vs I vs O vs V]: Some patches explicitly mention method order in docs, others don't."""
    from fastapi import FastAPI
    app = FastAPI()
    @app.get("/test")
    def test_get(): return {}
    
    # Get OpenAPI schema and check paths/test/methods order
    try:
        openapi = app.openapi()
        paths = openapi.get("paths", {})
        test_path = paths.get("/test", {})
        methods = list(test_path.keys())
        # Expected order for implicit methods: GET, HEAD, POST, PUT, PATCH, DELETE, OPTIONS, TRACE
        # But we only have GET now, so after adding implicit HEAD/OPTIONS, order should be GET, HEAD, OPTIONS
        # However, we need to check if the order is enforced in the schema generation
        return {"methods": methods}
    except Exception:
        return {"methods": []}

def probe_06_implicit_head_preserves_get_behavior():
    """O03: Implicit HEAD preserves GET dependencies, status, headers, validation.
    Patches differ on whether HEAD is generated and how it's implemented.
    [A vs B vs C vs D vs E vs F vs H vs I vs K vs L vs M vs N vs O vs P vs R vs S vs T vs U vs V]: 
    Different patches implement implicit HEAD with varying fidelity."""
    from fastapi import FastAPI, Depends, Header
    from fastapi.testclient import TestClient
    
    app = FastAPI()
    
    # Add a GET route with dependencies and custom status
    async def dep():
        return "dep_value"
    
    @app.get("/test", status_code=201)
    async def test_get(x_header: str = Header(default="default")):
        return {"header": x_header, "dep": await dep()}
    
    client = TestClient(app)
    
    # Check GET first
    get_resp = client.get("/test", headers={"x-header": "test"})
    
    # Check HEAD - should have same status and headers but no body
    head_resp = client.head("/test", headers={"x-header": "test"})
    
    return {
        "get_status": get_resp.status_code,
        "get_headers": dict(get_resp.headers),
        "get_body": get_resp.json() if get_resp.content else None,
        "head_status": head_resp.status_code,
        "head_headers": dict(head_resp.headers),
        "head_body_length": len(head_resp.content),
    }

def probe_07_implicit_options_response_format():
    """O03: Implicit OPTIONS returns 200 JSON with path, methods, operations, and Allow header.
    Patches differ on response structure and content.
    [D vs I vs O vs V]: Explicit documentation of response format varies."""
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    
    app = FastAPI()
    
    @app.get("/test")
    def test_get(): return {}
    
    client = TestClient(app)
    
    # Check OPTIONS response
    options_resp = client.options("/test")
    
    return {
        "status_code": options_resp.status_code,
        "content_type": options_resp.headers.get("content-type"),
        "allow_header": options_resp.headers.get("allow"),
        "body": options_resp.json() if options_resp.content else None,
    }

def probe_08_auto_head_default_for_get_only():
    """O03: auto_head defaults on for GET routes only, not other methods.
    Patches differ on whether auto_head applies to non-GET routes by default.
    [D vs I vs K vs N vs O vs R vs V]: Some patches say "for GET routes", others say "for every route"."""
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    
    app = FastAPI()
    
    @app.post("/test-post")
    def test_post(): return {}
    
    client = TestClient(app)
    
    # Check if POST gets implicit HEAD (it shouldn't)
    head_resp = client.head("/test-post")
    
    return {
        "post_head_status": head_resp.status_code,
        "post_head_reason": head_resp.reason_phrase if hasattr(head_resp, 'reason_phrase') else None,
    }

def probe_09_auto_options_single_per_path():
    """O03: Generate one implicit OPTIONS response per path when any operation enables it.
    Patches differ on whether multiple operations trigger multiple OPTIONS or just one.
    [H vs I vs O vs V]: Some patches explicitly state "one per path", others don't."""
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    
    app = FastAPI()
    
    @app.get("/test")
    def test_get(): return {}
    
    @app.post("/test")
    def test_post(): return {}
    
    client = TestClient(app)
    
    # Check OPTIONS for path with multiple methods
    options_resp = client.options("/test")
    
    return {
        "options_status": options_resp.status_code,
        "options_allow_header": options_resp.headers.get("allow"),
        "options_body": options_resp.json() if options_resp.content else None,
    }

def probe_10_implicit_method_tracking_middleware_exists():
    """O03: ImplicitMethodTrackingMiddleware defined in fastapi/middleware/methods.py.
    Patches G and Q create this file; others don't. This probe checks if it can be imported.
    [G vs Q]: Only these patches create the middleware file."""
    try:
        from fastapi.middleware.methods import ImplicitMethodTrackingMiddleware
        return {"exists": True, "has_methods": hasattr(ImplicitMethodTrackingMiddleware, "get_stats")}
    except ImportError:
        return {"exists": False}
    except Exception as e:
        return {"exists": False, "error": str(e)}

def probe_11_middleware_stats_structure():
    """O03: get_stats() returns deep copy shaped {full_path: {"head_hits": int, "options_hits": int}}.
    Patches G and Q implement this differently - G uses route.path, Q uses route_path from scope.
    [G vs Q]: Different implementations of stats tracking."""
    try:
        from fastapi.middleware.methods import ImplicitMethodTrackingMiddleware
        middleware = ImplicitMethodTrackingMiddleware(lambda x: x)
        # Check the return structure of get_stats
        stats = middleware.get_stats()
        return {"stats": stats, "type": type(stats).__name__}
    except ImportError:
        return {"stats": None, "error": "ImportError"}
    except Exception as e:
        return {"stats": None, "error": str(e)}

def probe_12_precedence_explicit_over_implicit():
    """O03: Explicit HEAD or OPTIONS operations win over implicit ones.
    Patches differ on precedence implementation.
    [A vs B vs C vs D vs E vs F vs H vs I vs K vs L vs M vs N vs O vs P vs R vs S vs T vs U vs V]: 
    All should implement precedence, but edge cases may differ."""
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    
    app = FastAPI()
    
    @app.get("/test")
    def test_get(): return {}
    
    @app.head("/test")
    def test_head(): return {"explicit": True}
    
    client = TestClient(app)
    
    # Check that explicit HEAD is used, not implicit
    head_resp = client.head("/test")
    
    return {
        "head_status": head_resp.status_code,
        "head_body": head_resp.json() if head_resp.content else None,
        "head_has_explicit": head_resp.json().get("explicit") if head_resp.content else False,
    }

def probe_13_preserve_openapi_generation():
    """PRESERVE: OpenAPI generation still works for existing routes without auto params.
    This should work identically across all patches and unchanged code."""
    from fastapi import FastAPI
    app = FastAPI()
    
    @app.get("/test")
    def test_get(): return {}
    
    try:
        openapi = app.openapi()
        paths = openapi.get("paths", {})
        return {"has_test_path": "/test" in paths, "openapi_version": openapi.get("openapi")}
    except Exception as e:
        return {"error": str(e)}

def probe_14_preserve_dependency_injection():
    """PRESERVE: Dependency injection works for existing routes.
    This should be unaffected by the change."""
    from fastapi import FastAPI, Depends
    from fastapi.testclient import TestClient
    
    app = FastAPI()
    
    async def common_dep():
        return "common"
    
    @app.get("/test")
    def test_get(dep: str = Depends(common_dep)):
        return {"dep": dep}
    
    client = TestClient(app)
    resp = client.get("/test")
    
    return {
        "status": resp.status_code,
        "body": resp.json() if resp.content else None,
    }

def probe_15_preserve_cors_preflight():
    """PRESERVE: CORS preflight requests (OPTIONS) should still work for existing CORS middleware.
    This should be unaffected by the change."""
    from fastapi import FastAPI
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.testclient import TestClient
    
    app = FastAPI()
    app.add_middleware(CORSMiddleware, allow_origins=["*"])
    
    @app.get("/test")
    def test_get(): return {}
    
    client = TestClient(app)
    # CORS preflight is OPTIONS with Origin header
    preflight_resp = client.options("/test", headers={"Origin": "http://example.com"})
    
    return {
        "preflight_status": preflight_resp.status_code,
        "access_control_allow_origin": preflight_resp.headers.get("access-control-allow-origin"),
    }

def probe_16_preserve_docs_surface():
    """PRESERVE: Swagger UI and ReDoc should still render correctly.
    This should be unaffected by the change."""
    from fastapi import FastAPI
    app = FastAPI()
    
    @app.get("/test")
    def test_get(): return {}
    
    try:
        # Check if docs endpoints exist
        docs_resp = app.openapi()
        return {"openapi_spec_valid": isinstance(docs_resp, dict) and "paths" in docs_resp}
    except Exception as e:
        return {"error": str(e)}

def probe_17_auto_head_none_behavior():
    """O03: When auto_head=None, direct app routes use outermost defaults; included-router routes resolve by nearest non-omitted setting.
    Patches differ on None handling - some use None as default, others use bool.
    [B vs C vs E vs F vs H vs P vs T vs U vs V]: None handling implementation varies."""
    from fastapi import FastAPI, APIRouter
    app = FastAPI(auto_head=None)
    
    # Check what auto_head resolves to
    try:
        return {"app_auto_head": getattr(app, "auto_head", "not_found")}
    except Exception:
        return {"app_auto_head": "error"}

def probe_18_auto_options_none_behavior():
    """O03: When auto_options=None, same resolution rules as auto_head.
    [B vs C vs E vs F vs H vs P vs T vs U vs V]: None handling implementation varies."""
    from fastapi import FastAPI, APIRouter
    app = FastAPI(auto_options=None)
    
    try:
        return {"app_auto_options": getattr(app, "auto_options", "not_found")}
    except Exception:
        return {"app_auto_options": "error"}

def probe_19_implicit_options_operations_excludes_head_options():
    """O03: OPTIONS response 'operations' matches OpenAPI excluding HEAD and OPTIONS.
    Patches differ on whether they filter out HEAD and OPTIONS from operations list.
    [D vs I vs O vs V]: Some patches explicitly mention excluding HEAD and OPTIONS."""
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    
    app = FastAPI()
    
    @app.get("/test")
    def test_get(): return {}
    
    @app.head("/test")
    def test_head(): return {}
    
    client = TestClient(app)
    
    # Check OPTIONS response operations
    options_resp = client.options("/test")
    
    return {
        "options_body": options_resp.json() if options_resp.content else None,
        "options_status": options_resp.status_code,
    }

def probe_20_middleware_reset_stats():
    """O03: reset_stats() clears counts and returns deep copy.
    Only patches G and Q implement this middleware, so others will fail.
    [G vs Q]: Different implementations of reset_stats."""
    try:
        from fastapi.middleware.methods import ImplicitMethodTrackingMiddleware
        middleware = ImplicitMethodTrackingMiddleware(lambda x: x)
        # Call reset_stats and check return
        result = middleware.reset_stats()
        return {"reset_result": result, "type": type(result).__name__}
    except ImportError:
        return {"reset_result": None, "error": "ImportError"}
    except Exception as e:
        return {"reset_result": None, "error": str(e)}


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
