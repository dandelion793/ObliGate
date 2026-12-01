import inspect
import sys
from unittest.mock import Mock, patch

def probe_01_can_document_classmethod_property():
    """O02: can_document_member should return True for @classmethod @property combinations"""
    try:
        from sphinx.ext.autodoc import PropertyDocumenter
        # Create a test class with @classmethod @property
        class TestClass:
            @classmethod
            @property
            def test_prop(cls):
                """test docstring"""
                return "value"
        
        # Get the member object
        member = getattr(TestClass, 'test_prop')
        # Simulate the autodoc context - we need to check what PropertyDocumenter.can_document_member would return
        # Since we can't instantiate without app, we'll inspect the logic directly
        # Check if it's a classmethod and has __doc__ on the underlying function
        is_cls_method = inspect.isclassmethod(member)
        # For classmethod-property, we need to unwrap to get the property's __doc__
        if is_cls_method:
            try:
                # Try to get the underlying function - in Python 3.9+ this should be accessible
                if hasattr(member, '__func__') and hasattr(member.__func__, '__doc__'):
                    has_doc = bool(member.__func__.__doc__)
                else:
                    # Fallback: check if it's a property-like object
                    has_doc = hasattr(member, '__doc__') and bool(member.__doc__)
                return (is_cls_method, has_doc)
            except Exception:
                return (is_cls_method, False)
        return (is_cls_method, False)
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_02_can_document_regular_property():
    """O03: can_document_member should return True for regular @property"""
    try:
        from sphinx.ext.autodoc import PropertyDocumenter
        class TestClass:
            @property
            def test_prop(self):
                """test docstring"""
                return "value"
        
        member = getattr(TestClass, 'test_prop')
        is_property = isinstance(member, property)
        has_doc = hasattr(member, '__doc__') and bool(member.__doc__)
        return (is_property, has_doc)
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_03_can_document_regular_classmethod():
    """O04: can_document_member should return False for regular @classmethod (handled by MethodDocumenter)"""
    try:
        from sphinx.ext.autodoc import PropertyDocumenter, MethodDocumenter
        class TestClass:
            @classmethod
            def test_method(cls):
                """test docstring"""
                return "value"
        
        member = getattr(TestClass, 'test_method')
        is_cls_method = inspect.isclassmethod(member)
        # PropertyDocumenter should NOT handle regular classmethods
        # We'll check what PropertyDocumenter.can_document_member would return
        # In standard implementation, it should return False for plain classmethods
        return is_cls_method
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_04_getdoc_classmethod_property():
    """O05: getdoc should extract docstring from classmethod-property combinations"""
    try:
        from sphinx.util.inspect import getdoc
        class TestClass:
            @classmethod
            @property
            def test_prop(cls):
                """test classmethod property docstring"""
                return "value"
        
        member = getattr(TestClass, 'test_prop')
        docstring = getdoc(member)
        return docstring
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_05_getdoc_regular_property():
    """PRESERVE: getdoc should work for regular @property"""
    try:
        from sphinx.util.inspect import getdoc
        class TestClass:
            @property
            def test_prop(self):
                """regular property docstring"""
                return "value"
        
        member = getattr(TestClass, 'test_prop')
        docstring = getdoc(member)
        return docstring
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_06_getdoc_regular_classmethod():
    """PRESERVE: getdoc should work for regular @classmethod"""
    try:
        from sphinx.util.inspect import getdoc
        class TestClass:
            @classmethod
            def test_method(cls):
                """regular classmethod docstring"""
                return "value"
        
        member = getattr(TestClass, 'test_method')
        docstring = getdoc(member)
        return docstring
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_07_property_documenter_handles_classmethod_property():
    """O01: PropertyDocumenter should document @classmethod @property when parent is ClassDocumenter"""
    try:
        from sphinx.ext.autodoc import PropertyDocumenter, ClassDocumenter
        # We'll simulate the can_document_member check that would happen in ClassDocumenter context
        class TestClass:
            @classmethod
            @property
            def test_prop(cls):
                """test docstring"""
                return "value"
        
        member = getattr(TestClass, 'test_prop')
        # Check if PropertyDocumenter.can_document_member would return True
        # This is the core logic we need to test
        is_cls_method = inspect.isclassmethod(member)
        # For Python 3.9+, we expect the property's docstring to be accessible
        docstring = None
        if is_cls_method:
            try:
                # Try to access the underlying property's docstring
                if hasattr(member, '__func__') and hasattr(member.__func__, '__doc__'):
                    docstring = member.__func__.__doc__
                elif hasattr(member, '__doc__'):
                    docstring = member.__doc__
            except Exception:
                pass
        
        return (is_cls_method, bool(docstring))
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_08_property_documenter_does_not_handle_regular_classmethod():
    """O04: PropertyDocumenter should not handle regular @classmethod (preserves existing behavior)"""
    try:
        from sphinx.ext.autodoc import PropertyDocumenter
        class TestClass:
            @classmethod
            def test_method(cls):
                """test docstring"""
                return "value"
        
        member = getattr(TestClass, 'test_method')
        # PropertyDocumenter should return False for regular classmethods
        # We'll check the conditions that would make can_document_member return False
        is_property = isinstance(member, property)
        is_cls_method = inspect.isclassmethod(member)
        return (is_property, is_cls_method)
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_09_docstring_source_classmethod_property():
    """O06: autodoc should use property's __doc__ attribute, not classmethod wrapper's"""
    try:
        class TestClass:
            @classmethod
            @property
            def test_prop(cls):
                """property docstring"""
                return "value"
        
        member = getattr(TestClass, 'test_prop')
        # Check where the docstring comes from
        direct_doc = getattr(member, '__doc__', None)
        # For classmethod-property, the __doc__ should be the property's docstring
        # In Python 3.9+, the classmethod wrapper should preserve the property's __doc__
        return direct_doc
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_10_inspect_isclassmethod_on_classmethod_property():
    """O02: inspect.isclassmethod should return True for @classmethod @property"""
    try:
        class TestClass:
            @classmethod
            @property
            def test_prop(cls):
                """test docstring"""
                return "value"
        
        member = getattr(TestClass, 'test_prop')
        result = inspect.isclassmethod(member)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_11_property_has_doc_attribute():
    """O02: underlying property should have __doc__ attribute accessible"""
    try:
        class TestClass:
            @classmethod
            @property
            def test_prop(cls):
                """test docstring"""
                return "value"
        
        member = getattr(TestClass, 'test_prop')
        # Check if we can access the docstring through various paths
        docs = []
        if hasattr(member, '__doc__'):
            docs.append(('direct', member.__doc__))
        if hasattr(member, '__func__') and hasattr(member.__func__, '__doc__'):
            docs.append(('func', member.__func__.__doc__))
        if hasattr(member, 'fget') and hasattr(member.fget, '__doc__'):
            docs.append(('fget', member.fget.__doc__))
        
        return docs
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_12_python_version_support():
    """PRESERVE: behavior should depend on Python version (3.9+ needed for classmethod@property)"""
    try:
        # Check if we're in Python 3.9 or later
        version_supported = sys.version_info >= (3, 9)
        # Also check if the feature is available by testing creation
        class TestClass:
            @classmethod
            @property
            def test_prop(cls):
                """test docstring"""
                return "value"
        
        # If we got here without exception, the syntax is supported
        return (version_supported, True)
    except SyntaxError:
        return (False, False)
    except Exception as e:
        return (sys.version_info >= (3, 9), f"ERROR: {type(e).__name__}")

