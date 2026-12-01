import sys
import os

def probe_01_ident_parameter_accepted_for_non_bcrypt():
    """O01: Expose an optional ‘ident’ parameter in the password-hashing filter API used to generate “blowfish/BCrypt” hashes; for non-BCrypt algorithms this parameter is accepted but has no effect."""
    from ansible.plugins.filter.core import get_encrypted_password
    # Try with sha512 and ident='2a' - should not fail and ident should be ignored
    result = get_encrypted_password("password", hashtype="sha512", ident="2a")
    # Observe that result starts with $6$ (sha512 crypt) not $2a$
    return result[:3]

def probe_02_ident_parameter_accepted_for_bcrypt():
    """O01: Expose an optional ‘ident’ parameter in the password-hashing filter API used to generate “blowfish/BCrypt” hashes."""
    from ansible.plugins.filter.core import get_encrypted_password
    # Try with bcrypt and ident='2a' - should not raise exception
    try:
        result = get_encrypted_password("password", hashtype="blowfish", ident="2a")
        return "success"
    except TypeError as e:
        if "unexpected keyword argument" in str(e):
            return "missing_ident_param"
        return f"type_error_{str(e)[:20]}"
    except Exception as e:
        return f"other_error_{type(e).__name__}"

def probe_03_ident_values_2_2a_2y_2b_accepted():
    """O01: Accept the values ‘2’, ‘2a’, ‘2y’, and ‘2b’ for the BCrypt variant selector."""
    from ansible.plugins.filter.core import get_encrypted_password
    results = {}
    for ident in ["2", "2a", "2y", "2b"]:
        try:
            result = get_encrypted_password("test", hashtype="blowfish", ident=ident)
            results[ident] = result[:4]  # first 4 chars to see prefix
        except Exception as e:
            results[ident] = f"error_{type(e).__name__}"
    return results

def probe_04_backward_compatibility_no_ident():
    """PRESERVE: Preserve backward compatibility: callers that don’t pass ‘ident’ continue to get the same outputs they received previously for all algorithms, including BCrypt."""
    from ansible.plugins.filter.core import get_encrypted_password
    # Without ident parameter, should produce same hash format as before
    result = get_encrypted_password("password", hashtype="blowfish")
    return result[:4]  # Should be "$2a$" or "$2b$" depending on current default

def probe_05_backward_compatibility_non_bcrypt_no_ident():
    """PRESERVE: Preserve backward compatibility for non-BCrypt algorithms when no ident is provided."""
    from ansible.plugins.filter.core import get_encrypted_password
    # sha512 should still start with $6$
    result = get_encrypted_password("password", hashtype="sha512")
    return result[:3]

def probe_06_default_ident_is_2a_for_bcrypt():
    """O01: When ‘encrypt=bcrypt’ is requested and no ‘ident’ parameter is supplied, default to the value `'2a'`."""
    from ansible.plugins.filter.core import get_encrypted_password
    result = get_encrypted_password("test", hashtype="blowfish")
    # Check if it starts with $2a$ (the new default) rather than $2b$ (old default)
    return result[:4]

def probe_07_ident_propagated_to_underlying_implementation():
    """O01: Ensure the filter’s ‘get_encrypted_password(...)’ entry point propagates any provided ‘ident’ through to the underlying hashing implementation."""
    from ansible.plugins.filter.core import get_encrypted_password
    # We can't directly observe internal propagation, but we can check if output reflects ident
    # This is covered by other probes, so we check round-trip with salt/rounds
    result = get_encrypted_password("test", hashtype="blowfish", ident="2y", salt="abcd1234abcd1234abcd1234", rounds=10)
    return result[:4]

def probe_08_ident_honored_in_passlib_backend():
    """O01: Honor ‘ident’ in both available backends used by the hasher (passlib-backed and crypt-backed paths)."""
    from ansible.plugins.filter.core import get_encrypted_password
    # Try to trigger passlib path (if available) with ident
    try:
        result = get_encrypted_password("test", hashtype="blowfish", ident="2b")
        return result[:4]
    except Exception as e:
        return f"passlib_error_{type(e).__name__}"

def probe_09_ident_honored_in_crypt_backend():
    """O01: Honor ‘ident’ in both available backends used by the hasher (passlib-backed and crypt-backed paths)."""
    from ansible.plugins.filter.core import get_encrypted_password
    # Try to trigger crypt path (if available) with ident
    try:
        result = get_encrypted_password("test", hashtype="blowfish", ident="2a")
        return result[:4]
    except Exception as e:
        return f"crypt_error_{type(e).__name__}"

def probe_10_ident_composition_with_salt():
    """O01: Keep composition with ‘salt’ and ‘rounds’ unchanged: ‘ident’ can be combined with those options for BCrypt without changing their existing semantics."""
    from ansible.plugins.filter.core import get_encrypted_password
    # Use explicit salt and ident together
    result1 = get_encrypted_password("test", hashtype="blowfish", ident="2a", salt="abcd1234abcd1234abcd1234")
    result2 = get_encrypted_password("test", hashtype="blowfish", ident="2b", salt="abcd1234abcd1234abcd1234")
    return {
        "2a_with_salt": result1[:4],
        "2b_with_salt": result2[:4],
        "same_salt": result1[4:] == result2[4:]  # salt portion should be same
    }

