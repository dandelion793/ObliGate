"""
PROBES for the napoleon docstring multiple parameter rendering change request.

Each probe observes behavior without asserting. Probes are designed to distinguish
between patches A, B, C, and D by exercising scenarios where they behave differently.
"""

def probe_01_multiple_params_basic():
    """O01 [A vs B vs C vs D]: _consume_field with comma-separated names in numpydoc context"""
    from sphinx.ext.napoleon.docstring import NumpyDocstring
    from sphinx.ext.napoleon import Config
    
    # Create minimal config and docstring with multiple params
    config = Config()
    docstring_text = [
        "Parameters",
        "----------",
        "x1, x2 : array_like",
        "    Description of x1, x2."
    ]
    
    # Parse using NumpyDocstring which uses _consume_fields -> _consume_field
    doc = NumpyDocstring(docstring_text, config)
    # Extract the parsed fields by accessing the internal state
    # Since we can't call private methods directly, we use the public interface
    # and examine the generated lines to infer field parsing behavior
    lines = doc.lines()
    
    # Count how many :param directives appear (indicates whether splitting occurred)
    param_count = sum(1 for line in lines if line.strip().startswith(':param '))
    type_count = sum(1 for line in lines if line.strip().startswith(':type '))
    
    return {'param_count': param_count, 'type_count': type_count, 'lines': lines[:10]}


def probe_02_multiple_params_optional():
    """O02 [A vs B vs C vs D]: _consume_field preserves optional marker for each parameter"""
    from sphinx.ext.napoleon.docstring import NumpyDocstring
    from sphinx.ext.napoleon import Config
    
    config = Config()
    docstring_text = [
        "Parameters",
        "----------",
        "x1, x2 : array_like, optional",
        "    Description of x1, x2."
    ]
    
    doc = NumpyDocstring(docstring_text, config)
    lines = doc.lines()
    
    # Check if type lines contain 'optional' for both parameters
    type_lines = [line for line in lines if line.strip().startswith(':type ')]
    optional_count = sum(1 for line in type_lines if 'optional' in line)
    
    return {'type_lines': type_lines, 'optional_count': optional_count, 'lines_count': len(lines)}


def probe_03_format_docutils_params_split():
    """O03 [A vs B vs C vs D]: _format_docutils_params renders separate list items for each parameter"""
    from sphinx.ext.napoleon.docstring import GoogleDocstring
    from sphinx.ext.napoleon import Config
    
    config = Config(napoleon_use_param=True)
    # Simulate fields that would be passed to _format_docutils_params
    # We'll create a mock GoogleDocstring instance and call the method
    # Since _format_docutils_params is not public, we need to construct a scenario
    # that exercises it through normal usage
    
    # Use a simple docstring that will trigger the formatting
    docstring_text = [
        "Args:",
        "    x1, x2 (array_like): Description"
    ]
    
    doc = GoogleDocstring(docstring_text, config)
    lines = doc.lines()
    
    # Count param directives and check formatting pattern
    param_lines = [line for line in lines if ':param ' in line]
    type_lines = [line for line in lines if ':type ' in line]
    
    return {
        'param_lines_count': len(param_lines),
        'type_lines_count': len(type_lines),
        'param_lines': param_lines,
        'type_lines': type_lines
    }


def probe_04_single_param_backward_compatibility():
    """O04: _parse_parameters_section works correctly for single-parameter lines"""
    from sphinx.ext.napoleon.docstring import NumpyDocstring
    from sphinx.ext.napoleon import Config
    
    config = Config()
    docstring_text = [
        "Parameters",
        "----------",
        "x1 : array_like",
        "    Description of x1."
    ]
    
    doc = NumpyDocstring(docstring_text, config)
    lines = doc.lines()
    
    # Should have exactly one param and one type line
    param_count = sum(1 for line in lines if line.strip().startswith(':param x1:'))
    type_count = sum(1 for line in lines if line.strip().startswith(':type x1:'))
    
    return {'param_count': param_count, 'type_count': type_count, 'lines': lines[:5]}


