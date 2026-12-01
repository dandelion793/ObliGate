def probe_01_blockmul_zero_matrix_cols_attribute():
    """O01: BlockMatrix._blockmul should return a BlockMatrix where all zero blocks have the .cols attribute when multiplying BlockMatrix containing ZeroMatrix blocks"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    # Check that all blocks in result have .cols attribute
    blocks = result.blocks
    cols_attrs = []
    for i in range(blocks.shape[0]):
        for j in range(blocks.shape[1]):
            block = blocks[i, j]
            cols_attrs.append(hasattr(block, 'cols'))
    return cols_attrs


def probe_02_colblocksizes_no_attribute_error():
    """O02: BlockMatrix.colblocksizes should not raise AttributeError when accessing .cols on zero blocks after _blockmul"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    # Try to access colblocksizes - should not raise AttributeError
    try:
        col_sizes = result.colblocksizes
        return {'success': True, 'colblocksizes': col_sizes}
    except AttributeError as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_message': str(e)}


def probe_03_zero_matrix_preservation():
    """O03: BlockMatrix._blockmul should preserve the matrix nature of ZeroMatrix blocks (i.e., zero blocks should remain ZeroMatrix instances or other MatrixExpr subclasses with .cols attribute, not become core numbers.Zero instances)"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    from sympy.core.numbers import Zero
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    blocks = result.blocks
    block_types = []
    for i in range(blocks.shape[0]):
        for j in range(blocks.shape[1]):
            block = blocks[i, j]
            block_types.append(type(block).__name__)
    return block_types


def probe_04_multiple_multiplications_work():
    """O05: BlockMatrix multiplication with ZeroMatrix blocks should work for any number of multiplications (b*b, b*b*b, etc.)"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix, block_collapse
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    # Test b*b
    try:
        result2 = block_collapse(b * b)
        success2 = True
    except Exception as e:
        success2 = False
        error2 = str(e)
    
    # Test b*b*b
    try:
        result3 = block_collapse(b * b * b)
        success3 = True
    except Exception as e:
        success3 = False
        error3 = str(e)
    
    return {
        'b_times_b_success': success2,
        'b_times_b_times_b_success': success3,
        'b_times_b_result_type': type(result2).__name__ if success2 else None,
        'b_times_b_times_b_result_type': type(result3).__name__ if success3 else None
    }


def probe_05_blockmul_direct_call():
    """O01: Direct _blockmul call on BlockMatrix with ZeroMatrix blocks should preserve .cols on zero blocks"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    # Direct _blockmul call
    result = b._blockmul(b)
    # Check each block has cols attribute
    blocks = result.blocks
    has_cols = []
    for i in range(blocks.shape[0]):
        for j in range(blocks.shape[1]):
            block = blocks[i, j]
            has_cols.append(hasattr(block, 'cols') and hasattr(block, 'rows'))
    return has_cols


def probe_06_nested_zero_matrices():
    """O03: BlockMatrix with nested ZeroMatrix blocks should preserve ZeroMatrix type through _blockmul"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 1, 1)
    z1 = ZeroMatrix(1, 1)
    z2 = ZeroMatrix(1, 1)
    # Create nested structure: [[z1, a], [z2, z1]]
    b = BlockMatrix([[z1, a], [z2, z1]])
    result = b._blockmul(b)
    blocks = result.blocks
    types = []
    for i in range(blocks.shape[0]):
        for j in range(blocks.shape[1]):
            types.append(type(blocks[i, j]).__name__)
    return types


def probe_07_mixed_zero_nonzero_blocks():
    """O04: Existing BlockMatrix multiplication behavior with non-zero matrices must be preserved"""
    from sympy import MatrixSymbol, BlockMatrix, Matrix
    a = MatrixSymbol("a", 2, 2)
    b = MatrixSymbol("b", 2, 2)
    c = MatrixSymbol("c", 2, 2)
    d = MatrixSymbol("d", 2, 2)
    # Block matrix with all non-zero blocks
    bm = BlockMatrix([[a, b], [c, d]])
    result = bm._blockmul(bm)
    # Should be BlockMatrix with same structure
    return {
        'result_type': type(result).__name__,
        'block_shape': result.blockshape if hasattr(result, 'blockshape') else None,
        'is_blockmatrix': isinstance(result, type(bm))
    }


def probe_08_zero_matrix_dimensions():
    """O01: Verify dimensions of zero blocks after _blockmul are correct"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    blocks = result.blocks
    dimensions = []
    for i in range(blocks.shape[0]):
        for j in range(blocks.shape[1]):
            block = blocks[i, j]
            if hasattr(block, 'rows') and hasattr(block, 'cols'):
                dimensions.append((block.rows, block.cols))
            else:
                dimensions.append(('no_rows_or_cols',))
    return dimensions


def probe_09_blockmul_identity_preservation():
    """PRESERVE: BlockMatrix._blockmul with Identity matrices should work unchanged"""
    from sympy import MatrixSymbol, Identity, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    i = Identity(2)
    b = BlockMatrix([[a, i], [i, i]])
    try:
        result = b._blockmul(b)
        return {
            'success': True,
            'result_type': type(result).__name__,
            'block_shape': result.blockshape
        }
    except Exception as e:
        return {'success': False, 'error': str(e)}


def probe_10_blockmul_non_block_matrix_other():
    """PRESERVE: BlockMatrix._blockmul with non-BlockMatrix other should delegate correctly"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix, Matrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    # Use regular Matrix as other
    m = Matrix([[1, 0], [0, 1]])
    try:
        result = b._blockmul(m)
        return {
            'success': True,
            'result_type': type(result).__name__,
            'is_matrixexpr': hasattr(result, 'is_MatrixExpr')
        }
    except Exception as e:
        return {'success': False, 'error': str(e)}


