def probe_01_zarr_chunks_access():
    """O01: Accessing chunks on zarr-backed dataset should not trigger data loading.
    Uses a mock zarr-backed variable with encoding chunks to verify behavior.
    """
    import xarray as xr
    from xarray.core.variable import Variable
    from xarray.core.common import get_chunksizes
    
    # Create a mock zarr-backed variable with encoding chunks
    # This simulates what happens when opening a zarr dataset
    var = Variable(
        dims=('x', 'y'),
        data=[],
        encoding={'chunks': (10, 20)}
    )
    
    # The chunks property access should inspect encoding, not trigger data loading
    # We'll check if get_chunksizes works without accessing v.data
    try:
        # This should succeed without triggering data loading
        result = get_chunksizes([var])
        return {'success': True, 'chunks': dict(result)}
    except Exception as e:
        return {'success': False, 'error': type(e).__name__}


def probe_02_dask_chunks_preserve():
    """PRESERVE: chunks property must work correctly for dask-backed arrays.
    Verifies existing behavior is preserved for dask arrays.
    """
    import xarray as xr
    import numpy as np
    import dask.array as da
    
    # Create a dask-backed variable
    data = da.from_array(np.random.random((10, 20)), chunks=(5, 10))
    var = xr.Variable(('x', 'y'), data)
    
    try:
        # This should work and return the dask chunks
        chunks = var.chunks
        return {'success': True, 'chunks': chunks}
    except Exception as e:
        return {'success': False, 'error': type(e).__name__}


def probe_03_numpy_chunks_preserve():
    """PRESERVE: chunks property must work correctly for numpy-backed arrays.
    Verifies existing behavior is preserved for numpy arrays.
    """
    import xarray as xr
    import numpy as np
    
    # Create a numpy-backed variable
    data = np.random.random((10, 20))
    var = xr.Variable(('x', 'y'), data)
    
    try:
        # This should work and return None (no chunks for numpy arrays)
        chunks = var.chunks
        return {'success': True, 'chunks': chunks}
    except Exception as e:
        return {'success': False, 'error': type(e).__name__}


def probe_04_empty_encoding_chunks():
    """O02: get_chunksizes should not trigger loading when encoding has no chunks.
    Tests behavior when encoding['chunks'] is absent or empty.
    """
    import xarray as xr
    from xarray.core.variable import Variable
    from xarray.core.common import get_chunksizes
    
    # Variable with no encoding chunks - should fall back to data chunks
    var_no_encoding = Variable(('x', 'y'), [])
    
    # Variable with empty encoding chunks
    var_empty_encoding = Variable(('x', 'y'), [], encoding={'chunks': ()})
    
    try:
        result1 = get_chunksizes([var_no_encoding])
        result2 = get_chunksizes([var_empty_encoding])
        return {
            'no_encoding_success': True,
            'empty_encoding_success': True,
            'no_encoding_chunks': dict(result1),
            'empty_encoding_chunks': dict(result2)
        }
    except Exception as e:
        return {'success': False, 'error': type(e).__name__}


def probe_05_mismatched_encoding_dims():
    """O03: chunksizes property should use encoding information for zarr arrays.
    Tests behavior when encoding chunks dimension count doesn't match variable dims.
    """
    import xarray as xr
    from xarray.core.variable import Variable
    
    # Encoding chunks with wrong number of dimensions
    var_wrong_dims = Variable(
        dims=('x', 'y', 'z'),
        data=[],
        encoding={'chunks': (10, 20)}  # only 2 chunks for 3 dims
    )
    
    try:
        # This should handle the mismatch gracefully
        chunks = var_wrong_dims.chunks
        return {'success': True, 'chunks': chunks}
    except Exception as e:
        return {'success': False, 'error': type(e).__name__}


def probe_06_dataset_chunks_property():
    """O01 [A vs B vs C]: Dataset.chunks should inspect encoding instead of v.data.
    Tests the top-level dataset chunks property behavior.
    """
    import xarray as xr
    from xarray.core.dataset import Dataset
    from xarray.core.variable import Variable
    
    # Create a simple dataset with zarr-like encoding
    var = Variable(('x',), [], encoding={'chunks': (5,)})
    ds = Dataset({'var': var})
    
    try:
        chunks = ds.chunks
        return {'success': True, 'chunks': dict(chunks)}
    except Exception as e:
        return {'success': False, 'error': type(e).__name__}


def probe_07_variable_chunksizes_property():
    """O03 [A vs B vs C]: Variable.chunksizes should not access self.data.chunks for zarr.
    Tests the variable's chunksizes property directly.
    """
    import xarray as xr
    from xarray.core.variable import Variable
    
    # Zarr-backed variable with encoding chunks
    var = Variable(
        dims=('x', 'y'),
        data=[],
        encoding={'chunks': (10, 20)}
    )
    
    try:
        chunksizes = var.chunksizes
        return {'success': True, 'chunksizes': dict(chunksizes)}
    except Exception as e:
        return {'success': False, 'error': type(e).__name__}


def probe_08_get_chunksizes_with_encoding():
    """O02 [B vs A/C]: get_chunksizes should prefer encoding chunks over data chunks.
    Tests that encoding chunks are used when available.
    """
    import xarray as xr
    from xarray.core.variable import Variable
    from xarray.core.common import get_chunksizes
    
    # Variable with both encoding chunks and mock data chunks
    # We'll create a variable where encoding chunks should be preferred
    var = Variable(
        dims=('x', 'y'),
        data=[],  # empty data to avoid actual loading
        encoding={'chunks': (100, 200)}
    )
    
    try:
        result = get_chunksizes([var])
        return {'success': True, 'chunks': dict(result)}
    except Exception as e:
        return {'success': False, 'error': type(e).__name__}


