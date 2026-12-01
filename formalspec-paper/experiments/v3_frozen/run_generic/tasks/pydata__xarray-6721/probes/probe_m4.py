import sys
import tempfile
import os
from unittest.mock import patch, MagicMock

def probe_01_chunks_property_zarr_backed():
    """O01: chunks property in xarray/core/dataset.py should inspect the encoding attribute of variables instead of accessing v.data when determining chunk information for zarr-backed datasets"""
    # We'll simulate a zarr-backed variable with encoding chunks info
    # and check if chunks property accesses encoding instead of data
    try:
        import xarray as xr
        from xarray.core.variable import Variable
        import numpy as np
        
        # Create a mock zarr-backed variable with encoding chunks
        # Since we can't actually load zarr remotely in probes, we simulate
        # the behavior by creating a Variable with encoding and checking access patterns
        
        # We'll use a simple approach: check if accessing .chunks triggers data loading
        # by observing whether it accesses .data or uses encoding
        
        # Create variable with zarr-like encoding
        var = Variable(
            dims=('x', 'y'),
            data=np.ones((10, 10)),  # dummy data
            encoding={'chunks': (5, 5)}
        )
        
        # Store original data access to detect if it's accessed
        original_data_getter = var.__class__.data.fget
        
        # We'll create a wrapper that tracks if data is accessed
        accessed_data = [False]
        
        def tracking_data_getter(self):
            accessed_data[0] = True
            return original_data_getter(self)
        
        # Temporarily replace the property getter
        var.__class__.data = property(tracking_data_getter)
        
        # Access chunks - this should NOT trigger data access for zarr case
        chunks_result = getattr(var, 'chunks', None)
        
        # Reset the property
        var.__class__.data = property(original_data_getter)
        
        # Return observation: whether data was accessed during chunks access
        return {"data_accessed": accessed_data[0], "has_chunks_attr": hasattr(var, 'chunks')}
        
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}

def probe_02_get_chunksizes_no_data_loading():
    """O02: get_chunksizes function in xarray/core/common.py should not trigger loading of data arrays when checking for chunks information"""
    try:
        from xarray.core.common import get_chunksizes
        from xarray.core.variable import Variable
        import numpy as np
        
        # Create variables with different backends
        # Zarr-like variable: should use encoding, not data
        zarr_var = Variable(
            dims=('x',),
            data=np.array([1, 2, 3]),  # dummy data
            encoding={'chunks': (2,)}
        )
        
        # Track if data is accessed during get_chunksizes
        data_accessed = [False]
        
        # Replace data property temporarily
        original_data = zarr_var.__class__.data.fget
        
        def tracking_data(self):
            data_accessed[0] = True
            return original_data(self)
        
        zarr_var.__class__.data = property(tracking_data)
        
        # Call get_chunksizes
        try:
            result = get_chunksizes([zarr_var])
        except Exception:
            # If it fails, that's also an observation
            result = "exception"
        
        # Restore
        zarr_var.__class__.data = property(original_data)
        
        return {
            "data_accessed": data_accessed[0],
            "result_type": type(result).__name__,
            "result": str(result) if result != "exception" else "exception"
        }
        
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}

def probe_03_chunksizes_property_zarr_encoding():
    """O03: chunksizes property in xarray/core/variable.py should not access self.data.chunks when the underlying data is a zarr array and should instead use encoding information"""
    try:
        from xarray.core.variable import Variable
        import numpy as np
        
        # Create variable with zarr encoding but no actual zarr data
        var = Variable(
            dims=('x', 'y'),
            data=np.ones((10, 10)),
            encoding={'chunks': (5, 5)}
        )
        
        # Check if chunksizes property exists and what it returns
        chunksizes_exists = hasattr(var, 'chunksizes')
        
        # Try to access chunksizes and see if it uses encoding
        try:
            chunksizes_result = var.chunksizes
            # For zarr case, it should return from encoding
            return {
                "chunksizes_exists": chunksizes_exists,
                "result": dict(chunksizes_result) if hasattr(chunksizes_result, 'items') else str(chunksizes_result),
                "type": type(chunksizes_result).__name__
            }
        except Exception as e:
            return {
                "chunksizes_exists": chunksizes_exists,
                "error": str(e),
                "type": type(e).__name__
            }
            
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}

