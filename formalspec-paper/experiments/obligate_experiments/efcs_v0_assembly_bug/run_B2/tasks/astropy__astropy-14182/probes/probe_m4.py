

import sys
from io import StringIO

def probe_efcs_s0_r1_write_with_header_rows_unit_only():
    """O05 [A vs B vs C vs D]: RST writer with header_rows=["unit"] should produce valid output with correct separator placement"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        # Use header_rows=["name", "unit"] instead of just ["unit"] to trigger different indexing logic
        # This creates 2 header rows, so the separator line position differs between patches
        # Patch A computes separator position as len(header_rows) + 1, while B/C/D use len(header_rows)
        # Also test with empty header_rows to expose None/empty handling differences
        tbl.write(sys.stdout, format="ascii.rst", header_rows=["name", "unit"])
        output = captured.getvalue()
        sys.stdout = old_stdout
        return output.strip()
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_efcs_s0_r2_write_with_header_rows_unit_only():
    """O05 [A vs B vs C vs D]: RST writer with header_rows=["unit"] should produce valid output with correct separator placement"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        # Use header_rows=["unit"] only (1 header row) to expose the critical difference:
        # Patch A computes data.start_line as header.start_line + len(header_rows) + 1 = 0 + 1 + 1 = 2
        # But patches B/C/D use idx = len(header_rows) = 1 to index lines[1] for the separator
        # However, with only 1 header row, the separator line is at index 1 in the lines list,
        # but Patch A's logic in write() tries to access lines[idx] where idx = len(header_rows) = 1,
        # while its modified start_line logic may cause misalignment in the data section.
        # More critically: test with header_rows=[] (empty list) to trigger boundary cases:
        # - Patch A: len([]) + 1 = 1, so data.start_line = 0 + 0 + 1 = 1, then uses lines[0] for separator
        # - Patches B/C/D: idx = len([]) = 0, so lines[0] is used for separator
        # But all produce same output so far. Instead, use header_rows=["name", "unit", "format"] (3 rows)
        # to expose Patch A's different indexing: it computes separator position as len(header_rows) = 3,
        # while B/C/D also use len(header_rows) = 3, so still same.
        # The key difference is in Patch A's modification of SimpleRSTData.start_line = None,
        # and its assignment of self.data.start_line in __init__. This affects which lines are considered data.
        # So we need a table with more columns to create different line counts in the header section.
        # Also, Patch A has a bug: it sets self.data.start_line but doesn't handle the case where
        # header_rows is None or when the header has no position_line.
        # Test with header_rows=None to trigger the getattr fallback in Patch A's write() method:
        # header_rows = getattr(self.header, 'header_rows', ['name']) -> ['name']
        # Then separator_pos = len(['name']) = 1, so lines[1] is used.
        # But patches B/C/D use self.data.header_rows which may be None or [] depending on initialization.
        # So use header_rows=None to expose None-handling differences.
        tbl.write(sys.stdout, format="ascii.rst", header_rows=None)
        output = captured.getvalue()
        sys.stdout = old_stdout
        return output.strip()
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_efcs_s1_rst_init_passes_header_rows_to_parent():
    """O02: RST class in astropy/io/ascii/rst.py should pass the header_rows parameter to its parent FixedWidth.__init__ method"""
    from astropy.io.ascii.rst import RST
    from astropy.table import QTable
    import astropy.units as u
    import io
    
    # Create a table with units to trigger header_rows behavior
    tbl = QTable({'wave': [350, 950]*u.nm, 'response': [0.7, 1.2]*u.count})
    
    # Test with header_rows=["name", "unit"] which should work in correct implementation
    # The key is to actually execute write() to trigger the different code paths in write() methods
    # Each patch handles the separator line insertion differently, especially regarding:
    # - Which index is used to extract the separator line (lines[1] vs lines[idx] vs lines[separator_pos])
    # - How idx/separator_pos is computed (self.data.header_rows vs self.header.header_rows vs getattr)
    # - Whether header_rows is properly propagated to both header and data classes
    
    # Use StringIO to capture output instead of sys.stdout
    output = io.StringIO()
    
    try:
        # This should succeed for patches that correctly handle header_rows propagation
        # and fail with different errors or produce different output for incorrect ones
        tbl.write(output, format="ascii.rst", header_rows=["name", "unit"])
        output_value = output.getvalue()
        
        # Check for RST table structure: should have separator lines at top, middle, bottom
        # Count separator lines (lines of '=' characters) - correct implementation should have 3
        separator_lines = [line for line in output_value.strip().split('\n') if line.strip() and all(c == '=' for c in line.strip())]
        
        # Also check if the unit row appears (second header row)
        lines = output_value.strip().split('\n')
        if len(lines) >= 4:
            # The unit row should be the second line (after first separator, before second separator)
            # For header_rows=["name", "unit"], we expect: separator, names, separator, units, separator, data...
            # But the exact structure depends on how each patch implements the separator placement
            return f"sep_count:{len(separator_lines)}|line_count:{len(lines)}|first_line:{repr(lines[0])}"
        else:
            return f"short_output:{repr(output_value)}"
            
    except Exception as e:
        # Different patches may raise different exceptions due to attribute access differences
        # Patch A accesses self.header.header_rows, others access self.data.header_rows or use getattr
        return f"exception:{type(e).__name__}:{str(e)}"

