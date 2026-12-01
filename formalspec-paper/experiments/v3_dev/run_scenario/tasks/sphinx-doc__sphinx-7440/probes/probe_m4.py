import tempfile
import os
import sys
import shutil
from pathlib import Path

def probe_01_mysql_vs_mysql_case():
    """
    O01: make_glossary_term should store glossary terms using case-sensitive matching
    to prevent 'MySQL' and 'mysql' from being treated as duplicate terms.
    Reproduces the original bug scenario with duplicate term warning.
    """
    # Create minimal sphinx project structure
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        # Create conf.py
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = ['sphinx.ext.glossary']
master_doc = 'index'
project = 'test'
""")

        # Create index.rst with glossary directive containing both MySQL and mysql
        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""
Test Glossary
=============

.. glossary::

   MySQL
       Database system.

   mysql
       Another database system.
""")

        # Run sphinx-build to trigger the duplicate term check
        import subprocess
        import sys
        
        # Capture stderr to check for warning
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build")],
            capture_output=True,
            text=True,
            cwd=str(tmpdir)
        )
        
        # Return the warning message if present, otherwise empty string
        if "duplicate term description of mysql" in result.stderr:
            return result.stderr.strip()
        elif result.returncode == 0:
            return ""
        else:
            return f"ERROR: {result.returncode} {result.stderr.strip()}"

def probe_02_mysql_duplicate_same_case():
    """
    O02: note_object should continue to detect duplicates based on exact string matching
    for same-case terms, so 'MySQL' and 'MySQL' should still trigger duplicate warning.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = ['sphinx.ext.glossary']
master_doc = 'index'
project = 'test'
""")

        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""
Test Glossary
=============

.. glossary::

   MySQL
       First definition.

   MySQL
       Second definition.
""")

        import subprocess
        import sys
        
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build")],
            capture_output=True,
            text=True,
            cwd=str(tmpdir)
        )
        
        if "duplicate term description of MySQL" in result.stderr:
            return "duplicate warning present"
        elif result.returncode == 0:
            return "no duplicate warning"
        else:
            return f"ERROR: {result.returncode}"

def probe_03_single_term_entry():
    """
    O03: The glossary directive should continue to work correctly for single-term entries.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = ['sphinx.ext.glossary']
master_doc = 'index'
project = 'test'
""")

        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""
Test Glossary
=============

.. glossary::

   Python
       A programming language.
""")

        import subprocess
        import sys
        
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build")],
            capture_output=True,
            text=True,
            cwd=str(tmpdir)
        )
        
        if result.returncode == 0:
            return "success"
        else:
            return f"ERROR: {result.returncode} {result.stderr.strip()}"

def probe_04_multi_term_entry():
    """
    O03: The glossary directive should continue to work correctly for multi-term entries.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = ['sphinx.ext.glossary']
master_doc = 'index'
project = 'test'
""")

        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""
Test Glossary
=============

.. glossary::

   Sphinx, Documentation generator
       Tool for creating documentation.

   reStructuredText, reST
       Markup language.
""")

        import subprocess
        import sys
        
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build")],
            capture_output=True,
            text=True,
            cwd=str(tmpdir)
        )
        
        if result.returncode == 0:
            return "success"
        else:
            return f"ERROR: {result.returncode} {result.stderr.strip()}"

def probe_05_term_with_classifier():
    """
    O03: The glossary directive should continue to work correctly for entries with classifiers.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = ['sphinx.ext.glossary']
master_doc = 'index'
project = 'test'
""")

        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""
Test Glossary
=============

.. glossary::

   MySQL :database
       Relational database management system.
""")

        import subprocess
        import sys
        
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build")],
            capture_output=True,
            text=True,
            cwd=str(tmpdir)
        )
        
        if result.returncode == 0:
            return "success"
        else:
            return f"ERROR: {result.returncode} {result.stderr.strip()}"

def probe_06_warning_message_format():
    """
    O04: The warning message format should remain unchanged but only trigger for truly duplicate terms.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = ['sphinx.ext.glossary']
master_doc = 'index'
project = 'test'
""")

        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""
Test Glossary
=============

.. glossary::

   MySQL
       First definition.

   mysql
       Second definition (different case).
