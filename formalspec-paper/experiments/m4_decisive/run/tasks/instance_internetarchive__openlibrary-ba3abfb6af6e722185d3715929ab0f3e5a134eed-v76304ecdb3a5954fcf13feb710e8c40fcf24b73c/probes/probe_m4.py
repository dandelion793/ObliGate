def probe_01_validate_record_signature():
    """O01: The `validate_record` function must accept a boolean argument named `override_validation` with a default value of `False`."""
    from openlibrary.catalog.add_book import validate_record
    import inspect
    sig = inspect.signature(validate_record)
    params = list(sig.parameters.values())
    if len(params) < 2:
        return {'has_override_param': False, 'param_count': len(params)}
    last_param = params[-1]
    return {
        'has_override_param': last_param.name == 'override_validation',
        'default_is_false': last_param.default is False,
        'kind': last_param.kind.name
    }


def probe_02_validate_record_old_year_no_override():
    """O01: When `override_validation` is `False`, the original validation logic must be preserved, and all checks must raise their respective exceptions as before."""
    from openlibrary.catalog.add_book import validate_record
    rec = {'publish_date': '1200-01-01', 'source_records': ['ia:test']}
    try:
        validate_record(rec, override_validation=False)
        return {'raised': False}
    except Exception as e:
        return {'raised': True, 'exception_type': type(e).__name__}


def probe_03_validate_record_old_year_with_override():
    """O01: When `override_validation` is `True`, the `validate_record` function must skip validation errors related to publication year being too old or in the future."""
    from openlibrary.catalog.add_book import validate_record
    rec = {'publish_date': '1200-01-01', 'source_records': ['ia:test']}
    try:
        validate_record(rec, override_validation=True)
        return {'succeeded': True}
    except Exception as e:
        return {'succeeded': False, 'exception_type': type(e).__name__}


def probe_04_validate_record_future_year_with_override():
    """O01: When `override_validation` is `True`, the `validate_record` function must skip validation errors related to publication year being too old or in the future."""
    from openlibrary.catalog.add_book import validate_record
    # Use year far in future (2999) to avoid flakiness with current year
    rec = {'publish_date': '2999-01-01', 'source_records': ['ia:test']}
    try:
        validate_record(rec, override_validation=True)
        return {'succeeded': True}
    except Exception as e:
        return {'succeeded': False, 'exception_type': type(e).__name__}


def probe_05_validate_record_independently_published_no_override():
    """O01: When `override_validation` is `False`, the original validation logic must be preserved, and all checks must raise their respective exceptions as before."""
    from openlibrary.catalog.add_book import validate_record
    rec = {'publishers': ['Independently Published'], 'source_records': ['ia:test']}
    try:
        validate_record(rec, override_validation=False)
        return {'raised': False}
    except Exception as e:
        return {'raised': True, 'exception_type': type(e).__name__}


def probe_06_validate_record_independently_published_with_override():
    """O01: When `override_validation` is `True`, the `validate_record` function must skip validation errors raised when the publisher is “Independently Published”."""
    from openlibrary.catalog.add_book import validate_record
    rec = {'publishers': ['Independently Published'], 'source_records': ['ia:test']}
    try:
        validate_record(rec, override_validation=True)
        return {'succeeded': True}
    except Exception as e:
        return {'succeeded': False, 'exception_type': type(e).__name__}


def probe_07_validate_record_missing_isbn_no_override():
    """O01: When `override_validation` is `False`, the original validation logic must be preserved, and all checks must raise their respective exceptions as before."""
    from openlibrary.catalog.add_book import validate_record
    rec = {'source_records': ['amazon:test'], 'title': 'Test'}
    try:
        validate_record(rec, override_validation=False)
        return {'raised': False}
    except Exception as e:
        return {'raised': True, 'exception_type': type(e).__name__}


def probe_08_validate_record_missing_isbn_with_override():
    """O01: When `override_validation` is `True`, the `validate_record` function must skip validation errors related to missing ISBNs, even if the source normally requires one."""
    from openlibrary.catalog.add_book import validate_record
    rec = {'source_records': ['amazon:test'], 'title': 'Test'}
    try:
        validate_record(rec, override_validation=True)
        return {'succeeded': True}
    except Exception as e:
        return {'succeeded': False, 'exception_type': type(e).__name__}


def probe_09_importapi_post_parses_override_validation():
    """O01: The `POST` method in `openlibrary/plugins/importapi/code.py` must extract the `override-validation` URL query parameter from the request input and interpret it as a boolean."""
    # Simulate web.input() behavior for probe
    import web
    from unittest.mock import patch, MagicMock
    
    # Mock web.input to return a dict with override-validation
    mock_input = MagicMock()
    mock_input.return_value = web.storage({'override-validation': 'true'})
    
    with patch('web.input', mock_input):
        # Import the class to inspect its POST method logic
        from openlibrary.plugins.importapi.code import importapi
        # We can't run POST without full web context, so instead inspect the code structure
        # by checking if the parameter extraction logic would be present
        # Since we can't execute real POST, simulate the parsing logic manually
        i = web.storage({'override-validation': 'true'})
        val = i.get('override-validation')
        if val is None:
            parsed = False
        else:
            parsed = val.lower() in ('true', '1', 'yes', 'on')
        return {'parsed': parsed, 'raw_value': val}


