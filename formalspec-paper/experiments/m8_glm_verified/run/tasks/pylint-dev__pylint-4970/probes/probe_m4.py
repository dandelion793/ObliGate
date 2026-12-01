"""Behaviour probes for the min-similarity-lines=0 change request."""

import sys
from io import StringIO
import tempfile
import os


def probe_01_zero_iter_sims_count():
    """O03: _iter_sims produces no results when min_lines is 0"""
    from pylint.checkers.similar import Similar

    sim = Similar(min_lines=0)
    code = "def foo():\n    x = 1\n    y = 2\n    return x + y\n"
    sim.append_stream("file1.py", StringIO(code))
    sim.append_stream("file2.py", StringIO(code))

    results = list(sim._iter_sims())
    return len(results)


def probe_02_zero_compute_sims_count():
    """O03: _compute_sims produces no results when min_lines is 0"""
    from pylint.checkers.similar import Similar

    sim = Similar(min_lines=0)
    code = "def foo():\n    x = 1\n    y = 2\n    return x + y\n"
    sim.append_stream("file1.py", StringIO(code))
    sim.append_stream("file2.py", StringIO(code))

    results = sim._compute_sims()
    return len(results)


def probe_03_zero_run_output():
    """O04: run produces no similarity output when min_lines is 0"""
    from pylint.checkers.similar import Similar

    sim = Similar(min_lines=0)
    code = "def foo():\n    x = 1\n    y = 2\n    return x + y\n"
    sim.append_stream("file1.py", StringIO(code))
    sim.append_stream("file2.py", StringIO(code))

    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    try:
        sim.run()
    finally:
        sys.stdout = old_stdout

    return captured.getvalue().strip()


def probe_04_zero_no_files_iter_sims():
    """O03: _iter_sims with min_lines=0 and no files produces no results"""
    from pylint.checkers.similar import Similar

    sim = Similar(min_lines=0)
    results = list(sim._iter_sims())
    return len(results)


def probe_05_zero_single_file_iter_sims():
    """O03: _iter_sims with min_lines=0 and a single file produces no results"""
    from pylint.checkers.similar import Similar

    sim = Similar(min_lines=0)
    code = "def foo():\n    x = 1\n    y = 2\n    return x + y\n"
    sim.append_stream("file1.py", StringIO(code))

    results = list(sim._iter_sims())
    return len(results)


def probe_06_zero_find_common_count():
    """O03: _find_common produces no results when min_lines is 0"""
    from pylint.checkers.similar import Similar

    sim = Similar(min_lines=0)
    code = "def foo():\n    x = 1\n    y = 2\n    return x + y\n"
    sim.append_stream("file1.py", StringIO(code))
    sim.append_stream("file2.py", StringIO(code))

    if len(sim.linesets) >= 2:
        results = list(sim._find_common(sim.linesets[0], sim.linesets[1]))
        return len(results)
    return -1


def probe_07_zero_large_duplicate_iter_sims():
    """O03: _iter_sims with min_lines=0 and large duplicate code produces no results"""
    from pylint.checkers.similar import Similar

    sim = Similar(min_lines=0)
    lines = [f"    var_{i} = {i}" for i in range(30)]
    code = "\n".join(lines) + "\n"
    sim.append_stream("file1.py", StringIO(code))
    sim.append_stream("file2.py", StringIO(code))

    results = list(sim._iter_sims())
    return len(results)


def probe_08_checker_zero_r0801_count():
    """O01: SimilarChecker with min_lines=0 reports no R0801 messages"""
    from pylint.lint import PyLinter
    from pylint.checkers.similar import SimilarChecker

    dup_code = "def foo():\n    x = 1\n    y = 2\n    z = 3\n    return x + y + z\n"

    fd1, file1 = tempfile.mkstemp(suffix=".py")
    fd2, file2 = tempfile.mkstemp(suffix=".py")

    try:
        with open(file1, "w") as f:
            f.write(dup_code)
        with open(file2, "w") as f:
            f.write(dup_code)

        linter = PyLinter()
        linter.register_checker(SimilarChecker(linter))
        linter.set_option("min-similarity-lines", 0)
        linter.check([file1, file2])

        r0801_count = sum(
            1 for msg in linter.reporter.messages if msg.msgid == "R0801"
        )
        return r0801_count
    finally:
        os.close(fd1)
        os.unlink(file1)
        os.close(fd2)
        os.unlink(file2)


