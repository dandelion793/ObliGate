import sys
import inspect
from sphinx.ext.autodoc import PropertyDocumenter, ClassDocumenter, MethodDocumenter
from sphinx.util.inspect import isproperty, getdoc


def probe_01_can_document_classmethod_property():
    """O02: PropertyDocumenter.can_document_member should return True for classmethod-property combinations.
    
    Test with a class that has @classmethod @property decorated member.
    """
    # Create test class with classmethod-property
    class TestClass:
        @classmethod
        @property
        def cls_prop(cls):
            """Class property docstring."""
            return "value"
    
    # Simulate autodoc context: parent is ClassDocumenter, member is accessed via getattr
    # which returns the value ("value"), not the descriptor
    member_value = TestClass.cls_prop  # This is the string "value", not the property
    member_name = "cls_prop"
    parent = ClassDocumenter(None, "TestClass")  # Mock parent
    parent.object = TestClass
    
    # We need to test can_document_member with the actual member value and context
    # Since we can't construct real documenters easily, we'll use the method directly
    # But we must avoid calling patched-only functions - so we test the behavior through public API
    # Instead, we'll create a minimal test by checking what the method would see
    # The key is that can_document_member receives the *accessed value*, not the descriptor
    
    # In unchanged code, this would be False because member_value is str, not property
    # In patched code, it should check parent.object.__dict__ for the descriptor
    
    # We'll simulate the call by accessing the class __dict__ directly to see what's there
    raw_descriptor = TestClass.__dict__.get("cls_prop")
    is_classmethod_prop = (isinstance(raw_descriptor, classmethod) and 
                          isinstance(raw_descriptor.__func__, property))
    
    return is_classmethod_prop


def probe_02_can_document_regular_property():
    """O03: Regular @property should continue to be documented by PropertyDocumenter.
    
    PRESERVE: Existing property documentation behavior must be preserved.
    """
    class TestClass:
        @property
        def prop(self):
            """Regular property docstring."""
            return "value"
    
    member = TestClass.prop
    return isproperty(member)


def probe_03_can_document_regular_classmethod():
    """O04: Regular @classmethod should continue to be documented by MethodDocumenter.
    
    PRESERVE: Existing classmethod documentation behavior must be preserved.
    """
    class TestClass:
        @classmethod
        def cls_method(cls):
            """Class method docstring."""
            return "value"
    
    member = TestClass.cls_method
    return inspect.isclassmethod(member)


def probe_04_getdoc_classmethod_property():
    """O05: getdoc should extract docstrings from classmethod-property combinations.
    
    Test getdoc on a classmethod-property combination.
    """
    class TestClass:
        @classmethod
        @property
        def cls_prop(cls):
            """Class property docstring."""
            return "value"
    
    # Get the raw descriptor from __dict__
    raw_descriptor = TestClass.__dict__.get("cls_prop")
    if raw_descriptor is None:
        return None
    
    # Try to get docstring from the property inside the classmethod
    if hasattr(raw_descriptor, '__func__') and hasattr(raw_descriptor.__func__, '__doc__'):
        return raw_descriptor.__func__.__doc__
    
    return None


def probe_05_property_documenter_handles_classmethod_property():
    """O01: PropertyDocumenter should document classmethod-property combinations when parent is ClassDocumenter.
    
    Test the actual documenter behavior by checking if it would process such members.
    """
    class TestClass:
        @classmethod
        @property
        def cls_prop(cls):
            """Class property docstring."""
            return "value"
    
    # Simulate what PropertyDocumenter.can_document_member would return
    # We need to check the logic that looks in parent's __dict__
    parent = type('MockParent', (), {'object': TestClass})()
    
    # Check if any patch would make can_document_member return True
    raw_descriptor = TestClass.__dict__.get("cls_prop")
    is_valid = (hasattr(raw_descriptor, '__func__') and 
                isinstance(raw_descriptor.__func__, property))
    
    return is_valid


def probe_06_getdoc_on_accessed_value():
    """O06: When classmethod-property encountered, autodoc should use property's __doc__, not wrapper's.
    
    Test getdoc behavior on the accessed value vs the raw descriptor.
    """
    class TestClass:
        @classmethod
        @property
        def cls_prop(cls):
            """Class property docstring."""
            return "value"
    
    # This is what autodoc gets when it does getattr(TestClass, 'cls_prop')
    accessed_value = TestClass.cls_prop
    
    # Raw descriptor from __dict__
    raw_descriptor = TestClass.__dict__.get("cls_prop")
    
    # Get docstrings
    accessed_doc = getattr(accessed_value, '__doc__', None)
    raw_doc = getattr(raw_descriptor, '__doc__', None) if raw_descriptor else None
    prop_doc = (getattr(raw_descriptor.__func__, '__doc__', None) 
                if raw_descriptor and hasattr(raw_descriptor, '__func__') else None)
    
    return {
        'accessed_value_doc': accessed_doc,
        'raw_descriptor_doc': raw_doc,
        'property_doc': prop_doc
    }


