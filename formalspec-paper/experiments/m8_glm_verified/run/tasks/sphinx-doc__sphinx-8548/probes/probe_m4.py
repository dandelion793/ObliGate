"""
Behaviour probes for the autodoc inherited-members attribute docstring bug.
Each probe observes; it never asserts.
"""

def probe_01_find_attr_docs_key_format():
    """O06: find_attr_docs returns dict with (namespace, name) tuple keys."""
    from sphinx.pycode import ModuleAnalyzer
    code = 'class MyClass:\n    """My class."""\n    #: Doc for my_attr\n    my_attr = None\n'
    analyzer = ModuleAnalyzer.for_string(code, 'test_mod')
    attr_docs = analyzer.find_attr_docs()
    keys = list(attr_docs.keys())
    result = {'num_keys': len(keys)}
    if keys:
        k = keys[0]
        result['key_is_tuple'] = isinstance(k, tuple)
        result['key_len'] = len(k)
        result['namespace_type'] = type(k[0]).__name__
        result['name_type'] = type(k[1]).__name__
        result['namespace'] = k[0]
        result['name'] = k[1]
    else:
        result['keys_empty'] = True
    return result


def probe_02_find_attr_docs_base_class_attr_namespace():
    """O06: find_attr_docs stores base class attribute docstrings under base class namespace only."""
    from sphinx.pycode import ModuleAnalyzer
    code = (
        'class Base:\n'
        '    """Base."""\n'
        '    #: Base attr doc\n'
        '    base_attr = None\n'
        '\n'
        'class Derived(Base):\n'
        '    """Derived."""\n'
        '    pass\n'
    )
    analyzer = ModuleAnalyzer.for_string(code, 'test_mod')
    attr_docs = analyzer.find_attr_docs()
    return {
        'base_attr_in_Base_ns': ('Base', 'base_attr') in attr_docs,
        'base_attr_in_Derived_ns': ('Derived', 'base_attr') in attr_docs,
    }


def probe_03_find_attr_docs_derived_class_attr_namespace():
    """O03: find_attr_docs stores derived class attribute docstrings under derived class namespace."""
    from sphinx.pycode import ModuleAnalyzer
    code = (
        'class Base:\n'
        '    """Base."""\n'
        '    pass\n'
        '\n'
        'class Derived(Base):\n'
        '    """Derived."""\n'
        '    #: Derived attr doc\n'
        '    derived_attr = None\n'
    )
    analyzer = ModuleAnalyzer.for_string(code, 'test_mod')
    attr_docs = analyzer.find_attr_docs()
    return {
        'derived_attr_in_Derived_ns': ('Derived', 'derived_attr') in attr_docs,
        'derived_attr_in_Base_ns': ('Base', 'derived_attr') in attr_docs,
    }


def probe_04_simulate_filter_no_inherited_misses_base_attr():
    """O04: Without inherited-members, checking only (Derived, base_attr) in attr_docs misses inherited attr doc."""
    from sphinx.pycode import ModuleAnalyzer
    code = (
        'class Base:\n'
        '    """Base."""\n'
        '    #: Base attr doc\n'
        '    base_attr = None\n'
        '\n'
        'class Derived(Base):\n'
        '    """Derived."""\n'
        '    pass\n'
    )
    analyzer = ModuleAnalyzer.for_string(code, 'test_mod')
    attr_docs = analyzer.find_attr_docs()
    # Simulate current filter_members: only check current class namespace
    current_class_ns = 'Derived'
    member = 'base_attr'
    found = (current_class_ns, member) in attr_docs
    return {'found_in_current_ns_only': found}


def probe_05_simulate_filter_with_inherited_finds_base_attr():
    """O01/O02: With inherited-members, checking base class namespaces finds inherited attr docs."""
    from sphinx.pycode import ModuleAnalyzer
    code = (
        'class Base:\n'
        '    """Base."""\n'
        '    #: Base attr doc\n'
        '    base_attr = None\n'
        '\n'
        'class Derived(Base):\n'
        '    """Derived."""\n'
        '    pass\n'
    )
    analyzer = ModuleAnalyzer.for_string(code, 'test_mod')
    attr_docs = analyzer.find_attr_docs()
    current_class_ns = 'Derived'
    base_class_ns = 'Base'
    member = 'base_attr'
    found_current = (current_class_ns, member) in attr_docs
    found_base = (base_class_ns, member) in attr_docs
    found_with_inherited = found_current or found_base
    return {
        'found_in_current_ns': found_current,
        'found_in_base_ns': found_base,
        'found_with_inherited_lookup': found_with_inherited,
    }