def probe_04_chunks_dask_preserve():
    """PRESERVE: The chunks property must continue to work correctly for dask-backed arrays (existing behavior must be preserved)"""
    try:
        import xarray as xr
        import dask.array as da
        import numpy as np
        
        # Create dask-backed dataset
        data = da.ones((10, 10), chunks=(5, 5))
        ds = xr.Dataset({'var': (('x', 'y'), data)})
        
        # Access chunks property
        chunks_result = ds.chunks
        
        # Check structure
        return {
            "result_type": type(chunks_result).__name__,
            "is_mapping": hasattr(chunks_result, 'items'),
            "keys": list(chunks_result.keys()) if hasattr(chunks_result, 'keys') else [],
            "values": list(chunks_result.values()) if hasattr(chunks_result, 'values') else []
        }
        
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}

def probe_05_chunks_numpy_preserve():
    """PRESERVE: The chunks property must continue to work correctly for numpy-backed arrays (existing behavior must be preserved)"""
    try:
        import xarray as xr
        import numpy as np
        
        # Create numpy-backed dataset
        data = np.ones((10, 10))
        ds = xr.Dataset({'var': (('x', 'y'), data)})
        
        # Access chunks property
        chunks_result = ds.chunks
        
        return {
            "result_type": type(chunks_result).__name__,
            "is_none": chunks_result is None,
            "has_items_method": hasattr(chunks_result, 'items') if chunks_result is not None else False
        }
        
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}

def probe_06_chunks_structure_preserve():
    """PRESERVE: The chunks property must return the same mapping structure as before (Mapping[Hashable, tuple[int, ...]]) for all cases"""
    try:
        import xarray as xr
        import numpy as np
        
        # Test with numpy array
        ds_np = xr.Dataset({'var': (('x', 'y'), np.ones((10, 10)))})
        chunks_np = ds_np.chunks
        
        # Test with dask array
        import dask.array as da
        ds_dask = xr.Dataset({'var': (('x', 'y'), da.ones((10, 10), chunks=(5, 5)))})
        chunks_dask = ds_dask.chunks
        
        # Check structure consistency
        def check_structure(chunks):
            if chunks is None:
                return {"is_none": True}
            if not hasattr(chunks, 'items'):
                return {"has_items": False}
            items = list(chunks.items())
            if not items:
                return {"empty": True}
            first_key, first_val = items[0]
            return {
                "key_type": type(first_key).__name__,
                "val_type": type(first_val).__name__,
                "val_is_tuple": isinstance(first_val, tuple),
                "val_tuple_length": len(first_val) if isinstance(first_val, tuple) else None
            }
        
        return {
            "numpy_structure": check_structure(chunks_np),
            "dask_structure": check_structure(chunks_dask)
        }
        
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}

def probe_07_zarr_variable_with_encoding():
    """O01: Test chunks property behavior on variable with zarr encoding but no actual zarr backend"""
    try:
        from xarray.core.variable import Variable
        import numpy as np
        
        # Create variable that simulates zarr backend behavior
        var = Variable(
            dims=('time', 'lat', 'lon'),
            data=np.random.rand(100, 50, 50),
            encoding={
                'chunks': (10, 25, 25),
                'compressor': None,
                'filters': None
            }
        )
        
        # Check if chunks property exists and what it returns
        has_chunks_prop = hasattr(var, 'chunks')
        
        try:
            chunks_result = var.chunks
            return {
                "has_chunks_prop": has_chunks_prop,
                "chunks_result": chunks_result if chunks_result is not None else "None",
                "result_type": type(chunks_result).__name__
            }
        except Exception as e:
            return {
                "has_chunks_prop": has_chunks_prop,
                "error": str(e),
                "error_type": type(e).__name__
            }
            
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}

def probe_08_dataset_chunks_zarr_simulation():
    """O01: Test dataset.chunks property with simulated zarr-backed variables"""
    try:
        from xarray.core.dataset import Dataset
        from xarray.core.variable import Variable
        import numpy as np
        
        # Create dataset with variables having zarr encoding
        var1 = Variable(
            dims=('x',),
            data=np.array([1, 2, 3]),
            encoding={'chunks': (2,)}
        )
        var2 = Variable(
            dims=('y',),
            data=np.array([4, 5]),
            encoding={'chunks': (1,)}
        )
        
        # Create dataset
        ds = Dataset({'var1': var1, 'var2': var2})
        
        # Access chunks property
        chunks_result = ds.chunks
        
        return {
            "result_type": type(chunks_result).__name__,
            "is_mapping": hasattr(chunks_result, 'items'),
            "keys": list(chunks_result.keys()) if hasattr(chunks_result, 'keys') else [],
            "length": len(chunks_result) if hasattr(chunks_result, '__len__') else None
        }
        
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}

