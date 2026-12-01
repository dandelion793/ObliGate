def probe_01_trailing_text():
    """O01: Input with trailing text should raise ValueError. Original code accepted '10 BBQ sticks please' as 10."""
    from ansible.module_utils.common.text.formatters import human_to_bytes
    try:
        human_to_bytes('10 BBQ sticks please')
        return "accepted"
    except ValueError as e:
        return str(e)

def probe_02_zero_width_space():
    """O02: Input with zero-width space (U+200B) should raise ValueError. Original code truncated to '1'."""
    from ansible.module_utils.common.text.formatters import human_to_bytes
    # U+200B zero-width space between '1' and '0'
    s = '1\u200b000 MB'
    try:
        human_to_bytes(s)
        return "accepted"
    except ValueError as e:
        return str(e)

def probe_03_non_ascii_digit():
    """O02: Input with Myanmar digit '᭔' (U+1DB4) should raise ValueError. Original code parsed as 4."""
    from ansible.module_utils.common.text.formatters import human_to_bytes
    # Myanmar digit '᭔' = 4
    s = '᭔ MB'
    try:
        human_to_bytes(s)
        return "accepted"
    except ValueError as e:
        return str(e)

def probe_04_ogham_space_mark():
    """O02: Input with Ogham space mark ' ' (U+1680) should raise ValueError. Original code truncated."""
    from ansible.module_utils.common.text.formatters import human_to_bytes
    s = '8 B'
    try:
        human_to_bytes(s)
        return "accepted"
    except ValueError as e:
        return str(e)

def probe_05_unit_validation_case_sensitivity():
    """O03: Unit validation must be case-insensitive for full words but case-sensitive for abbreviations in some patches. Test 'KB' vs 'kb' vs 'Kb'."""
    from ansible.module_utils.common.text.formatters import human_to_bytes
    results = {}
    for unit in ['KB', 'kb', 'Kb', 'kB']:
        try:
            # Use a valid number with each unit form
            val = human_to_bytes(f'1{unit}')
            results[unit] = val
        except ValueError as e:
            results[unit] = str(e)
    return results

def probe_06_invalid_unit_substring():
    """O03: Input containing 'byte' as substring but not valid unit (e.g., 'prettybytes') should raise ValueError."""
    from ansible.module_utils.common.text.formatters import human_to_bytes
    try:
        human_to_bytes('3 prettybytes')
        return "accepted"
    except ValueError as e:
        return str(e)

def probe_07_comma_in_number():
    """O01: Input with comma in number ('12,000 MB') should raise ValueError. Original code parsed as 12."""
    from ansible.module_utils.common.text.formatters import human_to_bytes
    try:
        human_to_bytes('12,000 MB')
        return "accepted"
    except ValueError as e:
        return str(e)

def probe_08_mixed_case_unit():
    """O03 [A vs B vs O]: 'Mb' should be valid for bits mode, 'MB' for bytes mode. Test both modes."""
    from ansible.module_utils.common.text.formatters import human_to_bytes
    results = {}
    try:
        results['bytes_Mb'] = human_to_bytes('1Mb', isbits=False)
    except ValueError as e:
        results['bytes_Mb'] = str(e)
    try:
        results['bits_Mb'] = human_to_bytes('1Mb', isbits=True)
    except ValueError as e:
        results['bits_Mb'] = str(e)
    return results

def probe_09_full_word_units():
    """O03: Full word units like 'kilobyte' and 'megabit' should be accepted."""
    from ansible.module_utils.common.text.formatters import human_to_bytes
    results = {}
    for unit in ['kilobyte', 'megabit', 'gigabyte', 'terabit']:
        try:
            if 'bit' in unit:
                val = human_to_bytes(f'1{unit}', isbits=True)
            else:
                val = human_to_bytes(f'1{unit}', isbits=False)
            results[unit] = val
        except ValueError as e:
            results[unit] = str(e)
    return results

