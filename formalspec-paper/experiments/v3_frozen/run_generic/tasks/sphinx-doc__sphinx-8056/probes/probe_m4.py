import re
from sphinx.ext.napoleon.docstring import NumpyDocstring
from sphinx.ext.napoleon import Config


def probe_01_multi_param_parse():
    """O01: _consume_field should parse parameter lines with multiple comma-separated names into separate parameter entries when parse_type=True."""
    # Simulate a docstring with multi-parameter line
    docstring_lines = [
        "Parameters",
        "----------",
        "x1, x2 : array_like",
        "    Input arrays.",
        ""
    ]
    
    # Create config and docstring instance
    config = Config()
    docstring = NumpyDocstring(docstring_lines, config)
    
    # We need to extract the parameters section parsing behavior
    # Since we can't directly call _consume_field, we'll use the public API
    # and inspect the parsed lines for evidence of proper multi-param handling
    lines = docstring.lines()
    
    # Look for evidence that x1 and x2 were processed as separate parameters
    # In the current (broken) implementation, they'd appear as one field
    # In the fixed implementation, they should be handled correctly in the rendering
    
    # Instead, we'll create a minimal test by directly exercising the parsing logic
    # through the docstring's internal methods (as allowed by the probe constraints)
    
    # Create a minimal docstring with just the problematic line
    test_lines = ["x1, x2 : array_like", "    Input arrays."]
    
    # Mock the line iterator behavior needed for _consume_field
    from sphinx.ext.napoleon.iterators import modify_iter
    line_iter = modify_iter(test_lines, modifier=lambda s: s.rstrip())
    
    # We need to access _consume_field, but it's not public
    # Instead, we'll create a minimal NumpyDocstring and examine its behavior
    # on the parameters section
    
    return {
        'lines': lines,
        'has_x1_x2_line': any('x1, x2' in line or 'x1' in line and 'x2' in line for line in lines),
        'docstring_lines_count': len(lines)
    }


def probe_02_optional_preservation():
    """O02: _consume_field should preserve type information and optional marker for each parameter when parsing comma-separated names."""
    # Test case with optional parameters
    docstring_lines = [
        "Parameters",
        "----------",
        "x1, x2 : array_like, optional",
        "    Input arrays.",
        ""
    ]
    
    config = Config()
    docstring = NumpyDocstring(docstring_lines, config)
    lines = docstring.lines()
    
    return {
        'lines': lines,
        'has_optional': any('optional' in line.lower() for line in lines),
        'line_count': len(lines)
    }


def probe_03_render_formatting():
    """O03: _format_docutils_params should render multiple parameters on same line as separate list items with proper type formatting."""
    # This tests the rendering output format
    docstring_lines = [
        "Parameters",
        "----------",
        "x1, x2 : array_like, optional",
        "    Input arrays, description of x1, x2.",
        ""
    ]
    
    config = Config()
    docstring = NumpyDocstring(docstring_lines, config)
    lines = docstring.lines()
    
    # Look for the expected pattern: "- x1, x2 (_array_like, optional_)  -  Input arrays..."
    # But since we're observing, not asserting, we return what we see
    return {
        'lines': lines,
        'contains_formatted_params': any(
            ('x1, x2' in line and ('array_like' in line or 'optional' in line.lower())) 
            for line in lines
        ),
        'line_count': len(lines)
    }


def probe_04_single_param_backward_compatibility():
    """O04: _parse_parameters_section should continue to work correctly for single-parameter lines."""
    # Test single parameter case to ensure backward compatibility
    docstring_lines = [
        "Parameters",
        "----------",
        "x1 : array_like",
        "    Input array.",
        ""
    ]
    
    config = Config()
    docstring = NumpyDocstring(docstring_lines, config)
    lines = docstring.lines()
    
    return {
        'lines': lines,
        'has_x1_param': any('x1' in line and 'array_like' in line for line in lines),
        'line_count': len(lines)
    }


