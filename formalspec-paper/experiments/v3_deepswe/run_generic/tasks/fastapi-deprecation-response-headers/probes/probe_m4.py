import datetime
import json
from typing import Any, Dict, List, Optional

def probe_01_basic_deprecated_header():
    """O01: Route with deprecated=True emits Deprecation: true header"""
    from fastapi import FastAPI, APIRouter
    from fastapi.testclient import TestClient
    
    app = FastAPI()
    router = APIRouter()
    
    @router.get("/deprecated", deprecated=True)
    def deprecated_endpoint():
        return {"status": "ok"}
    
    app.include_router(router)
    client = TestClient(app)
    
    response = client.get("/deprecated")
    return {"deprecation_header": response.headers.get("Deprecation")}

def probe_02_sunset_header_rfc7231():
    """O02: Route with sunset=datetime emits Sunset header in RFC 7231 format"""
    from fastapi import FastAPI, APIRouter
    from fastapi.testclient import TestClient
    import email.utils
    
    app = FastAPI()
    router = APIRouter()
    
    # Use a fixed datetime for deterministic output
    sunset_dt = datetime.datetime(2030, 1, 1, 12, 0, 0, tzinfo=datetime.timezone.utc)
    
    @router.get("/sunset", sunset=sunset_dt)
    def sunset_endpoint():
        return {"status": "ok"}
    
    app.include_router(router)
    client = TestClient(app)
    
    response = client.get("/sunset")
    return {"sunset_header": response.headers.get("Sunset")}

def probe_03_x_sunset_in_openapi():
    """O03: Route with sunset emits x-sunset (ISO 8601) in OpenAPI schema"""
    from fastapi import FastAPI, APIRouter
    
    app = FastAPI()
    router = APIRouter()
    
    sunset_dt = datetime.datetime(2030, 1, 1, 12, 0, 0, tzinfo=datetime.timezone.utc)
    
    @router.get("/sunset", sunset=sunset_dt)
    def sunset_endpoint():
        return {"status": "ok"}
    
    app.include_router(router)
    openapi_schema = app.openapi()
    
    # Find the path and operation
    paths = openapi_schema.get("paths", {})
    if "/sunset" in paths:
        get_op = paths["/sunset"].get("get", {})
        x_sunset = get_op.get("x-sunset")
        return {"x_sunset": x_sunset}
    return {"x_sunset": None}

def probe_04_deprecation_date_header():
    """O04: Route with deprecation_date emits Deprecation header with RFC 7231 date"""
    from fastapi import FastAPI, APIRouter
    from fastapi.testclient import TestClient
    import email.utils
    
    app = FastAPI()
    router = APIRouter()
    
    # Fixed deprecation date
    dep_date = datetime.datetime(2025, 6, 15, 9, 30, 0, tzinfo=datetime.timezone.utc)
    
    @router.get("/dep-date", deprecation_date=dep_date)
    def dep_date_endpoint():
        return {"status": "ok"}
    
    app.include_router(router)
    client = TestClient(app)
    
    response = client.get("/dep-date")
    return {"deprecation_header": response.headers.get("Deprecation")}

def probe_05_deprecation_date_precedence():
    """O05: deprecation_date takes precedence over deprecated=True"""
    from fastapi import FastAPI, APIRouter
    from fastapi.testclient import TestClient
    
    app = FastAPI()
    router = APIRouter()
    
    dep_date = datetime.datetime(2025, 6, 15, 9, 30, 0, tzinfo=datetime.timezone.utc)
    
    @router.get("/precedence", deprecated=True, deprecation_date=dep_date)
    def precedence_endpoint():
        return {"status": "ok"}
    
    app.include_router(router)
    client = TestClient(app)
    
    response = client.get("/precedence")
    return {"deprecation_header": response.headers.get("Deprecation")}

def probe_06_x_deprecation_date_in_openapi():
    """O06: Route with deprecation_date emits x-deprecation-date (ISO 8601) in OpenAPI"""
    from fastapi import FastAPI, APIRouter
    
    app = FastAPI()
    router = APIRouter()
    
    dep_date = datetime.datetime(2025, 6, 15, 9, 30, 0, tzinfo=datetime.timezone.utc)
    
    @router.get("/dep-date", deprecation_date=dep_date)
    def dep_date_endpoint():
        return {"status": "ok"}
    
    app.include_router(router)
    openapi_schema = app.openapi()
    
    paths = openapi_schema.get("paths", {})
    if "/dep-date" in paths:
        get_op = paths["/dep-date"].get("get", {})
        x_dep_date = get_op.get("x-deprecation-date")
        return {"x_deprecation_date": x_dep_date}
    return {"x_deprecation_date": None}

