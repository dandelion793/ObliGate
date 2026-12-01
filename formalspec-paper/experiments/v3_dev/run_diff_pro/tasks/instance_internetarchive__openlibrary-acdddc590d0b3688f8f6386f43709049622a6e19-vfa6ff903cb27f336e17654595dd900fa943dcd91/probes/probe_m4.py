import web
from openlibrary.solr.data_provider import get_data_provider, DataProvider, LegacyDataProvider, BetterDataProvider


def probe_01_constructor_params():
    """O01: DataProvider constructor accepts optional site, db, and ia_db parameters.
    All patches should allow instantiation with these parameters without error.
    """
    # Try to instantiate DataProvider with all three optional params
    try:
        dp = DataProvider(site="mock_site", db="mock_db", ia_db="mock_ia_db")
        return {"has_site": hasattr(dp, "site"), "has_db": hasattr(dp, "db"), "has_ia_db": hasattr(dp, "ia_db")}
    except TypeError:
        return "constructor_rejected_optional_params"


def probe_02_legacy_constructor_params():
    """O01: LegacyDataProvider constructor accepts optional site, db, and ia_db parameters.
    Some patches add these params, others don't. This probes whether they're accepted.
    """
    try:
        lp = LegacyDataProvider(site="mock_site", db="mock_db", ia_db="mock_ia_db")
        return {"has_site": hasattr(lp, "site"), "has_db": hasattr(lp, "db"), "has_ia_db": hasattr(lp, "ia_db")}
    except TypeError:
        return "legacy_constructor_rejected_optional_params"


def probe_03_better_constructor_params():
    """O01: BetterDataProvider constructor accepts optional site, db, and ia_db parameters.
    Critical for dependency injection - patches differ on signature and handling.
    """
    try:
        bp = BetterDataProvider(site="mock_site", db="mock_db", ia_db="mock_ia_db")
        return {"has_site": hasattr(bp, "site"), "has_db": hasattr(bp, "db"), "has_ia_db": hasattr(bp, "ia_db")}
    except TypeError:
        return "better_constructor_rejected_optional_params"


def probe_04_clear_cache_abstract():
    """O03: DataProvider.clear_cache() raises NotImplementedError when called directly.
    This is the abstract base behavior that must be preserved.
    """
    dp = DataProvider()
    try:
        dp.clear_cache()
        return "no_exception_raised"
    except NotImplementedError:
        return "not_implemented_error"
    except Exception as e:
        return f"other_exception_{type(e).__name__}"


def probe_05_legacy_clear_cache():
    """O03: LegacyDataProvider.clear_cache() is a no-op (doesn't raise error).
    Most patches implement this as pass, but some might not have the method at all.
    """
    try:
        lp = LegacyDataProvider()
        lp.clear_cache()
        return "no_exception"
    except AttributeError:
        return "method_missing"
    except Exception as e:
        return f"exception_{type(e).__name__}"


def probe_06_better_clear_cache_exists():
    """O03: BetterDataProvider.clear_cache() exists and can be called without error.
    Patches differ on whether this method is implemented and what it does.
    """
    try:
        bp = BetterDataProvider()
        bp.clear_cache()
        return "no_exception"
    except AttributeError:
        return "method_missing"
    except Exception as e:
        return f"exception_{type(e).__name__}"


def probe_07_get_data_provider_signature():
    """O01: get_data_provider() accepts site, db, and ia_db parameters.
    Patches differ on whether the factory function signature supports dependency injection.
    """
    try:
        # Try calling with site parameter - this will fail on patches that don't support it
        dp = get_data_provider(type="default", site="mock_site")
        return "accepted_site_param"
    except TypeError as e:
        if "site" in str(e) or "unexpected" in str(e):
            return "rejected_site_param"
        else:
            return f"other_type_error_{str(e)}"
    except Exception as e:
        return f"other_exception_{type(e).__name__}"