def probe_09_get_chunksizes_mixed_backends():
    """O02: Test get_chunksizes with mixed backend variables (zarr encoding vs dask)"""
    try:
        from xarray.core.common import get_chunksizes
        from xarray.core.variable import Variable
        import numpy as np
        import dask.array as da
        
        # Zarr-like variable
        zarr_var = Variable(
            dims=('x',),
            data=np.array([1, 2, 3]),
            encoding={'chunks': (2,)}
        )
        
        # Dask variable
        dask_var = Variable(
            dims=('y',),
            data=da.array([4, 5, 6, 7], chunks=(2,))
        )
        
        # Call get_chunksizes with both
        result = get_chunksizes([zarr_var, dask_var])
        
        return {
            "result_type": type(result).__name__,
            "result_keys": list(result.keys()) if hasattr(result, 'keys') else [],
            "result_values": [str(v) for v in result.values()] if hasattr(result, 'values') else []
        }
        
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}

def probe_10_chunks_empty_dataset():
    """O06: Test chunks property on empty dataset to verify structure preservation"""
    try:
        from xarray.core.dataset import Dataset
        
        # Empty dataset
        ds = Dataset()
        
        # Access chunks property
        chunks_result = ds.chunks
        
        return {
            "result": chunks_result,
            "result_type": type(chunks_result).__name__,
            "is_empty_mapping": hasattr(chunks_result, '__len__') and len(chunks_result) == 0
        }
        
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}

def probe_11_chunks_single_dimension():
    """O03: Test chunksizes property on single-dimension variable with zarr encoding"""
    try:
        from xarray.core.variable import Variable
        import numpy as np
        
        var = Variable(
            dims=('x',),
            data=np.arange(10),
            encoding={'chunks': (3,)}
        )
        
        # Check chunksizes property
        if hasattr(var, 'chunksizes'):
            chunksizes = var.chunksizes
            return {
                "has_chunksizes": True,
                "chunksizes": dict(chunksizes) if hasattr(chunksizes, 'items') else str(chunksizes),
                "dims": var.dims
            }
        else:
            return {"has_chunksizes": False}
            
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}

def probe_12_chunks_no_encoding():
    """O03: Test chunksizes property on variable without encoding chunks (should fall back gracefully)"""
    try:
        from xarray.core.variable import Variable
        import numpy as np
        
        var = Variable(
            dims=('x',),
            data=np.arange(10),
            encoding={}  # No chunks in encoding
        )
        
        if hasattr(var, 'chunksizes'):
            chunksizes = var.chunksizes
            return {
                "has_chunksizes": True,
                "chunksizes": dict(chunksizes) if hasattr(chunksizes, 'items') else str(chunksizes),
                "encoding_empty": len(var.encoding) == 0
            }
        else:
            return {"has_chunksizes": False}
            
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}

def probe_13_dataset_chunks_with_coords():
    """O01: Test dataset.chunks with coordinates to ensure encoding-based logic works"""
    try:
        from xarray.core.dataset import Dataset
        from xarray.core.variable import Variable
        import numpy as np
        
        # Create coordinate variable with encoding
        coord_var = Variable(
            dims=('x',),
            data=np.arange(10),
            encoding={'chunks': (5,)}
        )
        
        # Create data variable with encoding
        data_var = Variable(
            dims=('x', 'y'),
            data=np.random.rand(10, 5),
            encoding={'chunks': (5, 5)}
        )
        
        # Create dataset with coords
        ds = Dataset(
            {'data': data_var},
            coords={'x': coord_var}
        )
        
        chunks_result = ds.chunks
        
        return {
            "result_type": type(chunks_result).__name__,
            "keys": list(chunks_result.keys()) if hasattr(chunks_result, 'keys') else [],
            "coord_included": 'x' in chunks_result if hasattr(chunks_result, 'keys') else False
        }
        
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}

def probe_14_chunks_0d_variable():
    """O06: Test chunks property on 0-dimensional variable to verify structure preservation"""
    try:
        from xarray.core.variable import Variable
        import numpy as np
        
        var = Variable(
            dims=(),
            data=np.array(42),
            encoding={'chunks': ()}
        )
        
        # Check if chunks property exists and works
        has_chunks = hasattr(var, 'chunks')
        
        try:
            chunks_result = var.chunks
            return {
                "has_chunks": has_chunks,
                "chunks_result": chunks_result,
                "result_type": type(chunks_result).__name__
            }
        except Exception as e:
            return {
                "has_chunks": has_chunks,
                "error": str(e),
                "error_type": type(e).__name__
            }
            
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}