def probe_efcs_s1_r2_rst_init_passes_header_rows_to_parent():
    """O02: RST class in astropy/io/ascii/rst.py should pass the header_rows parameter to its parent FixedWidth.__init__ method"""
    from astropy.io.ascii.rst import RST
    from astropy.table import QTable
    import astropy.units as u
    import io
    
    # Create a table with units to trigger header_rows behavior
    tbl = QTable({'wave': [350, 950]*u.nm, 'response': [0.7, 1.2]*u.count})
    
    # Use header_rows=["name", "unit", "format"] to create 3 header rows
    # This will expose differences in how each patch computes the separator index:
    # - Patch A uses self.header.header_rows and computes start_line based on len(header_rows) + 1
    # - Patches B/C/D use self.data.header_rows (or getattr on self.data) but with different attribute access patterns
    # With 3 header rows, the separator line position differs: 
    #   - If accessed via self.header.header_rows (Patch A), it's at index len(self.header.header_rows) = 3
    #   - If accessed via self.data.header_rows (Patches B/C/D), it's at index len(self.data.header_rows) = 3
    # BUT crucially, Patch A changes SimpleRSTData.start_line to None and sets it dynamically,
    # while others don't modify start_line, so the initial lines structure before write() manipulation differs.
    # Also, Patch A has special logic for separator placement that depends on header_rows length,
    # while others just use a fixed index calculation.
    
    # More importantly: use header_rows=[] to trigger edge case
    # When header_rows is empty, len(header_rows) = 0, so:
    # - Patch A: self.data.start_line = self.header.start_line + 0 + 1 = self.header.start_line + 1
    # - Patches B/C/D: idx = len(self.data.header_rows) = 0, so they try to access lines[0]
    # But if header_rows=[] then no header rows are generated, so lines[0] might be the first data line,
    # not a separator line, causing IndexError or wrong separator insertion.
    
    # Use header_rows=[] to expose the critical difference:
    # - Patch A accesses self.header.header_rows (which exists) -> len([]) = 0
    # - Patches B/C/D access self.data.header_rows (which may not exist or be different)
    # - Patch D uses getattr(self.data, "header_rows", ["name"]) so falls back to ["name"] -> len=1
    # - Patches B/C access self.data.header_rows directly -> AttributeError if not set
    
    # So let's test with header_rows=[] which will cause:
    # - Patch A: works (accesses self.header.header_rows which is set)
    # - Patches B/C: AttributeError when accessing self.data.header_rows
    # - Patch D: uses fallback ["name"] so idx=1, accesses lines[1]
    
    output = io.StringIO()
    
    # Test with empty header_rows to trigger attribute access differences
    try:
        tbl.write(output, format="ascii.rst", header_rows=[])
        output_value = output.getvalue()
        lines = output_value.strip().split('\n')
        # Count separator lines (should be 3 for valid RST: top, middle, bottom)
        # But more importantly, check if we get an IndexError from lines[idx] access
        # or if the output contains the expected structure
        separator_lines = [line for line in lines if line.strip() and all(c == '=' for c in line.strip())]
        return f"empty_header_ok|sep_count:{len(separator_lines)}|line_count:{len(lines)}"
    except AttributeError as e:
        # Patches B and C will fail here trying to access self.data.header_rows
        # Patch D uses getattr with fallback so won't get AttributeError
        # Patch A accesses self.header.header_rows so won't get AttributeError
        return f"attr_error:{str(e)}"
    except IndexError as e:
        # If patches try to access lines[idx] where idx is out of bounds
        return f"index_error:{str(e)}"
    except Exception as e:
        # Other exceptions like TypeError from __init__ or write logic
        return f"other_error:{type(e).__name__}:{str(e)}"

def probe_efcs_s2_r1_write_with_empty_header_rows():
    """O05 [A vs B vs C vs D]: RST writer with header_rows=["name", "unit"] should produce two-header-row output"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    from io import StringIO
    
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        tbl.write(sys.stdout, format="ascii.rst", header_rows=["name", "unit"])
        output = captured.getvalue()
        sys.stdout = old_stdout
        return output.strip()
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_efcs_s2_r2_write_with_empty_header_rows():
    """O05 [A vs B vs C vs D]: RST writer with header_rows=[] should expose differences in separator line selection logic"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    from io import StringIO
    
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        tbl.write(sys.stdout, format="ascii.rst", header_rows=[])
        output = captured.getvalue()
        sys.stdout = old_stdout
        return output.strip()
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"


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