def probe_06_simulate_filter_current_class_attr_always_found():
    """O03: Attribute docstrings in current class namespace are found regardless of inherited-members."""
    from sphinx.pycode import ModuleAnalyzer
    code = (
        'class Base:\n'
        '    """Base."""\n'
        '    pass\n'
        '\n'
        'class Derived(Base):\n'
        '    """Derived."""\n'
        '    #: Derived attr doc\n'
        '    derived_attr = None\n'
    )
    analyzer = ModuleAnalyzer.for_string(code, 'test_mod')
    attr_docs = analyzer.find_attr_docs()
    current_class_ns = 'Derived'
    member = 'derived_attr'
    found = (current_class_ns, member) in attr_docs
    return {'found_in_current_ns': found}


def probe_07_inherited_members_option_default():
    """PRESERVE: inherited_members_option(None) returns 'object'."""
    from sphinx.ext.autodoc import inherited_members_option
    result = inherited_members_option(None)
    return {'result': result, 'type': type(result).__name__}


def probe_08_inherited_members_option_custom_class():
    """PRESERVE: inherited_members_option('BaseClass') returns 'BaseClass'."""
    from sphinx.ext.autodoc import inherited_members_option
    result = inherited_members_option('BaseClass')
    return {'result': result, 'type': type(result).__name__}


def probe_09_inherited_members_option_empty_string():
    """PRESERVE: inherited_members_option('') returns empty string."""
    from sphinx.ext.autodoc import inherited_members_option
    result = inherited_members_option('')
    return {'result': result, 'type': type(result).__name__}


def probe_10_is_filtered_inherited_member_callable():
    """O05: is_filtered_inherited_member is importable and callable."""
    from sphinx.ext.autodoc import is_filtered_inherited_member
    return {'callable': callable(is_filtered_inherited_member), 'type': type(is_filtered_inherited_member).__name__}


def probe_11_is_filtered_inherited_member_object_filter():
    """O05: is_filtered_inherited_member filters members belonging to the 'object' class when that is the inherited-members value."""
    from sphinx.ext.autodoc import is_filtered_inherited_member
    # The function signature is is_filtered_inherited_member(name, inherited_members_option_value)
    # When inherited-members is 'object', members from object should be filtered
    result_object = is_filtered_inherited_member('__init__', 'object')
    result_custom = is_filtered_inherited_member('__init__', 'CustomBase')
    return {
        'filtered_when_object': result_object,
        'filtered_when_custom': result_custom,
    }


def probe_12_find_attr_docs_empty_module():
    """O06: find_attr_docs returns empty dict for module with no class attributes."""
    from sphinx.pycode import ModuleAnalyzer
    code = '\n'
    analyzer = ModuleAnalyzer.for_string(code, 'empty_mod')
    attr_docs = analyzer.find_attr_docs()
    return {'num_keys': len(attr_docs), 'is_empty': len(attr_docs) == 0}


def probe_13_find_attr_docs_module_level_attr():
    """O06: find_attr_docs includes module-level attributes with module-level namespace."""
    from sphinx.pycode import ModuleAnalyzer
    code = '#: Module level doc\nmodule_attr = 42\n'
    analyzer = ModuleAnalyzer.for_string(code, 'test_mod')
    attr_docs = analyzer.find_attr_docs()
    keys = list(attr_docs.keys())
    return {'keys': keys, 'num_keys': len(keys)}


def probe_14_find_attr_docs_nested_class_dotted_path():
    """O06: find_attr_docs uses dotted path for nested class namespaces."""
    from sphinx.pycode import ModuleAnalyzer
    code = (
        'class Outer:\n'
        '    """Outer."""\n'
        '    #: Outer attr doc\n'
        '    outer_attr = 1\n'
        '    class Inner:\n'
        '        """Inner."""\n'
        '        #: Inner attr doc\n'
        '        inner_attr = 2\n'
    )
    analyzer = ModuleAnalyzer.for_string(code, 'test_mod')
    attr_docs = analyzer.find_attr_docs()
    namespaces = sorted(set(ns for ns, _ in attr_docs.keys()))
    return {'namespaces': namespaces}


