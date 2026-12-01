import sys
import tempfile
import os

def probe_01_unicode_method_with_files():
    """PRESERVE: Unicode method name with files should not crash in Python 2.7 when fixed"""
    # This probe observes whether the specific failure case from the bug report occurs
    # We cannot actually run the full request without network, but we can observe
    # the preparation path and method handling behavior
    try:
        import requests
        from requests.models import Request
        # Create a request with unicode method and files to see if method normalization happens
        req = Request(method=u'POST', url='http://example.com', files={u'file': b'data'})
        # Observe what happens to req.method after preparation
        return {'method_type': type(req.method).__name__, 'method_value': req.method}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}

def probe_02_ascii_method_with_files():
    """PRESERVE: ASCII method name with files should work as before"""
    try:
        import requests
        from requests.models import Request
        req = Request(method='POST', url='http://example.com', files={u'file': b'data'})
        return {'method_type': type(req.method).__name__, 'method_value': req.method}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}

def probe_03_unicode_method_uppercase():
    """O03: Unicode method should be converted to ASCII string via upper()"""
    try:
        import requests
        from requests.models import Request
        req = Request(method=u'POST', url='http://example.com')
        # The bug is that req.method.upper() returns unicode, but httplib needs str
        uppered = req.method.upper()
        return {'upper_result_type': type(uppered).__name__, 'upper_result_value': uppered}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}

def probe_04_method_normalization_in_session():
    """O04: Session.request should normalize method to bytes/str before sending"""
    try:
        import requests
        from requests.sessions import Session
        session = Session()
        # This exercises the path mentioned in the bug: sessions.py line 313 req.method = method.upper()
        # We'll create a minimal request and observe the prepared request's method
        req = requests.Request(method=u'POST', url='http://example.com')
        prep = session.prepare_request(req)
        return {'prepared_method_type': type(prep.method).__name__, 'prepared_method_value': prep.method}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}

def probe_05_unicode_method_in_api_request():
    """O05: requests.request with unicode method should handle conversion"""
    try:
        import requests
        # This exercises the top-level API call mentioned in the bug
        # We'll use a mock approach since we can't make real network calls
        # But we can observe the request construction path
        from requests.api import request
        from requests.models import Request
        # Monkey patch temporarily to observe method handling
        original_Request_init = Request.__init__
        
        method_observed = []
        def patched_init(self, **kwargs):
            method_observed.append(kwargs.get('method'))
            original_Request_init(self, **kwargs)
        
        Request.__init__ = patched_init
        try:
            # This would normally fail with UnicodeDecodeError in the buggy version
            req = Request(method=u'POST', url='http://example.com')
            return {'method_observed': [type(m).__name__ for m in method_observed], 'final_method_type': type(req.method).__name__}
        finally:
            Request.__init__ = original_Request_init
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}

def probe_06_method_case_conversion():
    """O06: Method case conversion should preserve ASCII encoding"""
    try:
        import requests
        from requests.models import Request
        # Test various unicode methods to see how they're converted
        test_methods = [u'get', u'POST', u'pUt', u'DELETE']
        results = []
        for method in test_methods:
            req = Request(method=method, url='http://example.com')
            # Observe the method after upper() call
            uppered = method.upper()
            results.append({
                'original': method,
                'uppered': uppered,
                'uppered_type': type(uppered).__name__,
                'uppered_is_str': isinstance(uppered, str),
                'uppered_is_unicode': isinstance(uppered, unicode) if sys.version_info[0] == 2 else False
            })
        return results
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}

def probe_07_unicode_method_with_headers():
    """O07: Unicode method with unicode headers should not cause mixed encoding"""
    try:
        import requests
        from requests.models import Request
        req = Request(
            method=u'POST', 
            url='http://example.com',
            headers={u'Content-Type': u'application/json'}
        )
        return {
            'method_type': type(req.method).__name__,
            'headers_type': type(req.headers).__name__,
            'headers_keys_type': [type(k).__name__ for k in req.headers.keys()] if hasattr(req.headers, 'keys') else []
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}

