def probe_01_blockmul_preserves_zeromatrix():
    """PRESERVE: BlockMatrix._blockmul with non-zero matrices must work as before.
    O04: Existing BlockMatrix multiplication behavior with non-zero matrices must be preserved [A vs B vs D]: 
    All patches should preserve correct multiplication of non-zero blocks."""
    from sympy import MatrixSymbol, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    b = MatrixSymbol("b", 2, 2)
    c = MatrixSymbol("c", 2, 2)
    d = MatrixSymbol("d", 2, 2)
    bm1 = BlockMatrix([[a, b], [c, d]])
    bm2 = BlockMatrix([[a, b], [c, d]])
    result = bm1._blockmul(bm2)
    # Return shape and block structure info without triggering AttributeError
    return (result.shape, result.blockshape, type(result).__name__)

def probe_02_blockmul_zeromatrix_twice():
    """O05: BlockMatrix multiplication with ZeroMatrix blocks should work for any number of multiplications.
    O02: BlockMatrix.colblocksizes should not raise AttributeError when accessing .cols on zero blocks after _blockmul [A vs B vs D]:
    This tests b*b*b which previously failed with AttributeError."""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix, block_collapse
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    # This should not raise AttributeError in colblocksizes during block_collapse
    try:
        result = block_collapse(b * b * b)
        return ("success", result.shape)
    except AttributeError as e:
        return ("AttributeError", str(e))
    except Exception as e:
        return ("other_error", type(e).__name__)

def probe_03_blockmul_zeromatrix_once():
    """O01: BlockMatrix._blockmul should return BlockMatrix where all zero blocks have .cols attribute.
    O03: BlockMatrix._blockmul should preserve matrix nature of ZeroMatrix blocks [A vs B vs D]:
    Check the type of zero blocks after first multiplication."""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    # Check the type of the zero block at position (0,1) - this was becoming core.Zero before fix
    zero_block = result.blocks[0, 1]
    return (type(zero_block).__name__, hasattr(zero_block, 'cols'), hasattr(zero_block, 'rows'))

def probe_04_colblocksizes_after_blockmul():
    """O02: BlockMatrix.colblocksizes should not raise AttributeError when accessing .cols on zero blocks after _blockmul [A vs B vs D]:
    Directly test colblocksizes property on result of _blockmul."""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    try:
        sizes = result.colblocksizes
        return ("success", sizes)
    except AttributeError as e:
        return ("AttributeError", str(e))
    except Exception as e:
        return ("other_error", type(e).__name__)

def probe_05_rowblocksizes_after_blockmul():
    """O02: BlockMatrix.rowblocksizes should not raise AttributeError when accessing .rows on zero blocks after _blockmul [A vs B vs D]:
    Directly test rowblocksizes property on result of _blockmul."""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    try:
        sizes = result.rowblocksizes
        return ("success", sizes)
    except AttributeError as e:
        return ("AttributeError", str(e))
    except Exception as e:
        return ("other_error", type(e).__name__)

def probe_06_blockmul_identity_preserve():
    """PRESERVE: BlockMatrix._blockmul with Identity matrices must work as before.
    O04: Existing BlockMatrix multiplication behavior with non-zero matrices must be preserved [A vs B vs D]:
    Test multiplication with Identity to ensure no regression."""
    from sympy import MatrixSymbol, Identity, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    i = Identity(2)
    b = BlockMatrix([[a, i], [i, a]])
    result = b._blockmul(b)
    return (result.shape, result.blockshape)

def probe_07_blockmul_mixed_zero_nonzero():
    """O03: BlockMatrix._blockmul should preserve matrix nature of ZeroMatrix blocks [A vs B vs D]:
    Test with mixed zero and non-zero blocks to see if zero blocks retain their type."""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, a]])
    result = b._blockmul(b)
    # Check all four blocks
    blocks = [(0,0), (0,1), (1,0), (1,1)]
    types = []
    for i, j in blocks:
        block = result.blocks[i, j]
        types.append((type(block).__name__, hasattr(block, 'cols')))
    return types

def probe_08_blockmul_zeromatrix_dimensions():
    """O01: BlockMatrix._blockmul should return BlockMatrix where all zero blocks have correct dimensions.
    O03: BlockMatrix._blockmul should preserve matrix nature of ZeroMatrix blocks [A vs B vs D]:
    Check that converted zero matrices have correct row/col dimensions."""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 3, 3)
    z1 = ZeroMatrix(3, 2)
    z2 = ZeroMatrix(2, 3)
    z3 = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z1], [z2, z3]])
    result = b._blockmul(b)
    # Check dimensions of zero blocks
    dims = []
    for i in range(2):
        for j in range(2):
            block = result.blocks[i, j]
            if hasattr(block, 'rows') and hasattr(block, 'cols'):
                dims.append((block.rows, block.cols))
            else:
                dims.append(("no_dims", type(block).__name__))
    return dims