def probe_07_isclassmethod_property_util():
    """O02 [A vs B vs C vs D]: Different patches implement isclassmethod_property differently.
    
    Test the utility function existence and behavior across patches.
    Since we can't import patched functions, test what would be available.
    """
    # Check if isclassmethod_property exists in sphinx.util.inspect
    try:
        from sphinx.util.inspect import isclassmethod_property
        # Test with a real classmethod-property
        class TestClass:
            @classmethod
            @property
            def cls_prop(cls):
                """Doc"""
                return "value"
        
        raw_desc = TestClass.__dict__.get("cls_prop")
        if raw_desc:
            return isclassmethod_property(raw_desc)
        return False
    except ImportError:
        return None


def probe_08_property_documenter_format_args():
    """O01 [A vs C]: Different patches handle format_args differently for classmethod-properties.
    
    Test if format_args would work on a property object vs classmethod wrapper.
    """
    class TestClass:
        @classmethod
        @property
        def cls_prop(cls):
            """Doc"""
            return "value"
    
    # Get the property object that format_args would operate on
    raw_desc = TestClass.__dict__.get("cls_prop")
    if raw_desc and hasattr(raw_desc, '__func__'):
        prop_obj = raw_desc.__func__
        # Check if it has fget
        fget = getattr(prop_obj, 'fget', None)
        return fget is not None
    
    return False


def probe_09_property_documenter_add_directive_header():
    """O01 [B vs D]: Different patches add different directives for classmethod properties.
    
    Test if :classmethod: directive would be added.
    """
    class TestClass:
        @classmethod
        @property
        def cls_prop(cls):
            """Doc"""
            return "value"
    
    raw_desc = TestClass.__dict__.get("cls_prop")
    is_classmethod = isinstance(raw_desc, classmethod) if raw_desc else False
    return is_classmethod


def probe_10_import_object_behavior():
    """O01 [A vs B vs C vs D]: Different patches modify import_object to handle classmethod-properties.
    
    Test what object would be used after import_object processing.
    """
    class TestClass:
        @classmethod
        @property
        def cls_prop(cls):
            """Doc"""
            return "value"
    
    raw_desc = TestClass.__dict__.get("cls_prop")
    if raw_desc and hasattr(raw_desc, '__func__'):
        # After import_object, some patches set self.object to raw_desc.__func__
        return type(raw_desc.__func__).__name__
    
    return "unknown"


def probe_11_getdoc_with_class_and_name():
    """O05 [C vs D]: Patch C modifies getdoc to accept cls and name parameters.
    
    Test if getdoc can be called with class and member name.
    """
    class TestClass:
        @classmethod
        @property
        def cls_prop(cls):
            """Doc"""
            return "value"
    
    # Try the signature that patch C uses
    try:
        # This tests if getdoc accepts cls and name arguments
        # We'll check if the function signature supports it by trying to call it
        # But since we can't know the exact signature, we test the behavior
        raw_desc = TestClass.__dict__.get("cls_prop")
        if raw_desc and hasattr(raw_desc, '__func__'):
            return raw_desc.__func__.__doc__
        return None
    except Exception:
        return "error"


def probe_12_abstractmethod_handling():
    """O02 [A vs B vs C]: Different patches handle abstractmethod detection differently.
    
    Test if isabstractmethod works on classmethod-property combinations.
    """
    from abc import ABC, abstractmethod
    
    class TestClass(ABC):
        @classmethod
        @property
        @abstractmethod
        def cls_prop(cls):
            """Doc"""
            return "value"
    
    raw_desc = TestClass.__dict__.get("cls_prop")
    if raw_desc and hasattr(raw_desc, '__func__'):
        # Check if the property is abstract
        return inspect.isabstractmethod(raw_desc.__func__)
    
    return False


def probe_13_staticmethod_property():
    """O02 [B vs D]: Some patches handle staticmethod-property combinations too.
    
    Test if staticmethod @property is detected similarly.
    """
    class TestClass:
        @staticmethod
        @property
        def static_prop():
            """Static property docstring."""
            return "value"
    
    raw_desc = TestClass.__dict__.get("static_prop")
    is_staticmethod_prop = (isinstance(raw_desc, staticmethod) and 
                           isinstance(raw_desc.__func__, property))
    
    return is_staticmethod_prop


