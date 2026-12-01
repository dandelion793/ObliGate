import sys
from io import StringIO

def probe_b1g0_01_accepts_header_rows_param():
    """O01: RST class should accept a header_rows parameter in its __init__ method when instantiated"""
    from astropy.io.ascii.rst import RST
    # Try to instantiate RST with header_rows parameter - should not raise TypeError
    try:
        writer = RST(header_rows=["name"])
        return type(writer).__name__
    except TypeError as e:
        if "unexpected keyword argument" in str(e) and "header_rows" in str(e):
            return "rejects_header_rows"
        raise

def probe_b1g0_02_passes_header_rows_to_parent():
    """O02: RST class should pass the header_rows parameter to its parent FixedWidth.__init__ method"""
    from astropy.io.ascii.rst import RST
    # This is hard to observe directly, but we can check if the header_rows attribute is set on the instance
    try:
        writer = RST(header_rows=["name", "unit"])
        # Check if header_rows is accessible through the expected inheritance chain
        if hasattr(writer, 'header') and hasattr(writer.header, 'header_rows'):
            return writer.header.header_rows
        elif hasattr(writer, 'data') and hasattr(writer.data, 'header_rows'):
            return writer.data.header_rows
        else:
            return "header_rows_not_propagated"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g0_03_simple_rst_header_uses_header_rows():
    """O03: SimpleRSTHeader class should inherit the header_rows attribute from FixedWidthHeader and use it for header generation"""
    from astropy.io.ascii.rst import SimpleRSTHeader
    from astropy.io.ascii.fixedwidth import FixedWidthHeader
    # Check if SimpleRSTHeader inherits header_rows attribute handling
    # We can't easily test generation without full table context, but we can check inheritance
    if hasattr(SimpleRSTHeader, 'header_rows') or hasattr(FixedWidthHeader, 'header_rows'):
        # Check if the class has the expected attributes for header row handling
        attrs = []
        if hasattr(SimpleRSTHeader, 'position_line'):
            attrs.append('position_line')
        if hasattr(SimpleRSTHeader, 'start_line'):
            attrs.append('start_line')
        return attrs
    return "no_header_rows_attr"

