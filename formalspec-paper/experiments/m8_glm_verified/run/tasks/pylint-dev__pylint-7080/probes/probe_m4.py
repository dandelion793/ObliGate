import os
import re
import tempfile
import shutil


def probe_01_is_ignored_file_dir_path():
    """O01: _is_ignored_file with ignore-paths regex against a directory path that is an ancestor of matching files."""
    from pylint.lint.expand_modules import _is_ignored_file

    pattern = re.compile(r"^src/gen/.*$")
    # Before fix: False — pattern matches "src/gen/something", not "src/gen" itself
    # After fix: True — directory is ancestor of paths that would match the pattern
    return _is_ignored_file("src/gen", [], [], [pattern])


def probe_02_is_ignored_file_file_path():
    """O01: _is_ignored_file with ignore-paths regex against a file path under the ignored directory."""
    from pylint.lint.expand_modules import _is_ignored_file

    pattern = re.compile(r"^src/gen/.*$")
    return _is_ignored_file("src/gen/about.py", [], [], [pattern])


def probe_03_is_ignored_file_dir_trailing_sep():
    """O01: _is_ignored_file with ignore-paths regex against directory path ending with separator."""
    from pylint.lint.expand_modules import _is_ignored_file

    pattern = re.compile(r"^src/gen/.*$")
    return _is_ignored_file("src/gen/", [], [], [pattern])


def probe_04_is_ignored_file_parent_not_fully_covered():
    """O01: _is_ignored_file with ignore-paths regex against a parent dir that is NOT fully covered by the pattern."""
    from pylint.lint.expand_modules import _is_ignored_file

    pattern = re.compile(r"^src/gen/.*$")
    # "src" is a parent of "src/gen" but not all files under "src" match
    return _is_ignored_file("src", [], [], [pattern])


def probe_05_is_ignored_file_multiple_path_patterns():
    """O01: _is_ignored_file with multiple ignore-paths patterns against several directories."""
    from pylint.lint.expand_modules import _is_ignored_file

    p1 = re.compile(r"^src/gen/.*$")
    p2 = re.compile(r"^src/vendor/.*$")
    return {
        "gen_dir": _is_ignored_file("src/gen", [], [], [p1, p2]),
        "vendor_dir": _is_ignored_file("src/vendor", [], [], [p1, p2]),
        "utils_dir": _is_ignored_file("src/utils", [], [], [p1, p2]),
    }


def probe_06_is_ignored_file_deeply_nested_dir():
    """O01: _is_ignored_file with deeply nested directory path matching ignore-paths."""
    from pylint.lint.expand_modules import _is_ignored_file

    pattern = re.compile(r"^src/gen/sub/.*$")
    return {
        "sub_dir": _is_ignored_file("src/gen/sub", [], [], [pattern]),
        "gen_dir": _is_ignored_file("src/gen", [], [], [pattern]),
        "file_in_sub": _is_ignored_file("src/gen/sub/deep.py", [], [], [pattern]),
    }


def probe_07_discover_files_skip_ignored_dir():
    """O02/O03: _discover_files skips directories whose paths match ignore-paths patterns."""
    from pylint.lint.pylinter import _discover_files

    tmpdir = tempfile.mkdtemp()
    try:
        os.makedirs(os.path.join(tmpdir, "src", "gen"))
        os.makedirs(os.path.join(tmpdir, "src", "utils"))
        for path, content in [
            (os.path.join(tmpdir, "src", "main.py"), "x = 1\n"),
            (os.path.join(tmpdir, "src", "gen", "about.py"), "y = 2\n"),
            (os.path.join(tmpdir, "src", "utils", "helper.py"), "z = 3\n"),
        ]:
            with open(path, "w") as f:
                f.write(content)

        gen_path = os.path.join(tmpdir, "src", "gen")
        pattern = re.compile(r"^" + re.escape(gen_path) + r".*$")

        discovered = list(_discover_files([os.path.join(tmpdir, "src")], [], [], [pattern]))
        basenames = sorted(
            os.path.basename(f) if isinstance(f, str) else os.path.basename(getattr(f, "path", str(f)))
            for f in discovered
        )
        return basenames
    finally:
        shutil.rmtree(tmpdir)


