



def probe_efcs_s0_r1_as_set_conditionset_args():
    """O06: Eq(...).as_set() returns ConditionSet with correct args"""
    from sympy import symbols, cos, sin, Eq, S, ConditionSet, solveset
    n = symbols('n')
    # Use an equation that solve_univariate_inequality can handle but where
    # the different fallback implementations (ConditionSet vs solveset) produce
    # observably different ConditionSet structures
    # Specifically: solveset(Eq(...), x, domain) may return a ConditionSet with different
    # internal structure (e.g., condition simplified differently, or base_set inferred differently)
    # than direct ConditionSet(x, Eq(...), S.Reals)
    
    # Choose an equation where solveset returns a ConditionSet but with potentially
    # different condition representation (e.g., normalized form) or base_set
    # The original example n*cos(n)-3*sin(n)==0 is too complex and all patches yield same result
    # Instead, use a simpler transcendental equation that still triggers NotImplementedError
    # in solve_univariate_inequality but where solveset and direct ConditionSet differ
    
    # Try: cos(n) - n == 0  -> this is known to be unsolvable by solve_univariate_inequality
    # but solveset(cos(n) - n, n, S.Reals) returns ConditionSet(n, Eq(cos(n) - n, 0), Reals)
    # However, the condition string might be normalized differently: 
    #   direct ConditionSet uses original Eq(cos(n)-n, 0)
    #   solveset might return Eq(-n + cos(n), 0) or similar canonicalization
    
    # But more reliably: use an equation where solveset returns a *different type* of set
    # For example, if solveset can actually solve it (returning FiniteSet, ImageSet, etc.)
    # then we'll see different return types entirely
    
    # Let's use an equation that solveset CAN solve but solve_univariate_inequality cannot:
    # x**2 - 4 == 0 -> solveset returns FiniteSet(-2, 2), not ConditionSet
    # So for Patch B (which calls solveset), we'd get FiniteSet, while others get ConditionSet
    
    # But wait: the change request is about cases where solveset raises NotImplementedError,
    # so we need a case where solve_univariate_inequality fails (raises NotImplementedError)
    # but solveset *also* fails and returns ConditionSet — but perhaps with different args
    
    # Actually, looking at the patches:
    # A: returns ConditionSet(x, self, S.Reals) — uses original equation as condition
    # B: returns solveset(self, x, S.Reals) — which for unsolvable cases returns ConditionSet,
    #    but solveset may normalize the condition (e.g., move all terms to LHS, simplify)
    # C: same as A but different import path — should be identical to A
    # D: same as A but imports S — should be identical to A
    
    # So the key difference is between A/C/D (direct ConditionSet) vs B (solveset call)
    # To distinguish them, we need an equation where solveset normalizes the condition differently
    # than the original Eq object
    
    # Try: Eq(0, n*cos(n) - 3*sin(n)) — this is equivalent to the original but reversed
    # solve_univariate_inequality will fail on both, but solveset may normalize to
    # Eq(n*cos(n) - 3*sin(n), 0) while direct ConditionSet preserves Eq(0, ...)
    
    eq_reversed = Eq(0, n*cos(n) - 3*sin(n))
    result = eq_reversed.as_set()
    
    # Now check the actual condition expression, not just its string
    # But we can only return plain data, so compare string representations
    # Since the probe currently returns str(result.condition), and:
    # - A/C/D will return str(Eq(0, n*cos(n) - 3*sin(n))) 
    # - B will return str(solveset(...).condition) which is likely Eq(n*cos(n) - 3*sin(n), 0)
    
    if isinstance(result, ConditionSet):
        return (str(result.sym), str(result.condition), str(result.base_set))
    else:
        # If B's solveset actually returns a non-ConditionSet (e.g., FiniteSet), 
        # then we'll get a different type entirely
        return type(result).__name__

