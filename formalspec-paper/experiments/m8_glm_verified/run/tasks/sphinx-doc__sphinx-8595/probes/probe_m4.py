"""
Behaviour probes for the autodoc empty __all__ bug fix.
Each probe observes; it never asserts.
"""


def probe_01_getall_no_all():
    """PRESERVE: getall returns None when module has no __all__ attribute"""
    import types
    from sphinx.util.inspect import getall

    mod = types.ModuleType('probe_no_all')
    # deliberately do NOT set __all__
    mod.foo = lambda: None
    return getall(mod)


def probe_02_getall_empty_list():
    """O01: getall returns empty list (not None) when module has __all__ = []"""
    import types
    from sphinx.util.inspect import getall

    mod = types.ModuleType('probe_empty_all')
    mod.__all__ = []
    mod.foo = lambda: None
    result = getall(mod)
    return {'type': type(result).__name__, 'value': result, 'is_none': result is None}


def probe_03_getall_nonempty_list():
    """PRESERVE: getall returns the list when module has non-empty __all__"""
    import types
    from sphinx.util.inspect import getall

    mod = types.ModuleType('probe_nonempty_all')
    mod.__all__ = ['foo', 'bar']
    mod.foo = lambda: None
    mod.bar = lambda: None
    return getall(mod)


def probe_04_getall_tuple_all():
    """PRESERVE: getall accepts tuple __all__ and returns it as a tuple"""
    import types
    from sphinx.util.inspect import getall

    mod = types.ModuleType('probe_tuple_all')
    mod.__all__ = ('foo',)
    mod.foo = lambda: None
    result = getall(mod)
    return {'type': type(result).__name__, 'value': list(result)}


def probe_05_getall_invalid_raises():
    """PRESERVE: getall raises ValueError for __all__ containing non-strings"""
    import types
    from sphinx.util.inspect import getall

    mod = types.ModuleType('probe_invalid_all')
    mod.__all__ = [1, 2, 3]
    try:
        getall(mod)
        return 'no_error'
    except ValueError:
        return 'ValueError'
    except Exception as e:
        return type(e).__name__


def probe_06_not_all_branching():
    """O01: The 'if not __all__' condition treats None and [] identically (the bug)"""
    from sphinx.util.inspect import getall
    import types

    mod_none = types.ModuleType('p6_none')
    mod_none.foo = lambda: None

    mod_empty = types.ModuleType('p6_empty')
    mod_empty.__all__ = []
    mod_empty.foo = lambda: None

    all_none = getall(mod_none)
    all_empty = getall(mod_empty)

    # This is the core of the bug: both are falsy in the current code
    branch_none = not all_none
    branch_empty = not all_empty

    return {
        'all_none': all_none,
        'all_empty_type': type(all_empty).__name__,
        'all_empty_len': len(all_empty) if all_empty is not None else None,
        'branch_none': branch_none,
        'branch_empty': branch_empty,
        'branches_equal': branch_none == branch_empty,
    }


def probe_07_object_member_defaults():
    """PRESERVE: ObjectMember defaults to skipped=False"""
    from sphinx.ext.autodoc import ObjectMember

    m = ObjectMember('name', None)
    return {'skipped': m.skipped, 'name': m.__name__}


def probe_08_object_member_skipped_true():
    """O01: ObjectMember can be created with skipped=True"""
    from sphinx.ext.autodoc import ObjectMember

    m = ObjectMember('hidden', None, skipped=True)
    return {'skipped': m.skipped, 'name': m.__name__}


