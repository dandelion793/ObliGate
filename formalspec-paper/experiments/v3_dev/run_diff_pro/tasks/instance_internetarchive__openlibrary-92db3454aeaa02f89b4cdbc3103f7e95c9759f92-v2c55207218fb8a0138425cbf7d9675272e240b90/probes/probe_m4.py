import os
import sys
import yaml
from io import StringIO

def probe_01_solr_opts_format():
    """O01 [A vs D vs E vs G vs I vs J vs K vs L vs N vs P]: Check SOLR_OPTS environment variable format in docker-compose.yml"""
    try:
        with open('docker-compose.yml') as f:
            dc = yaml.safe_load(f)
        solr_env = dc['services']['solr']['environment']
        # Find the SOLR_OPTS entry - it could be in various formats
        solr_opts_entry = None
        for env_var in solr_env:
            if isinstance(env_var, str) and env_var.startswith('SOLR_OPTS='):
                solr_opts_entry = env_var
                break
            elif isinstance(env_var, str) and 'SOLR_OPTS:' in env_var:
                # Handle YAML mapping syntax like "SOLR_OPTS: ..."
                # This is tricky to parse without full YAML parsing, so look for patterns
                pass
            elif isinstance(env_var, dict) and 'SOLR_OPTS' in env_var:
                solr_opts_entry = f"SOLR_OPTS={env_var['SOLR_OPTS']}"
                break
        if solr_opts_entry is None:
            # Try to find any entry containing SOLR_OPTS
            for env_var in solr_env:
                if isinstance(env_var, str) and 'SOLR_OPTS' in env_var:
                    solr_opts_entry = env_var
                    break
        return solr_opts_entry or "NOT_FOUND"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_02_solr_opts_parsing():
    """O02 [D vs E vs J vs K]: Check if SOLR_OPTS can be parsed by splitting on whitespace"""
    try:
        with open('docker-compose.yml') as f:
            dc = yaml.safe_load(f)
        solr_env = dc['services']['solr']['environment']
        # Extract SOLR_OPTS value
        solr_opts_value = None
        for env_var in solr_env:
            if isinstance(env_var, str):
                if env_var.startswith('SOLR_OPTS='):
                    solr_opts_value = env_var.split('=', 1)[1]
                    break
                elif env_var.strip().startswith('- SOLR_OPTS:'):
                    # Handle multi-line YAML format
                    # This is simplified - real parsing would need more context
                    pass
        if solr_opts_value is None:
            return "NO_SOLR_OPTS_FOUND"
        # Split on whitespace and count flags
        flags = solr_opts_value.split()
        return len(flags)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_03_filter_book_limit_import():
    """O03 [A vs B vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P]: Check FILTER_BOOK_LIMIT constant importability"""
    try:
        # Temporarily add current directory to path to import from openlibrary
        original_path = sys.path[:]
        sys.path.insert(0, '.')
        from openlibrary.core.bookshelves import FILTER_BOOK_LIMIT
        sys.path[:] = original_path
        return FILTER_BOOK_LIMIT
    except ImportError as e:
        return f"IMPORT_ERROR: {e}"
    except Exception as e:
        return f"OTHER_ERROR: {e}"

