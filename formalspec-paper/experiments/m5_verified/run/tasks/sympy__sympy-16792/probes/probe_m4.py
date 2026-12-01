def probe_01_cython_array_arg_unused():
    """O03: autowrap with cython backend fails when array arguments do not appear in wrapped expr"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    try:
        f = autowrap(expr, args=(x,), backend='cython')
        # If we get here, try to call it and capture result or exception
        result = f(np.array([[1.0, 2.0]]))
        return {'success': True, 'result': result}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_message': str(e)}


def probe_02_cython_array_arg_used():
    """PRESERVE: autowrap with cython backend works when array arguments appear in wrapped expr"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    x = MatrixSymbol('x', 2, 1)
    expr = x[0,0]
    try:
        f = autowrap(expr, args=(x,), backend='cython')
        result = f(np.array([[1.0, 2.0]]))
        return {'success': True, 'result': result}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_message': str(e)}


def probe_03_cython_scalar_arg_unused():
    """O03: autowrap with cython backend fails when scalar arguments do not appear in wrapped expr"""
    from sympy.utilities.autowrap import autowrap
    from sympy import Symbol
    import numpy as np
    
    x = Symbol('x')
    expr = 1.0
    try:
        f = autowrap(expr, args=(x,), backend='cython')
        result = f(5.0)
        return {'success': True, 'result': result}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_message': str(e)}


def probe_04_cython_matrix_symbol_1x1_unused():
    """O03: autowrap with cython backend fails when 1x1 matrix symbol argument does not appear in wrapped expr"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    x = MatrixSymbol('x', 1, 1)
    expr = 1.0
    try:
        f = autowrap(expr, args=(x,), backend='cython')
        result = f(np.array([[42.0]]))
        return {'success': True, 'result': result}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_message': str(e)}


def probe_05_cython_matrix_symbol_3x2_unused():
    """O03: autowrap with cython backend fails when 3x2 matrix symbol argument does not appear in wrapped expr"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    x = MatrixSymbol('x', 3, 2)
    expr = 1.0
    try:
        f = autowrap(expr, args=(x,), backend='cython')
        result = f(np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]]))
        return {'success': True, 'result': result}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_message': str(e)}


def probe_06_cython_multiple_array_args_unused():
    """O03: autowrap with cython backend fails when multiple array arguments do not appear in wrapped expr"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    x = MatrixSymbol('x', 2, 1)
    y = MatrixSymbol('y', 1, 3)
    expr = 1.0
    try:
        f = autowrap(expr, args=(x, y), backend='cython')
        result = f(np.array([[1.0, 2.0]]), np.array([[3.0, 4.0, 5.0]]))
        return {'success': True, 'result': result}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_message': str(e)}


def probe_07_cython_mixed_args_unused():
    """O03: autowrap with cython backend fails when mixed scalar and array arguments do not appear in wrapped expr"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol, Symbol
    import numpy as np
    
    x = MatrixSymbol('x', 2, 1)
    y = Symbol('y')
    expr = 1.0
    try:
        f = autowrap(expr, args=(x, y), backend='cython')
        result = f(np.array([[1.0, 2.0]]), 3.0)
        return {'success': True, 'result': result}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_message': str(e)}


