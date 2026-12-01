import tempfile
import os
import sys
import shutil

def probe_1_unicode_method_fails():
    """O04: Unicode method names cause UnicodeDecodeError for some requests in Python 2.7.2"""
    # This reproduces the failing scenario from the change request
    # We cannot actually open a real file in /usr/bin/diff in all environments,
    # so we create a minimal temporary file to simulate the behavior
    import requests
    
    # Create a small temporary file to use as 'file' content
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp.write(b"test content")
        tmp_path = tmp.name
    
    try:
        files = {u'file': open(tmp_path, u'rb')}
        # This should trigger the UnicodeDecodeError in the unchanged code
        response = requests.request(method=u'POST', url=u'http://httpbin.org/post', files=files)
        return response.status_code
    except Exception as e:
        return type(e).__name__
    finally:
        files[u'file'].close()
        os.unlink(tmp_path)

def probe_2_byte_string_method_works():
    """PRESERVE: Existing behavior with byte string method names (e.g., 'POST') must be preserved"""
    import requests
    
    # Create a small temporary file to use as 'file' content
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp.write(b"test content")
        tmp_path = tmp.name
    
    try:
        files = {'file': open(tmp_path, 'rb')}
        # This should work fine as described in the change request
        response = requests.request(method='POST', url='http://httpbin.org/post', files=files)
        return response.status_code
    except Exception as e:
        return type(e).__name__
    finally:
        files['file'].close()
        os.unlink(tmp_path)

def probe_3_unicode_lowercase_method():
    """O08: The HTTP method must remain uppercase after conversion (e.g., u'post' should become 'POST')"""
    import requests
    
    # Create a small temporary file to use as 'file' content
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp.write(b"test content")
        tmp_path = tmp.name
    
    try:
        files = {u'file': open(tmp_path, u'rb')}
        # Test with lowercase unicode method - should become uppercase
        response = requests.request(method=u'post', url=u'http://httpbin.org/post', files=files)
        return response.status_code
    except Exception as e:
        return type(e).__name__
    finally:
        files[u'file'].close()
        os.unlink(tmp_path)

def probe_4_session_request_unicode_method():
    """O03: Session.request method should convert unicode method names to byte strings"""
    import requests
    
    # Create a small temporary file to use as 'file' content
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp.write(b"test content")
        tmp_path = tmp.name
    
    try:
        files = {u'file': open(tmp_path, u'rb')}
        session = requests.Session()
        # This uses Session.request directly as mentioned in the requirement
        response = session.request(method=u'POST', url=u'http://httpbin.org/post', files=files)
        return response.status_code
    except Exception as e:
        return type(e).__name__
    finally:
        files[u'file'].close()
        os.unlink(tmp_path)

def probe_5_api_request_unicode_method():
    """O03: requests.request function should handle unicode method names"""
    import requests
    
    # Create a small temporary file to use as 'file' content
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp.write(b"test content")
        tmp_path = tmp.name
    
    try:
        files = {u'file': open(tmp_path, u'rb')}
        # This is the top-level API call from the change request example
        response = requests.request(method=u'POST', url=u'http://httpbin.org/post', files=files)
        return response.status_code
    except Exception as e:
        return type(e).__name__
    finally:
        files[u'file'].close()
        os.unlink(tmp_path)

def probe_6_unicode_method_with_get():
    """O06: Unicode method names (e.g., u'GET') must be handled gracefully"""
    import requests
    
    # Simple GET request with unicode method - should not require files
    try:
        response = requests.request(method=u'GET', url=u'http://httpbin.org/get')
        return response.status_code
    except Exception as e:
        return type(e).__name__

def probe_7_unicode_method_with_head():
    """O06: Unicode method names (e.g., u'HEAD') must be handled gracefully"""
    import requests
    
    # Simple HEAD request with unicode method
    try:
        response = requests.request(method=u'HEAD', url=u'http://httpbin.org/get')
        return response.status_code
    except Exception as e:
        return type(e).__name__

def probe_8_unicode_method_with_options():
    """O06: Unicode method names (e.g., u'OPTIONS') must be handled gracefully"""
    import requests
    
    # Simple OPTIONS request with unicode method
    try:
        response = requests.request(method=u'OPTIONS', url=u'http://httpbin.org/get')
        return response.status_code
    except Exception as e:
        return type(e).__name__

def probe_9_session_prepare_request_unicode_method():
    """O02: Session.prepare_request should ensure method parameter is byte string"""
    import requests
    
    # Create a small temporary file to use as 'file' content
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp.write(b"test content")
        tmp_path = tmp.name
    
    try:
        files = {u'file': open(tmp_path, u'rb')}
        req = requests.Request(
            method=u'POST',
            url=u'http://httpbin.org/post',
            files=files
        )
        session = requests.Session()
        # This calls prepare_request directly as mentioned in O02
        prep = session.prepare_request(req)
        # If we get here without exception, the preparation succeeded
        return "prepared"
    except Exception as e:
        return type(e).__name__
    finally:
        if 'files' in locals() and u'file' in files:
            files[u'file'].close()
        if 'tmp_path' in locals():
            try:
                os.unlink(tmp_path)
            except OSError:
                pass

def probe_10_unicode_method_with_put():
    """O06: Unicode method names (e.g., u'PUT') must be handled gracefully"""
    import requests
    
    # Simple PUT request with unicode method
    try:
        response = requests.request(method=u'PUT', url=u'http://httpbin.org/put', data=b'test')
        return response.status_code
    except Exception as e:
        return type(e).__name__

def probe_11_unicode_method_with_delete():
    """O06: Unicode method names (e.g., u'DELETE') must be handled gracefully"""
    import requests
    
    # Simple DELETE request with unicode method
    try:
        response = requests.request(method=u'DELETE', url=u'http://httpbin.org/delete')
        return response.status_code
    except Exception as e:
        return type(e).__name__

def probe_12_unicode_method_with_patch():
    """O06: Unicode method names (e.g., u'PATCH') must be handled gracefully"""
    import requests
    
    # Simple PATCH request with unicode method
    try:
        response = requests.request(method=u'PATCH', url=u'http://httpbin.org/patch', data=b'test')
        return response.status_code
    except Exception as e:
        return type(e).__name__

def probe_13_unicode_method_mixed_case():
    """O08: The HTTP method must remain uppercase after conversion (e.g., u'pOsT')"""
    import requests
    
    # Create a small temporary file to use as 'file' content
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp.write(b"test content")
        tmp_path = tmp.name
    
    try:
        files = {u'file': open(tmp_path, u'rb')}
        # Test with mixed case unicode method - should become uppercase
        response = requests.request(method=u'pOsT', url=u'http://httpbin.org/post', files=files)
        return response.status_code
    except Exception as e:
        return type(e).__name__
    finally:
        files[u'file'].close()
        os.unlink(tmp_path)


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
