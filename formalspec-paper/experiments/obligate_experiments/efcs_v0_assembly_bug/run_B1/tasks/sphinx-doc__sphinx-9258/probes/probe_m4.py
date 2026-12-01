def probe_b1g0_01_union_type_parsing():
    """O01: type_to_xref handles union type strings containing | by splitting on | and creating separate cross-reference nodes for each type.
    Tests the core behavior using the public type_to_xref function with a union type string.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    # Create minimal mock environment
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    # Call type_to_xref with union type
    result = type_to_xref("bytes | str", env)
    
    # Observe the structure - we can't assert but can observe what's returned
    # The key observation is whether it processes the union or treats as single string
    return str(type(result)) + "|" + str(hasattr(result, 'children')) + "|" + str(len(result.children) if hasattr(result, 'children') else 0)


def probe_b1g0_02_single_type_preserved():
    """O02 [A vs B vs C vs D]: type_to_xref preserves existing behavior for single types (e.g., 'str', 'int').
    Tests that single types are handled identically across all patches and unchanged code.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    result = type_to_xref("str", env)
    return str(type(result)) + "|" + str(hasattr(result, 'reftarget')) + "|" + str(getattr(result, 'reftarget', ''))


def probe_b1g0_03_none_handling_preserved():
    """O03 [A vs B vs C vs D]: type_to_xref preserves existing behavior for None type handling.
    Tests that 'None' is handled consistently as a special case.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    result = type_to_xref("None", env)
    return str(getattr(result, 'reftype', '')) + "|" + str(getattr(result, 'reftarget', ''))


def probe_b1g0_04_docstring_field_union():
    """O04: Python domain's type parsing supports | syntax for union types in :type: docstring fields.
    Tests through the PyTypedField.make_xrefs method which is used for :type: fields.
    """
    from sphinx.domains.python import PyTypedField
    from sphinx.environment import BuildEnvironment
    from docutils import nodes
    
    field = PyTypedField('test', label='Test', names=('test',), typerolename='class', typenames=('testtype',))
    
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    # Test union type parsing through make_xrefs
    try:
        result = field.make_xrefs('class', 'py', 'bytes | str', env=env)
        return len(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_b1g0_05_cross_reference_functionality():
    """O05 [A vs B vs C vs D]: Type parsing works with existing Python domain functionality including cross-references to classes and built-in types.
    Tests union type with built-in types that should be cross-referenced.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': True})()
    
    result = type_to_xref("int | str", env)
    return str(getattr(result, 'reftype', '')) + "|" + str(getattr(result, 'reftarget', ''))


def probe_b1g0_06_existing_syntax_preserved():
    """O06 [A vs B vs C vs D]: Change does not break existing documentation that uses current type specification syntax.
    Tests compound types without | to ensure they still work.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    result = type_to_xref("typing.List[str]", env)
    return str(getattr(result, 'reftarget', ''))


def probe_b1g0_07_union_with_none():
    """O01 [A vs B vs C vs D]: Union type handling with None specifically.
    Tests the edge case of bytes | None which should preserve None handling while supporting union.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    result = type_to_xref("bytes | None", env)
    return str(getattr(result, 'reftype', '')) + "|" + str(getattr(result, 'reftarget', ''))


def probe_b1g0_08_whitespace_in_union():
    """O01 [A vs B vs C vs D]: Union type handling with various whitespace patterns around |.
    Tests 'bytes|str', 'bytes | str', 'bytes  |  str' to see how different patches handle spacing.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    # Test different whitespace variants
    results = []
    for test_type in ["bytes|str", "bytes | str", "bytes  |  str"]:
        try:
            result = type_to_xref(test_type, env)
            results.append(str(getattr(result, 'reftarget', '')))
        except Exception as e:
            results.append(f"ERROR: {type(e).__name__}")
    
    return "|".join(results)


def probe_b1g0_09_nested_union():
    """O01 [A vs B vs C vs D]: Union type handling with nested structures like List[bytes | str].
    Tests interaction between union syntax and other type constructs.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    try:
        result = type_to_xref("List[bytes | str]", env)
        return str(getattr(result, 'reftarget', ''))
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_b1g0_10_multiple_union_parts():
    """O01 [A vs B vs C vs D]: Union type handling with more than two parts: bytes | str | int.
    Tests scalability of union parsing.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    result = type_to_xref("bytes | str | int", env)
    return str(getattr(result, 'reftarget', ''))


def probe_b1g0_11_empty_union_part():
    """PRESERVE: Behavior with empty union parts like 'bytes |  | str' to ensure robustness.
    Tests error handling or normalization of malformed unions.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    try:
        result = type_to_xref("bytes |  | str", env)
        return str(getattr(result, 'reftarget', ''))
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_b1g0_12_union_with_builtin():
    """PRESERVE: Union type with built-in types that have special handling like 'int | float'.
    Ensures built-in type cross-referencing still works in unions.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    result = type_to_xref("int | float", env)
    return str(getattr(result, 'reftype', '')) + "|" + str(getattr(result, 'reftarget', ''))


def probe_b1g0_13_union_with_module_qualification():
    """PRESERVE: Union type with module-qualified names like 'os.PathLike | str'.
    Tests that qualified names are preserved in union parsing.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    result = type_to_xref("os.PathLike | str", env)
    return str(getattr(result, 'reftarget', ''))


