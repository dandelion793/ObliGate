import re
import sys
from pathlib import Path

def probe_01_solr_opts_exists():
    """O01: Check whether SOLR_OPTS environment variable is defined in solr service"""
    try:
        with open("docker-compose.yml") as f:
            content = f.read()
        lines = content.splitlines()
        solr_section_start = False
        for line in lines:
            if "solr:" in line and "services:" in content[:content.find(line)]:
                solr_section_start = True
            if solr_section_start and "environment:" in line:
                # Look for SOLR_OPTS in next lines until next service or indentation ends
                env_lines = []
                for next_line in lines[lines.index(line)+1:]:
                    if next_line.strip() == "" or (next_line.startswith("  ") and not next_line.startswith("    ")) or "services:" in next_line or next_line.strip().endswith(":"):
                        break
                    env_lines.append(next_line.strip())
                for env_line in env_lines:
                    if "SOLR_OPTS=" in env_line or (env_line.startswith("-") and "SOLR_OPTS" in env_line):
                        return True
                return False
        return False
    except FileNotFoundError:
        return False

def probe_02_solr_opts_contains_boolean_clauses_flag():
    """O01: Check whether SOLR_OPTS contains -Dsolr.max.booleanClauses flag"""
    try:
        with open("docker-compose.yml") as f:
            content = f.read()
        # Extract SOLR_OPTS value from docker-compose.yml
        solr_opts_match = re.search(r'SOLR_OPTS\s*=\s*([^\n]+)', content)
        if not solr_opts_match:
            # Try multi-line format: - SOLR_OPTS=...
            solr_env_block = re.search(r'solr:\s*[\s\S]*?environment:\s*([\s\S]*?)(?:\n\s*\w+:|\Z)', content)
            if solr_env_block:
                env_content = solr_env_block.group(1)
                # Find line with SOLR_OPTS
                for line in env_content.splitlines():
                    if "SOLR_OPTS" in line and "=" in line:
                        solr_opts_match = re.search(r'SOLR_OPTS\s*=\s*(.+)', line)
                        if solr_opts_match:
                            break
        if not solr_opts_match:
            return False
        solr_opts_value = solr_opts_match.group(1).strip().strip('"\'')
        # Split on whitespace to get individual JVM flags
        flags = solr_opts_value.split()
        for flag in flags:
            if flag.startswith("-Dsolr.max.booleanClauses="):
                return True
        return False
    except FileNotFoundError:
        return False

def probe_03_filter_book_limit_constant_exists():
    """O03: Check whether FILTER_BOOK_LIMIT constant exists in openlibrary/core/bookshelves.py"""
    try:
        with open("openlibrary/core/bookshelves.py") as f:
            content = f.read()
        # Look for FILTER_BOOK_LIMIT = <number> pattern
        match = re.search(r'FILTER_BOOK_LIMIT\s*=\s*(\d+|_\d+|\d+_\d+)', content)
        return bool(match)
    except FileNotFoundError:
        return False

def probe_04_filter_book_limit_value():
    """O03: Get the numeric value of FILTER_BOOK_LIMIT constant"""
    try:
        with open("openlibrary/core/bookshelves.py") as f:
            content = f.read()
        # Look for FILTER_BOOK_LIMIT = <number> pattern, handle underscores
        match = re.search(r'FILTER_BOOK_LIMIT\s*=\s*(\d+(_\d+)*)', content)
        if not match:
            return None
        val_str = match.group(1).replace('_', '')
        return int(val_str)
    except (FileNotFoundError, ValueError):
        return None

def probe_05_solr_boolean_clauses_value():
    """O01: Get the numeric value of -Dsolr.max.booleanClauses from SOLR_OPTS"""
    try:
        with open("docker-compose.yml") as f:
            content = f.read()
        # Extract SOLR_OPTS value
        solr_opts_match = re.search(r'SOLR_OPTS\s*=\s*([^\n]+)', content)
        if not solr_opts_match:
            # Try multi-line format
            solr_env_block = re.search(r'solr:\s*[\s\S]*?environment:\s*([\s\S]*?)(?:\n\s*\w+:|\Z)', content)
            if solr_env_block:
                env_content = solr_env_block.group(1)
                for line in env_content.splitlines():
                    if "SOLR_OPTS" in line and "=" in line:
                        solr_opts_match = re.search(r'SOLR_OPTS\s*=\s*(.+)', line)
                        if solr_opts_match:
                            break
        if not solr_opts_match:
            return None
        solr_opts_value = solr_opts_match.group(1).strip().strip('"\'')
        # Split on whitespace to get individual JVM flags
        flags = solr_opts_value.split()
        for flag in flags:
            if flag.startswith("-Dsolr.max.booleanClauses="):
                try:
                    return int(flag.split("=", 1)[1])
                except ValueError:
                    return None
        return None
    except FileNotFoundError:
        return None