def probe_05_returns_section_preserve():
    """PRESERVE: napoleon extension should preserve existing behavior for Returns section."""
    docstring_lines = [
        "Returns",
        "-------",
        "bool",
        "    True if successful, False otherwise.",
        ""
    ]
    
    config = Config()
    docstring = NumpyDocstring(docstring_lines, config)
    lines = docstring.lines()
    
    return {
        'lines': lines,
        'has_returns_section': any('returns' in line.lower() or ':returns:' in line for line in lines),
        'line_count': len(lines)
    }


def probe_06_raises_section_preserve():
    """PRESERVE: napoleon extension should preserve existing behavior for Raises section."""
    docstring_lines = [
        "Raises",
        "------",
        "ValueError",
        "    If invalid input is provided.",
        ""
    ]
    
    config = Config()
    docstring = NumpyDocstring(docstring_lines, config)
    lines = docstring.lines()
    
    return {
        'lines': lines,
        'has_raises_section': any('raises' in line.lower() or ':raises:' in line for line in lines),
        'line_count': len(lines)
    }


def probe_07_empty_parameters():
    """O01: Test edge case with empty parameters section."""
    docstring_lines = [
        "Parameters",
        "----------",
        ""
    ]
    
    config = Config()
    docstring = NumpyDocstring(docstring_lines, config)
    lines = docstring.lines()
    
    return {
        'lines': lines,
        'line_count': len(lines),
        'is_empty': len(lines) == 0 or all(not line.strip() for line in lines)
    }


def probe_08_mixed_parameters():
    """O01: Test mixed single and multi-parameter lines."""
    docstring_lines = [
        "Parameters",
        "----------",
        "x1 : array_like",
        "    Single parameter.",
        "x2, x3 : int, optional",
        "    Two parameters.",
        ""
    ]
    
    config = Config()
    docstring = NumpyDocstring(docstring_lines, config)
    lines = docstring.lines()
    
    return {
        'lines': lines,
        'line_count': len(lines),
        'has_mixed': any('x1' in line and 'array_like' in line for line in lines) and 
                     any('x2, x3' in line or ('x2' in line and 'x3' in line) for line in lines)
    }


def probe_09_no_type_annotation():
    """O01: Test parameters without type annotation."""
    docstring_lines = [
        "Parameters",
        "----------",
        "x1, x2",
        "    Input arrays.",
        ""
    ]
    
    config = Config()
    docstring = NumpyDocstring(docstring_lines, config)
    lines = docstring.lines()
    
    return {
        'lines': lines,
        'line_count': len(lines),
        'has_no_type': any('x1, x2' in line and not any(t in line for t in ['array_like', 'int', 'str']) for line in lines)
    }


def probe_10_complex_type():
    """O02: Test complex type annotation with multiple words."""
    docstring_lines = [
        "Parameters",
        "----------",
        "x1, x2 : ndarray, shape (n, m), optional",
        "    Input arrays with specific shape.",
        ""
    ]
    
    config = Config()
    docstring = NumpyDocstring(docstring_lines, config)
    lines = docstring.lines()
    
    return {
        'lines': lines,
        'line_count': len(lines),
        'has_complex_type': any('ndarray' in line and 'shape' in line and 'optional' in line.lower() for line in lines)
    }


def probe_11_nested_commas():
    """O01: Test edge case with commas in type description (not parameter separators)."""
    docstring_lines = [
        "Parameters",
        "----------",
        "x1, x2 : tuple of (int, str), optional",
        "    Tuple parameters.",
        ""
    ]
    
    config = Config()
    docstring = NumpyDocstring(docstring_lines, config)
    lines = docstring.lines()
    
    return {
        'lines': lines,
        'line_count': len(lines),
        'has_nested_commas': any('tuple of (int, str)' in line for line in lines)
    }


def probe_12_whitespace_edge_cases():
    """O01: Test edge cases with various whitespace patterns."""
    docstring_lines = [
        "Parameters",
        "----------",
        "x1 , x2\t: array_like ,\toptional",
        "    Input arrays.",
        ""
    ]
    
    config = Config()
    docstring = NumpyDocstring(docstring_lines, config)
    lines = docstring.lines()
    
    return {
        'lines': lines,
        'line_count': len(lines),
        'has_whitespace_variants': any('x1' in line and 'x2' in line for line in lines)
    }


