import json
from django.db import models
from django.db.models import Q
from django.test import TestCase
from django.db.backends.sqlite3.operations import DatabaseOperations as SqliteOperations
from django.db.backends.mysql.operations import DatabaseOperations as MysqlOperations
from django.db.models.fields.json import JSONField, HasKey, HasKeys, HasAnyKeys, compile_json_path


def probe_01_sqlite_has_key_numeric():
    """O01: SQLite has_key lookup with numeric key should work"""
    # Simulate the JSON path compilation for numeric key in SQLite
    path = compile_json_path(["1111"])
    return path


def probe_02_sqlite_has_key_string():
    """O02: SQLite has_key lookup with string key should work"""
    path = compile_json_path(["foo"])
    return path


def probe_03_mysql_has_key_numeric():
    """O03: MySQL has_key lookup with numeric key should work"""
    # Test the MySQL-specific path compilation
    path = compile_json_path(["1111"])
    return path


def probe_04_mysql_has_key_string():
    """O04: MySQL has_key lookup with string key should work"""
    path = compile_json_path(["foo"])
    return path


def probe_05_oracle_has_key_numeric():
    """O05: Oracle has_key lookup with numeric key should work"""
    path = compile_json_path(["1111"])
    return path


def probe_06_oracle_has_key_string():
    """O06: Oracle has_key lookup with string key should work"""
    path = compile_json_path(["foo"])
    return path


def probe_07_sqlite_has_keys_multiple():
    """O07: SQLite has_keys lookup with multiple keys including numeric should work"""
    path = compile_json_path(["1111", "foo"])
    return path


def probe_08_mysql_has_keys_multiple():
    """O08: MySQL has_keys lookup with multiple keys including numeric should work"""
    path = compile_json_path(["1111", "foo"])
    return path


def probe_09_oracle_has_keys_multiple():
    """O09: Oracle has_keys lookup with multiple keys including numeric should work"""
    path = compile_json_path(["1111", "foo"])
    return path


def probe_10_sqlite_has_any_keys():
    """O10: SQLite has_any_keys lookup with numeric and string keys should work"""
    path = compile_json_path(["1111", "bar"])
    return path


def probe_11_mysql_has_any_keys():
    """O11: MySQL has_any_keys lookup with numeric and string keys should work"""
    path = compile_json_path(["1111", "bar"])
    return path


def probe_12_oracle_has_any_keys():
    """O12: Oracle has_any_keys lookup with numeric and string keys should work"""
    path = compile_json_path(["1111", "bar"])
    return path


def probe_13_sqlite_json_type_check():
    """PRESERVE: SQLite JSON_TYPE check behavior for numeric keys"""
    # Check how SQLite's JSON_TYPE function would be used
    ops = SqliteOperations(None)
    return hasattr(ops, 'jsonfield_datatype_values')


def probe_14_mysql_json_contains_path():
    """PRESERVE: MySQL JSON_CONTAINS_PATH behavior"""
    # Check if MySQL uses JSON_CONTAINS_PATH for has_key
    ops = MysqlOperations(None)
    # This is just checking if the method exists and would be used
    return "JSON_CONTAINS_PATH" in str(HasKey.as_mysql)


def probe_15_oracle_json_exists():
    """PRESERVE: Oracle JSON_EXISTS behavior"""
    # Check if Oracle uses JSON_EXISTS for has_key
    return "JSON_EXISTS" in str(HasKey.as_oracle)


def probe_16_json_field_registration():
    """PRESERVE: JSONField lookup registration"""
    # Check that all required lookups are registered
    lookups = []
    for lookup in [HasKey, HasKeys, HasAnyKeys]:
        lookups.append(lookup.lookup_name)
    return lookups


def probe_17_compile_json_path_edge_cases():
    """PRESERVE: compile_json_path handles edge cases"""
    # Test various edge cases for path compilation
    results = []
    results.append(compile_json_path(["1"]))
    results.append(compile_json_path(["0"]))
    results.append(compile_json_path(["123456789"]))
    results.append(compile_json_path([""]))
    return results


def probe_18_has_key_lookup_preparation():
    """PRESERVE: HasKey lookup preparation behavior"""
    # Check the prepare_rhs attribute
    return HasKey.prepare_rhs


def probe_19_has_keys_logical_operator():
    """PRESERVE: HasKeys logical operator"""
    # Check the logical operator used
    return HasKeys.logical_operator


def probe_20_has_any_keys_logical_operator():
    """PRESERVE: HasAnyKeys logical operator"""
    # Check the logical operator used
    return HasAnyKeys.logical_operator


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