def probe_09_module_doc_empty_all_members():
    """O01: ModuleDocumenter.get_object_members with __all__=[] — observes whether
    members are returned or all are skipped (the core bug scenario)"""
    import types
    import sys
    from unittest.mock import MagicMock
    from docutils.statemachine import StringList
    from sphinx.ext.autodoc import ModuleDocumenter
    from sphinx.util.inspect import getall

    modname = '_probe_09_empty_all'
    mod = types.ModuleType(modname)
    mod.__all__ = []

    def foo():
        "docstring for foo"
    def bar():
        "docstring for bar"
    mod.foo = foo
    mod.bar = bar

    sys.modules[modname] = mod

    directive = MagicMock()
    directive.genopt = {}
    directive.env = MagicMock()
    directive.env.config = MagicMock()
    directive.env.config.autodoc_member_order = 'alphabetical'
    directive.env.config.autodoc_default_options = {}
    directive.env.config.autodoc_warningiserror = False
    directive.env.app = MagicMock()
    directive.env.app.registry = MagicMock()
    directive.env.app.registry.documenters = {}
    directive.result = StringList()

    documenter = ModuleDocumenter(directive, modname)
    documenter.options = MagicMock()
    documenter.options.members = ['foo', 'bar']
    documenter.options.inherited_members = None
    documenter.options.undoc_members = True
    documenter.options.private_members = False
    documenter.options.special_members = None
    documenter.options.imported_members = False
    documenter.options.exclude_members = set()
    documenter.options.member_order = 'alphabetical'
    documenter.options.filter_modules = None
    documenter.options.noindex = False
    documenter.options.annotation = None

    documenter.parse_name()
    documenter.import_object()

    all_val = getall(documenter.object)
    want_all, members = documenter.get_object_members(True)

    skipped_names = [m.__name__ for m in members if m.skipped]
    unskipped_names = [m.__name__ for m in members if not m.skipped]

    del sys.modules[modname]

    return {
        'all_value_type': type(all_val).__name__,
        'all_value_len': len(all_val) if all_val is not None else None,
        'want_all': want_all,
        'total_members': len(members),
        'skipped_names': sorted(skipped_names),
        'unskipped_names': sorted(unskipped_names),
    }


def probe_10_module_doc_no_all_members():
    """O02: ModuleDocumenter.get_object_members with no __all__ — all implicit
    module members should be returned (existing behaviour must be preserved)"""
    import types
    import sys
    from unittest.mock import MagicMock
    from docutils.statemachine import StringList
    from sphinx.ext.autodoc import ModuleDocumenter
    from sphinx.util.inspect import getall

    modname = '_probe_10_no_all'
    mod = types.ModuleType(modname)
    # No __all__ defined

    def foo():
        "docstring for foo"
    def bar():
        "docstring for bar"
    mod.foo = foo
    mod.bar = bar

    sys.modules[modname] = mod

    directive = MagicMock()
    directive.genopt = {}
    directive.env = MagicMock()
    directive.env.config = MagicMock()
    directive.env.config.autodoc_member_order = 'alphabetical'
    directive.env.config.autodoc_default_options = {}
    directive.env.config.autodoc_warningiserror = False
    directive.env.app = MagicMock()
    directive.env.app.registry = MagicMock()
    directive.env.app.registry.documenters = {}
    directive.result = StringList()

    documenter = ModuleDocumenter(directive, modname)
    documenter.options = MagicMock()
    documenter.options.members = ['foo', 'bar']
    documenter.options.inherited_members = None
    documenter.options.undoc_members = True
    documenter.options.private_members = False
    documenter.options.special_members = None
    documenter.options.imported_members = False
    documenter.options.exclude_members = set()
    documenter.options.member_order = 'alphabetical'
    documenter.options.filter_modules = None
    documenter.options.noindex = False
    documenter.options.annotation = None

    documenter.parse_name()
    documenter.import_object()

    all_val = getall(documenter.object)
    want_all, members = documenter.get_object_members(True)

    skipped_names = [m.__name__ for m in members if m.skipped]
    unskipped_names = [m.__name__ for m in members if not m.skipped]

    del sys.modules[modname]

    return {
        'all_value': all_val,
        'want_all': want_all,
        'total_members': len(members),
        'skipped_names': sorted(skipped_names),
        'unskipped_names': sorted(unskipped_names),
    }


def probe_11_module_doc_nonempty_all_members():
    """O03: ModuleDocumenter.get_object_members with non-empty __all__ — members
    not in __all__ should be marked as skipped, want_all should be False"""
    import types
    import sys
    from unittest.mock import MagicMock
    from docutils.statemachine import StringList
    from sphinx.ext.autodoc import ModuleDocumenter
    from sphinx.util.inspect import getall

    modname = '_probe_11_nonempty_all'
    mod = types.ModuleType(modname)
    mod.__all__ = ['foo']

    def foo():
        "docstring for foo"
    def bar():
        "docstring for bar"
    mod.foo = foo
    mod.bar = bar

    sys.modules[modname] = mod

    directive = MagicMock()
    directive.genopt = {}
    directive.env = MagicMock()
    directive.env.config = MagicMock()
    directive.env.config.autodoc_member_order = 'alphabetical'
    directive.env.config.autodoc_default_options = {}
    directive.env.config.autodoc_warningiserror = False
    directive.env.app = MagicMock()
    directive.env.app.registry = MagicMock()
    directive.env.app.registry.documenters = {}
    directive.result = StringList()

    documenter = ModuleDocumenter(directive, modname)
    documenter.options = MagicMock()
    documenter.options.members = ['foo', 'bar']
    documenter.options.inherited_members = None
    documenter.options.undoc_members = True
    documenter.options.private_members = False
    documenter.options.special_members = None
    documenter.options.imported_members = False
    documenter.options.exclude_members = set()
    documenter.options.member_order = 'alphabetical'
    documenter.options.filter_modules = None
    documenter.options.noindex = False
    documenter.options.annotation = None

    documenter.parse_name()
    documenter.import_object()

    all_val = getall(documenter.object)
    want_all, members = documenter.get_object_members(True)

    skipped_names = [m.__name__ for m in members if m.skipped]
    unskipped_names = [m.__name__ for m in members if not m.skipped]

    del sys.modules[modname]

    return {
        'all_value': list(all_val) if all_val is not None else None,
        'want_all': want_all,
        'total_members': len(members),
        'skipped_names': sorted(skipped_names),
        'unskipped_names': sorted(unskipped_names),
    }


