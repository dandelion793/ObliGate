"""
Behaviour probes for the Python domain attribute cross-reference fix.
Tests find_obj and resolve_xref in sphinx.domains.python.PythonDomain.
"""


def _make_env():
    """Create a minimal mock BuildEnvironment for testing."""
    class MockEnv:
        def __init__(self):
            self.domaindata = {}
            self.docname = 'testdoc'
            self.ref_context = {}
    return MockEnv()


def _make_domain(env=None):
    """Create a PythonDomain with a mock environment."""
    from sphinx.domains.python import PythonDomain
    if env is None:
        env = _make_env()
    return PythonDomain(env)


def _add_obj(domain, name, objtype, node_id=None, docname='testdoc'):
    """Directly insert an object entry into the domain's object inventory."""
    from sphinx.domains.python import ObjectEntry
    if node_id is None:
        node_id = name.replace('.', '-')
    domain.data['objects'][name] = ObjectEntry(docname, node_id, objtype, False)


def _find(domain, modname, classname, name, objtype, searchmode=0):
    """Call find_obj and return list of (fully_qualified_name, objtype) tuples."""
    results = domain.find_obj(modname, classname, name, objtype, searchmode)
    return [(n, entry.objtype) for n, entry in results]


def probe_01_attr_refspecific_cross_class_module():
    """O01: find_obj searchmode=1 type=attr should not fuzzy-match attributes
    from a different class AND different module than the referencing context."""
    domain = _make_domain()
    _add_obj(domain, 'pkg.subA.Foo.limit', 'attribute')
    _add_obj(domain, 'pkg.subB.Bar.limit', 'attribute')
    results = _find(domain, 'pkg.subA', 'Foo', 'limit', 'attr', searchmode=1)
    return results


def probe_02_attr_refspecific_no_same_context():
    """O01/O02: When no attribute of the same name exists in the referencing
    class/module context, find_obj searchmode=1 should not return an unrelated
    attribute from a completely different class and module."""
    domain = _make_domain()
    _add_obj(domain, 'pkg.subB.Bar.limit', 'attribute')
    results = _find(domain, 'pkg.subA', 'Foo', 'limit', 'attr', searchmode=1)
    return results


def probe_03_attr_refspecific_same_class():
    """O02: find_obj searchmode=1 type=attr should match an attribute in the
    same class context as the referencing node."""
    domain = _make_domain()
    _add_obj(domain, 'pkg.subA.Foo.limit', 'attribute')
    _add_obj(domain, 'pkg.subB.Bar.limit', 'attribute')
    results = _find(domain, 'pkg.subA', 'Foo', 'limit', 'attr', searchmode=1)
    return results


def probe_04_attr_refspecific_same_module_diff_class():
    """O02: find_obj searchmode=1 type=attr should match an attribute in the
    same module but a different class (shares module context)."""
    domain = _make_domain()
    _add_obj(domain, 'pkg.subA.Foo.limit', 'attribute')
    _add_obj(domain, 'pkg.subA.Bar.limit', 'attribute')
    _add_obj(domain, 'pkg.subB.Baz.limit', 'attribute')
    results = _find(domain, 'pkg.subA', 'Foo', 'limit', 'attr', searchmode=1)
    return results


def probe_05_attr_nonrefspecific_resolution():
    """O03: find_obj searchmode=0 type=attr should preserve the existing
    resolution order: exact name, then classname.name, then modname.name,
    then modname.classname.name."""
    domain = _make_domain()
    _add_obj(domain, 'limit', 'attribute')
    _add_obj(domain, 'Foo.limit', 'attribute')
    _add_obj(domain, 'pkg.limit', 'attribute')
    _add_obj(domain, 'pkg.Foo.limit', 'attribute')
    results = _find(domain, 'pkg', 'Foo', 'limit', 'attr', searchmode=0)
    return results


def probe_06_attr_nonrefspecific_qualified():
    """O03: find_obj searchmode=0 with a fully-qualified target name should
    resolve to the exact match regardless of modname/classname context."""
    domain = _make_domain()
    _add_obj(domain, 'pkg.Foo.limit', 'attribute')
    _add_obj(domain, 'other.Bar.limit', 'attribute')
    results = _find(domain, 'other', 'Bar', 'pkg.Foo.limit', 'attr', searchmode=0)
    return results


def probe_07_func_refspecific_fuzzy():
    """O04: find_obj searchmode=1 type=func should still return fuzzy matches
    across different modules (non-attribute types unaffected by the fix)."""
    domain = _make_domain()
    _add_obj(domain, 'pkg.subA.process', 'function')
    _add_obj(domain, 'pkg.subB.process', 'function')
    results = _find(domain, 'pkg.subA', None, 'process', 'func', searchmode=1)
    return results


