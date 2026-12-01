def probe_01_encoded_path_increment():
    """O01 [A vs C vs D vs H vs I vs J vs N vs S vs T vs U vs V]: Increment on path with encoded colon: http://localhost/%3A5 -> should not modify %3A, but increment 5 to 6"""
    from qutebrowser.utils.urlutils import incdec_number, IncDecError
    from PyQt5.QtCore import QUrl
    try:
        url = QUrl("http://localhost/%3A5")
        result = incdec_number(url, "increment")
        return result.toString()
    except Exception as e:
        return type(e).__name__

def probe_02_encoded_anchor_decrement():
    """O01 [A vs C vs D vs H vs I vs J vs N vs S vs T vs U vs V]: Decrement on anchor with encoded sequence: http://example.com/#%3A10 -> should not modify %3A, decrement 10 to 9"""
    from qutebrowser.utils.urlutils import incdec_number, IncDecError
    from PyQt5.QtCore import QUrl
    try:
        url = QUrl("http://example.com/#%3A10")
        result = incdec_number(url, "decrement")
        return result.toString()
    except Exception as e:
        return type(e).__name__

def probe_03_decrement_too_large():
    """O01 [D vs H vs I vs J vs N vs S vs T vs U vs V]: Decrement by more than value: http://example.com/page_1.html with count=2 -> should raise IncDecError"""
    from qutebrowser.utils.urlutils import incdec_number, IncDecError
    from PyQt5.QtCore import QUrl
    try:
        url = QUrl("http://example.com/page_1.html")
        result = incdec_number(url, "decrement", count=2)
        return result.toString()
    except IncDecError as e:
        return "IncDecError"
    except Exception as e:
        return type(e).__name__

def probe_04_invalid_operation():
    """O01 [I vs J vs T vs U vs V]: Invalid operation 'multiply' -> should raise ValueError"""
    from qutebrowser.utils.urlutils import incdec_number, IncDecError, ValueError
    from PyQt5.QtCore import QUrl
    try:
        url = QUrl("http://example.com/page_1.html")
        result = incdec_number(url, "multiply")
        return result.toString()
    except ValueError as e:
        return "ValueError"
    except Exception as e:
        return type(e).__name__

def probe_05_no_number_found():
    """O01 [A vs C vs D vs H vs I vs J vs N vs S vs T vs U vs V]: No number in URL -> should raise IncDecError"""
    from qutebrowser.utils.urlutils import incdec_number, IncDecError
    from PyQt5.QtCore import QUrl
    try:
        url = QUrl("http://example.com/no-numbers-here")
        result = incdec_number(url, "increment")
        return result.toString()
    except IncDecError as e:
        return "IncDecError"
    except Exception as e:
        return type(e).__name__

def probe_06_count_zero():
    """O01 [T vs U vs V]: count=0 -> should raise ValueError"""
    from qutebrowser.utils.urlutils import incdec_number, IncDecError, ValueError
    from PyQt5.QtCore import QUrl
    try:
        url = QUrl("http://example.com/page_1.html")
        result = incdec_number(url, "increment", count=0)
        return result.toString()
    except ValueError as e:
        return "ValueError"
    except Exception as e:
        return type(e).__name__

def probe_07_count_negative():
    """O01 [T vs U vs V]: count=-1 -> should raise ValueError"""
    from qutebrowser.utils.urlutils import incdec_number, IncDecError, ValueError
    from PyQt5.QtCore import QUrl
    try:
        url = QUrl("http://example.com/page_1.html")
        result = incdec_number(url, "increment", count=-1)
        return result.toString()
    except ValueError as e:
        return "ValueError"
    except Exception as e:
        return type(e).__name__

def probe_08_default_segments():
    """O01 [O vs T vs U vs V]: Default segments should be {'path'} not {'path','query'} -> http://example.com/path?query=1 should only modify path, not query"""
    from qutebrowser.utils.urlutils import incdec_number, IncDecError
    from PyQt5.QtCore import QUrl
    try:
        url = QUrl("http://example.com/path?query=1")
        result = incdec_number(url, "increment")
        return result.toString()
    except Exception as e:
        return type(e).__name__

def probe_09_port_not_modified():
    """O01 [O]: Port numbers must never be modified -> http://example.com:8080/path_1 should keep port 8080 unchanged"""
    from qutebrowser.utils.urlutils import incdec_number, IncDecError
    from PyQt5.QtCore import QUrl
    try:
        url = QUrl("http://example.com:8080/path_1")
        result = incdec_number(url, "increment")
        return result.toString()
    except Exception as e:
        return type(e).__name__

def probe_10_leading_zeros_preserved():
    """O01 [A vs C vs D vs H vs I vs J vs N vs S vs T vs U vs V]: Leading zero preservation: '009' -> '010', '010' -> '009'"""
    from qutebrowser.utils.urlutils import incdec_number, IncDecError
    from PyQt5.QtCore import QUrl
    try:
        url = QUrl("http://example.com/file_009.html")
        result = incdec_number(url, "increment")
        return result.toString()
    except Exception as e:
        return type(e).__name__

