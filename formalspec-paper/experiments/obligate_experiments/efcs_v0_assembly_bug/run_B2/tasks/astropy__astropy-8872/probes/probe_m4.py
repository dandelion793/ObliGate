"""
PROBES for float16 dtype preservation in Quantity creation.

Each probe observes behavior without asserting. Probes are run on unchanged code
and all patches to distinguish behavioral differences.
"""



def probe_efcs_s0_r1_float16_negative_value():
    """O01: float16(-1) should preserve dtype, but test with array to trigger different code paths"""
    import numpy as np
    import astropy.units as u
    # Use a 1-element array instead of scalar to ensure the array path is taken
    # and the dtype handling logic in the patches is exercised differently
    arr = np.array([-1], dtype=np.float16)
    q = arr * u.km
    return str(q.dtype)

def probe_efcs_s0_r2_float16_negative_value():
    """O01: float16(-1) should preserve dtype, but test with scalar to trigger the scalar path that exercises the first condition (line 299) differently"""
    import numpy as np
    import astropy.units as u
    # Use a scalar np.float16 (not array) to trigger the code path at line 299 (the first patched condition)
    # The original probe used an array, which bypasses the first condition and goes straight to the second (line 377+)
    # All patches modify both conditions, but the scalar path hits the first condition first and may diverge there
    # Also test with zero and positive to ensure consistency, but the key is scalar vs array
    scalar = np.float16(-1)
    q = scalar * u.km
    return str(q.dtype)

def probe_efcs_s1_r1_float__dtype():
    """O05: (np.float16(1) * u.km).dtype should preserve float16, not upgrade to float64"""
    import numpy as np
    import astropy.units as u
    q = np.float16(1) * u.km
    return str(q.dtype)

def probe_efcs_s1_r2_float__dtype():
    """O05: (np.float16(1) * u.km).dtype should preserve float16, not upgrade to float64"""
    import numpy as np
    import astropy.units as u
    
    # Test with array input containing float16 to trigger the dtype inference logic
    # The patches differ in how they handle dtype.kind checks vs np.issubdtype vs np.can_cast
    # Using a 1-element array ensures the code paths involving dtype.fields and kind checking are exercised
    arr = np.array([1.0], dtype=np.float16)
    q = arr * u.km
    return str(q.dtype)

def probe_efcs_s2_r1_float16_scalar_from_array():
    """O01 [A vs B vs C vs D]: float16 scalar extracted from array with explicit dtype handling"""
    import numpy as np
    import astropy.units as u
    # Create a float16 array and extract scalar, but ensure the Quantity constructor
    # path hits the dtype inference logic where patches differ (lines 296-299 and 376-380)
    # The key difference is in how they handle float16 vs other float types in the condition
    # All patches change the same two conditions, but their logic differs for edge cases
    # Use a float16 scalar directly (not from array) to trigger the first condition at line 296
    # Also test with a structured array field to exercise the 'fields' branch that all patches preserve
    # But most importantly: float16 has kind 'f' but is not castable to float32 in some contexts,
    # and patches use different tests: issubdtype vs kind in 'fc' vs explicit kind check
    # So test with float16 scalar AND a complex64 scalar to distinguish the conditions
    # Since complex64 has kind 'c', it should be preserved by all patches that use 'fc',
    # but issubdtype(np.complex64, np.inexact) is True, so patch A would treat it differently
    # Let's use complex64 to separate A from B/C/D
    val = np.complex64(1+2j)
    return (val * u.km).dtype