def probe_12_sort_members_bysource_empty_all():
    """O04: sort_members with __all__=[] and order='bysource' — should handle
    empty __all__ without error and produce consistent (empty) result"""
    import types
    import sys
    from unittest.mock import MagicMock
    from docutils.statemachine import StringList
    from sphinx.ext.autodoc import ModuleDocumenter, ObjectMember

    modname = '_probe_12_sort_empty'
    mod = types.ModuleType(modname)
    mod.__all__ = []

    def foo():
        "docstring"
    mod.foo = foo

    sys.modules[modname] = mod

    directive = MagicMock()
    directive.genopt = {}
    directive.env = MagicMock()
    directive.env.config = MagicMock()
    directive.env.config.autodoc_member_order = 'bysource'
    directive.env.config.autodoc_default_options = {}
    directive.env.config.autodoc_warningiserror = False
    directive.env.app = MagicMock()
    directive.env.app.registry = MagicMock()
    directive.env.app.registry.documenters = {}
    directive.result = StringList()

    documenter = ModuleDocumenter(directive, modname)
    documenter.options = MagicMock()
    documenter.options.members = ['foo']
    documenter.options.inherited_members = None
    documenter.options.undoc_members = True
    documenter.options.private_members = False
    documenter.options.special_members = None
    documenter.options.imported_members = False
    documenter.options.exclude_members = set()
    documenter.options.member_order = 'bysource'
    documenter.options.filter_modules = None
    documenter.options.noindex = False
    documenter.options.annotation = None

    documenter.parse_name()
    documenter.import_object()

    # Build member list as get_object_members would
    want_all, members = documenter.get_object_members(True)

    # Now call sort_members
    documenter.sort_members(members, want_all)

    sorted_names = [m.__name__ for m in members]
    sorted_skipped = [m.skipped for m in members]

    del sys.modules[modname]

    return {
        'want_all': want_all,
        'sorted_names': sorted_names,
        'sorted_skipped': sorted_skipped,
    }


def probe_13_sort_members_bysource_nonempty_all():
    """PRESERVE: sort_members with non-empty __all__ and order='bysource' works"""
    import types
    import sys
    from unittest.mock import MagicMock
    from docutils.statemachine import StringList
    from sphinx.ext.autodoc import ModuleDocumenter

    modname = '_probe_13_sort_nonempty'
    mod = types.ModuleType(modname)
    mod.__all__ = ['foo', 'bar']

    def foo():
        "docstring foo"
    def bar():
        "docstring bar"
    mod.foo = foo
    mod.bar = bar

    sys.modules[modname] = mod

    directive = MagicMock()
    directive.genopt = {}
    directive.env = MagicMock()
    directive.env.config = MagicMock()
    directive.env.config.autodoc_member_order = 'bysource'
    directive.env.config.autodoc_default_options = {}
    directive.env.config.autodoc_warningiserror = False
    directive.env.app = MagicMock()
    directive.env.app.registry = MagicMock()
    directive.env.app.registry.documenters = {}
    directive.result = StringList()

    documenter = ModuleDocumenter(directive, modname)
    documenter.options = MagicMock()
    documenter.options.members = ['foo', 'bar']
    documenter.options.inherited_members = None
    documenter.options.undoc_members = True
    documenter.options.private_members = False
    documenter.options.special_members = None
    documenter.options.imported_members = False
    documenter.options.exclude_members = set()
    documenter.options.member_order = 'bysource'
    documenter.options.filter_modules = None
    documenter.options.noindex = False
    documenter.options.annotation = None

    documenter.parse_name()
    documenter.import_object()

    want_all, members = documenter.get_object_members(True)
    documenter.sort_members(members, want_all)

    sorted_names = [m.__name__ for m in members]
    sorted_skipped = [m.skipped for m in members]

    del sys.modules[modname]

    return {
        'want_all': want_all,
        'sorted_names': sorted_names,
        'sorted_skipped': sorted_skipped,
    }