def probe_08_cache_behavior_before_clear():
    """O02: Repeated get_document calls with same key return cached result (no redundant fetches).
    We need to observe caching behavior by checking if site access happens multiple times.
    Since we can't directly observe internal state, we'll use web.ctx.site mocking pattern.
    """
    # Set up a mock site that counts calls
    class MockSite:
        def __init__(self):
            self.get_many_count = 0
            
        def get_many(self, keys):
            self.get_many_count += 1
            return []
    
    # Create BetterDataProvider with mock site
    try:
        mock_site = MockSite()
        bp = BetterDataProvider(site=mock_site)
        
        # First call
        bp.get_document("/books/OL1M")
        
        # Second call with same key
        bp.get_document("/books/OL1M")
        
        return {"get_many_count": mock_site.get_many_count}
    except Exception as e:
        return f"exception_{type(e).__name__}"


def probe_09_cache_behavior_after_clear():
    """O03: After clear_cache(), subsequent get_document calls perform fresh fetches.
    This tests the cache clearing behavior - critical difference between patches.
    """
    # Set up a mock site that counts calls
    class MockSite:
        def __init__(self):
            self.get_many_count = 0
            
        def get_many(self, keys):
            self.get_many_count += 1
            return []
    
    try:
        mock_site = MockSite()
        bp = BetterDataProvider(site=mock_site)
        
        # First call
        bp.get_document("/books/OL1M")
        
        # Clear cache
        bp.clear_cache()
        
        # Second call after clear
        bp.get_document("/books/OL1M")
        
        return {"get_many_count": mock_site.get_many_count}
    except AttributeError:
        return "clear_cache_method_missing"
    except Exception as e:
        return f"exception_{type(e).__name__}"


def probe_10_better_provider_caches_exist():
    """O02: BetterDataProvider maintains internal caches (cache, metadata_cache, etc.).
    Some patches add caching to LegacyDataProvider, others don't - this probes BetterDataProvider's caches.
    """
    bp = BetterDataProvider()
    return {
        "has_cache": hasattr(bp, "cache"),
        "has_metadata_cache": hasattr(bp, "metadata_cache"),
        "has_redirect_cache": hasattr(bp, "redirect_cache"),
        "has_edition_keys_cache": hasattr(bp, "edition_keys_of_works_cache")
    }


def probe_11_legacy_provider_caching():
    """PRESERVE: LegacyDataProvider does NOT implement caching in unchanged code.
    This probes whether patches incorrectly add caching to LegacyDataProvider.
    """
    lp = LegacyDataProvider()
    return {
        "has_cache_attr": hasattr(lp, "cache"),
        "get_document_calls_site": "withKey" in str(lp._withKey) if hasattr(lp, "_withKey") else False
    }


def probe_12_get_data_provider_default_behavior():
    """PRESERVE: get_data_provider() with no parameters returns BetterDataProvider instance.
    This ensures backward compatibility is maintained across patches.
    """
    try:
        dp = get_data_provider()
        return type(dp).__name__
    except Exception as e:
        return f"exception_{type(e).__name__}"


def probe_13_get_data_provider_legacy_behavior():
    """PRESERVE: get_data_provider(type="legacy") returns LegacyDataProvider instance.
    Critical for backward compatibility - all patches should maintain this.
    """
    try:
        dp = get_data_provider(type="legacy")
        return type(dp).__name__
    except Exception as e:
        return f"exception_{type(e).__name__}"


def probe_14_clear_cache_on_legacy():
    """O03: LegacyDataProvider.clear_cache() is safe to call (no side effects).
    Some patches implement it as pass, others might not have it, or might do something unexpected.
    """
    try:
        lp = LegacyDataProvider()
        # Call clear_cache multiple times to check idempotency
        lp.clear_cache()
        lp.clear_cache()
        return "idempotent_no_exception"
    except AttributeError:
        return "method_missing"
    except Exception as e:
        return f"exception_{type(e).__name__}"