def probe_04_filter_book_limit_type():
    """O03 [A vs B vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P]: Check FILTER_BOOK_LIMIT is integer"""
    try:
        original_path = sys.path[:]
        sys.path.insert(0, '.')
        from openlibrary.core.bookshelves import FILTER_BOOK_LIMIT
        sys.path[:] = original_path
        return type(FILTER_BOOK_LIMIT).__name__
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_05_filter_book_limit_value():
    """O03 [A vs B vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P]: Check FILTER_BOOK_LIMIT equals 30000"""
    try:
        original_path = sys.path[:]
        sys.path.insert(0, '.')
        from openlibrary.core.bookshelves import FILTER_BOOK_LIMIT
        sys.path[:] = original_path
        return FILTER_BOOK_LIMIT == 30000
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_06_filter_book_limit_module_location():
    """O04 [M]: Check FILTER_BOOK_LIMIT is not inside Bookshelves class (vs Patch M)"""
    try:
        original_path = sys.path[:]
        sys.path.insert(0, '.')
        import openlibrary.core.bookshelves as bookshelves_module
        sys.path[:] = original_path
        # Check if FILTER_BOOK_LIMIT is a module-level attribute, not a class attribute
        module_attrs = dir(bookshelves_module)
        class_attrs = dir(bookshelves_module.Bookshelves) if hasattr(bookshelves_module, 'Bookshelves') else []
        is_module_level = 'FILTER_BOOK_LIMIT' in module_attrs
        is_class_level = 'FILTER_BOOK_LIMIT' in class_attrs
        return {'module_level': is_module_level, 'class_level': is_class_level}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_07_solr_boolean_clauses_in_opts():
    """O01 [A vs B vs D vs E vs F vs G vs H vs I vs J vs K vs L vs N vs P]: Check if -Dsolr.max.booleanClauses=30000 is present in SOLR_OPTS"""
    try:
        with open('docker-compose.yml') as f:
            dc = yaml.safe_load(f)
        solr_env = dc['services']['solr']['environment']
        solr_opts_value = None
        for env_var in solr_env:
            if isinstance(env_var, str):
                if env_var.startswith('SOLR_OPTS='):
                    solr_opts_value = env_var.split('=', 1)[1]
                    break
                elif 'SOLR_OPTS:' in env_var:
                    # Handle YAML mapping format
                    pass
        if solr_opts_value is None:
            return "NOT_FOUND"
        # Check if the specific flag is present
        has_flag = '-Dsolr.max.booleanClauses=30000' in solr_opts_value
        return has_flag
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_08_solr_boolean_clauses_value():
    """O01 [H]: Check if SOLR_OPTS uses environment variable substitution ${FILTER_BOOK_LIMIT:-30000} (Patch H)"""
    try:
        with open('docker-compose.yml') as f:
            content = f.read()
        # Look for the specific pattern from Patch H
        has_env_subst = '${FILTER_BOOK_LIMIT:-30000}' in content
        return has_env_subst
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_09_solr_opts_multiline_format():
    """O02 [D vs E vs J vs K]: Check SOLR_OPTS multiline format handling"""
    try:
        with open('docker-compose.yml') as f:
            content = f.read()
        # Count occurrences of SOLR_OPTS and check for multiline indicators
        lines = content.split('\n')
        solr_opts_lines = [line for line in lines if 'SOLR_OPTS' in line]
        # Look for YAML multiline indicators
        has_multiline_indicator = any('|' in line or '>' in line for line in solr_opts_lines)
        return has_multiline_indicator
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_10_solr_opts_quoted_format():
    """O01 [A vs G]: Check if SOLR_OPTS is quoted (vs unquoted)"""
    try:
        with open('docker-compose.yml') as f:
            content = f.read()
        # Look for quoted SOLR_OPTS
        quoted_count = content.count('SOLR_OPTS="') + content.count("SOLR_OPTS='")
        unquoted_count = len([line for line in content.split('\n') if 'SOLR_OPTS=' in line and not ('SOLR_OPTS="' in line or "SOLR_OPTS='" in line)])
        return {'quoted': quoted_count > 0, 'unquoted': unquoted_count > 0}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_11_filter_book_limit_documentation():
    """PRESERVE: Check that bookshelves module can still be imported and used normally"""
    try:
        original_path = sys.path[:]
        sys.path.insert(0, '.')
        import openlibrary.core.bookshelves as bookshelves_module
        # Test basic functionality
        result = hasattr(bookshelves_module, 'Bookshelves')
        sys.path[:] = original_path
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_12_solr_service_exists():
    """PRESERVE: Check that solr service definition exists in docker-compose.yml"""
    try:
        with open('docker-compose.yml') as f:
            dc = yaml.safe_load(f)
        has_solr = 'solr' in dc.get('services', {})
        return has_solr
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_13_bookshelves_class_importable():
    """PRESERVE: Check that Bookshelves class is still importable"""
    try:
        original_path = sys.path[:]
        sys.path.insert(0, '.')
        from openlibrary.core.bookshelves import Bookshelves
        sys.path[:] = original_path
        return True
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_14_solr_opts_original_flags_present():
    """PRESERVE: Check that original SOLR_OPTS flags (-Dsolr.autoSoftCommit.maxTime and -Dsolr.autoCommit.maxTime) are still present"""
    try:
        with open('docker-compose.yml') as f:
            content = f.read()
        has_soft_commit = '-Dsolr.autoSoftCommit.maxTime' in content
        has_hard_commit = '-Dsolr.autoCommit.maxTime' in content
        return {'soft_commit': has_soft_commit, 'hard_commit': has_hard_commit}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_15_filter_book_limit_name_consistency():
    """O04 [A vs B vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P]: Check constant name is exactly 'FILTER_BOOK_LIMIT'"""
    try:
        original_path = sys.path[:]
        sys.path.insert(0, '.')
        import openlibrary.core.bookshelves as bookshelves_module
        sys.path[:] = original_path
        # Check if the exact name exists
        has_exact_name = hasattr(bookshelves_module, 'FILTER_BOOK_LIMIT')
        return has_exact_name
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_16_solr_opts_whitespace_separated():
    """O02 [A vs B vs D vs E vs F vs G vs I vs J vs K vs L vs N vs P]: Check SOLR_OPTS flags are whitespace-separated"""
    try:
        with open('docker-compose.yml') as f:
            dc = yaml.safe_load(f)
        solr_env = dc['services']['solr']['environment']
        solr_opts_value = None
        for env_var in solr_env:
            if isinstance(env_var, str) and env_var.startswith('SOLR_OPTS='):
                solr_opts_value = env_var.split('=', 1)[1]
                break
        if solr_opts_value is None:
            return "NOT_FOUND"
        # Check if flags are separated by spaces (not commas or other separators)
        flags = solr_opts_value.split()
        # All flags should start with -D
        valid_flags = all(flag.startswith('-D') for flag in flags if flag.strip())
        return valid_flags
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_17_filter_book_limit_value_literal():
    """O03 [A vs B vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P]: Check FILTER_BOOK_LIMIT uses 30_000 literal (not 30000)"""
    try:
        original_path = sys.path[:]
        sys.path.insert(0, '.')
        import openlibrary.core.bookshelves as bookshelves_module
        # Get the source code representation by checking how it's defined
        # Since we can't easily get the source, check the actual value and type
        val = bookshelves_module.FILTER_BOOK_LIMIT
        # The literal form 30_000 evaluates to the same int as 30000
        # So we check if it's exactly 30000
        return val == 30000
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_18_solr_opts_environment_variable_syntax():
    """O01 [D vs E vs J vs K]: Check SOLR_OPTS uses YAML mapping syntax vs list item syntax"""
    try:
        with open('docker-compose.yml') as f:
            content = f.read()
        # Look for different syntax patterns
        has_mapping_syntax = 'SOLR_OPTS:' in content and not 'SOLR_OPTS=' in content.split('\n')[0]
        has_list_syntax = '- SOLR_OPTS=' in content
        has_pipe_syntax = '|-' in content and 'SOLR_OPTS' in content
        return {
            'mapping_syntax': has_mapping_syntax,
            'list_syntax': has_list_syntax,
            'pipe_syntax': has_pipe_syntax
        }
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_19_filter_book_limit_import_style():
    """O03 [A vs B vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P]: Check multiple import styles work"""
    try:
        original_path = sys.path[:]
        sys.path.insert(0, '.')
        # Test direct import
        from openlibrary.core.bookshelves import FILTER_BOOK_LIMIT as direct
        # Test module import
        import openlibrary.core.bookshelves as bs
        module_val = bs.FILTER_BOOK_LIMIT
        sys.path[:] = original_path
        return {'direct': direct, 'module': module_val, 'equal': direct == module_val}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_20_solr_boolean_clauses_minimum_requirement():
    """O01: Check that SOLR_OPTS booleanClauses value is >= FILTER_BOOK_LIMIT (30000)"""
    try:
        # Get FILTER_BOOK_LIMIT first
        original_path = sys.path[:]
        sys.path.insert(0, '.')
        from openlibrary.core.bookshelves import FILTER_BOOK_LIMIT
        filter_limit = FILTER_BOOK_LIMIT
        sys.path[:] = original_path
        
        # Get SOLR_OPTS booleanClauses value
        with open('docker-compose.yml') as f:
            dc = yaml.safe_load(f)
        solr_env = dc['services']['solr']['environment']
        solr_opts_value = None
        for env_var in solr_env:
            if isinstance(env_var, str) and env_var.startswith('SOLR_OPTS='):
                solr_opts_value = env_var.split('=', 1)[1]
                break
        if solr_opts_value is None:
            return "SOLR_OPTS_NOT_FOUND"
        
        # Extract booleanClauses value
        import re
        match = re.search(r'-Dsolr\.max\.booleanClauses=(\d+)', solr_opts_value)
        if match:
            solr_limit = int(match.group(1))
            return {'filter_limit': filter_limit, 'solr_limit': solr_limit, 'sufficient': solr_limit >= filter_limit}
        else:
            return "BOOLEANCLAUSES_NOT_FOUND"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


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