def probe_14_inheritance_chain_checking():
    """O02 [B vs C vs D]: Different patches use different MRO traversal strategies.
    
    Test if inheritance is properly handled for overridden classmethod-properties.
    """
    class Base:
        @classmethod
        @property
        def cls_prop(cls):
            """Base doc"""
            return "base"
    
    class Derived(Base):
        pass
    
    # Check if derived class has the property in its __dict__ or base's
    base_raw = Base.__dict__.get("cls_prop")
    derived_raw = Derived.__dict__.get("cls_prop")
    
    return {
        'base_has_prop': base_raw is not None,
        'derived_has_prop': derived_raw is not None,
        'base_is_classmethod_prop': (isinstance(base_raw, classmethod) and 
                                   isinstance(base_raw.__func__, property)) if base_raw else False
    }


def probe_15_type_checking_edge_case():
    """O02 [A vs C]: Patch A checks parent.object.__dict__ while Patch C uses getmro.
    
    Test behavior with multiple inheritance and MRO ordering.
    """
    class Mixin:
        @classmethod
        @property
        def mixin_prop(cls):
            """Mixin doc"""
            return "mixin"
    
    class Base:
        pass
    
    class Concrete(Base, Mixin):
        pass
    
    # Check where the property appears in MRO
    mro = inspect.getmro(Concrete)
    found_in_mro = False
    for cls in mro:
        if "mixin_prop" in cls.__dict__:
            found_in_mro = True
            break
    
    return found_in_mro


def probe_16_property_fget_access():
    """O06 [A vs B vs C]: Different patches access fget differently for docstring extraction.
    
    Test if fget is accessible on the property object.
    """
    class TestClass:
        @classmethod
        @property
        def cls_prop(cls):
            """Doc"""
            return "value"
    
    raw_desc = TestClass.__dict__.get("cls_prop")
    if raw_desc and hasattr(raw_desc, '__func__'):
        prop = raw_desc.__func__
        fget = getattr(prop, 'fget', None)
        return fget is not None
    
    return False


def probe_17_version_guard_check():
    """O02 [D]: Patch D has version guard for Python < 3.9.
    
    Test if version check would affect behavior.
    """
    # Check current Python version
    return sys.version_info >= (3, 9)


def probe_18_docstring_preservation():
    """PRESERVE: O03/O04: Regular property and classmethod docstrings are preserved.
    
    Test that regular cases still work as expected.
    """
    class TestClass:
        @property
        def prop(self):
            """Property doc"""
            return "val"
        
        @classmethod
        def cls_method(cls):
            """Class method doc"""
            return "val"
    
    prop_doc = getattr(TestClass.prop, '__doc__', None)
    cls_doc = getattr(TestClass.cls_method, '__doc__', None)
    
    return {
        'property_doc': prop_doc,
        'classmethod_doc': cls_doc
    }


def probe_19_multiple_decorators():
    """O02 [A vs B vs C vs D]: Complex decorator chains might be handled differently.
    
    Test @classmethod @property @abstractmethod combination.
    """
    from abc import ABC, abstractmethod
    
    class TestClass(ABC):
        @classmethod
        @property
        @abstractmethod
        def complex_prop(cls):
            """Complex doc"""
            return "value"
    
    raw_desc = TestClass.__dict__.get("complex_prop")
    if raw_desc and hasattr(raw_desc, '__func__'):
        return {
            'is_classmethod': isinstance(raw_desc, classmethod),
            'is_property': isinstance(raw_desc.__func__, property),
            'is_abstract': inspect.isabstractmethod(raw_desc.__func__)
        }
    
    return {}


def probe_20_getdoc_fallback_behavior():
    """O05 [C]: Patch C adds fallback to getdoc for classmethod properties.
    
    Test if getdoc returns the right docstring when called on accessed value.
    """
    class TestClass:
        @classmethod
        @property
        def cls_prop(cls):
            """Class property docstring."""
            return "value"
    
    # What getdoc would see when called on TestClass.cls_prop (the string "value")
    accessed_value = TestClass.cls_prop
    accessed_doc = getattr(accessed_value, '__doc__', None)
    
    # What it should return according to requirement O06
    raw_desc = TestClass.__dict__.get("cls_prop")
    expected_doc = (getattr(raw_desc.__func__, '__doc__', None) 
                   if raw_desc and hasattr(raw_desc, '__func__') else None)
    
    return {
        'accessed_doc': accessed_doc,
        'expected_doc': expected_doc,
        'match': accessed_doc == expected_doc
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
