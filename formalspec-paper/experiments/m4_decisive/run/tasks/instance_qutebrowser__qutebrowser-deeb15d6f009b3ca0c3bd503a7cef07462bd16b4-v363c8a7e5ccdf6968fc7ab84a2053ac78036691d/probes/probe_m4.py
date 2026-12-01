"""PROBES for incdec_number behavior verification."""

def probe_01_encoded_percent_in_path():
    """O01: Numbers inside percent-encoded sequences must be ignored in path segment."""
    from qutebrowser.utils.urlutils import incdec_number
    from PyQt5.QtCore import QUrl
    url = QUrl('http://example.com/%3A5')
    try:
        result = incdec_number(url, 'increment')
        return {'url': result.toString(), 'error': None}
    except Exception as e:
        return {'url': None, 'error': type(e).__name__}

def probe_02_encoded_percent_in_anchor():
    """O01: Numbers inside percent-encoded sequences must be ignored in anchor segment."""
    from qutebrowser.utils.urlutils import incdec_number
    from PyQt5.QtCore import QUrl
    url = QUrl('http://example.com/#%3A10')
    try:
        result = incdec_number(url, 'decrement', count=1)
        return {'url': result.toString(), 'error': None}
    except Exception as e:
        return {'url': None, 'error': type(e).__name__}

def probe_03_decrement_below_zero():
    """O01: Decrement operation with count > current value must raise IncDecError."""
    from qutebrowser.utils.urlutils import incdec_number
    from PyQt5.QtCore import QUrl
    url = QUrl('http://example.com/page_1.html')
    try:
        result = incdec_number(url, 'decrement', count=2)
        return {'url': result.toString(), 'error': None}
    except Exception as e:
        return {'url': None, 'error': type(e).__name__}

def probe_04_invalid_operation():
    """O01: Invalid operation (not 'increment' or 'decrement') must raise ValueError."""
    from qutebrowser.utils.urlutils import incdec_number
    from PyQt5.QtCore import QUrl
    url = QUrl('http://example.com/page_5.html')
    try:
        result = incdec_number(url, 'multiply')
        return {'url': result.toString(), 'error': None}
    except Exception as e:
        return {'url': None, 'error': type(e).__name__}

def probe_05_no_numeric_sequence():
    """O01: No numeric sequence in selected segments must raise IncDecError."""
    from qutebrowser.utils.urlutils import incdec_number
    from PyQt5.QtCore import QUrl
    url = QUrl('http://example.com/no_numbers_here')
    try:
        result = incdec_number(url, 'increment')
        return {'url': result.toString(), 'error': None}
    except Exception as e:
        return {'url': None, 'error': type(e).__name__}

def probe_06_count_not_positive():
    """O01: Non-positive count must raise ValueError."""
    from qutebrowser.utils.urlutils import incdec_number
    from PyQt5.QtCore import QUrl
    url = QUrl('http://example.com/page_5.html')
    try:
        result = incdec_number(url, 'increment', count=0)
        return {'url': result.toString(), 'error': None}
    except Exception as e:
        return {'url': None, 'error': type(e).__name__}

def probe_07_count_negative():
    """O01: Negative count must raise ValueError."""
    from qutebrowser.utils.urlutils import incdec_number
    from PyQt5.QtCore import QUrl
    url = QUrl('http://example.com/page_5.html')
    try:
        result = incdec_number(url, 'increment', count=-1)
        return {'url': result.toString(), 'error': None}
    except Exception as e:
        return {'url': None, 'error': type(e).__name__}

def probe_08_default_segments_path_only():
    """O01: Default segments must be ['path'] only."""
    from qutebrowser.utils.urlutils import incdec_number
    from PyQt5.QtCore import QUrl
    url = QUrl('http://example.com/path_123?query_456#anchor_789')
    try:
        result = incdec_number(url, 'increment')
        return {'url': result.toString(), 'error': None}
    except Exception as e:
        return {'url': None, 'error': type(e).__name__}

def probe_09_custom_segments_host():
    """O01: Custom segments including host must operate on host first if present."""
    from qutebrowser.utils.urlutils import incdec_number
    from PyQt5.QtCore import QUrl
    url = QUrl('http://host123.example.com/path_456')
    try:
        result = incdec_number(url, 'increment', segments=['host', 'path'])
        return {'url': result.toString(), 'error': None}
    except Exception as e:
        return {'url': None, 'error': type(e).__name__}

def probe_10_preserve_encoded_data():
    """PRESERVE: Percent-encoded data must remain unchanged in non-modified parts."""
    from qutebrowser.utils.urlutils import incdec_number
    from PyQt5.QtCore import QUrl
    url = QUrl('http://example.com/%3A5/path%2Fto%2Ffile.html')
    try:
        result = incdec_number(url, 'increment', segments=['path'])
        return {'original_path': url.path(), 'result_path': result.path(), 'error': None}
    except Exception as e:
        return {'original_path': url.path(), 'result_path': None, 'error': type(e).__name__}