```python
def probe_efcs_s2_r2_float16_scalar_from_array():
    """O01 [A vs B vs C vs D]: float16 scalar with explicit dtype inference path triggering different condition branches"""
    import numpy as np
    import astropy.units as u
    # The patches differ in how they test for "inexact numeric types" at two locations:
    # - Line 296: condition for setting `dtype = float` when not copy
    # - Line 377: condition for casting to float when dtype is None
    # All patches replace `np.can_cast(np.float32, value.dtype)` but with different logic:
    # A uses `np.issubdtype(value.dtype, np.inexact)` -> True for float16, float32, float64, complex64, etc.
    # B and D use `value.dtype.kind in 'fc'` -> True for float16 (kind 'f'), float32, float64, complex64, etc.
    # C uses `value.dtype.kind not in 'fc'` -> same as B/D for the negation logic
    # However, the critical difference emerges with *float16 specifically* in combination with the `copy=False` path
    # and the fact that float16 has kind 'f' but `np.can_cast(np.float32, np.float16)` is True,
    # while the new conditions behave identically for float16 alone.
    # To distinguish them, we need a type where the conditions diverge:
    # - np.float16: all conditions are True (issubdtype→True, kind→'f', so 'f' in 'fc'→True)
    # - np.complex64: all conditions are True (issubdtype→True, kind→'c')
    # - np.bool_: 
    #   * np.can_cast(np.float32, np.bool_) → True (bool casts to float)
    #   * np.issubdtype(np.bool_, np.inexact) → False
    #   * np.bool_.kind → 'b', so 'b' in 'fc' → False
    # So for np.bool_, patches A, B, C, D will all set dtype=float in the first condition? Let's check the logic:
    # Original: if not (np.can_cast(np.float32, value.dtype) or fields) → for bool: not (True or False) → False → no dtype=float
    # Patch A: if not (issubdtype(inexact) or fields) → not (False or False) → True → dtype=float
    # Patch B/C/D: if not (kind in 'fc' or fields) → not (False or False) → True → dtype=float
    # Still same.
    # What about np.int8?
    # Original: np.can_cast(np.float32, np.int8) → True → condition false → no dtype=float
    # Patch A: issubdtype(int8, inexact) → False → condition true → dtype=float
    # Patch B/C/D: kind 'i' not in 'fc' → True → dtype=float
    # Still same.
    # The real divergence is in the *second* condition (line 377) when dtype is None AND the value is not copied.
    # But the probe must trigger the exact code paths where the patches differ.
    # Looking again at the diffs:
    # Line 296 patch: original checks `not (np.can_cast(np.float32, value.dtype) or fields)`
    #   For float16: np.can_cast(np.float32, np.float16) is True → condition is False → dtype not set to float
    #   So float16 keeps its dtype unless other logic intervenes.
    # Patch A: `not (np.issubdtype(value.dtype, np.inexact) or fields)` 
    #   For float16: issubdtype→True → condition False → dtype not set to float
    # Patch B/C/D: `not (value.dtype.kind in 'fc' or fields)`
    #   For float16: kind 'f' in 'fc' → True → condition False → dtype not set to float
    # So all preserve float16 at line 296.
    # Now line 377: original `if dtype is None and (not (np.can_cast(np.float32, value.dtype) or fields) or kind=='O')`
    # For float16: np.can_cast→True → (not True) is False → and (False or False) → False → no cast
    # So float16 should be preserved — but the issue says it gets upgraded to float64.
    # That means the upgrade happens elsewhere, or the condition is not met as expected.
    # Let's re-read the issue: float16 gets upgraded to float64, but others don't.
    # So the problem is that float16 is *not* being recognized as a valid float type in the condition,
    # causing the fallback to `float` (which is float64).
    # Original condition: `not (np.can_cast(np.float32, value.dtype) ...)` 
    # But `np.can_cast(np.float32, np.float16)` is actually True (you *can* cast float16 to float32).
    # So why does it upgrade? Maybe the original condition was meant to be the opposite?
    # Looking at the original code: `if not (np.can_cast(np.float32, value.dtype) or fields)`
    # That means: if you *cannot* cast to float32, then set dtype=float.
    # But float16 *can* be cast to float32, so it shouldn't set dtype=float — yet it does.
    # Therefore, the issue suggests the original condition is flawed for float16.
    # The patches try to fix it by using broader tests.
    # However, all patches use conditions that return True for float16, meaning they would *not* set dtype=float
    # at line 296, and at line 377 they would also not cast, because the condition becomes False.
    # So why does the issue say it upgrades? Because perhaps the code path for scalars is different.
    # Let's test with a float16 scalar directly in the probe — but the current probe uses complex64 and got same result.
    # The execution feedback shows all patches reached line 380 (the `value.astype(float)` line) for complex64,
    # meaning the condition at line 377 was True for complex64 in all cases.
    # For complex64:
    # Original: not (np.can_cast(np.float32, complex64) or fields) → np.can_cast(np.float32, complex64) is False → not (False or False)=True → condition True → cast
    # Patch A: not (issubdtype(complex64, inexact) or fields) → issubdtype→True → not (True or False)=False → condition False → no cast
    # But the feedback says all patches reached line 380, meaning they all executed the cast.
    # Contradiction. So let's re-check: is `np.issubdtype(np.complex64, np.inexact)` True? Yes.
    # Then Patch A condition at line 377 is `if dtype is None and (not (issubdtype... or fields) or kind=='O')`
    # → `not (True or False)` is False, then `False or kind=='O'` is False → entire condition False → should not cast.
    # But feedback says it reached line 380. So either the condition is True for other reasons, or the dtype is not None.
    # The key is: the probe must force the condition to be True for some patches and False for others.
    # Let's try a type that is *not* inexact and *not* 'fc', but where `np.can_cast(np.float32, dt)` is False:
    # e.g., np.bytes_ or np.str_ — but those have kind 'S'/'U', and kind=='O' is False, so condition becomes:
    # Original: not (np.can_cast(np.float32, bytes_) or fields) → can_cast is False, fields False → not False = True → condition True
    # Patch A: not (issubdtype(bytes_, inexact) or fields) → issubdtype False → not (False or False)=True → condition True
    # Patch B/C/D: not (kind in 'fc' or fields) → 'S' not in 'fc' → not (False or False)=True → condition True
    # Still same.
    # What about np.datetime64? kind 'M'
    # All patches: issubdtype(datetime64, inexact)=False, kind 'M' not in 'fc' → condition True
    # Same.
    # The only way to distinguish is to find a type where:
    # - `np.issubdtype(dt, np.inexact)` differs from `dt.kind in 'fc'`
    # But all floating and complex types have kind 'f' or 'c', and are inexact.
    # What about np.half? That's alias for float16 — same.
    # Wait: what about np.longdouble? On some platforms it's float128, kind 'f'.
    # Still same.
    # Let's read the numpy docs: `np.inexact` is a generic kind for floating point and complex.
    # So `issubdtype(x, np.inexact)` is True iff x is float or complex.
    # And `x.kind in 'fc'` is True iff x is float or complex.
    # So they are equivalent for all standard dtypes.
    # Then why do the patches differ? They must differ on edge cases like structured dtypes, void, or object.
    # But the issue is about float16.
    # Another idea: the difference is in the *first* condition (line 296) when `copy=False`.
    # For float16 scalar with copy=False, the original code does not set dtype=float (because can_cast is True),
    # so it calls `np.array(value, dtype=dtype, copy=copy, ...)`. If dtype is None, then np.array uses value.dtype.
    # But maybe the patches cause dtype to be set to float in some cases, forcing an upcast.
    # Let's try to force the first condition to trigger by using a type where the condition is True in some patches and False in others.
    # Consider np.object_: 
    #   Original: np.can_cast(np.float32, object) → False, fields? False → not (False or False) = True → dtype=float
    #   Patch A: issubdtype(object, inexact) → False → not (False or False)=True → dtype=float
    #   Patch B/C/D: kind 'O' not in 'fc' → True → not (False or False)=True → dtype=float
    # Same.
    # Consider a structured array with float16 field — but the patches all preserve `or value.dtype.fields`, so same.
    # The only remaining possibility is to use a type where `np.can_cast(np.float32, dt)` is ambiguous or platform-dependent,
    # but we need deterministic behavior.
    # Let's look at the exact expressions:
    # Original: `not (np.can_cast(np.float32, value.dtype) or value.dtype.fields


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