def probe_08_discover_files_skip_ignored_file():
    """O02: _discover_files skips individual .py files matching ignore-paths even when their directory is not ignored."""
    from pylint.lint.pylinter import _discover_files

    tmpdir = tempfile.mkdtemp()
    try:
        os.makedirs(os.path.join(tmpdir, "src"))
        for path, content in [
            (os.path.join(tmpdir, "src", "main.py"), "x = 1\n"),
            (os.path.join(tmpdir, "src", "resources_rc.py"), "y = 2\n"),
        ]:
            with open(path, "w") as f:
                f.write(content)

        rc_path = os.path.join(tmpdir, "src", "resources_rc.py")
        pattern = re.compile(r"^" + re.escape(rc_path) + r"$")

        discovered = list(_discover_files([os.path.join(tmpdir, "src")], [], [], [pattern]))
        basenames = sorted(
            os.path.basename(f) if isinstance(f, str) else os.path.basename(getattr(f, "path", str(f)))
            for f in discovered
        )
        return basenames
    finally:
        shutil.rmtree(tmpdir)


def probe_09_discover_files_recursive_ignore_paths_full():
    """O03: _discover_files with recursive walk and ignore-paths skips all files under matching directories."""
    from pylint.lint.pylinter import _discover_files

    tmpdir = tempfile.mkdtemp()
    try:
        os.makedirs(os.path.join(tmpdir, "src", "gen"))
        os.makedirs(os.path.join(tmpdir, "src", "utils"))
        for path, content in [
            (os.path.join(tmpdir, "src", "main.py"), "x = 1\n"),
            (os.path.join(tmpdir, "src", "gen", "about.py"), "y = 2\n"),
            (os.path.join(tmpdir, "src", "gen", "design.py"), "z = 3\n"),
            (os.path.join(tmpdir, "src", "utils", "helper.py"), "w = 4\n"),
        ]:
            with open(path, "w") as f:
                f.write(content)

        gen_path = os.path.join(tmpdir, "src", "gen")
        pattern = re.compile(r"^" + re.escape(gen_path) + r".*$")

        discovered = list(_discover_files([os.path.join(tmpdir, "src")], [], [], [pattern]))
        basenames = sorted(
            os.path.basename(f) if isinstance(f, str) else os.path.basename(getattr(f, "path", str(f)))
            for f in discovered
        )
        return basenames
    finally:
        shutil.rmtree(tmpdir)


def probe_10_discover_files_ignore_list():
    """O04: _discover_files still respects ignore list (basename matching) for directories."""
    from pylint.lint.pylinter import _discover_files

    tmpdir = tempfile.mkdtemp()
    try:
        os.makedirs(os.path.join(tmpdir, "src", "gen"))
        for path, content in [
            (os.path.join(tmpdir, "src", "main.py"), "x = 1\n"),
            (os.path.join(tmpdir, "src", "gen", "about.py"), "y = 2\n"),
        ]:
            with open(path, "w") as f:
                f.write(content)

        discovered = list(_discover_files([os.path.join(tmpdir, "src")], ["gen"], [], []))
        basenames = sorted(
            os.path.basename(f) if isinstance(f, str) else os.path.basename(getattr(f, "path", str(f)))
            for f in discovered
        )
        return basenames
    finally:
        shutil.rmtree(tmpdir)


def probe_11_discover_files_ignore_patterns():
    """O04: _discover_files still respects ignore-patterns (regex on basename)."""
    from pylint.lint.pylinter import _discover_files

    tmpdir = tempfile.mkdtemp()
    try:
        os.makedirs(os.path.join(tmpdir, "src"))
        for path, content in [
            (os.path.join(tmpdir, "src", "main.py"), "x = 1\n"),
            (os.path.join(tmpdir, "src", "resources_rc.py"), "y = 2\n"),
        ]:
            with open(path, "w") as f:
                f.write(content)

        pattern = re.compile(r".*_rc\.py$")
        discovered = list(_discover_files([os.path.join(tmpdir, "src")], [], [pattern], []))
        basenames = sorted(
            os.path.basename(f) if isinstance(f, str) else os.path.basename(getattr(f, "path", str(f)))
            for f in discovered
        )
        return basenames
    finally:
        shutil.rmtree(tmpdir)


def probe_12_expand_modules_ignore_paths():
    """O05: expand_modules respects ignore-paths without recursive mode."""
    from pylint.lint.expand_modules import expand_modules

    tmpdir = tempfile.mkdtemp()
    try:
        os.makedirs(os.path.join(tmpdir, "src", "gen"))
        for path, content in [
            (os.path.join(tmpdir, "src", "__init__.py"), ""),
            (os.path.join(tmpdir, "src", "gen", "__init__.py"), ""),
            (os.path.join(tmpdir, "src", "gen", "about.py"), "x = 1\n"),
            (os.path.join(tmpdir, "src", "main.py"), "y = 2\n"),
        ]:
            with open(path, "w") as f:
                f.write(content)

        gen_path = os.path.join(tmpdir, "src", "gen")
        pattern = re.compile(r"^" + re.escape(gen_path) + r".*$")

        result, errors = expand_modules([os.path.join(tmpdir, "src")], [], [], [pattern])
        basenames = sorted(os.path.basename(r["path"]) for r in result)
        return {"files": basenames, "errors": len(errors)}
    finally:
        shutil.rmtree(tmpdir)


