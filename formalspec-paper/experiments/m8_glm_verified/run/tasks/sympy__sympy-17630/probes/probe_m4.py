"""
Behaviour probes for the BlockMatrix ZeroMatrix multiplication fix.
Each probe observes; it never asserts. Exceptions are observations.
"""


def probe_01_blockmul_zero_type():
    """O01: Type of zero-valued block [0,1] after _blockmul should be ZeroMatrix"""
    from sympy import MatrixSymbol, ZeroMatrix
    from sympy.matrices.expressions.blockmatrix import BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    return type(result.blocks[0, 1]).__name__


def probe_02_blockmul_zero_cols():
    """O01: Zero block [0,1] after _blockmul should have .cols attribute"""
    from sympy import MatrixSymbol, ZeroMatrix
    from sympy.matrices.expressions.blockmatrix import BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    return result.blocks[0, 1].cols


def probe_03_blockmul_zero_rows():
    """O01: Zero block [0,1] after _blockmul should have .rows attribute"""
    from sympy import MatrixSymbol, ZeroMatrix
    from sympy.matrices.expressions.blockmatrix import BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    return result.blocks[0, 1].rows


def probe_04_triple_collapse():
    """O02: block_collapse(b * b * b) should not raise AttributeError"""
    from sympy import MatrixSymbol, ZeroMatrix
    from sympy.matrices.expressions.blockmatrix import BlockMatrix, block_collapse
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = block_collapse(b * b * b)
    return str(result)


def probe_05_double_blockmul():
    """O03: b._blockmul(b)._blockmul(b) should not raise AttributeError"""
    from sympy import MatrixSymbol, ZeroMatrix
    from sympy.matrices.expressions.blockmatrix import BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)._blockmul(b)
    return str(result)


def probe_06_single_blockmul_str():
    """O04: b._blockmul(b) should return BlockMatrix([[a**2, 0], [0, 0]])"""
    from sympy import MatrixSymbol, ZeroMatrix
    from sympy.matrices.expressions.blockmatrix import BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    return str(result)


def probe_07_double_collapse_str():
    """O05: block_collapse(b * b) should return Matrix([[a**2, 0], [0, 0]])"""
    from sympy import MatrixSymbol, ZeroMatrix
    from sympy.matrices.expressions.blockmatrix import BlockMatrix, block_collapse
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = block_collapse(b * b)
    return str(result)


def probe_08_colblocksizes_blockmul():
    """O06: colblocksizes should not raise after _blockmul produces Zero blocks"""
    from sympy import MatrixSymbol, ZeroMatrix
    from sympy.matrices.expressions.blockmatrix import BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    return result.colblocksizes


def probe_09_rowblocksizes_blockmul():
    """O06: rowblocksizes should not raise after _blockmul produces Zero blocks"""
    from sympy import MatrixSymbol, ZeroMatrix
    from sympy.matrices.expressions.blockmatrix import BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    return result.rowblocksizes


def probe_10_all_block_types():
    """O01: Types of all four blocks after _blockmul"""
    from sympy import MatrixSymbol, ZeroMatrix
    from sympy.matrices.expressions.blockmatrix import BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    types = []
    for i in range(result.blockshape[0]):
        for j in range(result.blockshape[1]):
            types.append(type(result.blocks[i, j]).__name__)
    return types


def probe_11_colblocksizes_direct_zero():
    """O06: colblocksizes should handle scalar Zero in first row when other rows provide dimensions"""
    from sympy.core import Basic
    from sympy.matrices.immutable import ImmutableDenseMatrix
    from sympy import S, MatrixSymbol, ZeroMatrix
    from sympy.matrices.expressions.blockmatrix import BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z3x2 = ZeroMatrix(3, 2)
    z3x3 = ZeroMatrix(3, 3)
    blocks = ImmutableDenseMatrix([[a, S.Zero], [z3x2, z3x3]], evaluate=False)
    bm = Basic.__new__(BlockMatrix, blocks)
    return bm.colblocksizes


def probe_12_rowblocksizes_direct_zero():
    """O06: rowblocksizes should handle scalar Zero in first column when other columns provide dimensions"""
    from sympy.core import Basic
    from sympy.matrices.immutable import ImmutableDenseMatrix
    from sympy import S, MatrixSymbol, ZeroMatrix
    from sympy.matrices.expressions.blockmatrix import BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z2x3 = ZeroMatrix(2, 3)
    z3x3 = ZeroMatrix(3, 3)
    blocks = ImmutableDenseMatrix([[a, z2x3], [S.Zero, z3x3]], evaluate=False)
    bm = Basic.__new__(BlockMatrix, blocks)
    return bm.rowblocksizes