def probe_11_preserve_leading_zeros():
    """PRESERVE: Leading zero width must be preserved when possible."""
    from qutebrowser.utils.urlutils import incdec_number
    from PyQt5.QtCore import QUrl
    url = QUrl('http://example.com/file_009.html')
    try:
        result = incdec_number(url, 'increment')
        return {'original': url.toString(), 'result': result.toString(), 'error': None}
    except Exception as e:
        return {'original': url.toString(), 'result': None, 'error': type(e).__name__}

def probe_12_preserve_port_unchanged():
    """PRESERVE: Port numbers must never be modified."""
    from qutebrowser.utils.urlutils import incdec_number
    from PyQt5.QtCore import QUrl
    url = QUrl('http://example.com:8080/path_123')
    try:
        result = incdec_number(url, 'increment')
        return {'original_port': url.port(), 'result_port': result.port(), 'error': None}
    except Exception as e:
        return {'original_port': url.port(), 'result_port': None, 'error': type(e).__name__}

def probe_13_encoded_triplet_in_query():
    """O01: Numbers part of percent-encoded triplets must be ignored in query."""
    from qutebrowser.utils.urlutils import incdec_number
    from PyQt5.QtCore import QUrl
    url = QUrl('http://example.com/?q=%3123&other=456')
    try:
        result = incdec_number(url, 'increment', segments=['query'])
        return {'url': result.toString(), 'error': None}
    except Exception as e:
        return {'url': None, 'error': type(e).__name__}

def probe_14_last_numeric_sequence():
    """O01: Only the last numeric sequence in the selected scope must be modified."""
    from qutebrowser.utils.urlutils import incdec_number
    from PyQt5.QtCore import QUrl
    url = QUrl('http://example.com/path_123/query_456/anchor_789')
    try:
        result = incdec_number(url, 'increment', segments=['path'])
        return {'url': result.toString(), 'error': None}
    except Exception as e:
        return {'url': None, 'error': type(e).__name__}

def probe_15_multiple_segments_order():
    """O01: First applicable segment in order (path, query, anchor, host) must be used."""
    from qutebrowser.utils.urlutils import incdec_number
    from PyQt5.QtCore import QUrl
    url = QUrl('http://host123.example.com/path_456?query_789#anchor_012')
    try:
        result = incdec_number(url, 'increment', segments=['path', 'query', 'anchor', 'host'])
        return {'url': result.toString(), 'error': None}
    except Exception as e:
        return {'url': None, 'error': type(e).__name__}

def probe_16_decrement_zero_handling():
    """O01: Decrementing zero must raise IncDecError when count >= 1."""
    from qutebrowser.utils.urlutils import incdec_number
    from PyQt5.QtCore import QUrl
    url = QUrl('http://example.com/page_0.html')
    try:
        result = incdec_number(url, 'decrement', count=1)
        return {'url': result.toString(), 'error': None}
    except Exception as e:
        return {'url': None, 'error': type(e).__name__}

def probe_17_encoded_in_host():
    """O01: Numbers inside percent-encoded sequences must be ignored in host."""
    from qutebrowser.utils.urlutils import incdec_number
    from PyQt5.QtCore import QUrl
    url = QUrl('http://%32example.com/path_123')
    try:
        result = incdec_number(url, 'increment', segments=['host'])
        return {'url': result.toString(), 'error': None}
    except Exception as e:
        return {'url': None, 'error': type(e).__name__}

def probe_18_count_default_value():
    """O01: Count parameter must default to 1."""
    from qutebrowser.utils.urlutils import incdec_number
    from PyQt5.QtCore import QUrl
    url = QUrl('http://example.com/page_5.html')
    try:
        result = incdec_number(url, 'increment')
        return {'url': result.toString(), 'error': None}
    except Exception as e:
        return {'url': None, 'error': type(e).__name__}

def probe_19_no_modification_of_other_segments():
    """PRESERVE: Only the modified segment should change; others preserved exactly."""
    from qutebrowser.utils.urlutils import incdec_number
    from PyQt5.QtCore import QUrl
    url = QUrl('http://example.com:8080/path_123?query_456#anchor_789')
    try:
        result = incdec_number(url, 'increment', segments=['path'])
        return {
            'original_host': url.host(),
            'result_host': result.host(),
            'original_port': url.port(),
            'result_port': result.port(),
            'original_query': url.query(),
            'result_query': result.query(),
            'original_fragment': url.fragment(),
            'result_fragment': result.fragment(),
            'error': None
        }
    except Exception as e:
        return {
            'original_host': url.host(),
            'result_host': None,
            'original_port': url.port(),
            'result_port': None,
            'original_query': url.query(),
            'result_query': None,
            'original_fragment': url.fragment(),
            'result_fragment': None,
            'error': type(e).__name__
        }

def probe_20_percent_encoded_in_anchor_with_digits():
    """O01: Numbers in encoded sequences like %3A10 in anchor must be ignored."""
    from qutebrowser.utils.urlutils import incdec_number
    from PyQt5.QtCore import QUrl
    url = QUrl('http://example.com/#%3A10')
    try:
        result = incdec_number(url, 'decrement', count=1)
        return {'url': result.toString(), 'error': None}
    except Exception as e:
        return {'url': None, 'error': type(e).__name__}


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
