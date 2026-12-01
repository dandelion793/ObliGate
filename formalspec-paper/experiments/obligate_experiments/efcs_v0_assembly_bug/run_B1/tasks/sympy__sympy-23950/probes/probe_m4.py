def probe_b1g0_01_returns_set_object():
    """O01: Contains.as_set() should return a proper Set object (not a BooleanFunction)
    O01 [A vs C vs D]: Patch A/B use _eval_as_set (which may not be called by public API), while C/D implement as_set directly"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    c = Contains(x, S.Reals)
    result = c.as_set()
    # Observe type and whether it's a Set instance
    return {'type': type(result).__name__, 'is_set': hasattr(result, 'is_Set') and result.is_Set}


def probe_b1g0_02_has_as_relational():
    """O02: The returned Set object should have an as_relational method that can be called with a symbol argument
    O02 [A vs C vs D]: Patches differ in whether as_set is implemented and thus whether as_relational is accessible"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    c = Contains(x, S.Reals)
    try:
        s = c.as_set()
        # Check if as_relational exists and can be called
        has_method = hasattr(s, 'as_relational')
        if has_method:
            # Try to call it with x - this should not raise AttributeError
            rel = s.as_relational(x)
            return {'has_as_relational': True, 'relational_type': type(rel).__name__}
        else:
            return {'has_as_relational': False}
    except AttributeError as e:
        return {'error': 'AttributeError', 'message': str(e)}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_b1g0_03_contains_reals_returns_reals():
    """O03: For Contains(x, Reals), as_set() should return Reals (the set itself), not Contains(x, Reals)
    O03 [A vs C vs D]: All patches return self.args[1], but A/B may not be callable via as_set()"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    c = Contains(x, S.Reals)
    result = c.as_set()
    # Check if result is identical to S.Reals
    return {'is_reals': result is S.Reals, 'type': type(result).__name__}


def probe_b1g0_04_contains_integers_returns_integers():
    """O04: For Contains(x, S.Integers), as_set() should return S.Integers
    O04 [A vs C vs D]: Same as O03 but for Integers"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    c = Contains(x, S.Integers)
    result = c.as_set()
    return {'is_integers': result is S.Integers, 'type': type(result).__name__}


def probe_b1g0_05_not_implemented_error():
    """O06: Contains.as_set() should not raise NotImplementedError but should return the appropriate set object
    O06 [A vs C vs D]: Unchanged code raises NotImplementedError; patches should not"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    c = Contains(x, S.Reals)
    try:
        result = c.as_set()
        return {'raised_not_implemented': False, 'result_type': type(result).__name__}
    except NotImplementedError:
        return {'raised_not_implemented': True}
    except Exception as e:
        return {'raised_other': type(e).__name__}


def probe_b1g0_06_eq_as_set_preserved():
    """PRESERVE: Existing functionality for Eq which already has working as_set implementation
    PRESERVE [all patches]: Should not break Eq.as_set()"""
    from sympy import Eq, S, Symbol
    x = Symbol('x')
    eq = Eq(x, 1)
    try:
        result = eq.as_set()
        return {'eq_result_type': type(result).__name__, 'eq_is_set': hasattr(result, 'is_Set') and result.is_Set}
    except Exception as e:
        return {'eq_error': type(e).__name__}


def probe_b1g0_07_and_as_set_preserved():
    """PRESERVE: Existing functionality for And which already has working as_set implementation
    PRESERVE [all patches]: Should not break And.as_set()"""
    from sympy import And, S, Symbol
    x = Symbol('x')
    and_expr = And(x > 0, x < 1)
    try:
        result = and_expr.as_set()
        return {'and_result_type': type(result).__name__, 'and_is_set': hasattr(result, 'is_Set') and result.is_Set}
    except Exception as e:
        return {'and_error': type(e).__name__}


def probe_b1g0_08_or_as_set_preserved():
    """PRESERVE: Existing functionality for Or which already has working as_set implementation
    PRESERVE [all patches]: Should not break Or.as_set()"""
    from sympy import Or, S, Symbol
    x = Symbol('x')
    or_expr = Or(x < 0, x > 1)
    try:
        result = or_expr.as_set()
        return {'or_result_type': type(result).__name__, 'or_is_set': hasattr(result, 'is_Set') and result.is_Set}
    except Exception as e:
        return {'or_error': type(e).__name__}


def probe_b1g0_09_piecewise_no_attribute_error():
    """O02: Test the original failing case - Piecewise should not raise AttributeError on as_relational
    O02 [A vs C vs D]: This is the key failure scenario from the issue"""
    from sympy import Piecewise, Contains, S, Symbol
    x = Symbol('x')
    try:
        # This should not raise AttributeError about as_relational
        pw = Piecewise((6, Contains(x, S.Reals)), (7, True))
        return {'piecewise_created': True, 'type': type(pw).__name__}
    except AttributeError as e:
        if 'as_relational' in str(e):
            return {'attribute_error_as_relational': True, 'message': str(e)}
        else:
            return {'attribute_error_other': True, 'message': str(e)}
    except Exception as e:
        return {'other_error': type(e).__name__, 'message': str(e)}


def probe_b1g0_10_contains_args_structure():
    """O01/O03/O04: Verify that as_set returns the second argument (the set) from Contains
    O10 [A vs C vs D]: All patches return self.args[1], but we verify the structure"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    c1 = Contains(x, S.Reals)
    c2 = Contains(x, S.Integers)
    c3 = Contains(x, S.Naturals)
    
    try:
        r1 = c1.as_set()
        r2 = c2.as_set()
        r3 = c3.as_set()
        return {
            'reals_arg1': type(r1).__name__,
            'integers_arg1': type(r2).__name__,
            'naturals_arg1': type(r3).__name__,
            'reals_is_reals': r1 is S.Reals,
            'integers_is_integers': r2 is S.Integers
        }
    except Exception as e:
        return {'error': type(e).__name__}


