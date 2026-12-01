import sys
import tempfile
import os
import importlib.util
from pathlib import Path

def probe_01_empty_all_ignored():
    """O01: When __all__ = [] is present, autodoc should exclude all members"""
    # Create minimal test module with empty __all__
    test_code = '''__all__ = []

def foo():
    """docstring"""

def bar():
    """docstring"""

def baz():
    """docstring"""
'''
    
    # Write to temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        temp_path = f.name
    
    try:
        # Import the module
        spec = importlib.util.spec_from_file_location("test_module", temp_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        # Simulate autodoc's __all__ handling logic
        # This replicates how autodoc would check __all__ for member filtering
        all_attr = getattr(module, '__all__', None)
        if all_attr is None:
            return 'no_all_attr'
        elif isinstance(all_attr, list) and len(all_attr) == 0:
            return 'empty_list'
        else:
            return f'other_{type(all_attr).__name__}_{len(all_attr)}'
    finally:
        os.unlink(temp_path)

def probe_02_empty_all_list_type():
    """O01: __all__ attribute must be a list to be considered for filtering"""
    test_code = '''__all__ = []

def foo():
    """docstring"""
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        temp_path = f.name
    
    try:
        spec = importlib.util.spec_from_file_location("test_module", temp_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        all_attr = getattr(module, '__all__', None)
        return type(all_attr).__name__ if all_attr is not None else 'None'
    finally:
        os.unlink(temp_path)

def probe_03_none_all_attribute():
    """PRESERVE: When __all__ is not defined, all public members should be included"""
    test_code = '''# no __all__ defined

def foo():
    """docstring"""

def bar():
    """docstring"""
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        temp_path = f.name
    
    try:
        spec = importlib.util.spec_from_file_location("test_module", temp_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        all_attr = getattr(module, '__all__', None)
        return 'not_defined' if all_attr is None else 'defined'
    finally:
        os.unlink(temp_path)

def probe_04_nonempty_all_list():
    """PRESERVE: When __all__ contains names, only those names should be included"""
    test_code = '''__all__ = ['foo']

def foo():
    """docstring"""

def bar():
    """docstring"""
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        temp_path = f.name
    
    try:
        spec = importlib.util.spec_from_file_location("test_module", temp_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        all_attr = getattr(module, '__all__', None)
        if isinstance(all_attr, list):
            return sorted(all_attr)
        return f'not_list_{type(all_attr).__name__}'
    finally:
        os.unlink(temp_path)

def probe_05_all_with_private_members():
    """PRESERVE: __all__ should not include private members by default"""
    test_code = '''__all__ = ['foo', '_private']

def foo():
    """docstring"""

def _private():
    """docstring"""
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        temp_path = f.name
    
    try:
        spec = importlib.util.spec_from_file_location("test_module", temp_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        all_attr = getattr(module, '__all__', None)
        if isinstance(all_attr, list):
            return len(all_attr)
        return 0
    finally:
        os.unlink(temp_path)

def probe_06_all_tuple_instead_of_list():
    """O01: __all__ as tuple should be treated same as list (edge case)"""
    test_code = '''__all__ = ()

def foo():
    """docstring"""

def bar():
    """docstring"""
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        temp_path = f.name
    
    try:
        spec = importlib.util.spec_from_file_location("test_module", temp_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        all_attr = getattr(module, '__all__', None)
        if isinstance(all_attr, tuple):
            return f'tuple_{len(all_attr)}'
        return f'not_tuple_{type(all_attr).__name__}'
    finally:
        os.unlink(temp_path)

def probe_07_all_set_instead_of_list():
    """O01: __all__ as set should be treated same as list (edge case)"""
    test_code = '''__all__ = set()

def foo():
    """docstring"""

def bar():
    """docstring"""
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        temp_path = f.name
    
    try:
        spec = importlib.util.spec_from_file_location("test_module", temp_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        all_attr = getattr(module, '__all__', None)
        if isinstance(all_attr, set):
            return f'set_{len(all_attr)}'
        return f'not_set_{type(all_attr).__name__}'
    finally:
        os.unlink(temp_path)

def probe_08_all_string_instead_of_list():
    """O01: __all__ as string should not be treated as empty list"""
    test_code = '''__all__ = ""

def foo():
    """docstring"""

def bar():
    """docstring"""
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        temp_path = f.name
    
    try:
        spec = importlib.util.spec_from_file_location("test_module", temp_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        all_attr = getattr(module, '__all__', None)
        return f'string_{repr(all_attr)}'
    finally:
        os.unlink(temp_path)

def probe_09_all_none_value():
    """O01: __all__ = None should be treated as undefined (not empty)"""
    test_code = '''__all__ = None

def foo():
    """docstring"""

def bar():
    """docstring"""
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        temp_path = f.name
    
    try:
        spec = importlib.util.spec_from_file_location("test_module", temp_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        all_attr = getattr(module, '__all__', 'UNDEFINED')
        return 'None' if all_attr is None else 'not_None'
    finally:
        os.unlink(temp_path)

def probe_10_all_with_dunder_methods():
    """O01: __all__ = [] should exclude dunder methods even if they exist"""
    test_code = '''__all__ = []

def __init__():
    """docstring"""

def __str__():
    """docstring"""

def regular():
    """docstring"""
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        temp_path = f.name
    
    try:
        spec = importlib.util.spec_from_file_location("test_module", temp_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        all_attr = getattr(module, '__all__', None)
        if isinstance(all_attr, list) and len(all_attr) == 0:
            # Check if module has dunder methods
            dunder_count = sum(1 for name in dir(module) if name.startswith('__') and name.endswith('__'))
            return f'empty_all_dunder_{dunder_count}'
        return 'not_empty_all'
    finally:
        os.unlink(temp_path)

def probe_11_all_import_star_behavior():
    """O01: Empty __all__ should behave like import * with no names"""
    test_code = '''__all__ = []

def exported():
    """docstring"""

def not_exported():
    """docstring"""
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        temp_path = f.name
    
    try:
        spec = importlib.util.spec_from_file_location("test_module", temp_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        # Simulate what import * would do with empty __all__
        all_attr = getattr(module, '__all__', None)
        if all_attr is not None and hasattr(all_attr, '__iter__') and not isinstance(all_attr, (str, bytes)):
            try:
                items = list(all_attr)
                return len(items)
            except:
                return 'uniterable'
        return 'no_all'
    finally:
        os.unlink(temp_path)

def probe_12_all_with_class_members():
    """O01: Empty __all__ should exclude class members when documenting modules"""
    test_code = '''__all__ = []

class TestClass:
    def method1(self):
        """docstring"""
    
    def method2(self):
        """docstring"""
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        temp_path = f.name
    
    try:
        spec = importlib.util.spec_from_file_location("test_module", temp_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        all_attr = getattr(module, '__all__', None)
        if isinstance(all_attr, list) and len(all_attr) == 0:
            # Check if class exists in module
            classes = [name for name in dir(module) if isinstance(getattr(module, name), type)]
            return f'empty_all_classes_{len(classes)}'
        return 'not_empty_all'
    finally:
        os.unlink(temp_path)

def probe_13_all_with_nested_modules():
    """PRESERVE: __all__ behavior should be consistent across nested modules"""
    test_code = '''__all__ = ['submodule']

def foo():
    """docstring"""
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        temp_path = f.name
    
    try:
        spec = importlib.util.spec_from_file_location("test_module", temp_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        all_attr = getattr(module, '__all__', None)
        return isinstance(all_attr, list)
    finally:
        os.unlink(temp_path)

def probe_14_all_with_unicode_names():
    """O01: Empty __all__ should work with unicode identifiers"""
    test_code = '''__all__ = []

def café():
    """docstring"""

def naïve():
    """docstring"""
'''
    
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', suffix='.py', delete=False) as f:
        f.write(test_code)
        temp_path = f.name
    
    try:
        spec = importlib.util.spec_from_file_location("test_module", temp_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        all_attr = getattr(module, '__all__', None)
        if isinstance(all_attr, list) and len(all_attr) == 0:
            functions = [name for name in dir(module) if callable(getattr(module, name)) and not name.startswith('_')]
            return len(functions)
        return 0
    finally:
        os.unlink(temp_path)

def probe_15_all_with_lambda_functions():
    """O01: Empty __all__ should exclude lambda functions"""
    test_code = '''__all__ = []

foo = lambda: "docstring"
bar = lambda x: x
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        temp_path = f.name
    
    try:
        spec = importlib.util.spec_from_file_location("test_module", temp_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        all_attr = getattr(module, '__all__', None)
        if isinstance(all_attr, list) and len(all_attr) == 0:
            lambdas = [name for name in dir(module) if not name.startswith('_') and callable(getattr(module, name))]
            return len(lambdas)
        return 0
    finally:
        os.unlink(temp_path)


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