def probe_15_get_chunksizes_empty_list():
    """O02: Test get_chunksizes with empty list input"""
    try:
        from xarray.core.common import get_chunksizes
        
        result = get_chunksizes([])
        
        return {
            "result": result,
            "result_type": type(result).__name__,
            "is_empty_dict": hasattr(result, '__len__') and len(result) == 0
        }
        
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}

def probe_16_chunks_multidim_encoding():
    """O01: Test chunks property with multi-dimensional encoding chunks"""
    try:
        from xarray.core.variable import Variable
        import numpy as np
        
        var = Variable(
            dims=('time', 'lat', 'lon'),
            data=np.random.rand(100, 50, 50),
            encoding={'chunks': (10, 25, 25)}
        )
        
        if hasattr(var, 'chunks'):
            chunks = var.chunks
            return {
                "chunks": chunks if chunks is not None else "None",
                "dims": var.dims,
                "encoding_chunks": var.encoding.get('chunks')
            }
        else:
            return {"has_chunks": False}
            
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}

def probe_17_chunks_non_zarr_encoding():
    """PRESERVE: Test chunks property with non-zarr encoding to ensure backward compatibility"""
    try:
        from xarray.core.variable import Variable
        import numpy as np
        
        var = Variable(
            dims=('x',),
            data=np.array([1, 2, 3]),
            encoding={'_FillValue': -999}
        )
        
        if hasattr(var, 'chunks'):
            chunks = var.chunks
            return {
                "chunks": chunks,
                "encoding_keys": list(var.encoding.keys()),
                "has_fill_value": '_FillValue' in var.encoding
            }
        else:
            return {"has_chunks": False}
            
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}

def probe_18_dataset_chunks_with_index_vars():
    """O01: Test dataset.chunks with index variables to ensure encoding-based logic handles them"""
    try:
        from xarray.core.dataset import Dataset
        from xarray.core.variable import Variable, IndexVariable
        import numpy as np
        
        # Index variable
        index_var = IndexVariable(
            dims=('x',),
            data=np.arange(10)
        )
        
        # Data variable with encoding
        data_var = Variable(
            dims=('x', 'y'),
            data=np.random.rand(10, 5),
            encoding={'chunks': (5, 5)}
        )
        
        ds = Dataset({'data': data_var}, coords={'x': index_var})
        
        chunks_result = ds.chunks
        
        return {
            "result_type": type(chunks_result).__name__,
            "keys": list(chunks_result.keys()) if hasattr(chunks_result, 'keys') else [],
            "index_var_handled": 'x' in chunks_result if hasattr(chunks_result, 'keys') else False
        }
        
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}

def probe_19_chunks_encoding_none():
    """O03: Test chunksizes property when encoding is None"""
    try:
        from xarray.core.variable import Variable
        import numpy as np
        
        var = Variable(
            dims=('x',),
            data=np.arange(10),
            encoding=None
        )
        
        if hasattr(var, 'chunksizes'):
            chunksizes = var.chunksizes
            return {
                "chunksizes": chunksizes,
                "encoding_is_none": var.encoding is None,
                "result_type": type(chunksizes).__name__
            }
        else:
            return {"has_chunksizes": False}
            
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}

def probe_20_chunks_mixed_encoding_types():
    """O01: Test chunks property with various encoding chunk specifications"""
    try:
        from xarray.core.variable import Variable
        import numpy as np
        
        # Test different encoding chunk formats
        test_cases = [
            {'chunks': (5, 5)},
            {'chunks': 5},
            {'chunks': None},
            {}
        ]
        
        results = []
        for i, encoding in enumerate(test_cases):
            var = Variable(
                dims=('x', 'y'),
                data=np.random.rand(10, 10),
                encoding=encoding
            )
            
            try:
                chunks = getattr(var, 'chunks', None)
                results.append({
                    "case": i,
                    "encoding": encoding,
                    "chunks": chunks,
                    "chunks_type": type(chunks).__name__ if chunks is not None else "None"
                })
            except Exception as e:
                results.append({
                    "case": i,
                    "encoding": encoding,
                    "error": str(e),
                    "error_type": type(e).__name__
                })
        
        return {"test_cases": results}
        
    except Exception as e:
        return {"error": str(e), "type": type(e).__name__}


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