def probe_07_successor_url_link_header():
    """O07: Route with successor_url emits Link header with rel='successor-version'"""
    from fastapi import FastAPI, APIRouter
    from fastapi.testclient import TestClient
    
    app = FastAPI()
    router = APIRouter()
    
    @router.get("/successor", successor_url="https://api.example.com/v2/")
    def successor_endpoint():
        return {"status": "ok"}
    
    app.include_router(router)
    client = TestClient(app)
    
    response = client.get("/successor")
    return {"link_header": response.headers.get("Link")}

def probe_08_successor_url_relative():
    """O08: Route with relative successor_url emits Link header with relative URL"""
    from fastapi import FastAPI, APIRouter
    from fastapi.testclient import TestClient
    
    app = FastAPI()
    router = APIRouter()
    
    @router.get("/relative", successor_url="/v2/")
    def relative_endpoint():
        return {"status": "ok"}
    
    app.include_router(router)
    client = TestClient(app)
    
    response = client.get("/relative")
    return {"link_header": response.headers.get("Link")}

def probe_09_x_successor_url_in_openapi():
    """O09: Route with successor_url emits x-successor-url in OpenAPI"""
    from fastapi import FastAPI, APIRouter
    
    app = FastAPI()
    router = APIRouter()
    
    @router.get("/successor", successor_url="https://api.example.com/v2/")
    def successor_endpoint():
        return {"status": "ok"}
    
    app.include_router(router)
    openapi_schema = app.openapi()
    
    paths = openapi_schema.get("paths", {})
    if "/successor" in paths:
        get_op = paths["/successor"].get("get", {})
        x_successor_url = get_op.get("x-successor-url")
        return {"x_successor_url": x_successor_url}
    return {"x_successor_url": None}

def probe_10_deprecation_tracking_middleware_exists():
    """O10: DeprecationTrackingMiddleware class exists in fastapi.middleware.deprecation"""
    try:
        from fastapi.middleware.deprecation import DeprecationTrackingMiddleware
        return {"exists": True, "class_name": DeprecationTrackingMiddleware.__name__}
    except ImportError:
        return {"exists": False}

def probe_11_middleware_stats_interface():
    """O11: DeprecationTrackingMiddleware has get_stats() and reset_stats() methods"""
    try:
        from fastapi.middleware.deprecation import DeprecationTrackingMiddleware
        middleware = DeprecationTrackingMiddleware()
        has_get_stats = hasattr(middleware, 'get_stats') and callable(getattr(middleware, 'get_stats'))
        has_reset_stats = hasattr(middleware, 'reset_stats') and callable(getattr(middleware, 'reset_stats'))
        return {"has_get_stats": has_get_stats, "has_reset_stats": has_reset_stats}
    except ImportError:
        return {"has_get_stats": False, "has_reset_stats": False}

def probe_12_header_preservation_case_insensitive():
    """O12: Existing Deprecation header is preserved (case-insensitive check)"""
    from fastapi import FastAPI, APIRouter
    from fastapi.testclient import TestClient
    
    app = FastAPI()
    router = APIRouter()
    
    @router.get("/preserve")
    def preserve_endpoint():
        from fastapi.responses import Response
        response = Response(content='{"status": "ok"}', media_type="application/json")
        response.headers["deprecation"] = "true"  # lowercase
        return response
    
    app.include_router(router)
    client = TestClient(app)
    
    response = client.get("/preserve")
    return {"deprecation_header": response.headers.get("Deprecation"), "original_header": response.headers.get("deprecation")}

def probe_13_link_header_merging():
    """O13: Existing Link header is merged with successor link"""
    from fastapi import FastAPI, APIRouter
    from fastapi.testclient import TestClient
    
    app = FastAPI()
    router = APIRouter()
    
    @router.get("/merge-link", successor_url="https://api.example.com/v2/")
    def merge_link_endpoint():
        from fastapi.responses import Response
        response = Response(content='{"status": "ok"}', media_type="application/json")
        response.headers["Link"] = '<https://api.example.com/v1/>; rel="self"'
        return response
    
    app.include_router(router)
    client = TestClient(app)
    
    response = client.get("/merge-link")
    link_header = response.headers.get("Link", "")
    return {"link_header": link_header, "contains_self": 'rel="self"' in link_header, "contains_successor": 'rel="successor-version"' in link_header}