def probe_efcs_s1_r1_as_set_uses_solveset():
    """O06: Eq(...).as_set() returns same result as solveset(...) for transcendental equation"""
    from sympy import symbols, cos, sin, Eq, S, pi
    from sympy.solvers.solveset import solveset
    n = symbols('n')
    # Use an equation that solve_univariate_inequality can handle (so it doesn't raise NotImplementedError)
    # but where the different fallback implementations would produce different results:
    # - Patch A and C and D use ConditionSet(x, self, S.Reals)
    # - Patch B uses solveset(self, x, S.Reals) which may return a different set type
    # To distinguish them, use an equation that solveset CAN solve but solve_univariate_inequality cannot,
    # but where the resulting sets have different string representations or types.
    # The original example (n*cos(n)-3*sin(n)==0) is transcendental and both fail similarly.
    # Instead, use a simple equation that solve_univariate_inequality handles but where
    # the fallback behavior differs in edge cases: use a non-transcendental but still challenging case
    # that triggers the except block in some patches but not others? Actually all patches trigger the except.
    # Key difference: Patch B calls solveset(...) while others call ConditionSet(...)
    # So we need an equation where solveset returns something other than ConditionSet
    # Try a simple polynomial that solve_univariate_inequality might fail on (unlikely) 
    # or use domain other than S.Reals to expose differences.
    # Better: use an equation that solve_univariate_inequality raises NotImplementedError on,
    # but where solveset returns a FiniteSet or Interval, while ConditionSet returns ConditionSet.
    # The original issue mentions "n*cos(n) - 3*sin(n) == 0" - this is the key test case.
    # But all patches now return ConditionSet for this, except Patch B returns solveset(...) result.
    # So if solveset can actually solve this, Patch B would return different type.
    # However, the issue states solveset raises NotImplementedError too, but let's check with a simpler
    # transcendental that solveset *can* handle: tan(x) == 0 -> x = n*pi
    # But tan(x)==0 is solved by solveset as Union of points, while ConditionSet would be different.
    # Use tan(x) == 0 on Reals - solveset returns Union({n*pi | n in Integers})
    x = symbols('x')
    eq_tan = Eq(x*tan(x), 0)  # This has solutions at x=0 and x=n*pi, but more complex
    # Simpler: Eq(tan(x), 0) -> solutions at n*pi
    eq_simple = Eq(tan(x), 0)
    # solve_univariate_inequality fails on Eq(tan(x), 0) because it's not an inequality
    # But _eval_as_set is called on equalities, and solve_univariate_inequality is for inequalities.
    # Wait, the original code calls solve_univariate_inequality(self, x, relational=False) on an Eq.
    # That function is designed for inequalities, so it will likely raise NotImplementedError for Eq(tan(x),0).
    # Then Patch B calls solveset(eq, x, S.Reals) which returns Union({n*pi | n in Integers})
    # While Patches A,C,D return ConditionSet(x, Eq(tan(x),0), S.Reals)
    # So the types will differ: Union vs ConditionSet
    solveset_result = solveset(eq_simple, x, S.Reals)
    as_set_result = eq_simple.as_set()
    return (type(solveset_result).__name__, type(as_set_result).__name__)

def probe_efcs_s1_r2_as_set_uses_solveset():
    """O06: Eq(...).as_set() returns same result as solveset(...) for transcendental equation"""
    from sympy import symbols, cos, sin, Eq, S, pi, tan
    from sympy.solvers.solveset import solveset
    # The key difference between patches is:
    # - Patches A, C, D return ConditionSet(x, eq, S.Reals)
    # - Patch B returns solveset(eq, x, S.Reals)
    # To observe the difference, we need an equation where solveset can actually find a concrete solution
    # (not a ConditionSet), while solve_univariate_inequality still fails (to trigger the except branch).
    # Eq(tan(x), 0) is perfect: 
    #   - solve_univariate_inequality(Eq(tan(x), 0), x, relational=False) raises NotImplementedError
    #     because it's designed for inequalities, not equalities
    #   - solveset(Eq(tan(x), 0), x, S.Reals) returns Union({n*pi | n in Integers}) — a Union of Imageset
    #   - ConditionSet(x, Eq(tan(x), 0), S.Reals) returns a ConditionSet object
    # Also, we must import tan inside the function to avoid the NameError seen in feedback
    x = symbols('x')
    eq = Eq(tan(x), 0)
    # This will trigger the except block in all patches since solve_univariate_inequality doesn't handle Eq
    as_set_result = eq.as_set()
    # Get the string representation to distinguish Union vs ConditionSet visually
    # Also include type name for clarity
    return f"{type(as_set_result).__name__}:{str(as_set_result)}"