def probe_09_blockmul_scalar_zero_conversion():
    """O03: BlockMatrix._blockmul should preserve matrix nature of ZeroMatrix blocks [B vs D]:
    Test whether patches convert scalar Zero to ZeroMatrix with correct dimensions."""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix, S
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    # The (0,1) block should be a ZeroMatrix, not S.Zero
    zero_block = result.blocks[0, 1]
    return (type(zero_block).__name__, 
            getattr(zero_block, 'is_Matrix', False),
            getattr(zero_block, 'is_ZeroMatrix', False))

def probe_10_blockmul_nested_zero():
    """O05: BlockMatrix multiplication with ZeroMatrix blocks should work for any number of multiplications [A vs B vs D]:
    Test deeper nesting: b*b*b*b to stress the fix."""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix, block_collapse
    a = MatrixSymbol("a", 1, 1)
    z = ZeroMatrix(1, 1)
    b = BlockMatrix([[a, z], [z, z]])
    try:
        # This should work without AttributeError
        result = block_collapse(b * b * b * b)
        return ("success", result.shape)
    except AttributeError as e:
        return ("AttributeError", str(e))
    except Exception as e:
        return ("other_error", type(e).__name__)

def probe_11_blockmul_empty_blocks():
    """O04: Existing BlockMatrix multiplication behavior must be preserved [A vs B vs D]:
    Test edge case with 1x1 block matrices containing only zeros."""
    from sympy import ZeroMatrix, BlockMatrix
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[z]])
    result = b._blockmul(b)
    return (result.shape, result.blockshape, type(result.blocks[0, 0]).__name__)

def probe_12_blockmul_zero_matrix_vs_scalar():
    """O03: BlockMatrix._blockmul should preserve matrix nature of ZeroMatrix blocks [A vs B vs D]:
    Compare behavior when multiplying BlockMatrix containing ZeroMatrix vs when it contains scalar Zero."""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix, S
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    # Check if any block is S.Zero (scalar) vs ZeroMatrix
    scalar_zeros = 0
    matrix_zeros = 0
    for i in range(2):
        for j in range(2):
            block = result.blocks[i, j]
            if block == S.Zero:
                scalar_zeros += 1
            elif hasattr(block, 'is_ZeroMatrix') and block.is_ZeroMatrix:
                matrix_zeros += 1
    return (scalar_zeros, matrix_zeros, result.shape)

def probe_13_blockmul_structural_equality():
    """PRESERVE: BlockMatrix.structurally_equal should work as before [A vs B vs D]:
    Ensure structural equality check still works after patches."""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b1 = BlockMatrix([[a, z], [z, z]])
    b2 = BlockMatrix([[a, z], [z, z]])
    return b1.structurally_equal(b2)

def probe_14_blockmul_transpose_consistency():
    """PRESERVE: BlockMatrix.transpose should work as before [A vs B vs D]:
    Ensure transpose operation remains consistent after patches."""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    t = b.transpose()
    return (t.shape, t.blockshape)

def probe_15_blockmul_zero_matrix_dimensions_check():
    """O01: BlockMatrix._blockmul should return BlockMatrix where all zero blocks have .cols attribute [A vs B vs D]:
    Explicitly check .cols attribute access on zero blocks."""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    cols_attrs = []
    for i in range(2):
        for j in range(2):
            block = result.blocks[i, j]
            try:
                cols = getattr(block, 'cols', 'NO_COLS_ATTR')
                cols_attrs.append(cols)
            except Exception as e:
                cols_attrs.append(f"ERROR: {type(e).__name__}")
    return cols_attrs

def probe_16_blockmul_identity_with_zeros():
    """O04: Existing BlockMatrix multiplication behavior must be preserved [A vs B vs D]:
    Test multiplication with Identity and ZeroMatrix together."""
    from sympy import MatrixSymbol, ZeroMatrix, Identity, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    i = Identity(2)
    b = BlockMatrix([[a, z], [z, i]])
    result = b._blockmul(b)
    return (result.shape, result.blockshape)

def probe_17_blockmul_zero_matrix_creation():
    """O03: BlockMatrix._blockmul should preserve matrix nature of ZeroMatrix blocks [B vs D]:
    Check if patches create ZeroMatrix with correct dimensions during multiplication."""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 3, 2)
    z1 = ZeroMatrix(3, 3)
    z2 = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z1], [z2, a.T]])
    result = b._blockmul(b)
    # Check dimensions of blocks that should be zero matrices
    dims = []
    for i in range(2):
        for j in range(2):
            block = result.blocks[i, j]
            if hasattr(block, 'rows') and hasattr(block, 'cols'):
                dims.append((block.rows, block.cols))
            else:
                dims.append(("unknown", type(block).__name__))
    return dims

def probe_18_blockmul_error_path():
    """O02: BlockMatrix.colblocksizes should not raise AttributeError [A vs B vs D]:
    Test colblocksizes on malformed BlockMatrix to see error handling differences."""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    # Create a BlockMatrix that might trigger different error paths
    b = BlockMatrix([[a, z]])
    try:
        sizes = b.colblocksizes
        return ("success", sizes)
    except AttributeError as e:
        return ("AttributeError", str(e))
    except Exception as e:
        return ("other_error", type(e).__name__)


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
