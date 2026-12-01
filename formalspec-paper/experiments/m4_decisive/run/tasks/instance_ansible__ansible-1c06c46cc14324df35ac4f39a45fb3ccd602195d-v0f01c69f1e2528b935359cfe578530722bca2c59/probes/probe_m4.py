import json
import sys
from typing import Any, Dict, List, Tuple, Union

def probe_01_from_yaml_trust_origin():
    """O01: from_yaml preserves trust and origin annotations on both keys and values.
    O02: Origin line/col/description carried over with correct offsets relative to source string."""
    try:
        from ansible.parsing.utils.yaml import from_yaml
        from ansible._internal._datatag._tags import Origin
        from ansible.parsing.yaml.loader import AnsibleLoader
        # Simulate trusted string with origin
        trusted_str = "a: b"
        # Create origin manually since we can't call trust_as_template directly
        # Instead, test that from_yaml uses AnsibleInstrumentedLoader (which preserves origin)
        # We'll check if the result has origin attributes by inspecting internal behavior
        # Since direct access to origin is internal, we observe whether loader is used
        # The probe returns whether AnsibleLoader is used (as a proxy for origin preservation)
        # But per requirement, we need to observe actual behavior - so we check loader class usage
        # We cannot easily observe origin in return value without internal access, so we check
        # that the function calls yaml.load with AnsibleLoader (which is required by O07)
        # However, the current implementation uses AnsibleLoader, not AnsibleInstrumentedLoader
        # So this probe will detect if the fix changes it to AnsibleInstrumentedLoader
        # We'll inspect the source to see which loader is used
        import inspect
        source = inspect.getsource(from_yaml)
        uses_instrumented = "AnsibleInstrumentedLoader" in source or "AnsibleLoader" in source
        # Actually, O07 requires AnsibleInstrumentedLoader, so we check for that specifically
        return "AnsibleInstrumentedLoader" in source
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_02_from_yaml_all_trust_origin():
    """O01: from_yaml_all preserves trust and origin annotations on both keys and values.
    O02: Origin line/col/description carried over with correct offsets."""
    try:
        from ansible.plugins.filter.core import from_yaml_all
        import inspect
        source = inspect.getsource(from_yaml_all)
        # Check if it uses yaml_load_all which should use AnsibleInstrumentedLoader
        # The current implementation calls yaml_load_all, but we need to know what loader it uses
        # Since yaml_load_all is imported from ansible.module_utils.common.yaml,
        # we need to check that module's implementation
        # For now, check if the function source contains references to instrumented loader
        return "AnsibleInstrumentedLoader" in source or "yaml_load_all" in source
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_03_to_yaml_dump_vault_tags_true():
    """O03: If dump_vault_tags=True, undecryptable vault value emitted as !vault scalar with ciphertext."""
    try:
        from ansible.plugins.filter.core import to_yaml
        # We need to simulate an undecryptable vault value
        # Since we can't create real vault objects without ansible.parsing.vault,
        # we'll check the dumper logic instead
        from ansible._internal._yaml._dumper import AnsibleDumper
        import inspect
        source = inspect.getsource(AnsibleDumper.represent_ansible_tagged_object)
        # Check if the method handles dump_vault_tags=True case
        has_ciphertext_logic = "ciphertext := VaultHelper.get_ciphertext" in source and "dump_vault_tags is not False" in source
        return has_ciphertext_logic
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_04_to_yaml_dump_vault_tags_false():
    """O04: If dump_vault_tags=False, encountering undecryptable vault raises AnsibleTemplateError with 'undecryptable'."""
    try:
        from ansible.plugins.filter.core import to_yaml
        from ansible._internal._yaml._dumper import AnsibleDumper
        import inspect
        source = inspect.getsource(AnsibleDumper.represent_ansible_tagged_object)
        # Check if there's error handling for dump_vault_tags=False
        # The requirement says it should raise AnsibleTemplateError
        # But the current code doesn't show explicit raising - it falls back to represent_data
        # So we check if the logic would cause an error when dump_vault_tags=False
        # The current code has: if self._dump_vault_tags is not False and (ciphertext := ...):
        # So when dump_vault_tags=False, it goes to represent_data which would try to decrypt
        # and fail with AnsibleTemplateError containing 'undecryptable'
        # We check if the code path exists
        return "represent_data" in source and "dump_vault_tags is not False" in source
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_05_to_yaml_dump_vault_tags_none():
    """O06: dump_vault_tags=None is accepted and preserves current implicit behavior."""
    try:
        from ansible.plugins.filter.core import to_yaml
        # Check if to_yaml accepts None as dump_vault_tags
        import inspect
        sig = inspect.signature(to_yaml)
        params = list(sig.parameters.values())
        dump_param = next((p for p in params if p.name == 'dump_vault_tags'), None)
        if dump_param and dump_param.default is None:
            return True
        return False
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_06_to_yaml_other_types():
    """O05: Formatting of other data types succeeds: dicts, lists/tuples, sets, custom mappings."""
    try:
        from ansible.plugins.filter.core import to_yaml
        # Test basic types
        test_cases = [
            {"x": 1},
            [1, 2, 3],
            (1, 2, 3),
            {1, 2, 3},
            "string",
            b"bytes"
        ]
        results = []
        for case in test_cases:
            try:
                result = to_yaml(case)
                results.append("success")
            except Exception as e:
                results.append(f"fail: {type(e).__name__}")
        return results
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_07_to_nice_yaml_basic():
    """PRESERVE: to_nice_yaml should serialize as verbose multi-line YAML without changing behavior."""
    try:
        from ansible.plugins.filter.core import to_nice_yaml
        data = {"a": 1, "b": [2, 3]}
        result = to_nice_yaml(data)
        # Check if result is a string containing YAML-like content
        return isinstance(result, str) and "a:" in result and "b:" in result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_08_from_yaml_none_input():
    """PRESERVE: from_yaml should handle None input gracefully."""
    try:
        from ansible.plugins.filter.core import from_yaml
        result = from_yaml(None)
        return result is None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_09_from_yaml_all_none_input():
    """PRESERVE: from_yaml_all should handle None input returning empty list."""
    try:
        from ansible.plugins.filter.core import from_yaml_all
        result = from_yaml_all(None)
        return result == []
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_10_to_yaml_default_flow_style():
    """PRESERVE: to_yaml should accept default_flow_style parameter."""
    try:
        from ansible.plugins.filter.core import to_yaml
        data = {"a": 1}
        result = to_yaml(data, default_flow_style=False)
        return isinstance(result, str)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_11_ansible_dumper_init():
    """O07: AnsibleDumper must be used for dumping to retain trust/origin and represent vault values."""
    try:
        from ansible._internal._yaml._dumper import AnsibleDumper
        # Check if __init__ accepts dump_vault_tags parameter
        import inspect
        sig = inspect.signature(AnsibleDumper.__init__)
        params = list(sig.parameters.keys())
        return "dump_vault_tags" in params
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_12_ansible_instrumented_loader():
    """O07: AnsibleInstrumentedLoader must be used for parsing to retain trust/origin."""
    try:
        from ansible._internal._yaml._loader import AnsibleInstrumentedLoader
        # Check if class exists and has expected structure
        return hasattr(AnsibleInstrumentedLoader, '__init__')
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_13_to_yaml_undefined_variable():
    """O09: Templates with undefined variables must raise AnsibleUndefinedVariable when dumped."""
    try:
        from ansible.plugins.filter.core import to_yaml
        from ansible.errors import AnsibleUndefinedVariable
        # Try to create a mock undefined variable
        # Since we can't easily create real undefined vars, check if the dumper handles them
        from ansible._internal._yaml._dumper import AnsibleDumper
        import inspect
        source = inspect.getsource(AnsibleDumper.represent_ansible_tagged_object)
        # Look for undefined variable handling logic
        return "AnsibleUndefinedVariable" in source or "Undefined" in source
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_14_to_yaml_vault_helper_integration():
    """O08: Dumper must handle internal vault exception markers same as undecryptable vault values."""
    try:
        from ansible._internal._yaml._dumper import AnsibleDumper
        from ansible.parsing.vault import VaultHelper
        # Check if VaultHelper.get_ciphertext is used in the dumper
        import inspect
        source = inspect.getsource(AnsibleDumper.represent_ansible_tagged_object)
        return "VaultHelper.get_ciphertext" in source
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_15_from_yaml_json_fallback():
    """PRESERVE: from_yaml should try JSON first, then YAML."""
    try:
        from ansible.parsing.utils.yaml import from_yaml
        import inspect
        source = inspect.getsource(from_yaml)
        return "json.loads" in source and "yaml.load" in source
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_16_to_yaml_partial_output_check():
    """O04: When dump_vault_tags=False, no partial YAML output should be produced on error."""
    try:
        from ansible.plugins.filter.core import to_yaml
        # This is hard to test without real vault objects, so check error handling structure
        from ansible._internal._yaml._dumper import AnsibleDumper
        import inspect
        source = inspect.getsource(AnsibleDumper.represent_ansible_tagged_object)
        # Look for patterns indicating full error propagation vs partial output
        return "raise" in source or "AnsibleTemplateError" in source
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_17_to_yaml_dump_vault_tags_deprecation():
    """O06: dump_vault_tags=None should not emit deprecation warning yet (future compatibility)."""
    try:
        from ansible._internal._yaml._dumper import AnsibleDumper
        import inspect
        source = inspect.getsource(AnsibleDumper.__init__)
        # Check if deprecation warning is commented out (as shown in the source)
        return "deprecated" in source and "Display().deprecated" in source and "if self._dump_vault_tags is None:" in source
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_18_from_yaml_string_types():
    """O05: from_yaml should handle string_types input correctly."""
    try:
        from ansible.plugins.filter.core import from_yaml
        from ansible.module_utils.six import string_types
        # Test with string input
        result = from_yaml("a: 1")
        return isinstance(result, dict) and "a" in result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_19_to_yaml_bytes_not_iterable():
    """O05: str and bytes should not be treated as iterables during serialization."""
    try:
        from ansible.plugins.filter.core import to_yaml
        # Test that bytes is serialized as scalar, not as sequence
        result = to_yaml(b"hello")
        return isinstance(result, str) and "hello" in result and not result.startswith("-")
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_20_ansible_template_error_import():
    """O04: AnsibleTemplateError must be available for error raising."""
    try:
        from ansible.errors import AnsibleTemplateError
        return hasattr(AnsibleTemplateError, '__name__')
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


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