def probe_06_solr_opts_whitespace_separated():
    """O02: Check whether SOLR_OPTS flags are whitespace-separated"""
    try:
        with open("docker-compose.yml") as f:
            content = f.read()
        solr_opts_match = re.search(r'SOLR_OPTS\s*=\s*([^\n]+)', content)
        if not solr_opts_match:
            # Try multi-line format
            solr_env_block = re.search(r'solr:\s*[\s\S]*?environment:\s*([\s\S]*?)(?:\n\s*\w+:|\Z)', content)
            if solr_env_block:
                env_content = solr_env_block.group(1)
                for line in env_content.splitlines():
                    if "SOLR_OPTS" in line and "=" in line:
                        solr_opts_match = re.search(r'SOLR_OPTS\s*=\s*(.+)', line)
                        if solr_opts_match:
                            break
        if not solr_opts_match:
            return False
        solr_opts_value = solr_opts_match.group(1).strip().strip('"\'')
        # Check if it contains non-whitespace separators like commas or semicolons
        if ',' in solr_opts_value or ';' in solr_opts_value:
            return False
        # Should be parseable by splitting on whitespace
        flags = solr_opts_value.split()
        return len(flags) > 0
    except FileNotFoundError:
        return False

def probe_07_filter_book_limit_importable():
    """O04: Check whether FILTER_BOOK_LIMIT can be imported from openlibrary.core.bookshelves"""
    try:
        # Attempt import inside function to avoid early failure
        import openlibrary.core.bookshelves
        return hasattr(openlibrary.core.bookshelves, 'FILTER_BOOK_LIMIT')
    except (ImportError, ModuleNotFoundError):
        return False

def probe_08_filter_book_limit_type():
    """O03: Check whether FILTER_BOOK_LIMIT is an integer"""
    try:
        import openlibrary.core.bookshelves
        val = getattr(openlibrary.core.bookshelves, 'FILTER_BOOK_LIMIT', None)
        return isinstance(val, int)
    except (ImportError, ModuleNotFoundError):
        return False

def probe_09_solr_boolean_clauses_ge_filter_limit():
    """O01: Check whether Solr's booleanClauses value >= FILTER_BOOK_LIMIT"""
    solr_val = probe_05_solr_boolean_clauses_value()
    filter_val = probe_04_filter_book_limit_value()
    if solr_val is None or filter_val is None:
        return None
    return solr_val >= filter_val

def probe_10_solr_opts_multiline_parsing():
    """O02: Check whether SOLR_OPTS with newlines still yields correct flags when split"""
    try:
        with open("docker-compose.yml") as f:
            content = f.read()
        # Look for multiline SOLR_OPTS (e.g., across multiple lines with proper indentation)
        solr_env_block = re.search(r'solr:\s*[\s\S]*?environment:\s*([\s\S]*?)(?:\n\s*\w+:|\Z)', content)
        if not solr_env_block:
            return True  # Not multiline, so trivially passes
        env_content = solr_env_block.group(1)
        # Find SOLR_OPTS definition
        solr_opts_lines = []
        for line in env_content.splitlines():
            stripped = line.strip()
            if stripped.startswith("- SOLR_OPTS="):
                solr_opts_lines.append(stripped.split("=", 1)[1].strip().strip('"\''))
                break
            elif "SOLR_OPTS=" in stripped:
                solr_opts_lines.append(stripped.split("SOLR_OPTS=", 1)[1].strip().strip('"\''))
                break
        if not solr_opts_lines:
            return True
        # Simulate splitting on whitespace
        flags = solr_opts_lines[0].split()
        # Check if any flag looks like a valid JVM flag
        has_jvm_flag = any(flag.startswith("-D") for flag in flags)
        return has_jvm_flag
    except FileNotFoundError:
        return True

