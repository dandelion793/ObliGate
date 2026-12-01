import datetime
from fastapi import FastAPI
from fastapi.routing import APIRouter
from fastapi.testclient import TestClient


def probe_01_deprecated_true_header():
    """O01: Route with deprecated=True emits Deprecation: true header [A vs B vs C vs D vs E vs F vs H vs I vs J vs L vs N vs Q vs R vs S vs T vs U vs V]"""
    app = FastAPI()
    
    @app.get("/test/", deprecated=True)
    def test():
        return {"ok": True}
    
    client = TestClient(app)
    response = client.get("/test/")
    return dict(response.headers)


def probe_02_sunset_header_format():
    """O01: Route with sunset=datetime emits Sunset header in RFC 7231 format [A vs B vs C vs D vs E vs F vs H vs I vs J vs L vs N vs Q vs R vs S vs T vs U vs V]"""
    app = FastAPI()
    dt = datetime.datetime(2030, 12, 31, 23, 59, 59, tzinfo=datetime.timezone.utc)
    
    @app.get("/test/", sunset=dt)
    def test():
        return {"ok": True}
    
    client = TestClient(app)
    response = client.get("/test/")
    return dict(response.headers)


def probe_03_deprecation_date_header_format():
    """O02: Route with deprecation_date=datetime emits Deprecation header with RFC 7231 date [A vs B vs C vs D vs E vs F vs H vs I vs J vs L vs N vs Q vs R vs S vs T vs U vs V]"""
    app = FastAPI()
    dt = datetime.datetime(2025, 6, 15, 10, 30, 0, tzinfo=datetime.timezone.utc)
    
    @app.get("/test/", deprecation_date=dt)
    def test():
        return {"ok": True}
    
    client = TestClient(app)
    response = client.get("/test/")
    return dict(response.headers)


def probe_04_deprecation_precedence():
    """O02: deprecation_date takes precedence over deprecated=True [A vs B vs C vs D vs E vs F vs H vs I vs J vs L vs N vs Q vs R vs S vs T vs U vs V]"""
    app = FastAPI()
    dt = datetime.datetime(2025, 6, 15, 10, 30, 0, tzinfo=datetime.timezone.utc)
    
    @app.get("/test/", deprecated=True, deprecation_date=dt)
    def test():
        return {"ok": True}
    
    client = TestClient(app)
    response = client.get("/test/")
    return dict(response.headers)


def probe_05_successor_url_link_header():
    """O03: Route with successor_url emits Link header with rel=\"successor-version\" [A vs B vs C vs D vs E vs F vs H vs I vs J vs L vs N vs Q vs R vs S vs T vs U vs V]"""
    app = FastAPI()
    
    @app.get("/test/", successor_url="/new/")
    def test():
        return {"ok": True}
    
    client = TestClient(app)
    response = client.get("/test/")
    return dict(response.headers)


def probe_06_successor_url_relative():
    """O03: Route with relative successor_url emits Link header with relative URL [A vs B vs C vs D vs E vs F vs H vs I vs J vs L vs N vs Q vs R vs S vs T vs U vs V]"""
    app = FastAPI()
    
    @app.get("/test/", successor_url="new/")
    def test():
        return {"ok": True}
    
    client = TestClient(app)
    response = client.get("/test/")
    return dict(response.headers)


def probe_07_successor_url_absolute():
    """O03: Route with absolute successor_url emits Link header with absolute URL [A vs B vs C vs D vs E vs F vs H vs I vs J vs L vs N vs Q vs R vs S vs T vs U vs V]"""
    app = FastAPI()
    
    @app.get("/test/", successor_url="https://example.com/new/")
    def test():
        return {"ok": True}
    
    client = TestClient(app)
    response = client.get("/test/")
    return dict(response.headers)


def probe_08_x_sunset_extension():
    """O01: sunset parameter appears as x-sunset in OpenAPI schema [A vs B vs C vs D vs E vs F vs H vs I vs J vs L vs N vs Q vs R vs S vs T vs U vs V]"""
    app = FastAPI()
    dt = datetime.datetime(2030, 12, 31, 23, 59, 59, tzinfo=datetime.timezone.utc)
    
    @app.get("/test/", sunset=dt)
    def test():
        return {"ok": True}
    
    openapi = app.openapi()
    paths = openapi.get("paths", {})
    test_path = paths.get("/test/", {})
    get_op = test_path.get("get", {})
    return get_op.get("x-sunset")


def probe_09_x_deprecation_date_extension():
    """O02: deprecation_date parameter appears as x-deprecation-date in OpenAPI schema [A vs B vs C vs D vs E vs F vs H vs I vs J vs L vs N vs Q vs R vs S vs T vs U vs V]"""
    app = FastAPI()
    dt = datetime.datetime(2025, 6, 15, 10, 30, 0, tzinfo=datetime.timezone.utc)
    
    @app.get("/test/", deprecation_date=dt)
    def test():
        return {"ok": True}
    
    openapi = app.openapi()
    paths = openapi.get("paths", {})
    test_path = paths.get("/test/", {})
    get_op = test_path.get("get", {})
    return get_op.get("x-deprecation-date")


