import matplotlib
matplotlib.use('Agg')
import numpy as np
from numpy import ma


def probe_01_contour_bool_no_levels():
    """O01: contour auto-detects boolean Z (dtype=bool) without explicit levels, defaults to [0.5]"""
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()
    Z = np.array([[True, False, True], [False, True, False], [True, False, True]], dtype=bool)
    cs = ax.contour(Z)
    result = [float(v) for v in cs.levels]
    plt.close(fig)
    return result


def probe_02_contour_bool_underscore_no_levels():
    """O01: contour auto-detects boolean Z (dtype=np.bool_) without explicit levels, defaults to [0.5]"""
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()
    Z = np.array([[True, False, True], [False, True, False], [True, False, True]], dtype=np.bool_)
    cs = ax.contour(Z)
    result = [float(v) for v in cs.levels]
    plt.close(fig)
    return result


def probe_03_contourf_bool_no_levels():
    """O02: contourf auto-detects boolean Z (dtype=bool) without explicit levels, defaults to [0.5]"""
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()
    Z = np.array([[True, False, True], [False, True, False], [True, False, True]], dtype=bool)
    cs = ax.contourf(Z)
    result = [float(v) for v in cs.levels]
    plt.close(fig)
    return result


def probe_04_contourf_bool_underscore_no_levels():
    """O02: contourf auto-detects boolean Z (dtype=np.bool_) without explicit levels, defaults to [0.5]"""
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()
    Z = np.array([[True, False, True], [False, True, False], [True, False, True]], dtype=np.bool_)
    cs = ax.contourf(Z)
    result = [float(v) for v in cs.levels]
    plt.close(fig)
    return result


def probe_05_pyplot_contour_bool():
    """O03: plt.contour auto-detects boolean Z without explicit levels, defaults to [0.5]"""
    import matplotlib.pyplot as plt
    Z = np.array([[True, False, True], [False, True, False], [True, False, True]], dtype=bool)
    cs = plt.contour(Z)
    result = [float(v) for v in cs.levels]
    plt.close(plt.gcf())
    return result


def probe_06_pyplot_contourf_bool():
    """O03: plt.contourf auto-detects boolean Z without explicit levels, defaults to [0.5]"""
    import matplotlib.pyplot as plt
    Z = np.array([[True, False, True], [False, True, False], [True, False, True]], dtype=bool)
    cs = plt.contourf(Z)
    result = [float(v) for v in cs.levels]
    plt.close(plt.gcf())
    return result


def probe_07_contour_bool_explicit_levels():
    """O04: contour with boolean Z and explicit levels=[0.3, 0.7] uses the explicit levels"""
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()
    Z = np.array([[True, False, True], [False, True, False], [True, False, True]], dtype=bool)
    cs = ax.contour(Z, levels=[0.3, 0.7])
    result = [float(v) for v in cs.levels]
    plt.close(fig)
    return result


def probe_08_contourf_bool_explicit_levels():
    """O04: contourf with boolean Z and explicit levels=[0.3, 0.7] uses the explicit levels"""
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()
    Z = np.array([[True, False, True], [False, True, False], [True, False, True]], dtype=bool)
    cs = ax.contourf(Z, levels=[0.3, 0.7])
    result = [float(v) for v in cs.levels]
    plt.close(fig)
    return result


def probe_09_contour_bool_explicit_single_level():
    """O04: contour with boolean Z and explicit levels=[0.5] uses the explicit level (not auto-detect)"""
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()
    Z = np.array([[True, False, True], [False, True, False], [True, False, True]], dtype=bool)
    cs = ax.contour(Z, levels=[0.5])
    result = [float(v) for v in cs.levels]
    plt.close(fig)
    return result


def probe_10_contour_float_no_levels():
    """O05: contour with float Z (0-1 range) without explicit levels uses auto-generated levels"""
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()
    Z = np.array([[0.0, 0.5, 1.0], [0.3, 0.8, 0.2], [0.7, 0.1, 0.9]], dtype=float)
    cs = ax.contour(Z)
    result = [float(v) for v in cs.levels]
    plt.close(fig)
    return result