def probe_05_returns_section_unchanged():
    """PRESERVE: Returns section behavior remains unchanged"""
    from sphinx.ext.napoleon.docstring import NumpyDocstring
    from sphinx.ext.napoleon import Config
    
    config = Config()
    docstring_text = [
        "Returns",
        "-------",
        "bool",
        "    True if successful."
    ]
    
    doc = NumpyDocstring(docstring_text, config)
    lines = doc.lines()
    
    # Should have returns and rtype directives
    returns_count = sum(1 for line in lines if ':returns:' in line)
    rtype_count = sum(1 for line in lines if ':rtype:' in line)
    
    return {'returns_count': returns_count, 'rtype_count': rtype_count, 'lines': lines[:5]}


def probe_06_raises_section_unchanged():
    """PRESERVE: Raises section behavior remains unchanged"""
    from sphinx.ext.napoleon.docstring import NumpyDocstring
    from sphinx.ext.napoleon import Config
    
    config = Config()
    docstring_text = [
        "Raises",
        "------",
        "ValueError",
        "    If invalid input."
    ]
    
    doc = NumpyDocstring(docstring_text, config)
    lines = doc.lines()
    
    # Should have raises directive
    raises_count = sum(1 for line in lines if ':raises:' in line)
    
    return {'raises_count': raises_count, 'lines': lines[:5]}


def probe_07_attributes_section_unchanged():
    """PRESERVE: Attributes section behavior remains unchanged"""
    from sphinx.ext.napoleon.docstring import NumpyDocstring
    from sphinx.ext.napoleon import Config
    
    config = Config()
    docstring_text = [
        "Attributes",
        "----------",
        "attr1 : int",
        "    Description of attr1."
    ]
    
    doc = NumpyDocstring(docstring_text, config)
    lines = doc.lines()
    
    # Should have attribute-related directives
    attr_count = sum(1 for line in lines if ':ivar ' in line or ':vartype ' in line)
    
    return {'attr_count': attr_count, 'lines': lines[:5]}


def probe_08_star_args_handling():
    """O01 [C vs others]: _consume_field handles *args, **kwargs patterns correctly"""
    from sphinx.ext.napoleon.docstring import NumpyDocstring
    from sphinx.ext.napoleon import Config
    
    config = Config()
    docstring_text = [
        "Parameters",
        "----------",
        "*args : int",
        "    Variable arguments.",
        "**kwargs : dict",
        "    Keyword arguments."
    ]
    
    doc = NumpyDocstring(docstring_text, config)
    lines = doc.lines()
    
    # Check if *args and **kwargs are treated as single parameters
    param_lines = [line for line in lines if line.strip().startswith(':param ')]
    
    return {
        'param_lines_count': len(param_lines),
        'star_args_present': any('*args' in line for line in param_lines),
        'star_kwargs_present': any('**kwargs' in line for line in param_lines),
        'lines': lines[:10]
    }


def probe_09_empty_name_handling():
    """O01 [D vs others]: _consume_fields handles empty parameter names gracefully"""
    from sphinx.ext.napoleon.docstring import NumpyDocstring
    from sphinx.ext.napoleon import Config
    
    config = Config()
    # Test with problematic input that might cause issues
    docstring_text = [
        "Parameters",
        "----------",
        ", x2 : array_like",
        "    Description."
    ]
    
    try:
        doc = NumpyDocstring(docstring_text, config)
        lines = doc.lines()
        success = True
    except Exception as e:
        success = False
        lines = []
    
    return {'success': success, 'lines_count': len(lines), 'error': str(type(e)) if not success else None}


def probe_10_nested_commas_in_type():
    """O02 [B vs others]: _consume_field preserves type information with commas in type"""
    from sphinx.ext.napoleon.docstring import NumpyDocstring
    from sphinx.ext.napoleon import Config
    
    config = Config()
    docstring_text = [
        "Parameters",
        "----------",
        "x1, x2 : tuple[int, str], optional",
        "    Description."
    ]
    
    doc = NumpyDocstring(docstring_text, config)
    lines = doc.lines()
    
    type_lines = [line for line in lines if line.strip().startswith(':type ')]
    
    return {
        'type_lines_count': len(type_lines),
        'type_lines': type_lines,
        'has_tuple_type': any('tuple[' in line for line in type_lines)
    }


