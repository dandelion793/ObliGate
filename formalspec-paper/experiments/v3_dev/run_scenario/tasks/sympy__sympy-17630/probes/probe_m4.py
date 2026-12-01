import tempfile
import os
import sys

def probe_01_zero_matrix_multiplication():
    """O01: BlockMatrix._blockmul should return a BlockMatrix where all zero blocks have the .cols attribute when multiplying BlockMatrix containing ZeroMatrix blocks"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    # Check that zero blocks in result have .cols attribute
    # The issue was that zero blocks became core.Zero instead of ZeroMatrix
    zero_block = result.blocks[0, 1]
    # Return the type and whether it has cols attribute to distinguish patches
    return {
        'type': type(zero_block).__name__,
        'has_cols': hasattr(zero_block, 'cols'),
        'is_ZeroMatrix': hasattr(zero_block, 'is_ZeroMatrix') and zero_block.is_ZeroMatrix
    }

def probe_02_colblocksizes_attribute_error():
    """O02: BlockMatrix.colblocksizes should not raise AttributeError when accessing .cols on zero blocks after _blockmul"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    # This should not raise AttributeError
    return result.colblocksizes

def probe_03_zero_matrix_preservation():
    """O03: BlockMatrix._blockmul should preserve the matrix nature of ZeroMatrix blocks (i.e., zero blocks should remain ZeroMatrix instances or other MatrixExpr subclasses with .cols attribute)"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    # Check the types of all blocks in the result
    blocks_info = []
    for i in range(result.blockshape[0]):
        for j in range(result.blockshape[1]):
            block = result.blocks[i, j]
            blocks_info.append({
                'position': (i, j),
                'type': type(block).__name__,
                'has_cols': hasattr(block, 'cols'),
                'is_MatrixExpr': hasattr(block, 'is_MatrixExpr') and block.is_MatrixExpr
            })
    return blocks_info

def probe_04_existing_nonzero_behavior():
    """PRESERVE: Existing BlockMatrix multiplication behavior with non-zero matrices must be preserved"""
    from sympy import MatrixSymbol, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    b = MatrixSymbol("b", 2, 2)
    c = MatrixSymbol("c", 2, 2)
    d = MatrixSymbol("d", 2, 2)
    bm = BlockMatrix([[a, b], [c, d]])
    # This should work as before
    result = bm._blockmul(bm)
    return {
        'blockshape': result.blockshape,
        'rows': result.rows,
        'cols': result.cols
    }

def probe_05_multiple_multiplications():
    """O05: BlockMatrix multiplication with ZeroMatrix blocks should work for any number of multiplications (b*b, b*b*b, etc.)"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix, block_collapse
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    # b*b should work
    result2 = b * b
    # b*b*b should work (this was failing before)
    result3 = b * b * b
    # Return shapes to verify they're computed
    return {
        'b_shape': b.shape,
        'b2_shape': result2.shape,
        'b3_shape': result3.shape
    }

def probe_06_block_collapse_three_times():
    """O05: BlockMatrix multiplication with ZeroMatrix blocks should work for any number of multiplications (b*b*b with block_collapse)"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix, block_collapse
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    # This was the failing case in the change request
    return block_collapse(b * b * b)

def probe_07_direct_blockmul_three_times():
    """O05: BlockMatrix multiplication with ZeroMatrix blocks should work for any number of multiplications (b._blockmul(b)._blockmul(b))"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    # This was the failing case in the change request
    return b._blockmul(b)._blockmul(b)

def probe_08_two_multiplications_works():
    """PRESERVE: The change request states that block-multiplying twice works fine"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix, block_collapse
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    # This should work (as stated in the change request)
    result = block_collapse(b * b)
    return str(result)

def probe_09_zero_matrix_blocks_in_result():
    """O01: Verify that zero blocks in the result have the expected attributes"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    # Check specific zero block positions
    zero_blocks = []
    for i in range(result.blockshape[0]):
        for j in range(result.blockshape[1]):
            block = result.blocks[i, j]
            if i == 0 and j == 1:
                zero_blocks.append(('top_right', hasattr(block, 'cols')))
            elif i == 1 and j == 0:
                zero_blocks.append(('bottom_left', hasattr(block, 'cols')))
            elif i == 1 and j == 1:
                zero_blocks.append(('bottom_right', hasattr(block, 'cols')))
    return zero_blocks

def probe_10_colblocksizes_on_multiplied_matrix():
    """O02: BlockMatrix.colblocksizes should not raise AttributeError on multiplied BlockMatrix"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    result = b._blockmul(b)
    # This accesses .cols on zero blocks - should not fail
    return {
        'colblocksizes': result.colblocksizes,
        'rowblocksizes': result.rowblocksizes
    }

def probe_11_zero_matrix_identity():
    """PRESERVE: Verify that ZeroMatrix blocks maintain their identity in simple cases"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    # Check original blocks first
    original_zero_type = type(b.blocks[0, 1]).__name__
    result = b._blockmul(b)
    result_zero_type = type(result.blocks[0, 1]).__name__
    return {
        'original_zero_type': original_zero_type,
        'result_zero_type': result_zero_type,
        'original_has_cols': hasattr(b.blocks[0, 1], 'cols'),
        'result_has_cols': hasattr(result.blocks[0, 1], 'cols')
    }

def probe_12_blockmul_vs_multiply():
    """PRESERVE: Both b._blockmul(b) and b*b should behave consistently"""
    from sympy import MatrixSymbol, ZeroMatrix, BlockMatrix
    a = MatrixSymbol("a", 2, 2)
    z = ZeroMatrix(2, 2)
    b = BlockMatrix([[a, z], [z, z]])
    # Compare the two approaches
    blockmul_result = b._blockmul(b)
    multiply_result = b * b
    return {
        'blockmul_shape': blockmul_result.shape,
        'multiply_shape': multiply_result.shape,
        'blockmul_blockshape': blockmul_result.blockshape,
        'multiply_blockshape': multiply_result.blockshape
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