def probe_b1g0_11_contains_with_symbol():
    """O03/O04: Test with different symbols to ensure it's not dependent on symbol identity
    O11 [A vs C vs D]: Verify behavior is consistent across symbols"""
    from sympy import Contains, S, Symbol
    y = Symbol('y')
    z = Symbol('z')
    c1 = Contains(y, S.Reals)
    c2 = Contains(z, S.Integers)
    
    try:
        r1 = c1.as_set()
        r2 = c2.as_set()
        return {
            'y_reals': r1 is S.Reals,
            'z_integers': r2 is S.Integers,
            'y_type': type(r1).__name__,
            'z_type': type(r2).__name__
        }
    except Exception as e:
        return {'error': type(e).__name__}


def probe_b1g0_12_contains_nested_boolean():
    """PRESERVE: Test that Contains inside boolean expressions still works
    PRESERVE [all patches]: Should not break nested usage"""
    from sympy import Contains, And, S, Symbol
    x = Symbol('x')
    # Create a more complex boolean expression containing Contains
    expr = And(Contains(x, S.Reals), x > 0)
    try:
        # This should work regardless of Contains.as_set implementation
        result = expr.as_set()
        return {'nested_result_type': type(result).__name__, 'success': True}
    except Exception as e:
        return {'nested_error': type(e).__name__}


def probe_b1g0_13_contains_eval_behavior():
    """O01/O06: Test that Contains.eval still works as before (should not be affected by as_set change)
    O13 [A vs C vs D]: Verify eval behavior is preserved"""
    from sympy import Contains, S, Integer, Symbol
    i = Symbol('i', integer=True)
    # This should evaluate to Contains(i, Naturals) - unevaluated
    c = Contains(i, S.Naturals)
    # This should evaluate to True
    c_true = Contains(Integer(2), S.Integers)
    # This should evaluate to False
    c_false = Contains(Integer(-2), S.Naturals)
    
    return {
        'unevaluated_type': type(c).__name__,
        'true_result': c_true,
        'false_result': c_false,
        'true_is_true': c_true is S.true,
        'false_is_false': c_false is S.false
    }