def probe_15_simulate_filter_multilevel_inheritance():
    """O01/O02: Multi-level inheritance - attr docs only under the defining class namespace."""
    from sphinx.pycode import ModuleAnalyzer
    code = (
        'class A:\n'
        '    """A."""\n'
        '    #: A attr doc\n'
        '    a_attr = 1\n'
        '\n'
        'class B(A):\n'
        '    """B."""\n'
        '    #: B attr doc\n'
        '    b_attr = 2\n'
        '\n'
        'class C(B):\n'
        '    """C."""\n'
        '    pass\n'
    )
    analyzer = ModuleAnalyzer.for_string(code, 'test_mod')
    attr_docs = analyzer.find_attr_docs()
    a_in_a = ('A', 'a_attr') in attr_docs
    a_in_b = ('B', 'a_attr') in attr_docs
    a_in_c = ('C', 'a_attr') in attr_docs
    # With inherited-members on C, should find a_attr by checking A and B namespaces
    found_via_any_base = a_in_a or a_in_b or a_in_c
    return {
        'a_attr_in_A': a_in_a,
        'a_attr_in_B': a_in_b,
        'a_attr_in_C': a_in_c,
        'found_via_any_base': found_via_any_base,
    }


def probe_16_members_option_none_returns_all():
    """PRESERVE: members_option(None) returns the ALL sentinel object."""
    from sphinx.ext.autodoc import members_option, ALL
    result = members_option(None)
    return {'is_ALL': result is ALL, 'result_type': type(result).__name__}


def probe_17_members_option_false_returns_none():
    """PRESERVE: members_option(False) returns None."""
    from sphinx.ext.autodoc import members_option
    result = members_option(False)
    return {'result': result, 'result_type': type(result).__name__}


def probe_18_find_attr_docs_docstring_content():
    """O06: find_attr_docs returns docstring content as list of strings for each key."""
    from sphinx.pycode import ModuleAnalyzer
    code = 'class MyClass:\n    """My class."""\n    #: This is the attr docstring\n    my_attr = None\n'
    analyzer = ModuleAnalyzer.for_string(code, 'test_mod')
    attr_docs = analyzer.find_attr_docs()
    key = ('MyClass', 'my_attr')
    if key in attr_docs:
        doc = attr_docs[key]
        return {
            'doc_type': type(doc).__name__,
            'doc_len': len(doc),
            'first_line': doc[0] if doc else None,
        }
    return {'found': False}


def probe_19_is_filtered_inherited_member_non_object():
    """O05: is_filtered_inherited_member does not filter members not belonging to the specified class."""
    from sphinx.ext.autodoc import is_filtered_inherited_member
    # A member from a subclass should not be filtered when inherited-members is 'object'
    result = is_filtered_inherited_member('custom_method', 'object')
    return {'filtered': result}


def probe_20_simulate_filter_no_inherited_no_base_lookup():
    """O04: Without inherited-members option, no base class namespace lookup occurs for attr docs."""
    from sphinx.pycode import ModuleAnalyzer
    code = (
        'class Base:\n'
        '    """Base."""\n'
        '    #: Base attr doc\n'
        '    base_attr = None\n'
        '\n'
        'class Derived(Base):\n'
        '    """Derived."""\n'
        '    #: Derived attr doc\n'
        '    derived_attr = None\n'
    )
    analyzer = ModuleAnalyzer.for_string(code, 'test_mod')
    attr_docs = analyzer.find_attr_docs()
    # Without inherited-members: only check Derived namespace
    derived_attr_found = ('Derived', 'derived_attr') in attr_docs
    base_attr_found_in_derived = ('Derived', 'base_attr') in attr_docs
    base_attr_found_in_base = ('Base', 'base_attr') in attr_docs
    return {
        'derived_attr_found_in_derived_ns': derived_attr_found,
        'base_attr_found_in_derived_ns': base_attr_found_in_derived,
        'base_attr_found_in_base_ns': base_attr_found_in_base,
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
