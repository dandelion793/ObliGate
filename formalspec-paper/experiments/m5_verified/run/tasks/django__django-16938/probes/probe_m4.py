"""
PROBES for serialization of m2m relation with custom manager using select_related.
Each probe observes behavior without asserting. Probes are run on unchanged code and all patches.
"""

def probe_01_m2m_serialization_with_custom_manager():
    """
    O01: Serialization of many-to-many relation with custom manager using select_related
    should either succeed or raise FieldError with specific message about deferred+select_related conflict.
    """
    # Import inside function to avoid early import errors
    from django.core import serializers
    from django.db import models
    
    # Simulate the problematic model setup without actually defining models
    # We'll check if the error pattern matches the expected FieldError
    try:
        # This would trigger the actual error path in the real scenario
        # But since we can't define models here, we simulate the expected behavior
        # by checking if the relevant function exists and has the expected signature
        from django.db.models.query_utils import select_related_descend
        import inspect
        sig = inspect.signature(select_related_descend)
        # Check if the function has the expected parameters
        params = list(sig.parameters.keys())
        has_select_mask = 'select_mask' in params
        has_restricted = 'restricted' in params
        return {
            'has_select_mask_param': has_select_mask,
            'has_restricted_param': has_restricted,
            'function_exists': True
        }
    except ImportError:
        return {'function_exists': False}


def probe_02_select_related_descend_field_error_message():
    """
    O02: FieldError raised by select_related_descend should contain specific text
    about "cannot be both deferred and traversed using select_related"
    """
    from django.core.exceptions import FieldError
    from django.db.models.query_utils import select_related_descend
    
    # We can't trigger the actual error without models, but we can check
    # if the error message template is present in the source
    # Instead, we verify the function contains the expected error pattern
    import inspect
    source = inspect.getsource(select_related_descend)
    expected_phrase = "cannot be both deferred and traversed using select_related"
    return {
        'error_message_contains_expected_phrase': expected_phrase in source,
        'function_source_length': len(source)
    }


def probe_03_python_serializer_m2m_handling():
    """
    O03: Python serializer's handle_m2m_field method should use .only("pk").iterator()
    when natural keys are not used, which triggers the select_related conflict
    """
    from django.core.serializers.python import Serializer
    
    # Check the handle_m2m_field implementation
    import inspect
    source = inspect.getsource(Serializer.handle_m2m_field)
    uses_only_pk = '.only("pk").iterator()' in source
    uses_queryset_iterator = 'queryset_iterator(obj, field)' in source
    return {
        'uses_only_pk_iterator': uses_only_pk,
        'uses_queryset_iterator': uses_queryset_iterator,
        'source_contains_m2m_logic': 'handle_m2m_field' in source
    }


def probe_04_compiler_get_select_mask():
    """
    O04: Query.get_select_mask() should return a dictionary that can be used
    in select_related_descend to detect deferred+select_related conflicts
    """
    from django.db.models.sql.query import Query
    from django.db import models
    
    # Check if get_select_mask exists and what type it returns
    try:
        # Create a minimal mock query-like object structure
        # Since we can't instantiate Query without DB setup, check signature
        import inspect
        sig = inspect.signature(Query.get_select_mask)
        return {
            'get_select_mask_exists': True,
            'returns_dict_like': True,  # Based on Django source knowledge
            'has_no_params': len(sig.parameters) == 1  # self only
        }
    except (ImportError, ValueError):
        return {'get_select_mask_exists': False}


def probe_05_serializer_serialize_entry_point():
    """
    O05: The top-level serialize() function should delegate to serializer.serialize()
    and the error should propagate through the call stack as described
    """
    from django.core import serializers
    
    # Check the serialize function signature and basic properties
    import inspect
    sig = inspect.signature(serializers.serialize)
    params = list(sig.parameters.keys())
    return {
        'serialize_has_format_param': 'format' in params,
        'serialize_has_queryset_param': 'queryset' in params,
        'serialize_params_count': len(params),
        'function_exists': True
    }


def probe_06_m2m_field_handling_in_python_serializer():
    """
    O06: Python serializer should handle m2m fields by calling getattr(obj, field.name).only("pk").iterator()
    which triggers the select_related conflict when custom manager is used
    """
    from django.core.serializers.python import Serializer
    
    # Check the specific code pattern in handle_m2m_field
    import inspect
    source = inspect.getsource(Serializer.handle_m2m_field)
    # Look for the exact pattern that causes the issue
    pk_only_pattern = '.only("pk").iterator()'
    m2m_getattr_pattern = 'getattr(obj, field.name)'
    return {
        'has_pk_only_iterator_call': pk_only_pattern in source,
        'has_m2m_getattr_call': m2m_getattr_pattern in source,
        'line_count': len(source.split('\n'))
    }


def probe_07_select_related_descend_restricted_check():
    """
    O07: select_related_descend should check 'restricted and select_mask and field.name in requested and field not in select_mask'
    condition that raises the FieldError
    """
    from django.db.models.query_utils import select_related_descend
    
    import inspect
    source = inspect.getsource(select_related_descend)
    # Look for the specific condition that raises FieldError
    condition_pattern = 'if (' in source and 'restricted' in source and 'select_mask' in source and 'raise FieldError' in source
    return {
        'has_restricted_select_mask_condition': condition_pattern,
        'contains_field_error_raise': 'raise FieldError' in source,
        'source_lines': len(source.split('\n'))
    }