def probe_08_meth_refspecific_fuzzy():
    """O04: find_obj searchmode=1 type=meth should still return fuzzy matches
    across different classes/modules (non-attribute types unaffected)."""
    domain = _make_domain()
    _add_obj(domain, 'pkg.Foo.run', 'method')
    _add_obj(domain, 'pkg.Bar.run', 'method')
    results = _find(domain, 'pkg', 'Foo', 'run', 'meth', searchmode=1)
    return results


def probe_09_attr_meth_fallback():
    """O05: When find_obj with type=attr returns no results, the fallback to
    type=meth should still find a method of the same name in the same context."""
    domain = _make_domain()
    _add_obj(domain, 'pkg.Foo.limit', 'method')
    attr_results = _find(domain, 'pkg', 'Foo', 'limit', 'attr', searchmode=1)
    meth_results = _find(domain, 'pkg', 'Foo', 'limit', 'meth', searchmode=1)
    return {'attr_results': attr_results, 'meth_results': meth_results}


def probe_10_instance_var_no_crosslink():
    """O06: An instance variable (attribute) documented in one class should not
    produce a cross-reference link to an attribute of the same name in an
    unrelated class in a different module (via find_obj searchmode=1)."""
    domain = _make_domain()
    _add_obj(domain, 'db_pkg.DBHandler.limit', 'attribute')
    _add_obj(domain, 'config_pkg.ConfigOpts.limit', 'attribute')
    results = _find(domain, 'db_pkg', 'DBHandler', 'limit', 'attr', searchmode=1)
    return results


def probe_11_explicit_qualified_attr():
    """O07: An explicit fully-qualified cross-reference like :attr:`Foo.limit`
    should resolve correctly when the context matches."""
    domain = _make_domain()
    _add_obj(domain, 'pkg.Foo.limit', 'attribute')
    _add_obj(domain, 'pkg.Bar.limit', 'attribute')
    results = _find(domain, 'pkg', 'Foo', 'Foo.limit', 'attr', searchmode=1)
    return results


def probe_12_explicit_qualified_attr_other_ctx():
    """O07: An explicit fully-qualified cross-reference should resolve to the
    correct target even when the referencing context is different."""
    domain = _make_domain()
    _add_obj(domain, 'pkg.Foo.limit', 'attribute')
    _add_obj(domain, 'other.Bar.limit', 'attribute')
    results = _find(domain, 'other', 'Bar', 'pkg.Foo.limit', 'attr', searchmode=1)
    return results


def probe_13_preserve_nonrefspecific_func():
    """PRESERVE: find_obj searchmode=0 for function type should preserve the
    existing resolution order (exact, classname, modname, modname.classname)."""
    domain = _make_domain()
    _add_obj(domain, 'myfunc', 'function')
    _add_obj(domain, 'pkg.myfunc', 'function')
    results = _find(domain, 'pkg', None, 'myfunc', 'func', searchmode=0)
    return results


def probe_14_preserve_class_refspecific():
    """PRESERVE: find_obj searchmode=1 for class type should still perform
    fuzzy matching across modules (class resolution unaffected by attr fix)."""
    domain = _make_domain()
    _add_obj(domain, 'pkg.subA.MyClass', 'class')
    _add_obj(domain, 'pkg.subB.MyClass', 'class')
    results = _find(domain, 'pkg.subA', None, 'MyClass', 'class', searchmode=1)
    return results


def probe_15_preserve_exact_match_attr():
    """PRESERVE: find_obj searchmode=1 with an exact fully-qualified name that
    exists in the object inventory should always return that exact match,
    regardless of the modname/classname context provided."""
    domain = _make_domain()
    _add_obj(domain, 'pkg.Foo.limit', 'attribute')
    results = _find(domain, None, None, 'pkg.Foo.limit', 'attr', searchmode=1)
    return results


def probe_16_preserve_none_context_attr():
    """PRESERVE: find_obj searchmode=0 with None modname and None classname
    should still resolve an unqualified name by exact match in the inventory."""
    domain = _make_domain()
    _add_obj(domain, 'limit', 'attribute')
    _add_obj(domain, 'pkg.Foo.limit', 'attribute')
    results = _find(domain, None, None, 'limit', 'attr', searchmode=0)
    return results


def probe_17_attr_refspecific_module_only_context():
    """O02: find_obj searchmode=1 type=attr with module context but no class
    context should match attributes in the same module and reject those in
    different modules."""
    domain = _make_domain()
    _add_obj(domain, 'pkg.subA.limit', 'attribute')
    _add_obj(domain, 'pkg.subB.limit', 'attribute')
    results = _find(domain, 'pkg.subA', None, 'limit', 'attr', searchmode=1)
    return results


def probe_18_attr_refspecific_class_only_context():
    """O02: find_obj searchmode=1 type=attr with class context but no module
    context — observe whether same-class-name matches across modules are
    returned (edge case for context sharing)."""
    domain = _make_domain()
    _add_obj(domain, 'pkgA.Foo.limit', 'attribute')
    _add_obj(domain, 'pkgB.Foo.limit', 'attribute')
    results = _find(domain, None, 'Foo', 'limit', 'attr', searchmode=1)
    return results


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