def probe_08_method_normalization_in_prepare_request():
    """O08: prepare_request should normalize method before passing to urllib3"""
    try:
        import requests
        from requests.sessions import Session
        session = Session()
        req = requests.Request(method=u'POST', url='http://example.com')
        prep = session.prepare_request(req)
        # The key observation is whether prep.method is str or unicode
        # since urllib3's conn.request expects str for method parameter
        return {
            'prep_method_type': type(prep.method).__name__,
            'prep_method_value': prep.method,
            'prep_method_is_str': isinstance(prep.method, str),
            'prep_method_is_unicode': isinstance(prep.method, unicode) if sys.version_info[0] == 2 else False
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}

def probe_09_unicode_method_edge_cases():
    """O09: Edge cases for unicode methods (empty, non-ASCII, mixed)"""
    try:
        import requests
        from requests.models import Request
        test_cases = [
            u'',  # empty unicode
            u'γειά',  # non-ASCII unicode
            u'POST ',  # unicode with space
            u'pOsT',  # mixed case unicode
        ]
        results = []
        for method in test_cases:
            try:
                req = Request(method=method, url='http://example.com')
                uppered = req.method.upper() if hasattr(req.method, 'upper') else req.method
                results.append({
                    'input': method,
                    'input_type': type(method).__name__,
                    'uppered_type': type(uppered).__name__,
                    'uppered_value': uppered if isinstance(uppered, (str, unicode)) else str(uppered)
                })
            except Exception as inner_e:
                results.append({
                    'input': method,
                    'error': type(inner_e).__name__
                })
        return results
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}

def probe_10_api_request_method_handling():
    """PRESERVE: requests.request should accept both str and unicode methods"""
    try:
        import requests
        from requests.api import request
        # We'll inspect the function signature and behavior without executing network calls
        # Since we can't actually run the request, we'll check the method parameter handling
        import inspect
        sig = inspect.signature(request)
        return {
            'function_name': request.__name__,
            'has_method_param': 'method' in sig.parameters,
            'method_param_kind': str(sig.parameters['method'].kind) if 'method' in sig.parameters else 'missing'
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}

def probe_11_session_request_method_handling():
    """PRESERVE: Session.request should accept both str and unicode methods"""
    try:
        import requests
        from requests.sessions import Session
        session = Session()
        import inspect
        sig = inspect.signature(session.request)
        return {
            'function_name': session.request.__name__,
            'has_method_param': 'method' in sig.parameters,
            'method_param_kind': str(sig.parameters['method'].kind) if 'method' in sig.parameters else 'missing'
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}

def probe_12_unicode_method_in_http_adapter():
    """O12: HTTPAdapter.send should receive str method, not unicode"""
    try:
        import requests
        from requests.adapters import HTTPAdapter
        adapter = HTTPAdapter()
        # We'll check what type of method the adapter expects by examining its send method
        import inspect
        sig = inspect.signature(adapter.send)
        # Look for method parameter in the signature
        method_param = sig.parameters.get('request')
        if method_param and hasattr(method_param.default, '__class__'):
            # Try to get the expected type from docstring or annotations
            return {
                'adapter_send_signature': str(sig),
                'has_request_param': 'request' in sig.parameters,
                'request_param_annotation': str(getattr(method_param, 'annotation', 'unknown'))
            }
        return {'adapter_send_signature': str(sig)}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}

def probe_13_unicode_method_with_none_files():
    """O13: Unicode method with None files should behave consistently"""
    try:
        import requests
        from requests.models import Request
        req = Request(method=u'POST', url='http://example.com', files=None)
        return {
            'method_type': type(req.method).__name__,
            'files_value': req.files,
            'files_type': type(req.files).__name__ if req.files is not None else 'None'
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}

