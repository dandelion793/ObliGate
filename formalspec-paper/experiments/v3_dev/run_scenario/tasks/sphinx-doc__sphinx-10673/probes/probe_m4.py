import tempfile
import os
import shutil
from pathlib import Path

def probe_01_genindex_warning_suppressed():
    """O01: resolve method should not emit warning 'toctree contains reference to nonexisting document %r' when ref is 'genindex' and html_use_index is enabled"""
    # Create minimal Sphinx project with toctree referencing genindex
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        # Create conf.py
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = []
html_use_index = True
master_doc = 'index'
""")
        
        # Create index.rst with toctree containing genindex
        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""\
Welcome to test docs
====================

.. toctree::
   :maxdepth: 1
   :caption: Indices and tables

   genindex
""")
        
        # Create genindex.rst (though it shouldn't be needed for the fix)
        genindex_rst = tmpdir / "genindex.rst"
        genindex_rst.write_text("Genindex\n========\n\n.. genindex::")
        
        # Run sphinx-build and capture warnings
        import subprocess
        import sys
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build/html")],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        # Check that no warning about genindex is present
        # The probe observes - returns the stderr output which contains warnings
        return result.stderr


def probe_02_modindex_warning_suppressed():
    """O01: resolve method should not emit warning 'toctree contains reference to nonexisting document %r' when ref is 'modindex' and html_use_modindex is enabled"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = []
html_use_modindex = True
master_doc = 'index'
""")
        
        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""\
Welcome to test docs
====================

.. toctree::
   :maxdepth: 1
   :caption: Indices and tables

   modindex
""")
        
        modindex_rst = tmpdir / "modindex.rst"
        modindex_rst.write_text("Modindex\n========\n\n.. modindex::")
        
        import subprocess
        import sys
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build/html")],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        return result.stderr


def probe_03_search_warning_suppressed():
    """O01: resolve method should not emit warning 'toctree contains reference to nonexisting document %r' when ref is 'search' and html_search is enabled"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = []
html_search = True
master_doc = 'index'
""")
        
        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""\
Welcome to test docs
====================

.. toctree::
   :maxdepth: 1
   :caption: Indices and tables

   search
""")
        
        search_rst = tmpdir / "search.rst"
        search_rst.write_text("Search\n======\n\n.. search::")
        
        import subprocess
        import sys
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build/html")],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        return result.stderr


def probe_04_genindex_in_toc_when_enabled():
    """O02: resolve method should include 'genindex' in the TOC tree when referenced and html_use_index is enabled"""
    # This probe checks that genindex appears in the generated TOC structure
    # We'll run a build and check if the generated HTML contains genindex in navigation
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = []
html_use_index = True
master_doc = 'index'
""")
        
        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""\
Welcome to test docs
====================

.. toctree::
   :maxdepth: 1
   :caption: Indices and tables

   genindex
""")
        
        genindex_rst = tmpdir / "genindex.rst"
        genindex_rst.write_text("Genindex\n========\n\n.. genindex::")
        
        import subprocess
        import sys
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build/html")],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        # Check if build succeeded (no critical errors) and genindex was processed
        # The probe observes the stderr - if there's no warning about genindex, it's included
        return result.stderr


def probe_05_modindex_in_toc_when_enabled():
    """O02: resolve method should include 'modindex' in the TOC tree when referenced and html_use_modindex is enabled"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = []
html_use_modindex = True
master_doc = 'index'
""")
        
        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""\
Welcome to test docs
====================

.. toctree::
   :maxdepth: 1
   :caption: Indices and tables

   modindex
""")
        
        modindex_rst = tmpdir / "modindex.rst"
        modindex_rst.write_text("Modindex\n========\n\n.. modindex::")
        
        import subprocess
        import sys
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build/html")],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        return result.stderr


def probe_06_search_in_toc_when_enabled():
    """O02: resolve method should include 'search' in the TOC tree when referenced and html_search is enabled"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = []
html_search = True
master_doc = 'index'
""")
        
        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""\
Welcome to test docs
====================

.. toctree::
   :maxdepth: 1
   :caption: Indices and tables

   search
""")
        
        search_rst = tmpdir / "search.rst"
        search_rst.write_text("Search\n======\n\n.. search::")
        
        import subprocess
        import sys
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build/html")],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        return result.stderr


def probe_07_nonexistent_doc_still_warns():
    """O03: resolve method should preserve existing behavior for all other document references (non-special documents must still trigger the warning if they don't exist)"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = []
html_use_index = True
master_doc = 'index'
""")
        
        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""\
Welcome to test docs
====================

.. toctree::
   :maxdepth: 1
   :caption: Indices and tables

   nonexistent
""")
        
        import subprocess
        import sys
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build/html")],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        # Should contain warning about nonexistent document
        return result.stderr


def probe_08_all_three_special_docs_together():
    """O04: The special documents 'genindex', 'modindex', and 'search' should be treated as valid document references in toctree directives when the corresponding builder features are enabled"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = []
html_use_index = True
html_use_modindex = True
html_search = True
master_doc = 'index'
""")
        
        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""\
Welcome to test docs
====================

.. toctree::
   :maxdepth: 1
   :caption: Indices and tables

   genindex
   modindex
   search
""")
        
        genindex_rst = tmpdir / "genindex.rst"
        genindex_rst.write_text("Genindex\n========\n\n.. genindex::")
        
        modindex_rst = tmpdir / "modindex.rst"
        modindex_rst.write_text("Modindex\n========\n\n.. modindex::")
        
        search_rst = tmpdir / "search.rst"
        search_rst.write_text("Search\n======\n\n.. search::")
        
        import subprocess
        import sys
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build/html")],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        return result.stderr


def probe_09_backward_compatibility_existing_works():
    """PRESERVE: The toctree processing should maintain backward compatibility - existing toctree directives that work correctly must continue to work without changes"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = []
master_doc = 'index'
""")
        
        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""\
Welcome to test docs
====================

.. toctree::
   :maxdepth: 1

   intro
""")
        
        intro_rst = tmpdir / "intro.rst"
        intro_rst.write_text("Introduction\n============\n\nThis is the introduction.")
        
        import subprocess
        import sys
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build/html")],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        # Should succeed without warnings about intro since it exists
        return result.stderr


def probe_10_genindex_disabled_still_warns():
    """O04: 'genindex' should still warn when html_use_index is False"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = []
html_use_index = False
master_doc = 'index'
""")
        
        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""\
Welcome to test docs
====================

.. toctree::
   :maxdepth: 1
   :caption: Indices and tables

   genindex
""")
        
        import subprocess
        import sys
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build/html")],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        return result.stderr


def probe_11_modindex_disabled_still_warns():
    """O04: 'modindex' should still warn when html_use_modindex is False"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = []
html_use_modindex = False
master_doc = 'index'
""")
        
        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""\
Welcome to test docs
====================

.. toctree::
   :maxdepth: 1
   :caption: Indices and tables

   modindex
""")
        
        import subprocess
        import sys
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build/html")],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        return result.stderr


def probe_12_search_disabled_still_warns():
    """O04: 'search' should still warn when html_search is False"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        conf_py = tmpdir / "conf.py"
        conf_py.write_text("""
extensions = []
html_search = False
master_doc = 'index'
""")
        
        index_rst = tmpdir / "index.rst"
        index_rst.write_text("""\
Welcome to test docs
====================

.. toctree::
   :maxdepth: 1
   :caption: Indices and tables

   search
""")
        
        import subprocess
        import sys
        result = subprocess.run(
            [sys.executable, "-m", "sphinx", "-b", "html", str(tmpdir), str(tmpdir / "_build/html")],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        return result.stderr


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