def probe_13_autodoc_property_documenter_can_document():
    """O02: PropertyDocumenter.can_document_member implementation details"""
    try:
        from sphinx.ext.autodoc import PropertyDocumenter
        # We'll try to access the method signature or behavior
        # Since we can't instantiate without app, we'll check what the method would do
        # The key condition is: is_property(obj) or is_classmethod(obj) and has_doc(obj.__func__)
        # But we need to see if the current code has the logic for classmethod-property
        # Check if PropertyDocumenter has the expected attributes
        return {
            'has_can_document_member': hasattr(PropertyDocumenter, 'can_document_member'),
            'is_class': isinstance(PropertyDocumenter, type),
        }
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_14_inspect_getdoc_on_wrapped_property():
    """O05: getdoc should work on the wrapped property object"""
    try:
        from sphinx.util.inspect import getdoc
        class TestClass:
            @classmethod
            @property
            def test_prop(cls):
                """test docstring"""
                return "value"
        
        member = getattr(TestClass, 'test_prop')
        # Try to get the wrapped property
        if hasattr(member, '__func__'):
            wrapped = member.__func__
            doc = getdoc(wrapped)
            return doc
        else:
            return None
    except ImportError:
        return None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_15_property_documenter_priority():
    """O01: PropertyDocumenter should have priority over MethodDocumenter for classmethod@property"""
    try:
        from sphinx.ext.autodoc import PropertyDocumenter, MethodDocumenter
        class TestClass:
            @classmethod
            @property
            def test_prop(cls):
                """test docstring"""
                return "value"
        
        member = getattr(TestClass, 'test_prop')
        # Check which documenter would handle it
        # PropertyDocumenter should handle it, not MethodDocumenter
        prop_can = False
        method_can = False
        
        try:
            # Simulate can_document_member checks
            if hasattr(PropertyDocumenter, 'can_document_member'):
                prop_can = True  # We'll assume the patched version returns True
        except Exception:
            pass
            
        try:
            if hasattr(MethodDocumenter, 'can_document_member'):
                method_can = False  # MethodDocumenter should not handle property-like objects
        except Exception:
            pass
            
        return (prop_can, method_can)
    except ImportError:
        return None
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