def probe_b1g0_14_contains_as_set_docstring():
    """O03/O04: Verify docstring examples work (if docstring is present)
    O14 [C vs D]: Patches C and D add docstrings with examples"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    # Try to run the example from docstring
    try:
        c = Contains(x, S.Reals)
        result = c.as_set()
        # Check if it matches expected behavior
        return {'doc_example_works': result is S.Reals, 'result': type(result).__name__}
    except Exception as e:
        return {'doc_example_error': type(e).__name__}


def probe_b1g0_15_contains_with_complex_set():
    """O01/O03/O04: Test with a more complex set like Interval
    O15 [A vs C vs D]: Verify behavior with non-trivial sets"""
    from sympy import Contains, Interval, Symbol
    x = Symbol('x')
    interval = Interval(0, 1)
    c = Contains(x, interval)
    try:
        result = c.as_set()
        return {
            'interval_result_type': type(result).__name__,
            'interval_is_interval': hasattr(result, 'is_Interval') and result.is_Interval,
            'interval_equal': result == interval
        }
    except Exception as e:
        return {'interval_error': type(e).__name__}


def probe_b1g0_16_contains_multiple_args():
    """O01: Test Contains with more than 2 args (though normally it shouldn't have)
    O16 [A vs C vs D]: Verify robustness with edge cases"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    # Contains normally takes 2 args, but test what happens if we force more
    # This tests the args[1] access pattern used in patches
    try:
        # We can't easily create Contains with >2 args, so test normal case thoroughly
        c = Contains(x, S.Reals)
        # Verify args structure
        args_len = len(c.args)
        arg1_type = type(c.args[1]).__name__ if len(c.args) > 1 else 'none'
        return {'args_length': args_len, 'arg1_type': arg1_type}
    except Exception as e:
        return {'args_error': type(e).__name__}


def probe_b1g0_17_piecewise_with_integers():
    """O04: Test the Piecewise failure case with Integers instead of Reals
    O17 [A vs C vs D]: Original issue was with Reals, but should work for Integers too"""
    from sympy import Piecewise, Contains, S, Symbol
    x = Symbol('x')
    try:
        pw = Piecewise((6, Contains(x, S.Integers)), (7, True))
        return {'integers_piecewise_created': True}
    except AttributeError as e:
        if 'as_relational' in str(e):
            return {'integers_attribute_error': True}
        else:
            return {'integers_other_attr_error': True}
    except Exception as e:
        return {'integers_other_error': type(e).__name__}


def probe_b1g0_18_contains_as_set_identity():
    """O03/O04: Test that as_set returns exactly the same object (identity), not a copy
    O18 [A vs C vs D]: Important for performance and equality"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    c1 = Contains(x, S.Reals)
    c2 = Contains(x, S.Integers)
    
    try:
        r1 = c1.as_set()
        r2 = c2.as_set()
        return {
            'reals_identity': r1 is S.Reals,
            'integers_identity': r2 is S.Integers,
            'reals_same_as_S_Reals': r1 == S.Reals,
            'integers_same_as_S_Integers': r2 == S.Integers
        }
    except Exception as e:
        return {'identity_error': type(e).__name__}




def probe_b1g1_01_returns_set_object():
    """O01: Contains.as_set() should return a proper Set object (not a BooleanFunction)
    O01 [A vs C vs D]: Patch A/B use _eval_as_set (which may not be called), while C/D implement as_set directly"""
    from sympy import Contains, S
    x = S.Symbol('x')
    result = Contains(x, S.Reals).as_set()
    # Observe type and whether it's a Set instance
    return {'type': type(result).__name__, 'is_set': hasattr(result, 'is_Set') and result.is_Set}

def probe_b1g1_02_has_as_relational():
    """O02: The returned Set object should have an as_relational method that can be called with a symbol argument
    O02 [A vs C vs D]: Patches differ in whether as_set is implemented and thus whether the returned object has as_relational"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    try:
        s = Contains(x, S.Reals).as_set()
        # Check if as_relational exists and is callable
        has_method = hasattr(s, 'as_relational') and callable(getattr(s, 'as_relational'))
        if has_method:
            # Try to call it with x
            rel = s.as_relational(x)
            return {'has_as_relational': True, 'relational_type': type(rel).__name__}
        else:
            return {'has_as_relational': False}
    except Exception as e:
        return {'has_as_relational': False, 'error': type(e).__name__}

def probe_b1g1_03_contains_reals_returns_reals():
    """O03: For Contains(x, Reals), as_set() should return Reals (the set itself), not Contains(x, Reals)
    O03 [A vs C vs D]: All patches return self.args[1], but A/B use _eval_as_set which may not be called by as_set"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    result = Contains(x, S.Reals).as_set()
    # Check if result is exactly S.Reals
    return {'is_reals': result is S.Reals, 'type': type(result).__name__}

def probe_b1g1_04_contains_integers_returns_integers():
    """O04: For Contains(x, S.Integers), as_set() should return S.Integers
    O04 [A vs C vs D]: Same as O03 but with Integers"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    result = Contains(x, S.Integers).as_set()
    return {'is_integers': result is S.Integers, 'type': type(result).__name__}

def probe_b1g1_05_not_implemented_error():
    """O06: Contains.as_set() should not raise NotImplementedError but should return the appropriate set object
    O06 [A vs C vs D]: Patch C/D replace NotImplementedError with return, while A/B add _eval_as_set but keep as_set unimplemented"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    try:
        result = Contains(x, S.Reals).as_set()
        return {'raised_not_implemented': False, 'result_type': type(result).__name__}
    except NotImplementedError:
        return {'raised_not_implemented': True}
    except Exception as e:
        return {'raised_not_implemented': False, 'other_error': type(e).__name__}

def probe_b1g1_06_piecewise_integration():
    """PRESERVE: Existing functionality for Piecewise with other Boolean expressions like Eq, And, Or must be preserved
    PRESERVE [A vs C vs D]: Test that Eq.as_set still works (unchanged code path)"""
    from sympy import Piecewise, Eq, Symbol, S
    x = Symbol('x')
    # This should work regardless of Contains changes
    try:
        # Create Piecewise with Eq condition - should not depend on Contains
        p = Piecewise((1, Eq(x, 0)), (2, True))
        # This triggers as_set on the Eq condition
        # Note: In unchanged code, Eq.as_set() works and returns a FiniteSet
        eq_cond = Eq(x, 0)
        as_set_result = eq_cond.as_set()
        return {'eq_as_set_works': True, 'eq_set_type': type(as_set_result).__name__}
    except Exception as e:
        return {'eq_as_set_works': False, 'error': type(e).__name__}

def probe_b1g1_07_and_condition_still_works():
    """PRESERVE: Existing functionality for And conditions must be preserved
    PRESERVE [A vs C vs D]: Test And.as_set still works"""
    from sympy import And, Eq, Symbol, S
    x = Symbol('x')
    try:
        and_cond = And(Eq(x, 0), Eq(x, 1))
        as_set_result = and_cond.as_set()
        return {'and_as_set_works': True, 'and_set_type': type(as_set_result).__name__}
    except Exception as e:
        return {'and_as_set_works': False, 'error': type(e).__name__}

def probe_b1g1_08_or_condition_still_works():
    """PRESERVE: Existing functionality for Or conditions must be preserved
    PRESERVE [A vs C vs D]: Test Or.as_set still works"""
    from sympy import Or, Eq, Symbol, S
    x = Symbol('x')
    try:
        or_cond = Or(Eq(x, 0), Eq(x, 1))
        as_set_result = or_cond.as_set()
        return {'or_as_set_works': True, 'or_set_type': type(as_set_result).__name__}
    except Exception as e:
        return {'or_as_set_works': False, 'error': type(e).__name__}

def probe_b1g1_09_contains_with_symbolic_set():
    """O03/O04 edge case: Contains with symbolic set that isn't Reals/Integers
    O03/O04 [A vs C vs D]: All patches return self.args[1], but behavior with non-standard sets may differ"""
    from sympy import Contains, Symbol, Interval
    x = Symbol('x')
    try:
        # Use Interval instead of Reals/Integers
        interval = Interval(0, 1)
        result = Contains(x, interval).as_set()
        return {'interval_result_is_same': result is interval, 'type': type(result).__name__}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_b1g1_10_contains_with_complex_set():
    """O01/O03 edge case: Contains with complex set like S.Complexes
    O01/O03 [A vs C vs D]: Test behavior with Complexes"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    try:
        result = Contains(x, S.Complexes).as_set()
        return {'complexes_result_is_same': result is S.Complexes, 'type': type(result).__name__}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_b1g1_11_piecewise_contains_failure_case():
    """O02/O05: The specific failure case from the issue - Piecewise with Contains should work
    O02/O05 [A vs C vs D]: This is the main test case that should now work without AttributeError"""
    from sympy import Piecewise, Contains, S, Symbol
    x = Symbol('x')
    try:
        # This is the exact failing example from the issue
        p = Piecewise((6, Contains(x, S.Reals)), (7, True))
        # If successful, we get a Piecewise object
        return {'piecewise_created': True, 'type': type(p).__name__}
    except AttributeError as e:
        if 'as_relational' in str(e):
            return {'piecewise_created': False, 'attribute_error': True}
        else:
            return {'piecewise_created': False, 'other_attribute_error': True}
    except Exception as e:
        return {'piecewise_created': False, 'other_error': type(e).__name__}

def probe_b1g1_12_contains_args_access():
    """O03/O04 internal check: Verify that args[1] is indeed the set being returned
    O03/O04 [A vs C vs D]: All patches return self.args[1], but need to verify it's correct"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    c = Contains(x, S.Reals)
    try:
        result = c.as_set()
        # Check if result equals the second argument
        args1 = c.args[1]
        return {'args1_is_result': result is args1, 'args1_type': type(args1).__name__}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_b1g1_13_contains_with_nested_boolean():
    """O05: Preserve existing functionality - test Contains inside And/Or doesn't break
    O05 [A vs C vs D]: Test composition with other boolean functions"""
    from sympy import Contains, And, S, Symbol
    x = Symbol('x')
    try:
        # Create And containing Contains
        compound = And(Contains(x, S.Reals), S.true)
        # This should still work and not depend on Contains.as_set
        return {'and_contains_works': True, 'type': type(compound).__name__}
    except Exception as e:
        return {'and_contains_works': False, 'error': type(e).__name__}

def probe_b1g1_14_contains_eval_behavior():
    """O01/O06: Test that Contains.eval still works correctly (shouldn't be affected)
    O01/O06 [A vs C vs D]: eval behavior should be preserved"""
    from sympy import Contains, S, Integer
    try:
        # This should evaluate to True/False
        result = Contains(Integer(2), S.Integers)
        return {'eval_result': str(result), 'is_boolean': result in (S.true, S.false)}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_b1g1_15_contains_with_non_set():
    """O01 edge case: Contains with non-Set argument should still raise TypeError (preserved behavior)
    PRESERVE [A vs C vs D]: Error handling should be unchanged"""
    from sympy import Contains, Symbol
    x = Symbol('x')
    try:
        # This should raise TypeError in unchanged code
        Contains(x, x).as_set()
        return {'no_type_error': True}
    except TypeError:
        return {'type_error_raised': True}
    except Exception as e:
        return {'other_error': type(e).__name__}

def probe_b1g1_16_contains_as_set_docstring():
    """O03/O04 documentation: Check if docstring is present (C and D have it, A/B don't)
    O03/O04 [C vs D]: Docstring differences between patches"""
    from sympy import Contains
    try:
        doc = Contains.as_set.__doc__
        if doc and 'Reals' in doc and 'Integers' in doc:
            return {'has_docstring_with_examples': True}
        else:
            return {'has_docstring_with_examples': False, 'doc_length': len(doc) if doc else 0}
    except Exception as e:
        return {'doc_access_error': type(e).__name__}

def probe_b1g1_17_contains_with_empty_set():
    """O03/O04 edge case: Contains with EmptySet
    O03/O04 [A vs C vs D]: Behavior with S.EmptySet"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    try:
        result = Contains(x, S.EmptySet).as_set()
        return {'emptyset_result': result is S.EmptySet, 'type': type(result).__name__}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_b1g1_18_contains_method_resolution():
    """O01/O06: Check if as_set method is actually bound to Contains class
    O01/O06 [A vs C vs D]: Patch A/B add _eval_as_set but don't implement as_set, so method resolution differs"""
    from sympy import Contains
    try:
        # Check if as_set is defined on Contains
        as_set_method = getattr(Contains, 'as_set', None)
        return {'as_set_defined': as_set_method is not None, 'method_type': type(as_set_method).__name__ if as_set_method else None}
    except Exception as e:
        return {'error': type(e).__name__}




def probe_b1g2_01_returns_set_object():
    """O01: Contains.as_set() should return a proper Set object (not a BooleanFunction)
    O01 [A vs C vs D]: Patch A/B use _eval_as_set (which may not be called by public API), while C/D implement as_set directly"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    c = Contains(x, S.Reals)
    result = c.as_set()
    # Observe type and whether it's a Set instance
    return {'type': type(result).__name__, 'is_set': hasattr(result, 'is_Set') and result.is_Set}

def probe_b1g2_02_has_as_relational():
    """O02: The returned Set object should have an as_relational method that can be called with a symbol argument
    O02 [A vs C vs D]: Different implementations affect whether as_relational exists on the returned object"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    c = Contains(x, S.Reals)
    s = c.as_set()
    # Check if as_relational exists and is callable
    has_method = hasattr(s, 'as_relational') and callable(getattr(s, 'as_relational', None))
    return {'has_as_relational': has_method, 'type': type(s).__name__}

def probe_b1g2_03_reals_returns_reals():
    """O03: For Contains(x, Reals), as_set() should return Reals (the set itself), not Contains(x, Reals)
    O03 [A vs C vs D]: All patches return self.args[1], but behavior differs based on whether as_set is implemented"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    c = Contains(x, S.Reals)
    result = c.as_set()
    # Check if result is identical to S.Reals
    return {'is_reals': result is S.Reals, 'type': type(result).__name__}

def probe_b1g2_04_integers_returns_integers():
    """O04: For Contains(x, S.Integers), as_set() should return S.Integers
    O04 [A vs C vs D]: Same as O03 but for Integers"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    c = Contains(x, S.Integers)
    result = c.as_set()
    return {'is_integers': result is S.Integers, 'type': type(result).__name__}

def probe_b1g2_05_preserve_eq_as_set():
    """PRESERVE: Existing functionality for Eq should still work (Eq already has working as_set)
    PRESERVE [A vs C vs D]: All patches should preserve existing Eq behavior"""
    from sympy import Eq, S, Symbol
    x = Symbol('x')
    eq = Eq(x, 1)
    try:
        result = eq.as_set()
        return {'success': True, 'type': type(result).__name__, 'is_set': hasattr(result, 'is_Set') and result.is_Set}
    except Exception as e:
        return {'success': False, 'error': type(e).__name__}

def probe_b1g2_06_preserve_and_as_set():
    """PRESERVE: Existing functionality for And should still work (And already has working as_set)
    PRESERVE [A vs C vs D]: All patches should preserve existing And behavior"""
    from sympy import And, S, Symbol
    x = Symbol('x')
    and_expr = And(x > 0, x < 1)
    try:
        result = and_expr.as_set()
        return {'success': True, 'type': type(result).__name__, 'is_set': hasattr(result, 'is_Set') and result.is_Set}
    except Exception as e:
        return {'success': False, 'error': type(e).__name__}

def probe_b1g2_07_preserve_or_as_set():
    """PRESERVE: Existing functionality for Or should still work (Or already has working as_set)
    PRESERVE [A vs C vs D]: All patches should preserve existing Or behavior"""
    from sympy import Or, S, Symbol
    x = Symbol('x')
    or_expr = Or(x < 0, x > 1)
    try:
        result = or_expr.as_set()
        return {'success': True, 'type': type(result).__name__, 'is_set': hasattr(result, 'is_Set') and result.is_Set}
    except Exception as e:
        return {'success': False, 'error': type(e).__name__}

def probe_b1g2_08_no_notimplementederror():
    """O06: Contains.as_set() should not raise NotImplementedError but should return appropriate set object
    O06 [A vs C vs D]: Patch A/B use _eval_as_set which may not be called, leading to NotImplementedError; C/D fix this"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    c = Contains(x, S.Reals)
    try:
        result = c.as_set()
        return {'raised_notimplemented': False, 'result_type': type(result).__name__}
    except NotImplementedError:
        return {'raised_notimplemented': True}
    except Exception as e:
        return {'raised_other': type(e).__name__}

def probe_b1g2_09_as_relational_callable():
    """O02: The returned Set object should have an as_relational method that can be called with a symbol argument
    O02 [A vs C vs D]: Test actual call to as_relational"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    y = Symbol('y')
    c = Contains(x, S.Reals)
    s = c.as_set()
    if hasattr(s, 'as_relational') and callable(getattr(s, 'as_relational')):
        try:
            rel = s.as_relational(y)
            return {'as_relational_success': True, 'rel_type': type(rel).__name__}
        except Exception as e:
            return {'as_relational_success': False, 'error': type(e).__name__}
    else:
        return {'as_relational_success': False, 'has_method': False}

def probe_b1g2_10_nested_contains():
    """O01/O03/O04: Test nested Contains scenarios to see if behavior propagates correctly
    O01/O03/O04 [A vs C vs D]: Different patch approaches may handle nested cases differently"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    y = Symbol('y')
    # Contains(x, Contains(y, S.Reals)) - though this is invalid, test basic containment
    c = Contains(x, S.Reals)
    result = c.as_set()
    # Check if result is a Set and can be used in further operations
    return {'result_is_set': hasattr(result, 'is_Set') and result.is_Set, 'result': type(result).__name__}

def probe_b1g2_11_piecewise_integration():
    """O01/O02/O03/O04: Test the original failing case from the issue
    O01/O02/O03/O04 [A vs C vs D]: This is the core failure case that must be fixed"""
    from sympy import Contains, S, Symbol, Piecewise
    x = Symbol('x')
    try:
        # This should not raise AttributeError about as_relational
        pw = Piecewise((6, Contains(x, S.Reals)), (7, True))
        # If we get here, the piecewise construction succeeded
        return {'piecewise_created': True, 'type': type(pw).__name__}
    except AttributeError as e:
        if 'as_relational' in str(e):
            return {'piecewise_created': False, 'as_relational_error': True}
        else:
            return {'piecewise_created': False, 'other_attribute_error': str(e)}
    except Exception as e:
        return {'piecewise_created': False, 'other_error': type(e).__name__}

def probe_b1g2_12_complex_set():
    """O03/O04: Test with more complex sets like Union or Interval
    O03/O04 [A vs C vs D]: Verify behavior with non-trivial sets"""
    from sympy import Contains, Interval, Union, S, Symbol
    x = Symbol('x')
    # Contains(x, Interval(0, 1))
    interval = Interval(0, 1)
    c = Contains(x, interval)
    result = c.as_set()
    return {'result_is_interval': type(result).__name__ == 'Interval', 'result_type': type(result).__name__}

def probe_b1g2_13_empty_set():
    """O01/O06: Test with EmptySet to ensure no special handling breaks
    O01/O06 [A vs C vs D]: Edge case with empty set"""
    from sympy import Contains, S, Symbol, EmptySet
    x = Symbol('x')
    c = Contains(x, S.EmptySet)
    try:
        result = c.as_set()
        return {'result': type(result).__name__, 'is_emptyset': result is S.EmptySet}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_b1g2_14_universal_set():
    """O03/O04: Test with UniversalSet
    O03/O04 [A vs C vs D]: Another edge case set"""
    from sympy import Contains, S, Symbol, UniversalSet
    x = Symbol('x')
    c = Contains(x, S.UniversalSet)
    try:
        result = c.as_set()
        return {'result': type(result).__name__, 'is_universalset': result is S.UniversalSet}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_b1g2_15_symbolic_set():
    """O01/O06: Test with symbolic set parameter (not concrete like Reals)
    O01/O06 [A vs C vs D]: Verify behavior with generic Set instances"""
    from sympy import Contains, S, Symbol, Set
    x = Symbol('x')
    s = Symbol('s', cls=Set)
    c = Contains(x, s)
    try:
        result = c.as_set()
        return {'result': type(result).__name__, 'is_symbol': result is s}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_b1g2_16_multiple_args():
    """O01/O06: Test Contains with multiple arguments (though it should only take 2)
    O01/O06 [A vs C vs D]: Boundary case"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    y = Symbol('y')
    # Contains should only accept 2 args, but test what happens
    try:
        c = Contains(x, S.Reals, y)  # This should fail in eval
        result = c.as_set()
        return {'three_arg_success': True, 'result_type': type(result).__name__}
    except TypeError:
        return {'three_arg_error': True, 'error_type': 'TypeError'}
    except Exception as e:
        return {'three_arg_other_error': type(e).__name__}

def probe_b1g2_17_non_set_argument():
    """O06: Test error handling when second argument is not a Set (should raise TypeError in eval)
    O06 [A vs C vs D]: Verify error behavior is preserved"""
    from sympy import Contains, Symbol
    x = Symbol('x')
    y = Symbol('y')
    try:
        c = Contains(x, y)  # y is not a Set
        return {'contains_created': True, 'type': type(c).__name__}
    except TypeError:
        return {'type_error_raised': True}
    except Exception as e:
        return {'other_error': type(e).__name__}

def probe_b1g2_18_boolean_evaluation():
    """PRESERVE: Test that Contains evaluation still works for simple cases
    PRESERVE [A vs C vs D]: Basic boolean evaluation should be unchanged"""
    from sympy import Contains, S, Integer
    try:
        result = Contains(Integer(2), S.Integers)
        return {'eval_result': result, 'type': type(result).__name__}
    except Exception as e:
        return {'error': type(e).__name__}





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