def probe_13_preserve_collapse():
    """PRESERVE: block_collapse with Identity and MatrixSymbol blocks unchanged"""
    from sympy import MatrixSymbol, ZeroMatrix, Identity
    from sympy.matrices.expressions.blockmatrix import BlockMatrix, block_collapse
    X = MatrixSymbol('X', 3, 3)
    Y = MatrixSymbol('Y', 2, 2)
    Z = MatrixSymbol('Z', 3, 2)
    B = BlockMatrix([[X, Z], [ZeroMatrix(2, 3), Y]])
    C = BlockMatrix([[Identity(3), Z]])
    result = block_collapse(C * B)
    return str(result)


def probe_14_preserve_blockadd():
    """PRESERVE: _blockadd with MatrixSymbol blocks unchanged"""
    from sympy import MatrixSymbol, ZeroMatrix
    from sympy.matrices.expressions.blockmatrix import BlockMatrix
    X = MatrixSymbol('X', 3, 3)
    Y = MatrixSymbol('Y', 2, 2)
    Z = MatrixSymbol('Z', 3, 2)
    B1 = BlockMatrix([[X, Z], [ZeroMatrix(2, 3), Y]])
    B2 = BlockMatrix([[X, Z], [ZeroMatrix(2, 3), Y]])
    result = B1._blockadd(B2)
    return str(result)


def probe_15_preserve_transpose():
    """PRESERVE: transpose with MatrixSymbol and ZeroMatrix blocks unchanged"""
    from sympy import MatrixSymbol, ZeroMatrix
    from sympy.matrices.expressions.blockmatrix import BlockMatrix
    X = MatrixSymbol('X', 3, 3)
    Y = MatrixSymbol('Y', 2, 2)
    Z = MatrixSymbol('Z', 3, 2)
    B = BlockMatrix([[X, Z], [ZeroMatrix(2, 3), Y]])
    result = B.transpose()
    return str(result)


def probe_16_preserve_entry():
    """PRESERVE: _entry with MatrixSymbol and ZeroMatrix blocks unchanged"""
    from sympy import MatrixSymbol, ZeroMatrix
    from sympy.matrices.expressions.blockmatrix import BlockMatrix
    X = MatrixSymbol('X', 3, 3)
    Y = MatrixSymbol('Y', 2, 2)
    Z = MatrixSymbol('Z', 3, 2)
    B = BlockMatrix([[X, Z], [ZeroMatrix(2, 3), Y]])
    result = B._entry(1, 1)
    return str(result)


def probe_17_preserve_blockdiag():
    """PRESERVE: BlockDiagMatrix _blockmul unchanged"""
    from sympy import MatrixSymbol
    from sympy.matrices.expressions.blockmatrix import BlockDiagMatrix
    X = MatrixSymbol('X', 3, 3)
    Y = MatrixSymbol('Y', 2, 2)
    B1 = BlockDiagMatrix(X, Y)
    B2 = BlockDiagMatrix(X, Y)
    result = B1._blockmul(B2)
    return str(result)


def probe_18_blockmul_shape():
    """O01: Result of _blockmul should have correct overall shape"""
    from sympy import MatrixSymbol, ZeroMatrix
    from sympy.matrices.expressions.blockmatrix import BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    return result.shape


def probe_19_blockadd_zeromatrix_type():
    """O01: _blockadd with ZeroMatrix blocks - check type of off-diagonal block"""
    from sympy import MatrixSymbol, ZeroMatrix
    from sympy.matrices.expressions.blockmatrix import BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockadd(b)
    return type(result.blocks[0, 1]).__name__


def probe_20_blockmul_nonsquare_type():
    """O01: Type of zero block after _blockmul with non-square ZeroMatrix blocks"""
    from sympy import MatrixSymbol, ZeroMatrix
    from sympy.matrices.expressions.blockmatrix import BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z1 = ZeroMatrix(2, 3)
    z2 = ZeroMatrix(3, 3)
    z3 = ZeroMatrix(3, 2)
    b = BlockMatrix([[a, z1], [z3, z2]])
    result = b._blockmul(b)
    return type(result.blocks[0, 1]).__name__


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