def probe_15_better_provider_cache_clearing_effect():
    """O03: BetterDataProvider.clear_cache() actually clears all caches.
    We'll check if caches are empty after calling clear_cache().
    """
    try:
        bp = BetterDataProvider()
        # Prime some caches
        bp.cache["/test"] = {"key": "/test"}
        bp.metadata_cache["test_id"] = {"identifier": "test_id"}
        bp.redirect_cache["/test"] = ["/redirect"]
        bp.edition_keys_of_works_cache["/work"] = ["/edition"]
        
        # Clear cache
        bp.clear_cache()
        
        return {
            "cache_empty": len(bp.cache) == 0,
            "metadata_cache_empty": len(bp.metadata_cache) == 0,
            "redirect_cache_empty": len(bp.redirect_cache) == 0,
            "edition_cache_empty": len(bp.edition_keys_of_works_cache) == 0
        }
    except AttributeError as e:
        return f"attribute_error_{str(e)}"
    except Exception as e:
        return f"exception_{type(e).__name__}"


def probe_16_get_data_provider_with_ia_db():
    """O01: get_data_provider() accepts ia_db parameter and passes it through.
    Patches differ on whether ia_db is properly handled in the factory function.
    """
    try:
        # Try with ia_db parameter only
        dp = get_data_provider(ia_db="test_db")
        # Check if the provider has ia_db attribute (if it's BetterDataProvider)
        if hasattr(dp, "ia_db"):
            return {"ia_db_set": dp.ia_db == "test_db"}
        else:
            return {"ia_db_not_available": True}
    except Exception as e:
        return f"exception_{type(e).__name__}"


def probe_17_data_provider_inheritance():
    """PRESERVE: LegacyDataProvider and BetterDataProvider inherit from DataProvider.
    This ensures the interface contract is maintained.
    """
    lp = LegacyDataProvider()
    bp = BetterDataProvider()
    return {
        "legacy_is_instance_of_dp": isinstance(lp, DataProvider),
        "better_is_instance_of_dp": isinstance(bp, DataProvider)
    }


def probe_18_clear_cache_interface_consistency():
    """O03: All concrete data providers implement clear_cache() method.
    This checks interface consistency across implementations.
    """
    try:
        lp = LegacyDataProvider()
        bp = BetterDataProvider()
        
        lp_has = hasattr(lp, "clear_cache") and callable(getattr(lp, "clear_cache"))
        bp_has = hasattr(bp, "clear_cache") and callable(getattr(bp, "clear_cache"))
        
        return {"legacy_has_clear_cache": lp_has, "better_has_clear_cache": bp_has}
    except Exception as e:
        return f"exception_{type(e).__name__}"


def probe_19_get_data_provider_type_parameter():
    """PRESERVE: get_data_provider() accepts type parameter and returns correct implementation.
    This ensures the factory pattern works correctly.
    """
    try:
        default_dp = get_data_provider(type="default")
        legacy_dp = get_data_provider(type="legacy")
        
        return {
            "default_type": type(default_dp).__name__,
            "legacy_type": type(legacy_dp).__name__
        }
    except Exception as e:
        return f"exception_{type(e).__name__}"


def probe_20_dependency_injection_fallback():
    """O01: When site/db/ia_db are not provided, BetterDataProvider falls back to default initialization.
    This tests whether patches properly handle the fallback case.
    """
    try:
        # Create without any injected dependencies
        bp = BetterDataProvider()
        # Check if it has the expected attributes from default initialization
        has_default_attrs = (
            hasattr(bp, "cache") and 
            hasattr(bp, "metadata_cache") and
            hasattr(bp, "redirect_cache") and
            hasattr(bp, "edition_keys_of_works_cache")
        )
        return {"has_default_attributes": has_default_attrs}
    except Exception as e:
        return f"exception_{type(e).__name__}"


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