def probe_11_encoded_host_segment():
    """O01 [A vs C vs D vs H vs I vs J vs N vs S vs T vs U vs V]: Host with encoded digits: http://example%3Acom/path -> should not modify %3A"""
    from qutebrowser.utils.urlutils import incdec_number, IncDecError
    from PyQt5.QtCore import QUrl
    try:
        url = QUrl("http://example%3Acom/path_1")
        result = incdec_number(url, "increment")
        return result.toString()
    except Exception as e:
        return type(e).__name__

def probe_12_multiple_numbers_path():
    """O01 [A vs C vs D vs H vs I vs J vs N vs S vs T vs U vs V]: Multiple numbers in path: /page_1_section_2 -> should modify last number (2)"""
    from qutebrowser.utils.urlutils import incdec_number, IncDecError
    from PyQt5.QtCore import QUrl
    try:
        url = QUrl("http://example.com/page_1_section_2")
        result = incdec_number(url, "increment")
        return result.toString()
    except Exception as e:
        return type(e).__name__

def probe_13_preserve_url_encoding():
    """PRESERVE: Percent-encoded data must remain encoded exactly as input -> http://example.com/%2Fpath%2F should preserve %2F after modification"""
    from qutebrowser.utils.urlutils import incdec_number, IncDecError
    from PyQt5.QtCore import QUrl
    try:
        url = QUrl("http://example.com/%2Fpath%2F1")
        result = incdec_number(url, "increment")
        return result.toString()
    except Exception as e:
        return type(e).__name__

def probe_14_preserve_original_url_parts():
    """PRESERVE: Only modified segment changed, all other parts preserved -> http://user:pass@example.com:8080/path?query#anchor should preserve auth, port, query, anchor"""
    from qutebrowser.utils.urlutils import incdec_number, IncDecError
    from PyQt5.QtCore import QUrl
    try:
        url = QUrl("http://user:pass@example.com:8080/path_1?query#anchor")
        result = incdec_number(url, "increment")
        return (result.userName(), result.password(), result.host(), result.port(), result.query(), result.fragment())
    except Exception as e:
        return type(e).__name__

def probe_15_preserve_scheme_and_authority():
    """PRESERVE: Scheme and authority parts must be preserved -> https://example.com/path_1 should remain https://example.com/"""
    from qutebrowser.utils.urlutils import incdec_number, IncDecError
    from PyQt5.QtCore import QUrl
    try:
        url = QUrl("https://example.com/path_1")
        result = incdec_number(url, "increment")
        return (result.scheme(), result.authority())
    except Exception as e:
        return type(e).__name__

def probe_16_segments_parameter_host():
    """O01 [A vs C vs D vs H vs I vs J vs N vs S vs T vs U vs V]: Explicit segments={'host'} with host containing number: http://example1.com/ -> should modify host number"""
    from qutebrowser.utils.urlutils import incdec_number, IncDecError
    from PyQt5.QtCore import QUrl
    try:
        url = QUrl("http://example1.com/")
        result = incdec_number(url, "increment", segments={'host'})
        return result.toString()
    except Exception as e:
        return type(e).__name__

def probe_17_segments_parameter_query():
    """O01 [A vs C vs D vs H vs I vs J vs N vs S vs T vs U vs V]: Explicit segments={'query'} with query containing number: http://example.com/?id=5 -> should modify query number"""
    from qutebrowser.utils.urlutils import incdec_number, IncDecError
    from PyQt5.QtCore import QUrl
    try:
        url = QUrl("http://example.com/?id=5")
        result = incdec_number(url, "increment", segments={'query'})
        return result.toString()
    except Exception as e:
        return type(e).__name__

def probe_18_segments_parameter_anchor():
    """O01 [A vs C vs D vs H vs I vs J vs N vs S vs T vs U vs V]: Explicit segments={'anchor'} with anchor containing number: http://example.com/#section5 -> should modify anchor number"""
    from qutebrowser.utils.urlutils import incdec_number, IncDecError
    from PyQt5.QtCore import QUrl
    try:
        url = QUrl("http://example.com/#section5")
        result = incdec_number(url, "increment", segments={'anchor'})
        return result.toString()
    except Exception as e:
        return type(e).__name__

def probe_19_encoded_triplet_boundary():
    """O01 [A vs C vs D vs H vs I vs J vs N vs S vs T vs U vs V]: Boundary case: %3A10 where 10 is separate from %3A -> should increment 10, not treat as part of encoding"""
    from qutebrowser.utils.urlutils import incdec_number, IncDecError
    from PyQt5.QtCore import QUrl
    try:
        url = QUrl("http://example.com/%3A10")
        result = incdec_number(url, "increment")
        return result.toString()
    except Exception as e:
        return type(e).__name__

def probe_20_percent_encoded_in_query():
    """O01 [A vs C vs D vs H vs I vs J vs N vs S vs T vs U vs V]: Query with encoded characters and numbers: http://example.com/?q=%3A5&x=10 -> should increment 10, not %3A5"""
    from qutebrowser.utils.urlutils import incdec_number, IncDecError
    from PyQt5.QtCore import QUrl
    try:
        url = QUrl("http://example.com/?q=%3A5&x=10")
        result = incdec_number(url, "increment")
        return result.toString()
    except Exception as e:
        return type(e).__name__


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