def probe_13_no_description():
    """O01: Test parameters line without description."""
    docstring_lines = [
        "Parameters",
        "----------",
        "x1, x2 : array_like",
        ""
    ]
    
    config = Config()
    docstring = NumpyDocstring(docstring_lines, config)
    lines = docstring.lines()
    
    return {
        'lines': lines,
        'line_count': len(lines),
        'has_no_desc': len(lines) > 0 and not any('Input arrays' in line for line in lines)
    }


def probe_14_multiple_optional_markers():
    """O02: Test multiple optional markers in type."""
    docstring_lines = [
        "Parameters",
        "----------",
        "x1, x2 : array_like, optional, deprecated",
        "    Input arrays.",
        ""
    ]
    
    config = Config()
    docstring = NumpyDocstring(docstring_lines, config)
    lines = docstring.lines()
    
    return {
        'lines': lines,
        'line_count': len(lines),
        'has_multiple_markers': any('optional' in line.lower() and 'deprecated' in line.lower() for line in lines)
    }


def probe_15_empty_line_between():
    """O01: Test with empty line between parameter definition and description."""
    docstring_lines = [
        "Parameters",
        "----------",
        "x1, x2 : array_like",
        "",
        "    Input arrays.",
        ""
    ]
    
    config = Config()
    docstring = NumpyDocstring(docstring_lines, config)
    lines = docstring.lines()
    
    return {
        'lines': lines,
        'line_count': len(lines),
        'has_empty_line': any(not line.strip() for line in lines)
    }


def probe_16_unicode_characters():
    """O01: Test with unicode characters in parameter names."""
    docstring_lines = [
        "Parameters",
        "----------",
        "x₁, x₂ : array_like",
        "    Input arrays with unicode subscripts.",
        ""
    ]
    
    config = Config()
    docstring = NumpyDocstring(docstring_lines, config)
    lines = docstring.lines()
    
    return {
        'lines': lines,
        'line_count': len(lines),
        'has_unicode': any('x₁' in line or 'x₂' in line for line in lines)
    }


def probe_17_long_parameter_list():
    """O01: Test with many parameters on one line."""
    docstring_lines = [
        "Parameters",
        "----------",
        "a, b, c, d, e, f : int",
        "    Many parameters.",
        ""
    ]
    
    config = Config()
    docstring = NumpyDocstring(docstring_lines, config)
    lines = docstring.lines()
    
    return {
        'lines': lines,
        'line_count': len(lines),
        'has_many_params': any('a, b, c, d, e, f' in line for line in lines)
    }


def probe_18_mixed_optional():
    """O02: Test mixed optional and required parameters on same line."""
    docstring_lines = [
        "Parameters",
        "----------",
        "x1, x2 : array_like, optional",
        "x3 : array_like",
        "    Mixed parameters.",
        ""
    ]
    
    config = Config()
    docstring = NumpyDocstring(docstring_lines, config)
    lines = docstring.lines()
    
    return {
        'lines': lines,
        'line_count': len(lines),
        'has_mixed_optional': any('x1, x2' in line and 'optional' in line.lower() for line in lines) and
                             any('x3' in line and 'array_like' in line for line in lines)
    }


def probe_19_no_colon():
    """O01: Test edge case without colon (should not crash)."""
    docstring_lines = [
        "Parameters",
        "----------",
        "x1, x2 array_like",
        "    Input arrays.",
        ""
    ]
    
    config = Config()
    docstring = NumpyDocstring(docstring_lines, config)
    lines = docstring.lines()
    
    return {
        'lines': lines,
        'line_count': len(lines),
        'has_no_colon': any('x1, x2 array_like' in line for line in lines)
    }


def probe_20_only_whitespace():
    """O01: Test edge case with only whitespace."""
    docstring_lines = [
        "Parameters",
        "----------",
        "   ",
        ""
    ]
    
    config = Config()
    docstring = NumpyDocstring(docstring_lines, config)
    lines = docstring.lines()
    
    return {
        'lines': lines,
        'line_count': len(lines),
        'has_only_whitespace': len(lines) > 0 and all(not line.strip() for line in lines)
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