def probe_10_x_successor_url_extension():
    """O03: successor_url parameter appears as x-successor-url in OpenAPI schema [A vs B vs C vs D vs E vs F vs H vs I vs J vs L vs N vs Q vs R vs S vs T vs U vs V]"""
    app = FastAPI()
    
    @app.get("/test/", successor_url="/new/")
    def test():
        return {"ok": True}
    
    openapi = app.openapi()
    paths = openapi.get("paths", {})
    test_path = paths.get("/test/", {})
    get_op = test_path.get("get", {})
    return get_op.get("x-successor-url")


def probe_11_router_inheritance():
    """O04: Parameters inherit from router to route [A vs B vs C vs D vs E vs F vs H vs I vs J vs L vs N vs Q vs R vs S vs T vs U vs V]"""
    app = FastAPI()
    router = APIRouter(deprecated=True, sunset=datetime.datetime(2030, 1, 1, tzinfo=datetime.timezone.utc))
    
    @router.get("/test/")
    def test():
        return {"ok": True}
    
    app.include_router(router)
    
    client = TestClient(app)
    response = client.get("/test/")
    return dict(response.headers)


def probe_12_include_router_override():
    """O04: include_router parameters override router defaults [A vs B vs C vs D vs E vs F vs H vs I vs J vs L vs N vs Q vs R vs S vs T vs U vs V]"""
    app = FastAPI()
    router = APIRouter(deprecated=True)
    
    @router.get("/test/")
    def test():
        return {"ok": True}
    
    # Override deprecated=True with deprecated=False at include time
    app.include_router(router, deprecated=False)
    
    client = TestClient(app)
    response = client.get("/test/")
    return dict(response.headers)


def probe_13_app_constructor_defaults():
    """O04: FastAPI constructor parameters serve as outermost defaults [A vs B vs C vs D vs E vs F vs H vs I vs J vs L vs N vs Q vs R vs S vs T vs U vs V]"""
    app = FastAPI(deprecated=True)
    
    @app.get("/test/")
    def test():
        return {"ok": True}
    
    client = TestClient(app)
    response = client.get("/test/")
    return dict(response.headers)


def probe_14_header_preservation():
    """O05: If response already sets Deprecation or Sunset, preserve it [PRESERVE: existing behavior not changed by this request]"""
    app = FastAPI()
    
    @app.get("/test/")
    def test():
        from fastapi.responses import Response
        response = Response(content='{"ok": true}', media_type="application/json")
        response.headers["Deprecation"] = "true"
        return response
    
    client = TestClient(app)
    response = client.get("/test/")
    return dict(response.headers)


def probe_15_link_merging():
    """O05: If response already sets Link, merge successor link by appending [PRESERVE: existing behavior not changed by this request]"""
    app = FastAPI()
    
    @app.get("/test/", successor_url="/new/")
    def test():
        from fastapi.responses import Response
        response = Response(content='{"ok": true}', media_type="application/json")
        response.headers["Link"] = '</old/>; rel="prev"'
        return response
    
    client = TestClient(app)
    response = client.get("/test/")
    return dict(response.headers)


def probe_16_no_deprecation_headers():
    """PRESERVE: Routes without deprecation parameters emit no deprecation headers [PRESERVE: existing behavior not changed by this request]"""
    app = FastAPI()
    
    @app.get("/test/")
    def test():
        return {"ok": True}
    
    client = TestClient(app)
    response = client.get("/test/")
    return dict(response.headers)


def probe_17_deprecation_tracking_middleware_exists():
    """O04: DeprecationTrackingMiddleware exists in fastapi.middleware.deprecation [A vs B vs C vs D vs E vs F vs H vs I vs J vs L vs N vs Q vs R vs S vs T vs U vs V]"""
    try:
        from fastapi.middleware.deprecation import DeprecationTrackingMiddleware
        return type(DeprecationTrackingMiddleware).__name__
    except ImportError:
        return None


def probe_18_deprecation_tracking_stats_interface():
    """O04: DeprecationTrackingMiddleware has get_stats() and reset_stats() methods [A vs B vs C vs D vs E vs F vs H vs I vs J vs L vs N vs Q vs R vs S vs T vs U vs V]"""
    try:
        from fastapi.middleware.deprecation import DeprecationTrackingMiddleware
        middleware = DeprecationTrackingMiddleware(app=lambda: None)
        return {
            "has_get_stats": hasattr(middleware, "get_stats"),
            "has_reset_stats": hasattr(middleware, "reset_stats"),
        }
    except ImportError:
        return {"has_get_stats": False, "has_reset_stats": False}


def probe_19_deprecation_date_none_handling():
    """O02: deprecation_date=None does not emit Deprecation header [A vs B vs C vs D vs E vs F vs H vs I vs J vs L vs N vs Q vs R vs S vs T vs U vs V]"""
    app = FastAPI()
    
    @app.get("/test/", deprecation_date=None)
    def test():
        return {"ok": True}
    
    client = TestClient(app)
    response = client.get("/test/")
    return dict(response.headers)


def probe_20_sunset_none_handling():
    """O01: sunset=None does not emit Sunset header [A vs B vs C vs D vs E vs F vs H vs I vs J vs L vs N vs Q vs R vs S vs T vs U vs V]"""
    app = FastAPI()
    
    @app.get("/test/", sunset=None)
    def test():
        return {"ok": True}
    
    client = TestClient(app)
    response = client.get("/test/")
    return dict(response.headers)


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