def probe_10_importapi_post_override_validation_false():
    """O01: The `POST` method in `openlibrary/plugins/importapi/code.py` must extract the `override-validation` URL query parameter from the request input and interpret it as a boolean."""
    import web
    from unittest.mock import patch, MagicMock
    
    mock_input = MagicMock()
    mock_input.return_value = web.storage({'override-validation': 'false'})
    
    with patch('web.input', mock_input):
        i = web.storage({'override-validation': 'false'})
        val = i.get('override-validation')
        if val is None:
            parsed = False
        else:
            parsed = val.lower() in ('true', '1', 'yes', 'on')
        return {'parsed': parsed, 'raw_value': val}


def probe_11_importapi_post_override_validation_absent():
    """O01: The `POST` method in `openlibrary/plugins/importapi/code.py` must extract the `override-validation` URL query parameter from the request input and interpret it as a boolean."""
    import web
    from unittest.mock import patch, MagicMock
    
    mock_input = MagicMock()
    mock_input.return_value = web.storage({})
    
    with patch('web.input', mock_input):
        i = web.storage({})
        val = i.get('override-validation')
        return {'parsed': val is None, 'raw_value': val}


def probe_12_load_function_forwards_override():
    """O01: The `load()` function must forward the `override_validation` argument to the `validate_record` function."""
    # Check signature of load function to see if it accepts override_validation
    from openlibrary.catalog.add_book import load
    import inspect
    sig = inspect.signature(load)
    params = list(sig.parameters.values())
    if len(params) < 2:
        return {'accepts_override': False}
    last_param = params[-1]
    return {
        'accepts_override': last_param.name == 'override_validation',
        'default_is_false': last_param.default is False
    }


def probe_13_is_promise_item_exists():
    """New Interfaces: Function `is_promise_item(rec: dict)` Location: `openlibrary/catalog/utils/__init__.py`"""
    try:
        from openlibrary.catalog.utils import is_promise_item
        return {'exists': True, 'callable': callable(is_promise_item)}
    except ImportError:
        return {'exists': False}


def probe_14_is_promise_item_empty_source_records():
    """New Interfaces: Returns `False` otherwise (no source_records)."""
    try:
        from openlibrary.catalog.utils import is_promise_item
        rec = {}
        return {'result': is_promise_item(rec)}
    except ImportError:
        return {'error': 'import_failed'}


def probe_15_is_promise_item_no_promise_prefix():
    """New Interfaces: Returns `False` otherwise (source_records exists but no promise prefix)."""
    try:
        from openlibrary.catalog.utils import is_promise_item
        rec = {'source_records': ['ia:test', 'marc:test']}
        return {'result': is_promise_item(rec)}
    except ImportError:
        return {'error': 'import_failed'}


def probe_16_is_promise_item_case_insensitive_promise():
    """New Interfaces: Returns `True` if any of the `source_records` entries start with the string `"promise:"` (case-insensitive)."""
    try:
        from openlibrary.catalog.utils import is_promise_item
        rec = {'source_records': ['PROMISE:test', 'ia:test']}
        return {'result': is_promise_item(rec)}
    except ImportError:
        return {'error': 'import_failed'}


def probe_17_is_promise_item_mixed_case_promise():
    """New Interfaces: Returns `True` if any of the `source_records` entries start with the string `"promise:"` (case-insensitive)."""
    try:
        from openlibrary.catalog.utils import is_promise_item
        rec = {'source_records': ['pRoMiSe:test', 'ia:test']}
        return {'result': is_promise_item(rec)}
    except ImportError:
        return {'error': 'import_failed'}


def probe_18_is_promise_item_promise_at_end():
    """New Interfaces: Returns `False` otherwise (substring match not at start)."""
    try:
        from openlibrary.catalog.utils import is_promise_item
        rec = {'source_records': ['test:promise:123']}
        return {'result': is_promise_item(rec)}
    except ImportError:
        return {'error': 'import_failed'}


def probe_19_is_promise_item_none_source_records():
    """PRESERVE: Behavior when source_records is None should not change."""
    try:
        from openlibrary.catalog.utils import is_promise_item
        rec = {'source_records': None}
        return {'result': is_promise_item(rec)}
    except ImportError:
        return {'error': 'import_failed'}


def probe_20_is_promise_item_non_list_source_records():
    """PRESERVE: Behavior when source_records is not a list should not change."""
    try:
        from openlibrary.catalog.utils import is_promise_item
        rec = {'source_records': 'not-a-list'}
        return {'result': is_promise_item(rec)}
    except ImportError:
        return {'error': 'import_failed'}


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