def probe_09_checker_zero_stats():
    """O02: SimilarChecker close with min_lines=0 results in zero duplicated lines stats"""
    from pylint.lint import PyLinter
    from pylint.checkers.similar import SimilarChecker

    dup_code = "def foo():\n    x = 1\n    y = 2\n    z = 3\n    return x + y + z\n"

    fd1, file1 = tempfile.mkstemp(suffix=".py")
    fd2, file2 = tempfile.mkstemp(suffix=".py")

    try:
        with open(file1, "w") as f:
            f.write(dup_code)
        with open(file2, "w") as f:
            f.write(dup_code)

        linter = PyLinter()
        linter.register_checker(SimilarChecker(linter))
        linter.set_option("min-similarity-lines", 0)
        linter.check([file1, file2])

        stats = linter.stats
        return {
            "nb_duplicated_lines": stats.get("nb_duplicated_lines", -1),
            "percent_duplicated_lines": stats.get("percent_duplicated_lines", -1),
        }
    finally:
        os.close(fd1)
        os.unlink(file1)
        os.close(fd2)
        os.unlink(file2)


def probe_10_run_zero_output():
    """O06: Run function with --duplicates 0 produces no similarity output"""
    from pylint.checkers.similar import Run

    dup_code = "def foo():\n    x = 1\n    y = 2\n    z = 3\n    return x + y + z\n"

    fd1, file1 = tempfile.mkstemp(suffix=".py")
    fd2, file2 = tempfile.mkstemp(suffix=".py")

    try:
        with open(file1, "w") as f:
            f.write(dup_code)
        with open(file2, "w") as f:
            f.write(dup_code)

        old_argv = sys.argv
        old_stdout = sys.stdout
        sys.argv = ["symilar", "--duplicates", "0", file1, file2]
        captured = StringIO()
        sys.stdout = captured
        try:
            Run()
        finally:
            sys.stdout = old_stdout
            sys.argv = old_argv

        return captured.getvalue().strip()
    finally:
        os.close(fd1)
        os.unlink(file1)
        os.close(fd2)
        os.unlink(file2)


def probe_11_default_iter_sims_count():
    """PRESERVE: _iter_sims produces results when min_lines is 4 and duplicate code exists"""
    from pylint.checkers.similar import Similar

    sim = Similar(min_lines=4)
    code = "def foo():\n    x = 1\n    y = 2\n    z = 3\n    return x + y + z\n"
    sim.append_stream("file1.py", StringIO(code))
    sim.append_stream("file2.py", StringIO(code))

    results = list(sim._iter_sims())
    return len(results)


def probe_12_default_run_has_output():
    """PRESERVE: run produces output when min_lines is 4 and duplicate code exists"""
    from pylint.checkers.similar import Similar

    sim = Similar(min_lines=4)
    code = "def foo():\n    x = 1\n    y = 2\n    z = 3\n    return x + y + z\n"
    sim.append_stream("file1.py", StringIO(code))
    sim.append_stream("file2.py", StringIO(code))

    old_stdout = sys.stdout
    captured = StringIO()
    sys.stdout = captured
    try:
        sim.run()
    finally:
        sys.stdout = old_stdout

    output = captured.getvalue().strip()
    return len(output) > 0


def probe_13_no_duplicates_default():
    """PRESERVE: Similar with min_lines=4 and different files produces no results"""
    from pylint.checkers.similar import Similar

    sim = Similar(min_lines=4)
    code1 = "def foo():\n    x = 1\n    y = 2\n    z = 3\n    return x + y + z\n"
    code2 = "def bar():\n    a = 10\n    b = 20\n    c = 30\n    return a * b * c\n"
    sim.append_stream("file1.py", StringIO(code1))
    sim.append_stream("file2.py", StringIO(code2))

    results = list(sim._iter_sims())
    return len(results)