def probe_11_colblocksizes_on_original():
    """PRESERVE: BlockMatrix.colblocksizes on original BlockMatrix with ZeroMatrix should work"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    try:
        sizes = b.colblocksizes
        return {'success': True, 'colblocksizes': sizes}
    except Exception as e:
        return {'success': False, 'error': str(e)}


def probe_12_rowblocksizes_on_result():
    """O02: BlockMatrix.rowblocksizes should not raise AttributeError on result of _blockmul"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    try:
        sizes = result.rowblocksizes
        return {'success': True, 'rowblocksizes': sizes}
    except AttributeError as e:
        return {'success': False, 'error_type': type(e).__name__}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__}


def probe_13_zero_matrix_vs_core_zero():
    """O03: Distinguish between ZeroMatrix and core.Zero instances in result blocks"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    from sympy.core.numbers import Zero
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    blocks = result.blocks
    zero_types = []
    for i in range(blocks.shape[0]):
        for j in range(blocks.shape[1]):
            block = blocks[i, j]
            if hasattr(block, 'is_ZeroMatrix') and block.is_ZeroMatrix:
                zero_types.append('ZeroMatrix')
            elif isinstance(block, Zero):
                zero_types.append('core.Zero')
            elif hasattr(block, 'is_Matrix') and block.is_Matrix:
                zero_types.append('other_Matrix')
            else:
                zero_types.append('other')
    return zero_types


def probe_14_blockmul_with_different_sizes():
    """O04: BlockMatrix._blockmul with different sized ZeroMatrix blocks should preserve behavior"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 3, 3)
    z1 = ZeroMatrix(3, 2)
    z2 = ZeroMatrix(2, 3)
    z3 = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z1], [z2, z3]])
    try:
        result = b._blockmul(b)
        return {
            'success': True,
            'result_blockshape': result.blockshape,
            'result_colblocksizes': result.colblocksizes if hasattr(result, 'colblocksizes') else None
        }
    except Exception as e:
        return {'success': False, 'error': str(e)}


def probe_15_structurally_equal_after_mul():
    """O04: BlockMatrix.structurally_equal should work after _blockmul"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    try:
        equal = b.structurally_equal(result)
        return {'structurally_equal': equal}
    except Exception as e:
        return {'error': str(e)}


def probe_16_blockmul_identity_matrix():
    """PRESERVE: BlockMatrix._blockmul with Identity matrix should work"""
    from sympy import MatrixSymbol, Identity, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    i = Identity(2)
    b = BlockMatrix([[a, i], [i, i]])
    try:
        result = b._blockmul(b)
        return {
            'success': True,
            'result_type': type(result).__name__
        }
    except Exception as e:
        return {'success': False, 'error': str(e)}


def probe_17_zero_matrix_cols_attribute_direct():
    """O01: Direct access to .cols on ZeroMatrix should work"""
    from sympy import ZeroMatrix
    z = ZeroMatrix(3, 4)
    try:
        cols = z.cols
        return {'cols': cols, 'has_cols': True}
    except Exception as e:
        return {'has_cols': False, 'error': str(e)}


def probe_18_core_zero_no_cols():
    """O03: Verify core.Zero indeed lacks .cols attribute (baseline)"""
    from sympy.core.numbers import Zero
    z = Zero
    return {'has_cols': hasattr(z, 'cols'), 'has_rows': hasattr(z, 'rows')}


def probe_19_blockmul_empty_zero_blocks():
    """O05: BlockMatrix with all zero blocks should handle multiple multiplications"""
    from sympy import ZeroMatrix, BlockMatrix
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[z, z], [z, z]])
    try:
        result2 = b._blockmul(b)
        result3 = result2._blockmul(b)
        return {
            'b2_success': True,
            'b3_success': True,
            'b2_block_count': result2.blocks.shape[0] * result2.blocks.shape[1],
            'b3_block_count': result3.blocks.shape[0] * result3.blocks.shape[1]
        }
    except Exception as e:
        return {'success': False, 'error': str(e)}


def probe_20_blockmul_mixed_zero_structure():
    """O03: BlockMatrix with mixed zero/non-zero structure should preserve ZeroMatrix types"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    b = MatrixSymbol("b", 2, 2)
    z = ZeroMatrix(2, 2)
    # Structure: [[a, z], [b, z]]
    bm = BlockMatrix([[a, z], [b, z]])
    result = bm._blockmul(bm)
    blocks = result.blocks
    types = []
    for i in range(blocks.shape[0]):
        for j in range(blocks.shape[1]):
            block = blocks[i, j]
            types.append(type(block).__name__)
    return types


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