def probe_11_filter_book_limit_name_consistency():
    """O04: Check whether constant is named exactly 'FILTER_BOOK_LIMIT'"""
    try:
        with open("openlibrary/core/bookshelves.py") as f:
            content = f.read()
        # Look for exact assignment to FILTER_BOOK_LIMIT
        lines = content.splitlines()
        for line in lines:
            if re.match(r'^\s*FILTER_BOOK_LIMIT\s*=', line):
                return True
        return False
    except FileNotFoundError:
        return False

def probe_12_solr_service_defined():
    """PRESERVE: Check whether solr service is defined in docker-compose.yml"""
    try:
        with open("docker-compose.yml") as f:
            content = f.read()
        return "solr:" in content and "services:" in content[:content.find("solr:")]
    except FileNotFoundError:
        return False

def probe_13_web_service_defined():
    """PRESERVE: Check whether web service is defined in docker-compose.yml"""
    try:
        with open("docker-compose.yml") as f:
            content = f.read()
        return "web:" in content and "services:" in content[:content.find("web:")]
    except FileNotFoundError:
        return False

def probe_14_bookshelves_class_exists():
    """PRESERVE: Check whether Bookshelves class exists in openlibrary/core/bookshelves.py"""
    try:
        with open("openlibrary/core/bookshelves.py") as f:
            content = f.read()
        return "class Bookshelves" in content
    except FileNotFoundError:
        return False

def probe_15_bookshelves_module_importable():
    """PRESERVE: Check whether openlibrary.core.bookshelves module can be imported"""
    try:
        import openlibrary.core.bookshelves
        return True
    except (ImportError, ModuleNotFoundError):
        return False

def probe_16_solr_opts_original_flags_present():
    """PRESERVE: Check whether original Solr flags (-Dsolr.autoSoftCommit.maxTime etc.) are still present"""
    try:
        with open("docker-compose.yml") as f:
            content = f.read()
        # Check for original flags that should remain
        return ("-Dsolr.autoSoftCommit.maxTime" in content and 
                "-Dsolr.autoCommit.maxTime" in content)
    except FileNotFoundError:
        return False

def probe_17_filter_book_limit_not_in_other_modules():
    """PRESERVE: Check whether FILTER_BOOK_LIMIT is not defined in other core modules (to avoid duplication)"""
    try:
        # Check a few other likely modules
        other_modules = [
            "openlibrary/core/db.py",
            "openlibrary/core/schema.py",
            "openlibrary/core/lending.py"
        ]
        for mod_path in other_modules:
            if Path(mod_path).exists():
                with open(mod_path) as f:
                    if "FILTER_BOOK_LIMIT" in f.read():
                        return False
        return True
    except Exception:
        return True

def probe_18_solr_image_version_unchanged():
    """PRESERVE: Check whether solr image version remains unchanged"""
    try:
        with open("docker-compose.yml") as f:
            content = f.read()
        solr_image_match = re.search(r'solr:\s*[\s\S]*?image:\s*([^\n]+)', content)
        if not solr_image_match:
            return False
        image = solr_image_match.group(1).strip().strip('"\'')
        return image == "solr:8.10.1"
    except FileNotFoundError:
        return False

def probe_19_solr_expose_port_unchanged():
    """PRESERVE: Check whether solr expose port remains 8983"""
    try:
        with open("docker-compose.yml") as f:
            content = f.read()
        solr_expose_match = re.search(r'solr:\s*[\s\S]*?expose:\s*[\s\S]*?-?\s*(\d+)', content)
        if not solr_expose_match:
            return False
        port = solr_expose_match.group(1)
        return port == "8983"
    except FileNotFoundError:
        return False

def probe_20_bookshelves_py_syntax_valid():
    """PRESERVE: Check whether openlibrary/core/bookshelves.py has valid Python syntax"""
    try:
        with open("openlibrary/core/bookshelves.py") as f:
            content = f.read()
        compile(content, "bookshelves.py", "exec")
        return True
    except (SyntaxError, FileNotFoundError):
        return False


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