def probe_13_is_ignored_file_no_match():
    """PRESERVE: _is_ignored_file returns False when no ignore-paths pattern matches the path."""
    from pylint.lint.expand_modules import _is_ignored_file

    pattern = re.compile(r"^src/gen/.*$")
    return _is_ignored_file("src/main/app.py", [], [], [pattern])


def probe_14_is_ignored_file_empty_lists():
    """PRESERVE: _is_ignored_file returns False with all empty ignore lists."""
    from pylint.lint.expand_modules import _is_ignored_file

    return _is_ignored_file("src/gen/about.py", [], [], [])


def probe_15_is_ignored_file_basename_still_works():
    """PRESERVE: _is_ignored_file still matches basenames against ignore list and ignore-patterns."""
    from pylint.lint.expand_modules import _is_ignored_file

    pat = re.compile(r".*_rc\.py$")
    return {
        "ignore_list_match": _is_ignored_file("some/path/gen", ["gen"], [], []),
        "ignore_list_no_match": _is_ignored_file("some/path/utils", ["gen"], [], []),
        "ignore_patterns_match": _is_ignored_file("some/path/resources_rc.py", [], [pat], []),
        "ignore_patterns_no_match": _is_ignored_file("some/path/main.py", [], [pat], []),
    }


def probe_16_expand_modules_no_ignore():
    """PRESERVE: expand_modules discovers all modules when no ignore settings are provided."""
    from pylint.lint.expand_modules import expand_modules

    tmpdir = tempfile.mkdtemp()
    try:
        os.makedirs(os.path.join(tmpdir, "src", "gen"))
        for path, content in [
            (os.path.join(tmpdir, "src", "__init__.py"), ""),
            (os.path.join(tmpdir, "src", "gen", "__init__.py"), ""),
            (os.path.join(tmpdir, "src", "gen", "about.py"), "x = 1\n"),
            (os.path.join(tmpdir, "src", "main.py"), "y = 2\n"),
        ]:
            with open(path, "w") as f:
                f.write(content)

        result, errors = expand_modules([os.path.join(tmpdir, "src")], [], [], [])
        basenames = sorted(os.path.basename(r["path"]) for r in result)
        return {"files": basenames, "errors": len(errors)}
    finally:
        shutil.rmtree(tmpdir)


def probe_17_discover_files_no_ignore():
    """PRESERVE: _discover_files discovers all .py files when no ignore settings are provided."""
    from pylint.lint.pylinter import _discover_files

    tmpdir = tempfile.mkdtemp()
    try:
        os.makedirs(os.path.join(tmpdir, "src", "gen"))
        os.makedirs(os.path.join(tmpdir, "src", "utils"))
        for path, content in [
            (os.path.join(tmpdir, "src", "main.py"), "x = 1\n"),
            (os.path.join(tmpdir, "src", "gen", "about.py"), "y = 2\n"),
            (os.path.join(tmpdir, "src", "gen", "design.py"), "z = 3\n"),
            (os.path.join(tmpdir, "src", "utils", "helper.py"), "w = 4\n"),
        ]:
            with open(path, "w") as f:
                f.write(content)

        discovered = list(_discover_files([os.path.join(tmpdir, "src")], [], [], []))
        basenames = sorted(
            os.path.basename(f) if isinstance(f, str) else os.path.basename(getattr(f, "path", str(f)))
            for f in discovered
        )
        return basenames
    finally:
        shutil.rmtree(tmpdir)


def probe_18_is_ignored_file_unanchored_pattern():
    """O01: _is_ignored_file with unanchored ignore-paths pattern against directory and file paths."""
    from pylint.lint.expand_modules import _is_ignored_file

    # Pattern without ^ and $ anchors — matches any path containing "gen"
    pattern = re.compile(r"gen")
    return {
        "dir_with_gen": _is_ignored_file("src/gen", [], [], [pattern]),
        "file_in_gen": _is_ignored_file("src/gen/about.py", [], [], [pattern]),
        "dir_without_gen": _is_ignored_file("src/utils", [], [], [pattern]),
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