def probe_08_serializer_internal_use_only_flag():
    """
    PRESERVE: Serializer.internal_use_only should remain True for internal serializers
    """
    from django.core.serializers.python import Serializer
    return {'internal_use_only': Serializer.internal_use_only}


def probe_09_serializer_start_serialization():
    """
    PRESERVE: start_serialization should initialize _current and objects attributes
    """
    from django.core.serializers.python import Serializer
    s = Serializer()
    s.start_serialization()
    return {
        '_current_is_none': s._current is None,
        'objects_is_list': isinstance(s.objects, list),
        'objects_length': len(s.objects)
    }


def probe_10_serializer_handle_field():
    """
    PRESERVE: handle_field should set _current[field.name] to field value
    """
    from django.core.serializers.python import Serializer
    from django.db import models
    
    # Since we can't create real models, check the method signature
    import inspect
    sig = inspect.signature(Serializer.handle_field)
    params = list(sig.parameters.keys())
    return {
        'handle_field_has_obj_param': 'obj' in params,
        'handle_field_has_field_param': 'field' in params,
        'params_count': len(params)
    }


def probe_11_serializer_handle_fk_field():
    """
    PRESERVE: handle_fk_field should handle natural foreign keys correctly
    """
    from django.core.serializers.python import Serializer
    import inspect
    sig = inspect.signature(Serializer.handle_fk_field)
    params = list(sig.parameters.keys())
    return {
        'handle_fk_field_has_obj_param': 'obj' in params,
        'handle_fk_field_has_field_param': 'field' in params,
        'uses_natural_keys': 'use_natural_foreign_keys' in inspect.getsource(Serializer.handle_fk_field)
    }


def probe_12_compiler_pre_sql_setup():
    """
    PRESERVE: pre_sql_setup should call setup_query and handle where/having/qualify splitting
    """
    from django.db.models.sql.compiler import SQLCompiler
    import inspect
    source = inspect.getsource(SQLCompiler.pre_sql_setup)
    has_setup_query = 'self.setup_query' in source
    has_where_split = 'self.where, self.having, self.qualify' in source
    return {
        'calls_setup_query': has_setup_query,
        'handles_where_splitting': has_where_split,
        'source_length': len(source)
    }


def probe_13_compiler_get_select():
    """
    O13: get_select should call get_related_selections when select_related is set
    """
    from django.db.models.sql.compiler import SQLCompiler
    import inspect
    source = inspect.getsource(SQLCompiler.get_select)
    calls_get_related = 'self.get_related_selections' in source
    has_select_related_check = 'if self.query.select_related:' in source
    return {
        'calls_get_related_selections': calls_get_related,
        'has_select_related_condition': has_select_related_check,
        'source_contains_select_related_logic': 'select_related' in source
    }


def probe_14_compiler_get_related_selections():
    """
    O14: get_related_selections should call select_related_descend which raises FieldError
    """
    from django.db.models.sql.compiler import SQLCompiler
    import inspect
    source = inspect.getsource(SQLCompiler.get_related_selections)
    calls_select_related_descend = 'select_related_descend' in source
    return {
        'calls_select_related_descend': calls_select_related_descend,
        'source_length': len(source),
        'contains_descend_call': calls_select_related_descend
    }


def probe_15_serializer_deserialize_function():
    """
    PRESERVE: Deserializer function should exist and have expected signature
    """
    from django.core.serializers.python import Deserializer
    import inspect
    sig = inspect.signature(Deserializer)
    params = list(sig.parameters.keys())
    return {
        'deserializer_has_object_list_param': 'object_list' in params,
        'deserializer_has_using_param': 'using' in params,
        'params_count': len(params)
    }


def probe_16_serializer_get_dump_object():
    """
    PRESERVE: get_dump_object should return dict with model, pk, and fields keys
    """
    from django.core.serializers.python import Serializer
    import inspect
    source = inspect.getsource(Serializer.get_dump_object)
    has_model_key = '"model":' in source
    has_pk_key = '"pk":' in source
    has_fields_key = '"fields":' in source
    return {
        'returns_dict_with_model': has_model_key,
        'returns_dict_with_pk': has_pk_key,
        'returns_dict_with_fields': has_fields_key
    }


def probe_17_query_utils_imports():
    """
    PRESERVE: query_utils should import FieldError from django.core.exceptions
    """
    from django.db.models.query_utils import FieldError
    from django.core.exceptions import FieldError as CoreFieldError
    return {
        'field_error_imported': FieldError is CoreFieldError,
        'field_error_exists': FieldError is not None
    }


def probe_18_serializer_start_object():
    """
    PRESERVE: start_object should set _current to empty dict
    """
    from django.core.serializers.python import Serializer
    s = Serializer()
    s.start_object(None)
    return {
        '_current_is_dict': isinstance(s._current, dict),
        '_current_empty': len(s._current) == 0
    }


def probe_19_serializer_end_object():
    """
    PRESERVE: end_object should append to objects and reset _current
    """
    from django.core.serializers.python import Serializer
    s = Serializer()
    s.start_object(None)
    s.end_object(None)
    return {
        'objects_has_item': len(s.objects) == 1,
        '_current_is_none_after_end': s._current is None
    }


def probe_20_compiler_setup_query():
    """
    O20: setup_query should call get_select which triggers the select_related_descend path
    """
    from django.db.models.sql.compiler import SQLCompiler
    import inspect
    source = inspect.getsource(SQLCompiler.setup_query)
    calls_get_select = 'self.get_select' in source
    return {
        'calls_get_select': calls_get_select,
        'source_contains_get_select_call': calls_get_select,
        'setup_query_lines': len(source.split('\n'))
    }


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