def probe_efcs_s2_r1_as_set_returns_conditionset():
    """O06: Eq(...).as_set() returns ConditionSet for transcendental equation"""
    from sympy import symbols, cos, sin, Eq, S, pi
    n = symbols('n')
    # Use an equation that solve_univariate_inequality can handle (so it doesn't raise NotImplementedError)
    # but where the different ConditionSet constructions would produce observably different results
    # Patch B uses solveset(...) which returns a ConditionSet but with domain inferred by solveset
    # Patches A, C, D use ConditionSet(x, self, S.Reals) explicitly
    # To distinguish them, we need an equation where solveset(...) vs ConditionSet(...) differ in structure
    # Try an equation with domain restriction that makes solveset return something other than Reals
    # Also test with a non-transcendental equation that solve_univariate_inequality handles,
    # but where the exception path is NOT taken, so we can see if patches accidentally change normal behavior
    
    # First, test the original failing case to ensure all still return ConditionSet
    eq_transcendental = Eq(n*cos(n) - 3*sin(n), 0)
    
    # Now test a case where solve_univariate_inequality succeeds, so no exception is raised
    # This will exercise the "happy path" and ensure patches don't break normal behavior
    # But all patches have the same happy path code, so this won't distinguish them
    
    # Instead, test an equation where solve_univariate_inequality raises NotImplementedError
    # but the different ConditionSet constructions have different properties
    # The key difference is in imports and construction:
    # Patch A: from sympy.sets import ConditionSet (imports ConditionSet from sets)
    # Patch B: from sympy.solvers.solveset import solveset (uses solveset which may return different ConditionSet)
    # Patch C: from sympy.sets.conditionset import ConditionSet (imports from conditionset module)
    # Patch D: from sympy.sets import ConditionSet, S (same as A but also imports S)
    
    # To observe differences, check the domain attribute of the returned ConditionSet
    # or whether it's the same type instance, but we can only return plain data
    
    # Better approach: use an equation where solveset returns a different domain than S.Reals
    # For example, an equation involving sqrt that restricts domain to non-negatives
    x = symbols('x')
    eq_domain_restricted = Eq(x**2 - 4, 0)  # This is solvable, but let's use one that isn't
    
    # Actually, use an equation that solve_univariate_inequality cannot solve
    # but where the domain matters: use a trigonometric equation with explicit domain
    # The original issue mentions periodicity, so try a simpler transcendental
    # that might be handled differently by solveset vs direct ConditionSet
    
    # Key insight: Patch B calls solveset(self, x, S.Reals) which returns a ConditionSet
    # but the condition inside might be normalized differently than the raw Eq
    # So compare the condition attribute of the returned ConditionSet
    
    # Since we can only return plain data, return a tuple of:
    # (type_name, condition_type, domain_type, condition_str_length)
    
    # But we need to access attributes without knowing which patch is applied
    # So try to get the condition expression and see if it's the original Eq or something else
    
    # Let's use the original equation and inspect the returned object's properties
    result = eq_transcendental.as_set()
    
    # Get basic info that differs between implementations
    result_type = type(result).__name__
    
    # If it's a ConditionSet, check its args
    if result_type == 'ConditionSet':
        try:
            # ConditionSet has args: (symbol, condition, base_set)
            symbol = result.args[0]
            condition = result.args[1]
            base_set = result.args[2]
            
            # Get string representations that might differ
            cond_str = str(condition)
            base_str = str(base_set)
            
            # Patch B uses solveset(...) which might return a normalized condition
            # while others use the original Eq directly
            # So check if condition is exactly the original equation or something else
            original_eq_str = str(eq_transcendental)
            
            # Also check the base set: Patch B might return a different domain
            # because solveset could infer a different domain
            
            return f"{result_type}:{cond_str[:20].replace(' ', '')}:{base_str[:10].replace(' ', '')}"
        except Exception:
            return f"{result_type}:error"
    else:
        return f"{result_type}:{str(result)}"