def probe_11_contourf_float_no_levels():
    """O05: contourf with float Z (0-1 range) without explicit levels uses auto-generated levels"""
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()
    Z = np.array([[0.0, 0.5, 1.0], [0.3, 0.8, 0.2], [0.7, 0.1, 0.9]], dtype=float)
    cs = ax.contourf(Z)
    result = [float(v) for v in cs.levels]
    plt.close(fig)
    return result


def probe_12_contour_masked_bool_no_levels():
    """O06: contour auto-detects masked boolean array (no masked values) without explicit levels"""
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()
    Z = ma.array([[True, False, True], [False, True, False], [True, False, True]], dtype=bool)
    cs = ax.contour(Z)
    result = [float(v) for v in cs.levels]
    plt.close(fig)
    return result


def probe_13_contourf_masked_bool_no_levels():
    """O06: contourf auto-detects masked boolean array (no masked values) without explicit levels"""
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()
    Z = ma.array([[True, False, True], [False, True, False], [True, False, True]], dtype=bool)
    cs = ax.contourf(Z)
    result = [float(v) for v in cs.levels]
    plt.close(fig)
    return result


def probe_14_contour_masked_bool_with_mask():
    """O06: contour auto-detects masked boolean array with actual masked entries without explicit levels"""
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()
    Z = ma.array([[True, False, True], [False, True, False], [True, False, True]], dtype=bool)
    Z[0, 0] = ma.masked
    Z[1, 1] = ma.masked
    cs = ax.contour(Z)
    result = [float(v) for v in cs.levels]
    plt.close(fig)
    return result


def probe_15_contourf_masked_bool_with_mask():
    """O06: contourf auto-detects masked boolean array with actual masked entries without explicit levels"""
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()
    Z = ma.array([[True, False, True], [False, True, False], [True, False, True]], dtype=bool)
    Z[0, 0] = ma.masked
    Z[1, 1] = ma.masked
    cs = ax.contourf(Z)
    result = [float(v) for v in cs.levels]
    plt.close(fig)
    return result


def probe_16_contour_int_no_levels():
    """PRESERVE: contour with int Z (0-1 range) without explicit levels uses auto-generated levels"""
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()
    Z = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], dtype=int)
    cs = ax.contour(Z)
    result = [float(v) for v in cs.levels]
    plt.close(fig)
    return result


def probe_17_contourf_int_no_levels():
    """PRESERVE: contourf with int Z (0-1 range) without explicit levels uses auto-generated levels"""
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()
    Z = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], dtype=int)
    cs = ax.contourf(Z)
    result = [float(v) for v in cs.levels]
    plt.close(fig)
    return result


def probe_18_contour_float_explicit_levels():
    """PRESERVE: contour with float Z and explicit levels uses the explicit levels"""
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()
    Z = np.array([[0.0, 0.5, 1.0], [0.3, 0.8, 0.2], [0.7, 0.1, 0.9]], dtype=float)
    cs = ax.contour(Z, levels=[0.25, 0.5, 0.75])
    result = [float(v) for v in cs.levels]
    plt.close(fig)
    return result


def probe_19_contourf_float_explicit_levels():
    """PRESERVE: contourf with float Z and explicit levels uses the explicit levels"""
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()
    Z = np.array([[0.0, 0.5, 1.0], [0.3, 0.8, 0.2], [0.7, 0.1, 0.9]], dtype=float)
    cs = ax.contourf(Z, levels=[0.25, 0.5, 0.75])
    result = [float(v) for v in cs.levels]
    plt.close(fig)
    return result


def probe_20_contour_uint8_no_levels():
    """PRESERVE: contour with uint8 Z (0-1 range) without explicit levels uses auto-generated levels"""
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots()
    Z = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], dtype=np.uint8)
    cs = ax.contour(Z)
    result = [float(v) for v in cs.levels]
    plt.close(fig)
    return result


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