def probe_11_whitespace_edge_cases():
    """O01 [A vs B vs C vs D]: _consume_field handles various whitespace patterns"""
    from sphinx.ext.napoleon.docstring import NumpyDocstring
    from sphinx.ext.napoleon import Config
    
    config = Config()
    test_cases = [
        "x1,x2 : array_like",  # no spaces
        "x1, x2 : array_like",  # space after comma
        "x1 ,x2 : array_like",  # space before comma
        "x1 , x2 : array_like",  # spaces around comma
    ]
    
    results = {}
    for i, case in enumerate(test_cases):
        docstring_text = [
            "Parameters",
            "----------",
            case,
            "    Description."
        ]
        try:
            doc = NumpyDocstring(docstring_text, config)
            lines = doc.lines()
            param_count = sum(1 for line in lines if line.strip().startswith(':param '))
            results[f'case_{i}'] = {'param_count': param_count, 'success': True}
        except Exception as e:
            results[f'case_{i}'] = {'param_count': 0, 'success': False, 'error': str(type(e))}
    
    return results


def probe_12_mixed_param_types():
    """O03 [A vs B vs C vs D]: _format_docutils_params handles mixed parameter types correctly"""
    from sphinx.ext.napoleon.docstring import GoogleDocstring
    from sphinx.ext.napoleon import Config
    
    config = Config(napoleon_use_param=True)
    # Test with Google style docstring containing multiple params
    docstring_text = [
        "Args:",
        "    x1, x2 (array_like): Description",
        "    y1 (int): Another param"
    ]
    
    doc = GoogleDocstring(docstring_text, config)
    lines = doc.lines()
    
    param_lines = [line for line in lines if ':param ' in line]
    type_lines = [line for line in lines if ':type ' in line]
    
    return {
        'total_param_lines': len(param_lines),
        'total_type_lines': len(type_lines),
        'x1_param': any('x1' in line for line in param_lines),
        'x2_param': any('x2' in line for line in param_lines),
        'y1_param': any('y1' in line for line in param_lines)
    }


def probe_13_no_comma_single_param():
    """O04: Single parameter without comma works correctly"""
    from sphinx.ext.napoleon.docstring import NumpyDocstring
    from sphinx.ext.napoleon import Config
    
    config = Config()
    docstring_text = [
        "Parameters",
        "----------",
        "single_param : str",
        "    Description."
    ]
    
    doc = NumpyDocstring(docstring_text, config)
    lines = doc.lines()
    
    param_count = sum(1 for line in lines if ':param single_param:' in line)
    type_count = sum(1 for line in lines if ':type single_param:' in line)
    
    return {'param_count': param_count, 'type_count': type_count, 'lines': lines[:5]}


def probe_14_html_rendering_pattern():
    """O06: Rendered HTML output displays proper type formatting with optional indicators"""
    from sphinx.ext.napoleon.docstring import NumpyDocstring
    from sphinx.ext.napoleon import Config
    
    config = Config()
    docstring_text = [
        "Parameters",
        "----------",
        "x1, x2 : array_like, optional",
        "    Input arrays."
    ]
    
    doc = NumpyDocstring(docstring_text, config)
    lines = doc.lines()
    
    # Look for patterns that indicate proper HTML rendering intent
    # The reStructuredText should contain proper formatting for optional
    optional_indicators = sum(1 for line in lines if 'optional' in line.lower())
    
    return {
        'optional_indicators': optional_indicators,
        'lines_with_optional': [line for line in lines if 'optional' in line.lower()],
        'total_lines': len(lines)
    }