def probe_b1g0_14_union_in_pyxrefmixin():
    """O04 [B vs C vs D]: Tests the PyXrefMixin.make_xrefs method which is used by typed fields.
    This is where Patch B/C/D modify the delimiter regex to include |.
    """
    from sphinx.domains.python import PyXrefMixin
    from sphinx.environment import BuildEnvironment
    from docutils import nodes
    
    # Create a minimal PyXrefMixin instance
    mixin = PyXrefMixin()
    
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    try:
        # This will use the modified delims regex in patches B/C/D
        result = mixin.make_xrefs('class', 'py', 'bytes | str', env=env)
        return len(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_b1g0_15_union_with_or_keyword():
    """O04 [A vs B vs C vs D]: Tests interaction between | and existing 'or' delimiter handling.
    Tests 'bytes or str' vs 'bytes | str' to see if patches handle both correctly.
    """
    from sphinx.domains.python import PyXrefMixin
    from sphinx.environment import BuildEnvironment
    
    mixin = PyXrefMixin()
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    results = []
    for test_type in ["bytes or str", "bytes | str"]:
        try:
            result = mixin.make_xrefs('class', 'py', test_type, env=env)
            results.append(len(result))
        except Exception as e:
            results.append(f"ERROR: {type(e).__name__}")
    
    return "|".join(str(r) for r in results)


def probe_b1g0_16_union_with_brackets():
    """O01 [A vs B vs C vs D]: Union type with brackets like 'List[bytes] | str'.
    Tests precedence and parsing of nested structures with union.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    try:
        result = type_to_xref("List[bytes] | str", env)
        return str(getattr(result, 'reftarget', ''))
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_b1g0_17_union_with_parentheses():
    """O01 [A vs B vs C vs D]: Union type with parentheses like '(bytes | str)'.
    Tests handling of grouping parentheses around unions.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    try:
        result = type_to_xref("(bytes | str)", env)
        return str(getattr(result, 'reftarget', ''))
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_b1g0_18_union_with_complex_name():
    """O05 [A vs B vs C vs D]: Union with complex class names like 'typing.Union[bytes, str]' vs 'bytes | str'.
    Tests that both forms are handled appropriately and don't interfere.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    results = []
    for test_type in ["typing.Union[bytes, str]", "bytes | str"]:
        try:
            result = type_to_xref(test_type, env)
            results.append(str(getattr(result, 'reftarget', '')))
        except Exception as e:
            results.append(f"ERROR: {type(e).__name__}")
    
    return "|".join(results)


def probe_b1g0_19_union_with_none_first():
    """O03 [A vs B vs C vs D]: Union with None as first element: 'None | str'.
    Tests whether None handling is preserved when it appears in union position.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    result = type_to_xref("None | str", env)
    return str(getattr(result, 'reftype', '')) + "|" + str(getattr(result, 'reftarget', ''))


def probe_b1g0_20_union_with_special_chars():
    """PRESERVE: Union with special characters that might interfere with parsing like 'bytes|str' (no spaces).
    Tests robustness against minimal spacing variations.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    try:
        result = type_to_xref("bytes|str", env)
        return str(getattr(result, 'reftarget', ''))
    except Exception as e:
        return f"ERROR: {type(e).__name__}"




def probe_b1g1_01_union_type_parsing():
    """O01: type_to_xref handles union type strings containing | by splitting on | and creating separate cross-reference nodes for each type.
    Tests the core behavior using the public type_to_xref function with a union type string.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    # Create minimal mock environment
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    # Call type_to_xref with union type
    result = type_to_xref('bytes | str', env)
    
    # Observe the structure - we can't assert but can observe what's returned
    # The key observation is that it should handle the string without error
    # and produce a pending_xref node (we return its attributes for comparison)
    return {
        'type': type(result).__name__,
        'reftarget': getattr(result, 'reftarget', None),
        'reftype': getattr(result, 'reftype', None),
        'children_count': len(list(result.children)) if hasattr(result, 'children') else 0,
        'text_content': [str(n) for n in result.children] if hasattr(result, 'children') else []
    }


def probe_b1g1_02_single_type_preservation():
    """O02: type_to_xref preserves existing behavior for single types (e.g., str, int).
    PRESERVE: This tests that single types still work as before.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    result = type_to_xref('str', env)
    return {
        'type': type(result).__name__,
        'reftarget': getattr(result, 'reftarget', None),
        'reftype': getattr(result, 'reftype', None),
        'children_count': len(list(result.children)) if hasattr(result, 'children') else 0
    }


def probe_b1g1_03_none_handling():
    """O03: type_to_xref preserves existing behavior for None type handling.
    PRESERVE: This tests that None is handled correctly as before.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    result = type_to_xref('None', env)
    return {
        'type': type(result).__name__,
        'reftarget': getattr(result, 'reftarget', None),
        'reftype': getattr(result, 'reftype', None),
        'children_count': len(list(result.children)) if hasattr(result, 'children') else 0
    }


def probe_b1g1_04_compound_type_without_pipe():
    """O02: type_to_xref preserves existing behavior for compound types without |.
    PRESERVE: Tests compound types like List[str] that shouldn't be affected.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    result = type_to_xref('List[str]', env)
    return {
        'type': type(result).__name__,
        'reftarget': getattr(result, 'reftarget', None),
        'reftype': getattr(result, 'reftype', None),
        'children_count': len(list(result.children)) if hasattr(result, 'children') else 0
    }


def probe_b1g1_05_union_type_in_docstring_field():
    """O04: Python domain's type parsing supports | syntax for union types in :type: docstring fields.
    Tests the actual docstring field processing path that would be used in real documentation.
    """
    from sphinx.domains.python import PyTypedField
    from sphinx.environment import BuildEnvironment
    from docutils import nodes
    
    # Create minimal environment
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    # Create a typed field and test make_xref with union type
    field = PyTypedField('parameter', label='Parameters', names=('param',), typerolename='class', typenames=('paramtype',))
    
    # Test the make_xref method directly
    try:
        result = field.make_xref('class', 'py', 'bytes | str', env=env)
        return {
            'type': type(result).__name__,
            'reftarget': getattr(result, 'reftarget', None),
            'reftype': getattr(result, 'reftype', None),
            'children_count': len(list(result.children)) if hasattr(result, 'children') else 0
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_b1g1_06_union_with_whitespace():
    """O01 [A vs B vs C vs D]: Different patches handle whitespace around | differently.
    Tests union types with varying whitespace: 'bytes|str', 'bytes | str', 'bytes  |  str'.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    results = {}
    for test_str in ['bytes|str', 'bytes | str', 'bytes  |  str']:
        try:
            result = type_to_xref(test_str, env)
            results[test_str] = {
                'reftarget': getattr(result, 'reftarget', None),
                'children_count': len(list(result.children)) if hasattr(result, 'children') else 0
            }
        except Exception as e:
            results[test_str] = {'error': str(type(e).__name__)}
    
    return results


def probe_b1g1_07_union_with_none():
    """O03 [A vs B vs C vs D]: Different patches handle None in unions differently.
    Tests 'bytes | None' and 'None | str' to see how None is processed in union contexts.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    results = {}
    for test_str in ['bytes | None', 'None | str', 'int | None | str']:
        try:
            result = type_to_xref(test_str, env)
            results[test_str] = {
                'reftarget': getattr(result, 'reftarget', None),
                'reftype': getattr(result, 'reftype', None),
                'children_count': len(list(result.children)) if hasattr(result, 'children') else 0
            }
        except Exception as e:
            results[test_str] = {'error': str(type(e).__name__)}
    
    return results


def probe_b1g1_08_nested_union():
    """O01 [A vs B vs C vs D]: Different patches handle nested unions or complex cases.
    Tests 'List[bytes] | Dict[str, int]' to see if complex types are split correctly.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    try:
        result = type_to_xref('List[bytes] | Dict[str, int]', env)
        return {
            'reftarget': getattr(result, 'reftarget', None),
            'reftype': getattr(result, 'reftype', None),
            'children_count': len(list(result.children)) if hasattr(result, 'children') else 0,
            'has_pipe_in_text': ' | ' in str(result) if hasattr(result, '__str__') else False
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_b1g1_09_make_xrefs_union():
    """O01 [B vs C vs D]: The PyXrefMixin.make_xrefs method is modified in patches B/C/D.
    Tests the make_xrefs method directly with union types to see different delimiter handling.
    """
    from sphinx.domains.python import PyXrefMixin
    from sphinx.environment import BuildEnvironment
    from docutils import nodes
    
    # Create a minimal instance of PyXrefMixin
    class TestXref(PyXrefMixin):
        def make_xref(self, rolename, domain, target, innernode=None, contnode=None, env=None):
            # Simple implementation that returns basic info
            return nodes.inline(target, target)
    
    mixin = TestXref()
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    try:
        result = mixin.make_xrefs('class', 'py', 'bytes | str', env=env)
        return {
            'result_type': type(result).__name__,
            'length': len(result) if hasattr(result, '__len__') else None,
            'first_item_type': type(result[0]).__name__ if result and hasattr(result, '__getitem__') else None
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_b1g1_10_union_with_or_keyword():
    """O01 [A vs B vs C vs D]: Different patches handle interaction between | and 'or' keywords.
    Tests 'bytes | str or int' to see how mixed delimiters are processed.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    try:
        result = type_to_xref('bytes | str or int', env)
        return {
            'reftarget': getattr(result, 'reftarget', None),
            'children_count': len(list(result.children)) if hasattr(result, 'children') else 0,
            'text_content': [str(n) for n in result.children] if hasattr(result, 'children') else []
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_b1g1_11_empty_union_parts():
    """O01 [A vs B vs C vs D]: Different patches handle empty parts around | differently.
    Tests edge cases like 'bytes || str', '|str', 'bytes|', '||' to see error handling.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    test_cases = ['bytes||str', '|str', 'bytes|', '||', ' | ']
    results = {}
    
    for test in test_cases:
        try:
            result = type_to_xref(test, env)
            results[test] = {
                'success': True,
                'reftarget': getattr(result, 'reftarget', None),
                'children_count': len(list(result.children)) if hasattr(result, 'children') else 0
            }
        except Exception as e:
            results[test] = {
                'success': False,
                'error': str(type(e).__name__)
            }
    
    return results


def probe_b1g1_12_union_with_builtin_types():
    """O05: Type parsing works with existing Python domain functionality including cross-references to classes and built-in types.
    Tests union types with various built-in and standard library types.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    test_types = ['int | float', 'str | bytes', 'list | dict', 'bool | None']
    results = {}
    
    for t in test_types:
        try:
            result = type_to_xref(t, env)
            results[t] = {
                'reftarget': getattr(result, 'reftarget', None),
                'reftype': getattr(result, 'reftype', None),
                'children_count': len(list(result.children)) if hasattr(result, 'children') else 0
            }
        except Exception as e:
            results[t] = {'error': str(type(e).__name__)}
    
    return results


def probe_b1g1_13_no_break_existing_docs():
    """O06: The change should not break existing documentation that uses current type specification syntax.
    PRESERVE: Tests various existing type specifications that should continue to work.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    existing_types = ['str', 'int', 'List[str]', 'Dict[str, int]', 'Optional[str]', 'None']
    results = {}
    
    for t in existing_types:
        try:
            result = type_to_xref(t, env)
            results[t] = {
                'success': True,
                'reftarget': getattr(result, 'reftarget', None),
                'reftype': getattr(result, 'reftype', None)
            }
        except Exception as e:
            results[t] = {
                'success': False,
                'error': str(type(e).__name__)
            }
    
    return results


def probe_b1g1_14_union_in_napoleon_context():
    """O04 [A]: Patch A modifies napoleon docstring processing for union types.
    Tests the _convert_type_spec function that Patch A changes.
    """
    # Import inside function to avoid issues if module doesn't exist in unchanged code
    try:
        from sphinx.ext.napoleon.docstring import _convert_type_spec
        # Test with union type
        result = _convert_type_spec('bytes | str')
        return {
            'result': result,
            'type': type(result).__name__
        }
    except ImportError:
        return {'error': 'napoleon module not available'}
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_b1g1_15_union_with_custom_translations():
    """O01 [A]: Patch A adds translation support for union types in napoleon.
    Tests _convert_type_spec with translations dictionary.
    """
    try:
        from sphinx.ext.napoleon.docstring import _convert_type_spec
        translations = {'bytes': ':class:`bytes`', 'str': ':class:`str`'}
        result = _convert_type_spec('bytes | str', translations)
        return {
            'result': result,
            'contains_pipe': '|' in result if isinstance(result, str) else False
        }
    except ImportError:
        return {'error': 'napoleon module not available'}
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_b1g1_16_make_xrefs_with_pipe_regex():
    """O01 [B vs C vs D]: All patches B/C/D modify the same regex in make_xrefs.
    Tests the actual regex behavior by examining the delims pattern.
    """
    import re
    from sphinx.domains.python import PyXrefMixin
    
    # Create test mixin instance
    class TestXref(PyXrefMixin):
        pass
    
    mixin = TestXref()
    
    # We need to access the method to see what regex it uses
    # Since we can't easily extract the regex from the method, test the behavior
    try:
        # Try to call make_xrefs with a string containing pipe
        # But we need a proper environment - use minimal approach
        from sphinx.environment import BuildEnvironment
        env = BuildEnvironment()
        env.ref_context = {'py:module': None, 'py:class': None}
        env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
        
        # Create a simple make_xrefs call
        result = mixin.make_xrefs('class', 'py', 'bytes | str', env=env)
        return {
            'result_type': type(result).__name__,
            'length': len(result) if hasattr(result, '__len__') else 0
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_b1g1_17_union_with_brackets():
    """O01 [A vs B vs C vs D]: Different patches handle interaction between | and brackets.
    Tests 'List[bytes | str]' to see if nested unions are handled correctly.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    try:
        result = type_to_xref('List[bytes | str]', env)
        return {
            'reftarget': getattr(result, 'reftarget', None),
            'children_count': len(list(result.children)) if hasattr(result, 'children') else 0,
            'text_content': str(result) if hasattr(result, '__str__') else ''
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_b1g1_18_union_with_complex_whitespace():
    """O01 [A vs B vs C vs D]: Tests complex whitespace patterns around |.
    Tests cases like 'bytes|str', 'bytes |str', 'bytes| str', 'bytes  |  str', 'bytes\t|\tstr'.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    test_cases = ['bytes|str', 'bytes |str', 'bytes| str', 'bytes  |  str', 'bytes\t|\tstr']
    results = {}
    
    for test in test_cases:
        try:
            result = type_to_xref(test, env)
            results[test] = {
                'success': True,
                'children_count': len(list(result.children)) if hasattr(result, 'children') else 0
            }
        except Exception as e:
            results[test] = {
                'success': False,
                'error': str(type(e).__name__)
            }
    
    return results


def probe_b1g1_19_union_with_special_chars():
    """O01 [A vs B vs C vs D]: Tests union types with special characters that might interfere with parsing.
    Tests 'bytes | str | None' and 'int | float | complex' to see consistency.
    """
    from sphinx.domains.python import type_to_xref
    from sphinx.environment import BuildEnvironment
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    test_cases = ['bytes | str | None', 'int | float | complex', 'str | bytes | bytearray']
    results = {}
    
    for test in test_cases:
        try:
            result = type_to_xref(test, env)
            results[test] = {
                'success': True,
                'reftarget': getattr(result, 'reftarget', None),
                'reftype': getattr(result, 'reftype', None)
            }
        except Exception as e:
            results[test] = {
                'success': False,
                'error': str(type(e).__name__)
            }
    
    return results


def probe_b1g1_20_union_in_typed_field():
    """O04 [A vs B vs C vs D]: Tests the actual TypedField make_xrefs method with union types.
    This exercises the docstring field processing that would be used in real documentation.
    """
    from sphinx.domains.python import PyTypedField
    from sphinx.environment import BuildEnvironment
    from docutils import nodes
    
    env = BuildEnvironment()
    env.ref_context = {'py:module': None, 'py:class': None}
    env.config = type('Config', (), {'python_use_unqualified_type_names': False})()
    
    field = PyTypedField('parameter', label='Parameters', names=('param',), typerolename='class', typenames=('paramtype',))
    
    try:
        # Test make_xrefs method which is used for type parsing in docstring fields
        result = field.make_xrefs('class', 'py', 'bytes | str', env=env)
        return {
            'result_type': type(result).__name__,
            'length': len(result) if hasattr(result, '__len__') else 0,
            'first_node_type': type(result[0]).__name__ if result and hasattr(result, '__getitem__') else None
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}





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