def probe_08_cython_array_arg_unused_fortran():
    """PRESERVE: autowrap with fortran backend works when array arguments do not appear in wrapped expr"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    try:
        f = autowrap(expr, args=(x,), backend='f2py')
        result = f(np.array([[1.0, 2.0]]))
        return {'success': True, 'result': result}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_message': str(e)}


def probe_09_cython_array_arg_unused_c():
    """PRESERVE: autowrap with C backend works when array arguments do not appear in wrapped expr"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    
    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    try:
        f = autowrap(expr, args=(x,), backend='cython')  # This is the problematic one, but let's check C backend too
        # Actually, C backend isn't directly supported in autowrap, so this tests the underlying codegen
        from sympy.utilities.codegen import CCodeGen, make_routine
        routine = make_routine('test', expr, args=[x])
        generator = CCodeGen()
        prototype = generator.get_prototype(routine)
        return {'prototype': prototype}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_10_cython_array_arg_unused_signature():
    """O03: Check generated C function signature for array argument not used in expression"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    import tempfile
    import os
    import shutil
    
    # We need to inspect the generated C code, so we'll use a temporary directory
    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    try:
        # Use tempdir to keep generated files
        temp_dir = tempfile.mkdtemp()
        f = autowrap(expr, args=(x,), backend='cython', tempdir=temp_dir)
        
        # Look for the generated .c file
        c_files = [f for f in os.listdir(temp_dir) if f.endswith('.c')]
        if c_files:
            with open(os.path.join(temp_dir, c_files[0]), 'r') as f:
                content = f.read()
                # Extract function signature line
                lines = content.split('\n')
                sig_line = None
                for line in lines:
                    if 'autofunc' in line and '(' in line and ')' in line:
                        sig_line = line.strip()
                        break
                return {'signature': sig_line, 'c_file_found': True}
        return {'signature': None, 'c_file_found': False}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}
    finally:
        try:
            shutil.rmtree(temp_dir)
        except:
            pass


def probe_11_cython_array_arg_unused_header():
    """O03: Check generated header file for array argument not used in expression"""
    from sympy.utilities.autowrap import autowrap
    from sympy import MatrixSymbol
    import numpy as np
    import tempfile
    import os
    import shutil
    
    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    try:
        temp_dir = tempfile.mkdtemp()
        f = autowrap(expr, args=(x,), backend='cython', tempdir=temp_dir)
        
        # Look for the generated .h file
        h_files = [f for f in os.listdir(temp_dir) if f.endswith('.h')]
        if h_files:
            with open(os.path.join(temp_dir, h_files[0]), 'r') as f:
                content = f.read()
                # Extract function declaration
                lines = content.split('\n')
                decl_line = None
                for line in lines:
                    if 'autofunc' in line and '(' in line and ')' in line:
                        decl_line = line.strip()
                        break
                return {'declaration': decl_line, 'h_file_found': True}
        return {'declaration': None, 'h_file_found': False}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}
    finally:
        try:
            shutil.rmtree(temp_dir)
        except:
            pass


def probe_12_cython_array_arg_unused_dtype():
    """O03: Check data type handling for unused array argument"""
    from sympy.utilities.codegen import make_routine, CCodeGen
    from sympy import MatrixSymbol
    
    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    try:
        routine = make_routine('test', expr, args=[x])
        generator = CCodeGen()
        # Get the argument info
        arg_info = []
        for arg in routine.arguments:
            arg_info.append({
                'name': str(arg.name),
                'datatype': arg.datatype.cname if hasattr(arg, 'datatype') else 'unknown',
                'dimensions': getattr(arg, 'dimensions', None)
            })
        return {'arguments': arg_info}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_13_cython_array_arg_unused_result_var():
    """O03: Check result variable handling for unused array argument"""
    from sympy.utilities.codegen import make_routine, CCodeGen
    from sympy import MatrixSymbol
    
    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    try:
        routine = make_routine('test', expr, args=[x])
        # Check results
        result_info = []
        for res in routine.results:
            result_info.append({
                'expr': str(res.expr),
                'result_var': str(res.result_var)
            })
        return {'results': result_info}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_14_cython_array_arg_unused_input_symbols():
    """O03: Check input symbols collection for unused array argument"""
    from sympy.utilities.codegen import make_routine, CCodeGen
    from sympy import MatrixSymbol
    
    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    try:
        routine = make_routine('test', expr, args=[x])
        # Check input_symbols set
        input_symbols = set()
        for arg in routine.arguments:
            if hasattr(arg, 'name'):
                input_symbols.add(str(arg.name))
        return {'input_symbols': list(input_symbols)}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_15_cython_array_arg_unused_local_vars():
    """O03: Check local variables handling for unused array argument"""
    from sympy.utilities.codegen import make_routine, CCodeGen
    from sympy import MatrixSymbol
    
    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    try:
        routine = make_routine('test', expr, args=[x])
        return {'local_vars_count': len(routine.local_vars)}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_16_cython_array_arg_unused_global_vars():
    """O03: Check global variables handling for unused array argument"""
    from sympy.utilities.codegen import make_routine, CCodeGen
    from sympy import MatrixSymbol
    
    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    try:
        routine = make_routine('test', expr, args=[x])
        return {'global_vars_count': len(routine.global_vars)}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_17_cython_array_arg_unused_routine_validation():
    """O03: Check Routine validation for unused array argument"""
    from sympy.utilities.codegen import Routine, InputArgument, Result, Variable
    from sympy import MatrixSymbol, S
    
    x = MatrixSymbol('x', 2, 1)
    expr = S.One
    try:
        # Manually construct routine to test validation logic
        arg = InputArgument(x)
        result = Result(expr, 'result')
        routine = Routine('test', [arg], [result], [], [])
        return {'routine_created': True}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_18_cython_array_arg_unused_codegen_argument():
    """O03: Check code generation argument processing for unused array argument"""
    from sympy.utilities.codegen import CCodeGen, make_routine
    from sympy import MatrixSymbol
    
    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    try:
        routine = make_routine('test', expr, args=[x])
        generator = CCodeGen()
        # Get the C code
        code = generator._get_code_lines(routine)
        # Look for parameter declarations
        param_lines = [line for line in code if 'x' in line and ('double' in line or 'float' in line)]
        return {'param_lines': param_lines}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_19_cython_array_arg_unused_cython_wrapper():
    """O03: Check Cython wrapper argument processing for unused array argument"""
    from sympy.utilities.autowrap import CythonCodeWrapper
    from sympy.utilities.codegen import CCodeGen, make_routine
    from sympy import MatrixSymbol
    
    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    try:
        routine = make_routine('test', expr, args=[x])
        generator = CCodeGen()
        wrapper = CythonCodeWrapper(generator)
        prototype = wrapper.generator.get_prototype(routine)
        return {'prototype': prototype}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_20_cython_array_arg_unused_partition_args():
    """O03: Check argument partitioning in Cython wrapper for unused array argument"""
    from sympy.utilities.autowrap import CythonCodeWrapper
    from sympy.utilities.codegen import CCodeGen, make_routine
    from sympy import MatrixSymbol
    
    x = MatrixSymbol('x', 2, 1)
    expr = 1.0
    try:
        routine = make_routine('test', expr, args=[x])
        generator = CCodeGen()
        wrapper = CythonCodeWrapper(generator)
        # Test partitioning logic
        py_rets, py_args, py_loc, py_inf = wrapper._partition_args(routine.arguments)
        return {
            'py_rets_count': len(py_rets),
            'py_args_count': len(py_args),
            'py_loc_count': len(py_loc),
            'py_inf_count': len(py_inf)
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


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