def probe_14_empty_all_vs_none_distinguishability():
    """O01: Core distinguishability — getall returns distinguishable types for
    no-__all__ vs empty-__all__, but 'if not' conflates them"""
    import types
    from sphinx.util.inspect import getall

    mod_no_all = types.ModuleType('p14_no_all')
    mod_no_all.x = 1

    mod_empty_all = types.ModuleType('p14_empty_all')
    mod_empty_all.__all__ = []
    mod_empty_all.x = 1

    val_none = getall(mod_no_all)
    val_empty = getall(mod_empty_all)

    return {
        'none_is_none': val_none is None,
        'empty_is_none': val_empty is None,
        'empty_is_list': isinstance(val_empty, list),
        'empty_len': len(val_empty) if val_empty is not None else None,
        'values_distinguishable': val_none != val_empty,
        'not_conflates': (not val_none) == (not val_empty),
        'is_none_distinguishes': (val_none is None) != (val_empty is None),
    }


def probe_15_module_doc_empty_all_want_all():
    """O01: When __all__=[], get_object_members should return want_all=False
    (the else branch), not want_all=True (the if-not branch)"""
    import types
    import sys
    from unittest.mock import MagicMock
    from docutils.statemachine import StringList
    from sphinx.ext.autodoc import ModuleDocumenter

    modname = '_probe_15_empty_want_all'
    mod = types.ModuleType(modname)
    mod.__all__ = []

    def baz():
        "docstring"
    mod.baz = baz

    sys.modules[modname] = mod

    directive = MagicMock()
    directive.genopt = {}
    directive.env = MagicMock()
    directive.env.config = MagicMock()
    directive.env.config.autodoc_member_order = 'alphabetical'
    directive.env.config.autodoc_default_options = {}
    directive.env.config.autodoc_warningiserror = False
    directive.env.app = MagicMock()
    directive.env.app.registry = MagicMock()
    directive.env.app.registry.documenters = {}
    directive.result = StringList()

    documenter = ModuleDocumenter(directive, modname)
    documenter.options = MagicMock()
    documenter.options.members = ['baz']
    documenter.options.inherited_members = None
    documenter.options.undoc_members = True
    documenter.options.private_members = False
    documenter.options.special_members = None
    documenter.options.imported_members = False
    documenter.options.exclude_members = set()
    documenter.options.member_order = 'alphabetical'
    documenter.options.filter_modules = None
    documenter.options.noindex = False
    documenter.options.annotation = None

    documenter.parse_name()
    documenter.import_object()

    want_all, members = documenter.get_object_members(True)

    # With the bug: want_all=True, members unskipped
    # After fix: want_all=False, members skipped
    all_skipped = all(m.skipped for m in members)
    any_skipped = any(m.skipped for m in members)

    del sys.modules[modname]

    return {
        'want_all': want_all,
        'member_count': len(members),
        'all_skipped': all_skipped,
        'any_skipped': any_skipped,
        'skipped_names': [m.__name__ for m in members if m.skipped],
        'unskipped_names': [m.__name__ for m in members if not m.skipped],
    }


def probe_16_module_doc_no_all_want_all():
    """O02: When __all__ is not defined, get_object_members must return
    want_all=True and all members unskipped (preserved behaviour)"""
    import types
    import sys
    from unittest.mock import MagicMock
    from docutils.statemachine import StringList
    from sphinx.ext.autodoc import ModuleDocumenter

    modname = '_probe_16_no_all_want'
    mod = types.ModuleType(modname)
    # No __all__

    def baz():
        "docstring"
    mod.baz = baz

    sys.modules[modname] = mod

    directive = MagicMock()
    directive.genopt = {}
    directive.env = MagicMock()
    directive.env.config = MagicMock()
    directive.env.config.autodoc_member_order = 'alphabetical'
    directive.env.config.autodoc_default_options = {}
    directive.env.config.autodoc_warningiserror = False
    directive.env.app = MagicMock()
    directive.env.app.registry = MagicMock()
    directive.env.app.registry.documenters = {}
    directive.result = StringList()

    documenter = ModuleDocumenter(directive, modname)
    documenter.options = MagicMock()
    documenter.options.members = ['baz']
    documenter.options.inherited_members = None
    documenter.options.undoc_members = True
    documenter.options.private_members = False
    documenter.options.special_members = None
    documenter.options.imported_members = False
    documenter.options.exclude_members = set()
    documenter.options.member_order = 'alphabetical'
    documenter.options.filter_modules = None
    documenter.options.noindex = False
    documenter.options.annotation = None

    documenter.parse_name()
    documenter.import_object()

    want_all, members = documenter.get_object_members(True)

    all_unskipped = all(not m.skipped for m in members)

    del sys.modules[modname]

    return {
        'want_all': want_all,
        'member_count': len(members),
        'all_unskipped': all_unskipped,
        'unskipped_names': [m.__name__ for m in members if not m.skipped],
    }