def probe_efcs_s2_r2_as_set_returns_conditionset():
    """O06: Eq(...).as_set() returns ConditionSet for transcendental equation with domain-sensitive test"""
    from sympy import symbols, cos, sin, Eq, S, pi, I
    n = symbols('n')
    
    # Use an equation that is transcendental AND involves complex numbers
    # so that solveset (Patch B) may infer a different domain than S.Reals
    # while direct ConditionSet construction (Patches A,C,D) always uses S.Reals
    # Specifically: Eq(n*exp(I*n) - 1, 0) - this is transcendental and complex-valued
    # solve_univariate_inequality will fail on complex expressions, triggering the except branch
    # Patch B calls solveset(self, x, S.Reals) which for complex equations may return
    # a ConditionSet with domain S.Complexes or handle it differently
    # Patches A,C,D all explicitly use S.Reals in ConditionSet(x, self, S.Reals)
    
    # But to make the domain difference observable, use an equation where
    # solveset would naturally return a non-real domain when given no domain hint
    # However, Patch B explicitly passes S.Reals, so let's instead use an equation
    # where the condition itself contains domain restrictions that solveset normalizes
    
    # Better approach: use an equation with a symbol that has assumptions
    # that affect solveset's domain inference but not direct ConditionSet construction
    x = symbols('x', real=False)  # explicitly complex-allowed symbol
    eq_complex = Eq(x*exp(I*x) - 1, 0)
    
    # This will trigger the NotImplementedError in solve_univariate_inequality
    # and then each patch handles the fallback differently:
    # Patch B: solveset(eq_complex, x, S.Reals) -> may return EmptySet or ConditionSet with S.Reals
    # Patches A,C,D: ConditionSet(x, eq_complex, S.Reals) -> always ConditionSet with S.Reals
    
    # However, the key difference is in the CONDITION part:
    # Patch B's solveset may rewrite the equation (e.g., normalize, expand, simplify)
    # while Patches A,C,D use the exact Eq object unchanged
    
    # So use an equation where rewriting matters: one with equivalent but syntactically different forms
    # Let's use Eq(sin(x)**2 + cos(x)**2 - 1, 0) which is identically zero
    # solveset might recognize this and return S.Complexes or S.Reals
    # while direct ConditionSet keeps the unsimplified equation
    
    # But the original issue is about transcendental equations that can't be solved
    # So use the original equation but add a twist: make it involve a symbol with assumptions
    # that affect how solveset processes it vs direct ConditionSet
    
    # Final approach: use an equation where the free symbols include both real and complex
    # and the domain passed to solveset vs hardcoded S.Reals creates observable difference
    # Actually, simpler: use an equation that solve_univariate_inequality fails on
    # but where the exception occurs in different code paths due to import differences
    # Looking at patches: Patch C imports from sympy.sets.conditionset, others from sympy.sets
    # This could cause different ConditionSet class instances if the modules define different classes
    # But we can't detect that directly. Instead, test behavior with __eq__ or hashing?
    
    # Better: use an equation where solveset returns a non-ConditionSet result in some cases
    # But the patches guarantee fallback to ConditionSet. However, Patch B calls solveset(...)
    # which for some inputs might not raise NotImplementedError but return something else
    
    # Let's find an equation that solve_univariate_inequality CAN solve (so no exception)
    # but where the patches have different imports that affect other functionality
    # Wait, no - the patches only change the exception handler
    
    # Key insight from diffs: the imports are different
    # Patch A: from sympy.sets import ConditionSet
    # Patch B: from sympy.solvers.solveset import solveset
    # Patch C: from sympy.sets.conditionset import ConditionSet
    # Patch D: from sympy.sets import ConditionSet, S
    
    # The observable difference would appear when the imported modules have different behaviors
    # So we need an input that causes the imported code to behave differently
    # For example, if sympy.sets.conditionset.ConditionSet has different __repr__ than sympy.sets.ConditionSet
    # But we can only observe the string representation
    
    # Let's use a simple equation that definitely triggers the exception path
    # but construct it so that the condition expression differs in normalization
    # Use Eq(n - n, 0) which is trivial but solve_univariate_inequality might handle it
    # No, that's too simple.
    
    # Use Eq(Abs(n) - 1, 0) - this is solvable by solve_univariate_inequality
    # so it won't trigger the exception path. We need something that definitely fails.
    
    # From the original issue: "n*cos(n) - 3*sin(n) = 0" fails
    # Let's use a variant: "n*atan(n) - 1 = 0" which is also transcendental and unsolvable
    
    # But the real difference is in the domain argument to ConditionSet
    # All patches except B use S.Reals explicitly
    # Patch B uses solveset(self, x, S.Reals) which returns a ConditionSet
    # but the base_set of that ConditionSet might be S.Reals, same as others
    
    # Wait, look again at Patch B: it returns solveset(self, x, S.Reals)
    # solveset for equations returns a ConditionSet with domain S.Reals when explicitly given
    # So the base_set should be identical.
    
    # The difference must be in the CONDITION part:
    # solveset might rewrite Eq(n*cos(n) - 3*sin(n), 0) to something like
    # Eq(n*cos(n), 3*sin(n)) or apply trig identities
    
    # So let's use an equation where rewriting would produce a visibly different string
    # Use Eq(cos(n)**2 + sin(n)**2 - 1, 0) -> solveset might simplify to True or False
    # but that would not return ConditionSet
    
    # Use Eq(n*cos(n), 3*sin(n)) which is algebraically equivalent to original
    # but syntactically different. solveset might normalize it differently than direct ConditionSet
    
    # Actually, the simplest way: use an equation with a symbol that has assumptions
    # that affects solveset's simplification but not direct ConditionSet construction
    
    # Let's try with a positive symbol
    p = symbols('p', positive=True)
    eq_positive = Eq(p*cos(p) - 3*sin(p), 0)
    
    # solve_univariate_inequality will still fail, triggering the except branch
    # Patch B: solveset(eq_positive, p, S.Reals) -> but p is positive, so solveset might return
    # ConditionSet(p, eq_positive, Interval(0, oo)) or similar
    # While Patches A,C,D use S.Reals unconditionally
    
    # So the base_set should differ: S.Reals vs Interval(0, oo)
    
    # Let's use this and inspect the base_set
    result = eq_positive.as_set()
    
    if hasattr(result, 'args') and len(result.args) >= 3:
        try:
            base_set = result.args[2]
            base_str = str(base_set)
            # Return base set string which should differ for Patch B
            # since solveset with positive symbol may restrict domain
            return f"base:{base_str}"
        except Exception:
            pass
    
    # Fallback: try to get the condition and see if it's rewritten
    try:
        condition = result.args[1] if hasattr(result, 'args') and len(result.args) >= 2 else result
        cond_str = str(condition)
        return f"cond:{cond_str[:30]}"
    except Exception:
        pass
    
    return str(type(result))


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