def probe_14_unicode_method_with_empty_files():
    """O14: Unicode method with empty files dict should behave consistently"""
    try:
        import requests
        from requests.models import Request
        req = Request(method=u'POST', url='http://example.com', files={})
        return {
            'method_type': type(req.method).__name__,
            'files_value': req.files,
            'files_type': type(req.files).__name__
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}

def probe_15_method_normalization_in_prepared_request():
    """O15: PreparedRequest.method should be str for httplib compatibility"""
    try:
        import requests
        from requests.models import PreparedRequest
        # Create a prepared request manually to observe method type
        prep = PreparedRequest()
        prep.prepare(method=u'POST', url='http://example.com')
        return {
            'prepared_method_type': type(prep.method).__name__,
            'prepared_method_value': prep.method,
            'prepared_method_is_str': isinstance(prep.method, str),
            'prepared_method_is_unicode': isinstance(prep.method, unicode) if sys.version_info[0] == 2 else False
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}

def probe_16_unicode_method_with_params():
    """O16: Unicode method with unicode params should not affect method encoding"""
    try:
        import requests
        from requests.models import Request
        req = Request(
            method=u'GET',
            url='http://example.com',
            params={u'key': u'value'}
        )
        return {
            'method_type': type(req.method).__name__,
            'params_type': type(req.params).__name__,
            'params_keys_type': [type(k).__name__ for k in req.params.keys()] if hasattr(req.params, 'keys') else []
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}

def probe_17_unicode_method_in_redirect_context():
    """O17: Unicode method should be handled correctly during redirects"""
    try:
        import requests
        from requests.sessions import SessionRedirectMixin
        # Check the redirect handling code that manipulates method
        mixin = SessionRedirectMixin()
        # Look at the redirect logic that sets prepared_request.method = method
        # This should preserve proper encoding
        return {
            'mixin_has_resolve_redirects': hasattr(mixin, 'resolve_redirects'),
            'mixin_module': mixin.__class__.__module__
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}

def probe_18_unicode_method_with_auth():
    """O18: Unicode method with unicode auth should not interfere with method encoding"""
    try:
        import requests
        from requests.models import Request
        req = Request(
            method=u'POST',
            url='http://example.com',
            auth=(u'user', u'pass')
        )
        return {
            'method_type': type(req.method).__name__,
            'auth_type': type(req.auth).__name__ if req.auth else 'None',
            'auth_tuple_types': [type(x).__name__ for x in req.auth] if isinstance(req.auth, tuple) else []
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}

def probe_19_unicode_method_error_path():
    """O19: Unicode method error path should provide clear diagnostic info"""
    try:
        import requests
        from requests.models import Request
        # Test with invalid unicode that might cause different error behaviors
        # In Python 2.7, some unicode operations can fail differently
        req = Request(method=u'POST', url='http://example.com')
        # Try to force the problematic path: method.upper() then use in string context
        method_str = str(req.method.upper()) if hasattr(req.method, 'upper') else str(req.method)
        return {
            'method_upper_str_conversion': 'success',
            'converted_type': type(method_str).__name__
        }
    except Exception as e:
        return {
            'error_type': type(e).__name__,
            'error_message': str(e),
            'error_args': str(e.args) if hasattr(e, 'args') else 'no args'
        }

def probe_20_unicode_method_compatibility_check():
    """PRESERVE: Ensure backward compatibility with existing string method usage"""
    try:
        import requests
        from requests.models import Request
        # Test that regular string methods still work identically
        str_req = Request(method='POST', url='http://example.com')
        unicode_req = Request(method=u'POST', url='http://example.com')
        return {
            'str_method_type': type(str_req.method).__name__,
            'unicode_method_type': type(unicode_req.method).__name__,
            'str_method_value': str_req.method,
            'unicode_method_value': unicode_req.method,
            'both_equal': str_req.method == unicode_req.method
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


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