def probe_10_error_message_format():
    """O04/O05: Error messages must contain specific strings. Check message content for malformed input vs invalid unit."""
    from ansible.module_utils.common.text.formatters import human_to_bytes
    results = {}
    # Malformed numeric input (non-ASCII digit)
    try:
        human_to_bytes('᭔ MB')
    except ValueError as e:
        results['non_ascii_digit'] = str(e)
    # Invalid unit (not in mapping)
    try:
        human_to_bytes('1 XYZ')
    except ValueError as e:
        results['invalid_unit'] = str(e)
    return results

def probe_11_whitespace_handling():
    """O06: Whitespace handling must be robust. Test various whitespace patterns around number and unit."""
    from ansible.module_utils.common.text.formatters import human_to_bytes
    inputs = [
        '1KB',
        '1 KB',
        '1  KB',
        '1\tKB',
        '1\nKB',
        '1  KB  ',
        '  1  KB  ',
    ]
    results = {}
    for inp in inputs:
        try:
            val = human_to_bytes(inp)
            results[inp] = val
        except ValueError as e:
            results[inp] = str(e)
    return results

def probe_12_default_unit_none():
    """PRESERVE: When no unit and default_unit=None, should return raw number."""
    from ansible.module_utils.common.text.formatters import human_to_bytes
    try:
        result = human_to_bytes('123')
        return result
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_13_valid_short_form():
    """PRESERVE: Valid short forms like '1K', '1MB', '1Gb' should work."""
    from ansible.module_utils.common.text.formatters import human_to_bytes
    results = {}
    for inp in ['1K', '1MB', '1Gb']:
        try:
            if 'b' in inp.lower() and 'G' in inp:
                val = human_to_bytes(inp, isbits=True)
            else:
                val = human_to_bytes(inp, isbits=False)
            results[inp] = val
        except ValueError as e:
            results[inp] = str(e)
    return results

def probe_14_valid_full_word():
    """PRESERVE: Valid full words like '1 kilobyte', '1 megabit' should work."""
    from ansible.module_utils.common.text.formatters import human_to_bytes
    results = {}
    for inp in ['1 kilobyte', '1 megabit']:
        try:
            if 'bit' in inp:
                val = human_to_bytes(inp, isbits=True)
            else:
                val = human_to_bytes(inp, isbits=False)
            results[inp] = val
        except ValueError as e:
            results[inp] = str(e)
    return results

def probe_15_isbits_true_false():
    """PRESERVE: isbits=True should use bit multipliers, isbits=False should use byte multipliers."""
    from ansible.module_utils.common.text.formatters import human_to_bytes
    results = {}
    # 1KB = 1024 bytes, 1Kb = 1024 bits = 128 bytes
    try:
        results['bytes_1KB'] = human_to_bytes('1KB', isbits=False)
        results['bits_1Kb'] = human_to_bytes('1Kb', isbits=True)
    except Exception as e:
        results['error'] = f"{type(e).__name__}: {e}"
    return results

def probe_16_empty_string():
    """Edge case: empty string should raise ValueError."""
    from ansible.module_utils.common.text.formatters import human_to_bytes
    try:
        human_to_bytes('')
        return "accepted"
    except ValueError as e:
        return str(e)

def probe_17_only_whitespace():
    """Edge case: only whitespace should raise ValueError."""
    from ansible.module_utils.common.text.formatters import human_to_bytes
    try:
        human_to_bytes('   ')
        return "accepted"
    except ValueError as e:
        return str(e)

def probe_18_decimal_number():
    """PRESERVE: Decimal numbers like '1.5KB' should work."""
    from ansible.module_utils.common.text.formatters import human_to_bytes
    try:
        result = human_to_bytes('1.5KB')
        return result
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_19_negative_number():
    """Edge case: negative numbers should be handled per original behavior (original accepted them)."""
    from ansible.module_utils.common.text.formatters import human_to_bytes
    try:
        result = human_to_bytes('-1KB')
        return result
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_20_unit_with_digits():
    """O03: Unit containing digits (e.g., 'KB1') should be rejected."""
    from ansible.module_utils.common.text.formatters import human_to_bytes
    try:
        human_to_bytes('1KB1')
        return "accepted"
    except ValueError as e:
        return str(e)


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