def probe_09_get_chunksizes_fallback_to_data():
    """O02 [B vs A/C]: get_chunksizes should fallback to data chunks when encoding missing.
    Tests the fallback behavior when encoding has no chunks.
    """
    import xarray as xr
    from xarray.core.variable import Variable
    from xarray.core.common import get_chunksizes
    
    # Variable with no encoding chunks - should fallback to data inspection
    var = Variable(
        dims=('x', 'y'),
        data=[]  # empty but still triggers hasattr check in some patches
    )
    
    try:
        result = get_chunksizes([var])
        return {'success': True, 'chunks': dict(result)}
    except Exception as e:
        return {'success': False, 'error': type(e).__name__}


def probe_10_inconsistent_chunks_error():
    """O06: chunks property must return same mapping structure for all cases.
    Tests error handling when inconsistent chunks are detected.
    """
    import xarray as xr
    from xarray.core.variable import Variable
    from xarray.core.common import get_chunksizes
    
    # Create two variables with inconsistent chunk sizes for same dimension
    var1 = Variable(('x',), [], encoding={'chunks': (10,)})
    var2 = Variable(('x',), [], encoding={'chunks': (20,)})
    
    try:
        result = get_chunksizes([var1, var2])
        return {'success': True, 'chunks': dict(result)}
    except ValueError as e:
        return {'success': False, 'error': 'ValueError', 'message': str(e)}
    except Exception as e:
        return {'success': False, 'error': type(e).__name__}


def probe_11_chunks_property_structure():
    """O06: chunks property must return Mapping[Hashable, tuple[int, ...]].
    Tests the exact return structure for different variable types.
    """
    import xarray as xr
    import numpy as np
    from xarray.core.variable import Variable
    
    # Test with zarr-like variable
    var_zarr = Variable(('x', 'y'), [], encoding={'chunks': (10, 20)})
    
    # Test with numpy variable
    var_numpy = Variable(('x', 'y'), np.random.random((10, 20)))
    
    try:
        zarr_chunks = var_zarr.chunks
        numpy_chunks = var_numpy.chunks
        
        # Check structure: should be mapping with tuple values
        zarr_result = {}
        if zarr_chunks is not None:
            zarr_result = {k: tuple(v) for k, v in zarr_chunks.items()}
        
        numpy_result = {}
        if numpy_chunks is not None:
            numpy_result = {k: tuple(v) for k, v in numpy_chunks.items()}
            
        return {
            'zarr_chunks_type': type(zarr_chunks).__name__,
            'numpy_chunks_type': type(numpy_chunks).__name__,
            'zarr_chunks': zarr_result,
            'numpy_chunks': numpy_result
        }
    except Exception as e:
        return {'success': False, 'error': type(e).__name__}


def probe_12_hasattr_data_chunks_vs_chunksizes():
    """O03 [A vs B]: Different patches use different hasattr checks.
    Tests the behavior difference between checking v.data vs v.chunksizes.
    """
    import xarray as xr
    from xarray.core.variable import Variable
    
    # Variable with encoding chunks but no data chunks attribute
    var = Variable(
        dims=('x',),
        data=[],
        encoding={'chunks': (5,)}
    )
    
    try:
        # Check what attributes exist
        has_data_chunks = hasattr(var.data, "chunks") if hasattr(var, 'data') else False
        has_chunksizes = hasattr(var, "chunksizes")
        has_chunks = hasattr(var, "chunks")
        
        return {
            'has_data_chunks': has_data_chunks,
            'has_chunksizes': has_chunksizes,
            'has_chunks': has_chunks,
            'chunks_value': var.chunks
        }
    except Exception as e:
        return {'success': False, 'error': type(e).__name__}


def probe_13_empty_variable_chunks():
    """O01 [B vs C]: Behavior with empty variable and no encoding.
    Tests edge case where variable has no data and no encoding chunks.
    """
    import xarray as xr
    from xarray.core.variable import Variable
    from xarray.core.common import get_chunksizes
    
    # Empty variable with no encoding
    var = Variable(('x',), [])
    
    try:
        result = get_chunksizes([var])
        return {'success': True, 'chunks': dict(result)}
    except Exception as e:
        return {'success': False, 'error': type(e).__name__}


def probe_14_single_dimension_chunks():
    """O06: Verify chunks structure for single dimension cases.
    Tests that single-dimension variables return correct tuple structure.
    """
    import xarray as xr
    from xarray.core.variable import Variable
    
    # Single dimension with encoding chunks
    var_1d = Variable(('x',), [], encoding={'chunks': (10,)})
    
    try:
        chunks = var_1d.chunks
        if chunks is not None:
            # Convert to consistent structure
            chunks_dict = {k: tuple(v) for k, v in chunks.items()}
        else:
            chunks_dict = {}
        return {'success': True, 'chunks': chunks_dict}
    except Exception as e:
        return {'success': False, 'error': type(e).__name__}


def probe_15_multidim_encoding_chunks():
    """O03 [B vs A/C]: Multi-dimensional encoding chunks handling.
    Tests behavior with multi-dimensional encoding chunks.
    """
    import xarray as xr
    from xarray.core.variable import Variable
    
    # Multi-dimensional encoding chunks
    var = Variable(
        dims=('time', 'lat', 'lon'),
        data=[],
        encoding={'chunks': (1, 180, 360)}
    )
    
    try:
        chunksizes = var.chunksizes
        return {'success': True, 'chunksizes': dict(chunksizes)}
    except Exception as e:
        return {'success': False, 'error': type(e).__name__}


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