def probe_14_inheritance_route_over_router():
    """PRESERVE: Route-level deprecated parameter overrides router-level default"""
    from fastapi import FastAPI, APIRouter
    
    app = FastAPI()
    router = APIRouter(deprecated=True)
    
    @router.get("/override", deprecated=False)
    def override_endpoint():
        return {"status": "ok"}
    
    app.include_router(router)
    openapi_schema = app.openapi()
    
    paths = openapi_schema.get("paths", {})
    if "/override" in paths:
        get_op = paths["/override"].get("get", {})
        deprecated_flag = get_op.get("deprecated")
        return {"deprecated_flag": deprecated_flag}
    return {"deprecated_flag": None}

def probe_15_inheritance_include_router_override():
    """PRESERVE: include_router parameters override router defaults"""
    from fastapi import FastAPI, APIRouter
    
    app = FastAPI()
    router = APIRouter(deprecated=True)
    
    @router.get("/inherited")
    def inherited_endpoint():
        return {"status": "ok"}
    
    # Include with deprecated=False to override
    app.include_router(router, deprecated=False)
    openapi_schema = app.openapi()
    
    paths = openapi_schema.get("paths", {})
    if "/inherited" in paths:
        get_op = paths["/inherited"].get("get", {})
        deprecated_flag = get_op.get("deprecated")
        return {"deprecated_flag": deprecated_flag}
    return {"deprecated_flag": None}

def probe_16_sunset_none_handling():
    """O16: sunset=None does not emit Sunset header"""
    from fastapi import FastAPI, APIRouter
    from fastapi.testclient import TestClient
    
    app = FastAPI()
    router = APIRouter()
    
    @router.get("/none-sunset", sunset=None)
    def none_sunset_endpoint():
        return {"status": "ok"}
    
    app.include_router(router)
    client = TestClient(app)
    
    response = client.get("/none-sunset")
    return {"sunset_header": response.headers.get("Sunset")}

def probe_17_deprecation_date_none_handling():
    """O17: deprecation_date=None does not emit Deprecation header (falls back to deprecated=True)"""
    from fastapi import FastAPI, APIRouter
    from fastapi.testclient import TestClient
    
    app = FastAPI()
    router = APIRouter()
    
    @router.get("/none-dep-date", deprecated=True, deprecation_date=None)
    def none_dep_date_endpoint():
        return {"status": "ok"}
    
    app.include_router(router)
    client = TestClient(app)
    
    response = client.get("/none-dep-date")
    return {"deprecation_header": response.headers.get("Deprecation")}

def probe_18_successor_url_none_handling():
    """O18: successor_url=None does not emit Link header"""
    from fastapi import FastAPI, APIRouter
    from fastapi.testclient import TestClient
    
    app = FastAPI()
    router = APIRouter()
    
    @router.get("/none-successor", successor_url=None)
    def none_successor_endpoint():
        return {"status": "ok"}
    
    app.include_router(router)
    client = TestClient(app)
    
    response = client.get("/none-successor")
    return {"link_header": response.headers.get("Link")}

def probe_19_all_parameters_on_add_api_route():
    """PRESERVE: add_api_route accepts all new parameters (sunset, deprecation_date, successor_url)"""
    from fastapi import FastAPI
    
    app = FastAPI()
    
    def test_endpoint():
        return {"status": "ok"}
    
    try:
        # Try to call add_api_route with all parameters
        app.add_api_route(
            "/test",
            test_endpoint,
            deprecated=True,
            sunset=datetime.datetime(2030, 1, 1, tzinfo=datetime.timezone.utc),
            deprecation_date=datetime.datetime(2025, 1, 1, tzinfo=datetime.timezone.utc),
            successor_url="https://api.example.com/v2/"
        )
        return {"add_api_route_accepts_all": True}
    except TypeError as e:
        return {"add_api_route_accepts_all": False, "error": str(e)}
    except Exception as e:
        return {"add_api_route_accepts_all": False, "error": type(e).__name__}

def probe_20_middleware_http_scope_only():
    """O20: DeprecationTrackingMiddleware only tracks http scopes, skips others"""
    try:
        from fastapi.middleware.deprecation import DeprecationTrackingMiddleware
        middleware = DeprecationTrackingMiddleware()
        
        # Simulate different scope types - we can't actually run ASGI here,
        # but we can check if the middleware has logic to skip non-http
        # Check if it has the expected attribute or method that would handle this
        has_scope_check = hasattr(middleware, '_track_request') or hasattr(middleware, 'dispatch')
        return {"has_scope_check": has_scope_check}
    except ImportError:
        return {"has_scope_check": False}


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