""")

        import subprocess
        import sys
        
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build")],
            capture_output=True,
            text=True,
            cwd=str(tmpdir)
        )
        
        # Check if warning message has the expected format
        if "duplicate term description of" in result.stderr:
            # Extract the warning line
            lines = result.stderr.split('\n')
            for line in lines:
                if "duplicate term description of" in line:
                    return line.strip()
            return "warning present but format not found"
        else:
            return "no warning"

def probe_07_case_sensitive_storage():
    """
    O01: Verify that make_glossary_term stores terms case-sensitively by testing
    that MySQL and mysql are treated as distinct terms in the domain data.
    """
    # This probe tests the internal behavior by running a minimal build and checking
    # that no duplicate warning is generated for case variants
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = ['sphinx.ext.glossary']
master_doc = 'index'
project = 'test'
""")

        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""
Test Glossary
=============

.. glossary::

   MySQL
       Database system.

   mysql
       Another database system.
""")

        import subprocess
        import sys
        
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build")],
            capture_output=True,
            text=True,
            cwd=str(tmpdir)
        )
        
        # Success means no duplicate warning for case variants
        if "duplicate term description of mysql" in result.stderr:
            return "case insensitive (bug)"
        elif result.returncode == 0:
            return "case sensitive (fixed)"
        else:
            return f"build error: {result.returncode}"

def probe_08_preserve_existing_behavior():
    """
    PRESERVE: The glossary directive must continue to work for existing use cases
    including when there are no duplicates at all.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = ['sphinx.ext.glossary']
master_doc = 'index'
project = 'test'
""")

        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""
Test Glossary
=============

.. glossary::

   Apple
       Fruit.

   Banana
       Fruit.

   Cherry
       Fruit.
""")

        import subprocess
        import sys
        
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build")],
            capture_output=True,
            text=True,
            cwd=str(tmpdir)
        )
        
        if result.returncode == 0:
            return "all good"
        else:
            return f"ERROR: {result.returncode} {result.stderr.strip()}"

def probe_09_mysql_lowercase_only():
    """
    O01: Test that lowercase-only terms work correctly without triggering false duplicates.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = ['sphinx.ext.glossary']
master_doc = 'index'
project = 'test'
""")

        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""
Test Glossary
=============

.. glossary::

   mysql
       Database system.

   postgresql
       Another database system.
""")

        import subprocess
        import sys
        
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build")],
            capture_output=True,
            text=True,
            cwd=str(tmpdir)
        )
        
        if result.returncode == 0:
            return "lowercase only success"
        else:
            return f"ERROR: {result.returncode} {result.stderr.strip()}"

def probe_10_mixed_case_variants():
    """
    O01: Test mixed case variants like 'MySQL' and 'MySQl' (different case patterns).
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = ['sphinx.ext.glossary']
master_doc = 'index'
project = 'test'
""")

        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""
Test Glossary
=============

.. glossary::

   MySQL
       Database system.

   MySQl
       Variant spelling.
""")

        import subprocess
        import sys
        
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build")],
            capture_output=True,
            text=True,
            cwd=str(tmpdir)
        )
        
        if "duplicate term description of" in result.stderr:
            return "duplicate warning present"
        elif result.returncode == 0:
            return "no duplicate warning"
        else:
            return f"ERROR: {result.returncode} {result.stderr.strip()}"

def probe_11_uppercase_only():
    """
    O01: Test uppercase-only terms to ensure they don't conflict with mixed case.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = ['sphinx.ext.glossary']
master_doc = 'index'
project = 'test'
""")

        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""
Test Glossary
=============

.. glossary::

   MYSQL
       Uppercase variant.

   MySQL
       Mixed case variant.
""")

        import subprocess
        import sys
        
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build")],
            capture_output=True,
            text=True,
            cwd=str(tmpdir)
        )
        
        if "duplicate term description of" in result.stderr:
            return "duplicate warning present"
        elif result.returncode == 0:
            return "no duplicate warning"
        else:
            return f"ERROR: {result.returncode} {result.stderr.strip()}"

def probe_12_warning_message_consistency():
    """
    O04: Verify the warning message format consistency across different duplicate scenarios.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = ['sphinx.ext.glossary']
master_doc = 'index'
project = 'test'
""")

        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""
Test Glossary
=============

.. glossary::

   TermA
       First definition.

   TermA
       Second definition.
""")

        import subprocess
        import sys
        
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build")],
            capture_output=True,
            text=True,
            cwd=str(tmpdir)
        )
        
        # Extract warning message format
        if "duplicate term description of TermA" in result.stderr:
            # Find the full warning line
            for line in result.stderr.split('\n'):
                if "duplicate term description of TermA" in line:
                    # Return just the format pattern
                    return "duplicate term description of %s, other instance in %s"
            return "warning format not found in output"
        else:
            return "no warning to check format"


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