def probe_11_ident_composition_with_rounds():
    """O01: Keep composition with ‘salt’ and ‘rounds’ unchanged: ‘ident’ can be combined with those options for BCrypt without changing their existing semantics."""
    from ansible.plugins.filter.core import get_encrypted_password
    # Use explicit rounds and ident together
    result1 = get_encrypted_password("test", hashtype="blowfish", ident="2y", rounds=12)
    result2 = get_encrypted_password("test", hashtype="blowfish", ident="2b", rounds=12)
    return {
        "2y_with_rounds": result1[:4],
        "2b_with_rounds": result2[:4],
        "both_have_rounds": "rounds=" in result1 or "rounds=" in result2
    }

def probe_12_ident_none_value_handling():
    """O01: Expose an optional ‘ident’ parameter - should handle None gracefully."""
    from ansible.plugins.filter.core import get_encrypted_password
    try:
        result = get_encrypted_password("test", hashtype="blowfish", ident=None)
        return result[:4]
    except Exception as e:
        return f"none_error_{type(e).__name__}"

def probe_13_ident_empty_string_handling():
    """O01: Expose an optional ‘ident’ parameter - should handle empty string."""
    from ansible.plugins.filter.core import get_encrypted_password
    try:
        result = get_encrypted_password("test", hashtype="blowfish", ident="")
        return result[:4]
    except Exception as e:
        return f"empty_error_{type(e).__name__}"

def probe_14_ident_invalid_value_handling():
    """O01: Accept only the values ‘2’, ‘2a’, ‘2y’, and ‘2b’ - invalid values should cause error."""
    from ansible.plugins.filter.core import get_encrypted_password
    try:
        result = get_encrypted_password("test", hashtype="blowfish", ident="3x")
        return result[:4]
    except Exception as e:
        return f"invalid_error_{type(e).__name__}"

def probe_15_ident_case_insensitive_handling():
    """O01: Accept the values ‘2’, ‘2a’, ‘2y’, and ‘2b’ - should handle case variations."""
    from ansible.plugins.filter.core import get_encrypted_password
    results = {}
    for ident in ["2A", "2Y", "2B"]:
        try:
            result = get_encrypted_password("test", hashtype="blowfish", ident=ident)
            results[ident] = result[:4]
        except Exception as e:
            results[ident] = f"error_{type(e).__name__}"
    return results

def probe_16_ident_with_salt_size():
    """O01: Keep composition with ‘salt’ and ‘rounds’ unchanged - also test with salt_size."""
    from ansible.plugins.filter.core import get_encrypted_password
    try:
        result = get_encrypted_password("test", hashtype="blowfish", ident="2a", salt_size=16)
        return result[:4]
    except Exception as e:
        return f"saltsize_error_{type(e).__name__}"

def probe_17_ident_in_password_lookup_workflow():
    """O01: Support ‘ident’ end to end in the password lookup workflow when ‘encrypt=bcrypt’."""
    # This requires the do_encrypt function which is used in password lookup
    from ansible.utils.encrypt import do_encrypt
    try:
        result = do_encrypt("test", "bcrypt", salt="abcd1234abcd1234abcd1234", salt_size=22)
        # Without ident param, should use default
        return result[:4]
    except Exception as e:
        return f"do_encrypt_error_{type(e).__name__}"

def probe_18_ident_propagation_to_do_encrypt():
    """O01: Ensure the filter’s ‘get_encrypted_password(...)’ entry point propagates any provided ‘ident’ through to the underlying hashing implementation."""
    # Test that get_encrypted_password with ident eventually calls do_encrypt with ident
    # Since we can't observe internal calls, we check that output differs with different idents
    from ansible.plugins.filter.core import get_encrypted_password
    result_a = get_encrypted_password("test", hashtype="blowfish", ident="2a")
    result_b = get_encrypted_password("test", hashtype="blowfish", ident="2b")
    return {
        "2a_prefix": result_a[:4],
        "2b_prefix": result_b[:4],
        "different_prefixes": result_a[:4] != result_b[:4]
    }

def probe_19_ident_with_unicode_password():
    """O01: Handle unicode passwords correctly with ident parameter."""
    from ansible.plugins.filter.core import get_encrypted_password
    try:
        result = get_encrypted_password(u"pässwörd", hashtype="blowfish", ident="2y")
        return result[:4]
    except Exception as e:
        return f"unicode_error_{type(e).__name__}"

def probe_20_ident_empty_password():
    """O01: Handle empty password correctly with ident parameter."""
    from ansible.plugins.filter.core import get_encrypted_password
    try:
        result = get_encrypted_password("", hashtype="blowfish", ident="2a")
        return result[:4]
    except Exception as e:
        return f"empty_password_error_{type(e).__name__}"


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