def probe_b1g0_04_defaults_to_name():
    """O04: RST class should maintain backward compatibility by defaulting header_rows to ["name"] when not specified"""
    from astropy.io.ascii.rst import RST
    try:
        writer = RST()
        # Check if header_rows defaults to ["name"] either on writer, header, or data
        if hasattr(writer, 'header') and hasattr(writer.header, 'header_rows'):
            return writer.header.header_rows
        elif hasattr(writer, 'data') and hasattr(writer.data, 'header_rows'):
            return writer.data.header_rows
        else:
            # Try to access through the standard path
            return "default_not_accessible"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g0_05_generates_two_row_header():
    """O05: The RST writer should generate appropriate reStructuredText table headers when header_rows=["name", "unit"] is specified"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    # Create test table
    tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
    
    # Capture output
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        # This should work without error after the fix
        tbl.write(sys.stdout, format="ascii.rst", header_rows=["name", "unit"])
        output = captured.getvalue()
        sys.stdout = old_stdout
        return output.strip()
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_b1g0_06_preserves_existing_behavior():
    """PRESERVE: The RST writer should preserve existing behavior when header_rows is not specified (i.e., only show column names in the header)"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    # Create test table
    tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
    
    # Capture output
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        # This should work as before
        tbl.write(sys.stdout, format="ascii.rst")
        output = captured.getvalue()
        sys.stdout = old_stdout
        return output.strip()
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_b1g0_07_header_rows_none():
    """O04 [A vs B vs C vs D]: Behavior when header_rows=None is passed"""
    from astropy.io.ascii.rst import RST
    try:
        writer = RST(header_rows=None)
        # Check what header_rows ends up being
        if hasattr(writer, 'header') and hasattr(writer.header, 'header_rows'):
            return writer.header.header_rows
        elif hasattr(writer, 'data') and hasattr(writer.data, 'header_rows'):
            return writer.data.header_rows
        else:
            return "not_found"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g0_08_header_rows_empty_list():
    """O04 [A vs B vs C vs D]: Behavior when header_rows=[] is passed"""
    from astropy.io.ascii.rst import RST
    try:
        writer = RST(header_rows=[])
        if hasattr(writer, 'header') and hasattr(writer.header, 'header_rows'):
            return writer.header.header_rows
        elif hasattr(writer, 'data') and hasattr(writer.data, 'header_rows'):
            return writer.data.header_rows
        else:
            return "not_found"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g0_09_write_with_header_rows_name_only():
    """O06 [A vs B vs C vs D]: Output structure when header_rows=["name"] (should match original behavior)"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
    
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        tbl.write(sys.stdout, format="ascii.rst", header_rows=["name"])
        output = captured.getvalue()
        sys.stdout = old_stdout
        lines = output.strip().split('\n')
        # Should have separator lines at top, middle, bottom
        if len(lines) >= 5:
            return {
                'line_count': len(lines),
                'top_separator': lines[0].strip(),
                'middle_separator': lines[2].strip() if len(lines) > 2 else None,
                'bottom_separator': lines[-1].strip()
            }
        return "too_few_lines"
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_b1g0_10_write_with_header_rows_name_unit():
    """O05 [A vs B vs C vs D]: Output structure when header_rows=["name", "unit"]"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
    
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        tbl.write(sys.stdout, format="ascii.rst", header_rows=["name", "unit"])
        output = captured.getvalue()
        sys.stdout = old_stdout
        lines = output.strip().split('\n')
        return {
            'line_count': len(lines),
            'first_line': lines[0].strip() if lines else None,
            'second_line': lines[1].strip() if len(lines) > 1 else None,
            'third_line': lines[2].strip() if len(lines) > 2 else None,
            'fourth_line': lines[3].strip() if len(lines) > 3 else None
        }
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_b1g0_11_write_with_header_rows_name_dtype():
    """O05 [A vs B vs C vs D]: Output with header_rows=["name", "dtype"] (edge case)"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
    
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        tbl.write(sys.stdout, format="ascii.rst", header_rows=["name", "dtype"])
        output = captured.getvalue()
        sys.stdout = old_stdout
        return len(output.strip().split('\n'))
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_b1g0_12_data_start_line_calculation():
    """O02 [A vs B vs C vs D]: How data.start_line is calculated relative to header rows"""
    from astropy.io.ascii.rst import RST
    try:
        writer = RST(header_rows=["name", "unit"])
        if hasattr(writer, 'data') and hasattr(writer.data, 'start_line'):
            return writer.data.start_line
        elif hasattr(writer, 'header') and hasattr(writer.header, 'start_line'):
            return writer.header.start_line
        else:
            return "start_line_not_found"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g0_13_position_line_index():
    """O05 [A vs B vs C vs D]: Where the position line (separator) appears in output"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
    
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        tbl.write(sys.stdout, format="ascii.rst", header_rows=["name", "unit"])
        output = captured.getvalue()
        sys.stdout = old_stdout
        lines = output.strip().split('\n')
        # Find separator lines (lines with only = characters)
        separators = []
        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped and all(c == '=' for c in stripped):
                separators.append(i)
        return separators
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_b1g0_14_fixed_width_inheritance():
    """O02 [A vs B vs C vs D]: Verify FixedWidth parent receives header_rows correctly"""
    from astropy.io.ascii.rst import RST
    from astropy.io.ascii.fixedwidth import FixedWidth
    try:
        # Check if RST properly calls FixedWidth.__init__ with header_rows
        # We'll check if the writer has the expected attributes that would come from FixedWidth
        writer = RST(header_rows=["name"])
        attrs = []
        if hasattr(writer, 'header_rows'):
            attrs.append('writer_header_rows')
        if hasattr(writer, 'header') and hasattr(writer.header, 'header_rows'):
            attrs.append('header_header_rows')
        if hasattr(writer, 'data') and hasattr(writer.data, 'header_rows'):
            attrs.append('data_header_rows')
        return attrs
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g0_15_write_without_header_rows_arg():
    """PRESERVE [A vs B vs C vs D]: Behavior of write() without header_rows argument"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
    
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        # This should work exactly as before
        tbl.write(sys.stdout, format="ascii.rst")
        output = captured.getvalue()
        sys.stdout = old_stdout
        # Count separator lines - should be exactly 2 (top and bottom) for simple table
        lines = output.strip().split('\n')
        separators = [line.strip() for line in lines if line.strip() and all(c == '=' for c in line.strip())]
        return len(separators)
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_b1g0_16_write_with_header_rows_and_other_args():
    """O01 [A vs B vs C vs D]: Behavior when header_rows is combined with other arguments"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
    
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        # Test with additional formatting args
        tbl.write(sys.stdout, format="ascii.rst", header_rows=["name"], delimiter_pad=" ")
        output = captured.getvalue()
        sys.stdout = old_stdout
        return len(output.strip().split('\n'))
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_b1g0_17_simple_rst_header_class():
    """O03 [A vs B vs C vs D]: SimpleRSTHeader class initialization behavior"""
    from astropy.io.ascii.rst import SimpleRSTHeader
    try:
        header = SimpleRSTHeader()
        # Check if it has the expected attributes for multi-row headers
        attrs = []
        if hasattr(header, 'position_line'):
            attrs.append('position_line')
        if hasattr(header, 'start_line'):
            attrs.append('start_line')
        if hasattr(header, 'header_rows'):
            attrs.append('header_rows')
        return attrs
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g0_18_rst_class_signature():
    """O01 [A vs B vs C vs D]: RST class __init__ signature inspection"""
    from astropy.io.ascii.rst import RST
    import inspect
    try:
        sig = inspect.signature(RST.__init__)
        params = list(sig.parameters.keys())
        # Remove 'self' parameter
        params = [p for p in params if p != 'self']
        return params
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g0_19_header_rows_attribute_propagation():
    """O02 [A vs B vs C vs D]: Trace header_rows attribute from RST through header to data"""
    from astropy.io.ascii.rst import RST
    try:
        writer = RST(header_rows=["name", "unit"])
        result = {}
        if hasattr(writer, 'header_rows'):
            result['writer'] = writer.header_rows
        if hasattr(writer, 'header') and hasattr(writer.header, 'header_rows'):
            result['header'] = writer.header.header_rows
        if hasattr(writer, 'data') and hasattr(writer.data, 'header_rows'):
            result['data'] = writer.data.header_rows
        return result
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g0_20_write_error_message_format():
    """PRESERVE: Error message format when unsupported format is used (baseline for comparison)"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
    
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        # This should fail with the original error before any patch
        tbl.write(sys.stdout, format="ascii.rst", header_rows=["name", "unit"])
        output = captured.getvalue()
        sys.stdout = old_stdout
        return "no_error"
    except TypeError as e:
        sys.stdout = old_stdout
        return str(e)
    except Exception as e:
        sys.stdout = old_stdout
        return f"other_error: {type(e).__name__}"




import sys
from io import StringIO

def probe_b1g1_01_accepts_header_rows_param():
    """O01: RST class should accept a header_rows parameter in its __init__ method when instantiated"""
    from astropy.io.ascii.rst import RST
    # Try to instantiate RST with header_rows parameter - should not raise TypeError
    try:
        writer = RST(header_rows=["name"])
        return type(writer).__name__
    except TypeError as e:
        if "unexpected keyword argument" in str(e) and "header_rows" in str(e):
            return "rejects_header_rows"
        raise

def probe_b1g1_02_passes_header_rows_to_parent():
    """O02: RST class should pass the header_rows parameter to its parent FixedWidth.__init__ method"""
    from astropy.io.ascii.rst import RST
    # This is hard to observe directly, but we can check if the header_rows attribute is set on the instance
    try:
        writer = RST(header_rows=["name", "unit"])
        # Check if header_rows is accessible through the expected inheritance chain
        if hasattr(writer, 'header') and hasattr(writer.header, 'header_rows'):
            return writer.header.header_rows
        elif hasattr(writer, 'data') and hasattr(writer.data, 'header_rows'):
            return writer.data.header_rows
        else:
            return "header_rows_not_propagated"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_03_simple_rst_header_uses_header_rows():
    """O03: SimpleRSTHeader class should inherit the header_rows attribute from FixedWidthHeader and use it for header generation"""
    from astropy.io.ascii.rst import SimpleRSTHeader
    from astropy.io.ascii.fixedwidth import FixedWidthHeader
    # Check if SimpleRSTHeader has header_rows attribute and if it's inherited properly
    try:
        header = SimpleRSTHeader()
        # The base FixedWidthHeader should have header_rows attribute
        if hasattr(FixedWidthHeader, 'header_rows'):
            # Check if SimpleRSTHeader instance has header_rows
            if hasattr(header, 'header_rows'):
                return header.header_rows
            else:
                return "no_header_rows_attr"
        else:
            return "base_missing_header_rows"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_04_default_header_rows_name():
    """O04: RST class should maintain backward compatibility by defaulting header_rows to ["name"] when not specified"""
    from astropy.io.ascii.rst import RST
    try:
        writer = RST()
        # Check default value - should be ["name"] or equivalent
        if hasattr(writer, 'header') and hasattr(writer.header, 'header_rows'):
            return writer.header.header_rows
        elif hasattr(writer, 'data') and hasattr(writer.data, 'header_rows'):
            return writer.data.header_rows
        else:
            return "default_not_set"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_05_header_rows_name_unit_output():
    """O05: RST writer should generate appropriate reStructuredText table headers when header_rows=["name", "unit"] is specified"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    # Capture output instead of writing to stdout
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        # This should work with the patch and produce RST output with name and unit rows
        tbl.write(sys.stdout, format="ascii.rst", header_rows=["name", "unit"])
        output = captured.getvalue()
        sys.stdout = old_stdout
        return output.strip()
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_b1g1_06_preserve_existing_behavior():
    """PRESERVE: RST writer should preserve existing behavior when header_rows is not specified (i.e., only show column names in the header)"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    # Capture output instead of writing to stdout
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        # This should work as before and produce standard RST output
        tbl.write(sys.stdout, format="ascii.rst")
        output = captured.getvalue()
        sys.stdout = old_stdout
        return output.strip()
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_b1g1_07_header_rows_empty_list():
    """O04 [A vs B vs C vs D]: RST class should handle empty header_rows list gracefully"""
    from astropy.io.ascii.rst import RST
    try:
        writer = RST(header_rows=[])
        if hasattr(writer, 'header') and hasattr(writer.header, 'header_rows'):
            return writer.header.header_rows
        elif hasattr(writer, 'data') and hasattr(writer.data, 'header_rows'):
            return writer.data.header_rows
        else:
            return "empty_not_handled"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_08_header_rows_none():
    """O04 [A vs B vs C vs D]: RST class should handle None header_rows gracefully"""
    from astropy.io.ascii.rst import RST
    try:
        writer = RST(header_rows=None)
        if hasattr(writer, 'header') and hasattr(writer.header, 'header_rows'):
            return writer.header.header_rows
        elif hasattr(writer, 'data') and hasattr(writer.data, 'header_rows'):
            return writer.data.header_rows
        else:
            return "none_not_handled"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_09_write_with_header_rows_name_unit():
    """O05 [A vs B vs C vs D]: Different patches may produce different RST table structures when header_rows=["name", "unit"]"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    # Capture output instead of writing to stdout
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        tbl.write(sys.stdout, format="ascii.rst", header_rows=["name", "unit"])
        output = captured.getvalue()
        sys.stdout = old_stdout
        
        # Count lines and look for patterns that differ between patches
        lines = [line.strip() for line in output.strip().split('\n') if line.strip()]
        if len(lines) >= 5:
            # Look for separator lines (lines with = characters)
            separator_lines = [line for line in lines if all(c in '=' for c in line.strip())]
            return {
                'total_lines': len(lines),
                'separator_lines_count': len(separator_lines),
                'first_line': lines[0] if lines else "",
                'last_line': lines[-1] if lines else ""
            }
        return {'output': output.strip()}
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_b1g1_10_write_without_header_rows():
    """PRESERVE [A vs B vs C vs D]: Existing behavior should be identical across patches"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    # Capture output instead of writing to stdout
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        tbl.write(sys.stdout, format="ascii.rst")
        output = captured.getvalue()
        sys.stdout = old_stdout
        
        lines = [line.strip() for line in output.strip().split('\n') if line.strip()]
        return {
            'total_lines': len(lines),
            'first_line': lines[0] if lines else "",
            'last_line': lines[-1] if lines else ""
        }
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_b1g1_11_rst_init_signature():
    """O01 [A vs B vs C vs D]: Different patches may have different __init__ signatures"""
    from astropy.io.ascii.rst import RST
    import inspect
    sig = inspect.signature(RST.__init__)
    params = list(sig.parameters.keys())
    # Should have self and optionally header_rows
    if 'header_rows' in params:
        return 'has_header_rows_param'
    else:
        return 'no_header_rows_param'

def probe_b1g1_12_rst_header_rows_attribute_access():
    """O02 [A vs B vs C vs D]: Different patches may store header_rows in different places"""
    from astropy.io.ascii.rst import RST
    try:
        writer = RST(header_rows=["name", "unit"])
        # Check various possible locations where header_rows might be stored
        locations = {}
        if hasattr(writer, 'header_rows'):
            locations['writer'] = writer.header_rows
        if hasattr(writer, 'header') and hasattr(writer.header, 'header_rows'):
            locations['header'] = writer.header.header_rows
        if hasattr(writer, 'data') and hasattr(writer.data, 'header_rows'):
            locations['data'] = writer.data.header_rows
        if hasattr(writer, '_header_rows'):
            locations['private'] = writer._header_rows
        return locations
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_13_rst_write_method_behavior():
    """O05 [A vs B vs C vs D]: Different patches may modify write() method differently"""
    from astropy.io.ascii.rst import RST
    import inspect
    # Get source of write method to see if it's been modified
    try:
        source = inspect.getsource(RST.write)
        # Look for patterns that differ between patches
        has_idx_var = 'idx =' in source
        has_getattr = 'getattr(' in source
        has_separator_pos = 'separator_pos =' in source
        has_start_line = 'start_line =' in source
        return {
            'has_idx_var': has_idx_var,
            'has_getattr': has_getattr,
            'has_separator_pos': has_separator_pos,
            'has_start_line': has_start_line
        }
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_14_simple_rst_data_start_line():
    """O03 [A vs B vs C vs D]: SimpleRSTData.start_line handling differs between patches"""
    from astropy.io.ascii.rst import SimpleRSTData
    try:
        data = SimpleRSTData()
        return getattr(data, 'start_line', 'not_found')
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_15_rst_with_header_rows_unit_only():
    """O05 [A vs B vs C vs D]: Behavior with ["unit"] only (edge case)"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        tbl.write(sys.stdout, format="ascii.rst", header_rows=["unit"])
        output = captured.getvalue()
        sys.stdout = old_stdout
        lines = [line.strip() for line in output.strip().split('\n') if line.strip()]
        return len(lines)
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_b1g1_16_rst_header_rows_mixed_types():
    """O04 [A vs B vs C vs D]: Behavior with mixed header row types"""
    from astropy.io.ascii.rst import RST
    try:
        writer = RST(header_rows=["name", "unit", "format"])
        if hasattr(writer, 'header') and hasattr(writer.header, 'header_rows'):
            return len(writer.header.header_rows)
        elif hasattr(writer, 'data') and hasattr(writer.data, 'header_rows'):
            return len(writer.data.header_rows)
        else:
            return "not_found"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_17_rst_inheritance_chain():
    """O02 [A vs B vs C vs D]: How header_rows is passed through inheritance"""
    from astropy.io.ascii.rst import RST
    from astropy.io.ascii.fixedwidth import FixedWidth
    try:
        writer = RST(header_rows=["name"])
        # Check if the parent class got the parameter
        if hasattr(writer, 'header_rows'):
            return "writer_has_header_rows"
        elif hasattr(writer, 'header') and hasattr(writer.header, 'header_rows'):
            return "header_has_header_rows"
        else:
            return "not_propagated"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_18_rst_write_output_structure():
    """O05 [A vs B vs C vs D]: Structure of RST output with header_rows=["name", "unit"]"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    
    try:
        tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
        tbl.write(sys.stdout, format="ascii.rst", header_rows=["name", "unit"])
        output = captured.getvalue()
        sys.stdout = old_stdout
        
        lines = output.strip().split('\n')
        # Look for the pattern: separator, name row, separator, unit row, separator, data...
        separators = [i for i, line in enumerate(lines) if line.strip() and all(c == '=' for c in line.strip())]
        return {
            'line_count': len(lines),
            'separator_positions': separators,
            'has_unit_row': any('nm' in line or 'ct' in line or 'count' in line.lower() for line in lines),
            'first_separator_after_header': separators[0] if separators else -1
        }
    except Exception as e:
        sys.stdout = old_stdout
        return f"error: {type(e).__name__}"

def probe_b1g1_19_rst_default_vs_explicit():
    """PRESERVE [A vs B vs C vs D]: Default behavior should match explicit ["name"]"""
    from astropy.table import QTable
    import astropy.units as u
    import sys
    
    # Capture both cases
    def get_output(header_rows=None):
        old_stdout = sys.stdout
        captured = StringIO()
        sys.stdout = captured
        try:
            tbl = QTable({'wave': [350,950]*u.nm, 'response': [0.7, 1.2]*u.count})
            if header_rows is None:
                tbl.write(sys.stdout, format="ascii.rst")
            else:
                tbl.write(sys.stdout, format="ascii.rst", header_rows=header_rows)
            output = captured.getvalue()
            sys.stdout = old_stdout
            return output.strip()
        except Exception as e:
            sys.stdout = old_stdout
            return f"error: {type(e).__name__}"
    
    default_out = get_output()
    explicit_out = get_output(["name"])
    
    return {
        'default_output': default_out[:100] if isinstance(default_out, str) else default_out,
        'explicit_output': explicit_out[:100] if isinstance(explicit_out, str) else explicit_out,
        'outputs_match': default_out == explicit_out
    }

def probe_b1g1_20_rst_header_rows_validation():
    """O04 [A vs B vs C vs D]: How patches handle invalid header_rows values"""
    from astropy.io.ascii.rst import RST
    try:
        # Try some edge cases
        writer1 = RST(header_rows="name")  # string instead of list
        writer2 = RST(header_rows=123)      # int instead of list
        return "accepts_invalid_types"
    except TypeError as e:
        if "header_rows" in str(e):
            return "rejects_invalid_types"
        else:
            return f"other_type_error: {e}"
    except Exception as e:
        return f"other_error: {type(e).__name__}"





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