def probe_17_nonempty_all_skips_unlisted():
    """O03: With __all__=['foo'], member 'bar' not in __all__ must be skipped"""
    import types
    import sys
    from unittest.mock import MagicMock
    from docutils.statemachine import StringList
    from sphinx.ext.autodoc import ModuleDocumenter

    modname = '_probe_17_partial_all'
    mod = types.ModuleType(modname)
    mod.__all__ = ['foo']

    def foo():
        "foo doc"
    def bar():
        "bar doc"
    mod.foo = foo
    mod.bar = bar

    sys.modules[modname] = mod

    directive = MagicMock()
    directive.genopt = {}
    directive.env = MagicMock()
    directive.env.config = MagicMock()
    directive.env.config.autodoc_member_order = 'alphabetical'
    directive.env.config.autodoc_default_options = {}
    directive.env.config.autodoc_warningiserror = False
    directive.env.app = MagicMock()
    directive.env.app.registry = MagicMock()
    directive.env.app.registry.documenters = {}
    directive.result = StringList()

    documenter = ModuleDocumenter(directive, modname)
    documenter.options = MagicMock()
    documenter.options.members = ['foo', 'bar']
    documenter.options.inherited_members = None
    documenter.options.undoc_members = True
    documenter.options.private_members = False
    documenter.options.special_members = None
    documenter.options.imported_members = False
    documenter.options.exclude_members = set()
    documenter.options.member_order = 'alphabetical'
    documenter.options.filter_modules = None
    documenter.options.noindex = False
    documenter.options.annotation = None

    documenter.parse_name()
    documenter.import_object()

    want_all, members = documenter.get_object_members(True)

    member_info = {m.__name__: m.skipped for m in members}

    del sys.modules[modname]

    return {
        'want_all': want_all,
        'member_info': member_info,
    }


def probe_18_members_option_all():
    """PRESERVE: members_option(None) returns ALL sentinel"""
    from sphinx.ext.autodoc import members_option, ALL

    result = members_option(None)
    return {'is_ALL': result is ALL, 'type': type(result).__name__}


def probe_19_empty_all_multiple_members():
    """O01: Empty __all__ with three functions — none should be documented
    (reproduces the exact scenario from the bug report)"""
    import types
    import sys
    from unittest.mock import MagicMock
    from docutils.statemachine import StringList
    from sphinx.ext.autodoc import ModuleDocumenter

    modname = '_probe_19_bug_report'
    mod = types.ModuleType(modname)
    mod.__all__ = []

    def foo():
        "docstring"
    def bar():
        "docstring"
    def baz():
        "docstring"
    mod.foo = foo
    mod.bar = bar
    mod.baz = baz

    sys.modules[modname] = mod

    directive = MagicMock()
    directive.genopt = {}
    directive.env = MagicMock()
    directive.env.config = MagicMock()
    directive.env.config.autodoc_member_order = 'alphabetical'
    directive.env.config.autodoc_default_options = {}
    directive.env.config.autodoc_warningiserror = False
    directive.env.app = MagicMock()
    directive.env.app.registry = MagicMock()
    directive.env.app.registry.documenters = {}
    directive.result = StringList()

    documenter = ModuleDocumenter(directive, modname)
    documenter.options = MagicMock()
    documenter.options.members = ['foo', 'bar', 'baz']
    documenter.options.inherited_members = None
    documenter.options.undoc_members = True
    documenter.options.private_members = False
    documenter.options.special_members = None
    documenter.options.imported_members = False
    documenter.options.exclude_members = set()
    documenter.options.member_order = 'alphabetical'
    documenter.options.filter_modules = None
    documenter.options.noindex = False
    documenter.options.annotation = None

    documenter.parse_name()
    documenter.import_object()

    want_all, members = documenter.get_object_members(True)

    unskipped = sorted([m.__name__ for m in members if not m.skipped])
    skipped = sorted([m.__name__ for m in members if m.skipped])

    del sys.modules[modname]

    return {
        'want_all': want_all,
        'unskipped': unskipped,
        'skipped': skipped,
        'total': len(members),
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