def probe_14_min_lines_2_detects():
    """PRESERVE: Similar with min_lines=2 detects two-line duplicates"""
    from pylint.checkers.similar import Similar

    sim = Similar(min_lines=2)
    code = "x = 1\ny = 2\n"
    sim.append_stream("file1.py", StringIO(code))
    sim.append_stream("file2.py", StringIO(code))

    results = list(sim._iter_sims())
    return len(results)


def probe_15_checker_default_r0801_count():
    """PRESERVE: SimilarChecker with default min_lines reports R0801 for duplicate code"""
    from pylint.lint import PyLinter
    from pylint.checkers.similar import SimilarChecker

    dup_code = "def foo():\n    x = 1\n    y = 2\n    z = 3\n    return x + y + z\n"

    fd1, file1 = tempfile.mkstemp(suffix=".py")
    fd2, file2 = tempfile.mkstemp(suffix=".py")

    try:
        with open(file1, "w") as f:
            f.write(dup_code)
        with open(file2, "w") as f:
            f.write(dup_code)

        linter = PyLinter()
        linter.register_checker(SimilarChecker(linter))
        linter.check([file1, file2])

        r0801_count = sum(
            1 for msg in linter.reporter.messages if msg.msgid == "R0801"
        )
        return r0801_count
    finally:
        os.close(fd1)
        os.unlink(file1)
        os.close(fd2)
        os.unlink(file2)


def probe_16_run_default_has_output():
    """PRESERVE: Run function with default --duplicates produces output for duplicate code"""
    from pylint.checkers.similar import Run

    dup_code = "def foo():\n    x = 1\n    y = 2\n    z = 3\n    return x + y + z\n"

    fd1, file1 = tempfile.mkstemp(suffix=".py")
    fd2, file2 = tempfile.mkstemp(suffix=".py")

    try:
        with open(file1, "w") as f:
            f.write(dup_code)
        with open(file2, "w") as f:
            f.write(dup_code)

        old_argv = sys.argv
        old_stdout = sys.stdout
        sys.argv = ["symilar", file1, file2]
        captured = StringIO()
        sys.stdout = captured
        try:
            Run()
        finally:
            sys.stdout = old_stdout
            sys.argv = old_argv

        output = captured.getvalue().strip()
        return len(output) > 0
    finally:
        os.close(fd1)
        os.unlink(file1)
        os.close(fd2)
        os.unlink(file2)


def probe_17_zero_iter_sims_commonality_details():
    """O03: _iter_sims yields no Commonality objects when min_lines is 0"""
    from pylint.checkers.similar import Similar

    sim = Similar(min_lines=0)
    code = "def foo():\n    x = 1\n    y = 2\n    z = 3\n    w = 4\n    return x+y+z+w\n"
    sim.append_stream("file1.py", StringIO(code))
    sim.append_stream("file2.py", StringIO(code))

    results = list(sim._iter_sims())
    if not results:
        return {"count": 0, "has_commonality": False}
    first = results[0]
    return {
        "count": len(results),
        "has_commonality": True,
        "cmn_lines_nb": first.cmn_lines_nb if hasattr(first, "cmn_lines_nb") else None,
    }


def probe_18_zero_compute_sims_structure():
    """O03: _compute_sims returns empty list when min_lines is 0"""
    from pylint.checkers.similar import Similar

    sim = Similar(min_lines=0)
    code = "def foo():\n    x = 1\n    y = 2\n    z = 3\n    return x + y + z\n"
    sim.append_stream("file1.py", StringIO(code))
    sim.append_stream("file2.py", StringIO(code))

    results = sim._compute_sims()
    if not results:
        return {"count": 0, "type": type(results).__name__}
    return {
        "count": len(results),
        "type": type(results).__name__,
        "first_entry_len": len(results[0]) if results else None,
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