def probe_15_empty_parameters_section():
    """PRESERVE: Empty parameters section handled gracefully"""
    from sphinx.ext.napoleon.docstring import NumpyDocstring
    from sphinx.ext.napoleon import Config
    
    config = Config()
    docstring_text = [
        "Parameters",
        "----------"
    ]
    
    doc = NumpyDocstring(docstring_text, config)
    lines = doc.lines()
    
    return {
        'lines_count': len(lines),
        'has_param_directives': any(':param ' in line for line in lines),
        'lines': lines[:5]
    }


def probe_16_complex_type_with_commas():
    """O02 [D vs others]: Complex type with commas preserved correctly"""
    from sphinx.ext.napoleon.docstring import NumpyDocstring
    from sphinx.ext.napoleon import Config
    
    config = Config()
    docstring_text = [
        "Parameters",
        "----------",
        "a, b : Union[int, str], optional",
        "    Description."
    ]
    
    doc = NumpyDocstring(docstring_text, config)
    lines = doc.lines()
    
    type_lines = [line for line in lines if line.strip().startswith(':type ')]
    
    return {
        'type_lines_count': len(type_lines),
        'union_present': any('Union[' in line for line in type_lines),
        'optional_present': any('optional' in line for line in type_lines),
        'lines': lines[:10]
    }


def probe_17_trailing_comma():
    """O01 [D vs others]: Trailing comma handling in parameter names"""
    from sphinx.ext.napoleon.docstring import NumpyDocstring
    from sphinx.ext.napoleon import Config
    
    config = Config()
    docstring_text = [
        "Parameters",
        "----------",
        "x1, x2, : array_like",
        "    Description."
    ]
    
    try:
        doc = NumpyDocstring(docstring_text, config)
        lines = doc.lines()
        success = True
    except Exception as e:
        success = False
        lines = []
    
    return {'success': success, 'lines_count': len(lines), 'error': str(type(e)) if not success else None}


def probe_18_leading_comma():
    """O01 [D vs others]: Leading comma handling in parameter names"""
    from sphinx.ext.napoleon.docstring import NumpyDocstring
    from sphinx.ext.napoleon import Config
    
    config = Config()
    docstring_text = [
        "Parameters",
        "----------",
        ", x1, x2 : array_like",
        "    Description."
    ]
    
    try:
        doc = NumpyDocstring(docstring_text, config)
        lines = doc.lines()
        success = True
    except Exception as e:
        success = False
        lines = []
    
    return {'success': success, 'lines_count': len(lines), 'error': str(type(e)) if not success else None}


def probe_19_mixed_optional_non_optional():
    """O02 [B vs others]: Mixed optional and non-optional parameters on same line"""
    from sphinx.ext.napoleon.docstring import NumpyDocstring
    from sphinx.ext.napoleon import Config
    
    config = Config()
    docstring_text = [
        "Parameters",
        "----------",
        "x1, x2 : array_like, optional",
        "    Description.",
        "y1 : int",
        "    Another param."
    ]
    
    doc = NumpyDocstring(docstring_text, config)
    lines = doc.lines()
    
    # Count how many optional indicators appear
    optional_count = sum(1 for line in lines if 'optional' in line)
    param_count = sum(1 for line in lines if ':param ' in line)
    
    return {
        'optional_count': optional_count,
        'param_count': param_count,
        'lines': lines[:10]
    }


def probe_20_unicode_parameter_names():
    """O01 [A vs B vs C vs D]: Unicode parameter names with commas"""
    from sphinx.ext.napoleon.docstring import NumpyDocstring
    from sphinx.ext.napoleon import Config
    
    config = Config()
    docstring_text = [
        "Parameters",
        "----------",
        "α, β : float",
        "    Greek parameters."
    ]
    
    doc = NumpyDocstring(docstring_text, config)
    lines = doc.lines()
    
    param_lines = [line for line in lines if ':param ' in line]
    
    return {
        'param_lines_count': len(param_lines),
        'alpha_present': any('α' in line for line in param_lines),
        'beta_present': any('β' in line for line in param_lines),
        'lines': lines[:5]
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
