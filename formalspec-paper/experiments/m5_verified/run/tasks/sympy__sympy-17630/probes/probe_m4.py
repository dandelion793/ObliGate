def probe_01_zero_matrix_block_creation():
    """PRESERVE: ZeroMatrix blocks can be created and used in BlockMatrix construction"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    return (b.shape, b.blockshape, b.rowblocksizes, b.colblocksizes)


def probe_02_single_block_multiplication():
    """PRESERVE: Single block multiplication works with ZeroMatrix blocks"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix, block_collapse
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = block_collapse(b * b)
    return str(result)


def probe_03_double_block_multiplication_exception():
    """O03: block_collapse(b * b * b) raises AttributeError when Zero objects lack 'cols' attribute"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix, block_collapse
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    try:
        block_collapse(b * b * b)
        return "no_exception"
    except AttributeError as e:
        return str(e)


def probe_04_direct_blockmul_twice_exception():
    """O03: b._blockmul(b)._blockmul(b) raises AttributeError when Zero objects lack 'cols' attribute"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    try:
        b._blockmul(b)._blockmul(b)
        return "no_exception"
    except AttributeError as e:
        return str(e)


def probe_05_blockmul_result_block_types():
    """O03: After b._blockmul(b), check types of resulting blocks to see if ZeroMatrix became Zero"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    block_types = []
    for i in range(result.blockshape[0]):
        for j in range(result.blockshape[1]):
            block_types.append(type(result.blocks[i, j]).__name__)
    return block_types


def probe_06_colblocksizes_access_on_mul_result():
    """O03: Accessing colblocksizes on b._blockmul(b) triggers AttributeError on Zero objects"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    try:
        _ = result.colblocksizes
        return "no_exception"
    except AttributeError as e:
        return str(e)


def probe_07_rowblocksizes_access_on_mul_result():
    """O03: Accessing rowblocksizes on b._blockmul(b) triggers AttributeError on Zero objects"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    try:
        _ = result.rowblocksizes
        return "no_exception"
    except AttributeError as e:
        return str(e)


def probe_08_zero_matrix_vs_zero_comparison():
    """PRESERVE: ZeroMatrix and Zero are distinct types with different attributes"""
    from sympy import ZeroMatrix, Zero
    zmat = ZeroMatrix(2, 2)
    zobj = Zero
    attrs_zmat = [hasattr(zmat, attr) for attr in ['rows', 'cols', 'shape']]
    attrs_zobj = [hasattr(zobj, attr) for attr in ['rows', 'cols', 'shape']]
    return {'ZeroMatrix_has_rows_cols_shape': attrs_zmat, 'Zero_has_rows_cols_shape': attrs_zobj}


def probe_09_block_structure_after_single_mul():
    """PRESERVE: b._blockmul(b) produces correct block structure shape and sizes"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    return (result.blockshape, result.shape, result.rowblocksizes, result.colblocksizes)


def probe_10_zero_matrix_in_different_positions():
    """O03: Test with ZeroMatrix in different positions to see if error is position-dependent"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    # Zero only in top-right
    b1 = BlockMatrix([[a, z], [a, a]])
    # Zero only in bottom-left
    b2 = BlockMatrix([[a, a], [z, a]])
    # Zero only in bottom-right
    b3 = BlockMatrix([[a, a], [a, z]])
    results = []
    for b in [b1, b2, b3]:
        try:
            b._blockmul(b)._blockmul(b)
            results.append("no_exception")
        except AttributeError:
            results.append("attribute_error")
    return results


def probe_11_blockmul_with_identity():
    """PRESERVE: Block multiplication with Identity instead of ZeroMatrix works"""
    from sympy import MatrixSymbol, Identity, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    i = Identity(2)
    b = BlockMatrix([[a, i], [i, i]])
    try:
        result = b._blockmul(b)._blockmul(b)
        return "no_exception"
    except Exception as e:
        return type(e).__name__


def probe_12_zero_matrix_block_shape_consistency():
    """PRESERVE: ZeroMatrix blocks have consistent shape attributes"""
    from sympy import ZeroMatrix
    z = ZeroMatrix(2, 2)
    return (z.rows, z.cols, z.shape)


def probe_13_block_collapse_on_simple_zero():
    """PRESERVE: block_collapse works on simple ZeroMatrix expressions"""
    from sympy import ZeroMatrix, block_collapse, MatrixSymbol
    z = ZeroMatrix(2, 2)
    a = MatrixSymbol("a", 2, 2)
    # Simple zero multiplication
    expr = z * a
    try:
        result = block_collapse(expr)
        return str(result)
    except Exception as e:
        return type(e).__name__


def probe_14_nested_zero_blocks():
    """O03: Test nested zero blocks - does deeper nesting trigger same issue?"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    # Create block matrix containing zero blocks, then multiply
    b_inner = BlockMatrix([[z, z], [z, z]])
    b_outer = BlockMatrix([[a, b_inner], [b_inner, a]])
    try:
        b_outer._blockmul(b_outer)
        return "no_exception"
    except AttributeError as e:
        return str(e)


def probe_15_zero_matrix_transpose_still_works():
    """PRESERVE: ZeroMatrix transpose operations work correctly"""
    from sympy import ZeroMatrix
    z = ZeroMatrix(3, 4)
    t = z.T
    return (t.rows, t.cols, t.shape)


def probe_16_block_matrix_with_mixed_zero_types():
    """O03: What happens when mixing ZeroMatrix and plain Zero in same block matrix?"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix, Zero
    a = MatrixSymbol("a", 2, 2)
    zmat = ZeroMatrix(2, 2)
    # Using sympy.core.numbers.Zero directly (though unlikely in practice)
    try:
        # This may not be constructible, but test the boundary
        b = BlockMatrix([[a, zmat], [Zero, Zero]])
        return "constructible"
    except Exception as e:
        return type(e).__name__


def probe_17_blockmul_identity_check():
    """O03: Check the exact condition that fails in _blockmul - colblocksizes vs rowblocksizes comparison"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    # Try to access the failing properties individually
    try:
        col_sizes = result.colblocksizes
    except AttributeError as e:
        col_sizes = f"error: {e}"
    try:
        row_sizes = result.rowblocksizes
    except AttributeError as e:
        row_sizes = f"error: {e}"
    return {"colblocksizes": col_sizes, "rowblocksizes": row_sizes}


def probe_18_zero_matrix_is_zero_matrix_property():
    """PRESERVE: ZeroMatrix instances report is_ZeroMatrix=True"""
    from sympy import ZeroMatrix
    z = ZeroMatrix(2, 2)
    return z.is_ZeroMatrix


def probe_19_zero_object_is_not_zero_matrix():
    """PRESERVE: sympy.core.numbers.Zero is not considered is_ZeroMatrix"""
    from sympy import Zero
    return Zero.is_ZeroMatrix


def probe_20_block_matrix_structural_equality_after_mul():
    """PRESERVE: structurally_equal works on BlockMatrix instances"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b1 = BlockMatrix([[a, z], [z, z]])
    b2 = BlockMatrix([[a, z], [z, z]])
    return b1.structurally_equal(b2)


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
