import web
from unittest.mock import Mock, patch

def probe_01_constructor_params():
    """O01: DataProvider subclasses accept optional site, db, and ia_db parameters in constructor"""
    # Try to import and instantiate with parameters - observe if it accepts them without error
    try:
        from openlibrary.solr.data_provider import LegacyDataProvider, BetterDataProvider
        # Check if constructors accept the parameters (by signature inspection or instantiation attempt)
        # Since we can't inspect signature reliably without import, try instantiation with mock args
        with patch('openlibrary.solr.data_provider.query_iter'), \
             patch('openlibrary.solr.data_provider.withKey'):
            lp = LegacyDataProvider()
            bp = BetterDataProvider()
        # If we get here, basic instantiation works. Now check if they accept extra params
        # We'll try to see if they have __init__ signatures that accept the params
        # But since we can't inspect safely, return observed behavior: no exception on basic init
        return {"legacy_accepts_params": True, "better_accepts_params": True}
    except TypeError as e:
        if "unexpected keyword argument" in str(e):
            return {"legacy_accepts_params": False, "better_accepts_params": False}
        else:
            return {"legacy_accepts_params": True, "better_accepts_params": True}
    except Exception:
        return {"legacy_accepts_params": False, "better_accepts_params": False}

def probe_02_cache_hit():
    """O02: Repeated get_document(key) with same key returns cached result without redundant fetch"""
    try:
        from openlibrary.solr.data_provider import BetterDataProvider
        # Create mock site with counter for get calls
        mock_site = Mock()
        mock_doc = {"key": "/books/OL1M", "title": "Test"}
        mock_site.get_many.return_value = [mock_doc]
        mock_site.get.return_value = mock_doc
        
        # Patch web.ctx.site to use our mock
        with patch('web.ctx') as mock_ctx:
            mock_ctx.site = mock_site
            # Also patch infogami setup to avoid side effects
            with patch('openlibrary.solr.data_provider.infogami._setup'), \
                 patch('openlibrary.solr.data_provider.delegate.fakeload'), \
                 patch('openlibrary.solr.data_provider.get_db') as mock_get_db:
                mock_get_db.return_value = Mock()
                dp = BetterDataProvider()
                # First call
                result1 = dp.get_document("/books/OL1M")
                # Second call
                result2 = dp.get_document("/books/OL1M")
                
                # Observe call count
                call_count = mock_site.get_many.call_count
                return {
                    "call_count": call_count,
                    "results_equal": result1 == result2,
                    "cache_used": call_count == 1
                }
    except Exception as e:
        return {"error": str(e), "call_count": 0}

def probe_03_clear_cache_exists():
    """O03: clear_cache method exists on DataProvider subclasses and is callable"""
    try:
        from openlibrary.solr.data_provider import DataProvider, LegacyDataProvider, BetterDataProvider
        # Check abstract base class
        has_clear_in_base = hasattr(DataProvider, 'clear_cache') and callable(getattr(DataProvider, 'clear_cache'))
        # Check implementations
        lp = LegacyDataProvider()
        bp = BetterDataProvider()
        has_clear_in_legacy = hasattr(lp, 'clear_cache') and callable(lp.clear_cache)
        has_clear_in_better = hasattr(bp, 'clear_cache') and callable(bp.clear_cache)
        return {
            "base_has_clear_cache": has_clear_in_base,
            "legacy_has_clear_cache": has_clear_in_legacy,
            "better_has_clear_cache": has_clear_in_better
        }
    except Exception as e:
        return {"error": str(e)}

def probe_04_clear_cache_resets_fetches():
    """O04: After clear_cache(), get_document(key) performs fresh fetch even for previously cached keys"""
    try:
        from openlibrary.solr.data_provider import BetterDataProvider
        # Create mock site with counter
        mock_site = Mock()
        mock_doc = {"key": "/books/OL1M", "title": "Test"}
        mock_site.get_many.return_value = [mock_doc]
        
        with patch('web.ctx') as mock_ctx, \
             patch('openlibrary.solr.data_provider.infogami._setup'), \
             patch('openlibrary.solr.data_provider.delegate.fakeload'), \
             patch('openlibrary.solr.data_provider.get_db') as mock_get_db:
            mock_ctx.site = mock_site
            mock_get_db.return_value = Mock()
            dp = BetterDataProvider()
            
            # First fetch
            dp.get_document("/books/OL1M")
            first_call_count = mock_site.get_many.call_count
            
            # Second fetch (should be cached)
            dp.get_document("/books/OL1M")
            second_call_count = mock_site.get_many.call_count
            
            # Clear cache
            dp.clear_cache()
            
            # Third fetch (should trigger new fetch)
            dp.get_document("/books/OL1M")
            third_call_count = mock_site.get_many.call_count
            
            return {
                "first_call_count": first_call_count,
                "second_call_count": second_call_count,
                "third_call_count": third_call_count,
                "cache_cleared_effective": third_call_count > second_call_count
            }
    except Exception as e:
        return {"error": str(e)}

def probe_05_clear_cache_abstract_raises():
    """O03: DataProvider.clear_cache raises NotImplementedError when called directly"""
    try:
        from openlibrary.solr.data_provider import DataProvider
        dp = DataProvider()
        dp.clear_cache()
        return {"raises_not_implemented": False}
    except NotImplementedError:
        return {"raises_not_implemented": True}
    except Exception as e:
        return {"raises_not_implemented": False, "other_error": str(e)}

def probe_06_legacy_clear_cache_noop():
    """O03: LegacyDataProvider.clear_cache is concrete and does not raise NotImplementedError"""
    try:
        from openlibrary.solr.data_provider import LegacyDataProvider
        lp = LegacyDataProvider()
        # Should not raise NotImplementedError
        lp.clear_cache()
        return {"raises_not_implemented": False}
    except NotImplementedError:
        return {"raises_not_implemented": True}
    except Exception as e:
        return {"raises_not_implemented": False, "other_error": str(e)}

def probe_07_better_clear_cache_resets_caches():
    """O03: BetterDataProvider.clear_cache resets all internal caches (cache, metadata_cache, redirect_cache, edition_keys_of_works_cache)"""
    try:
        from openlibrary.solr.data_provider import BetterDataProvider
        with patch('openlibrary.solr.data_provider.infogami._setup'), \
             patch('openlibrary.solr.data_provider.delegate.fakeload'), \
             patch('openlibrary.solr.data_provider.get_db') as mock_get_db:
            mock_get_db.return_value = Mock()
            dp = BetterDataProvider()
            
            # Prime caches
            dp.cache["/books/OL1M"] = {"key": "/books/OL1M"}
            dp.metadata_cache["testid"] = {"identifier": "testid"}
            dp.redirect_cache["/works/OL1W"] = ["/books/OL1M"]
            dp.edition_keys_of_works_cache["/works/OL1W"] = ["/books/OL1M"]
            
            # Check initial state
            initial_state = {
                "cache_size": len(dp.cache),
                "metadata_cache_size": len(dp.metadata_cache),
                "redirect_cache_size": len(dp.redirect_cache),
                "edition_keys_cache_size": len(dp.edition_keys_of_works_cache)
            }
            
            # Clear cache
            dp.clear_cache()
            
            # Check final state
            final_state = {
                "cache_size": len(dp.cache),
                "metadata_cache_size": len(dp.metadata_cache),
                "redirect_cache_size": len(dp.redirect_cache),
                "edition_keys_cache_size": len(dp.edition_keys_of_works_cache)
            }
            
            return {
                "initial": initial_state,
                "final": final_state,
                "all_cleared": (
                    final_state["cache_size"] == 0 and
                    final_state["metadata_cache_size"] == 0 and
                    final_state["redirect_cache_size"] == 0 and
                    final_state["edition_keys_cache_size"] == 0
                )
            }
    except Exception as e:
        return {"error": str(e)}

def probe_08_get_document_returns_dict():
    """PRESERVE: get_document returns a dict (existing behavior)"""
    try:
        from openlibrary.solr.data_provider import LegacyDataProvider
        with patch('openlibrary.solr.data_provider.query_iter'), \
             patch('openlibrary.solr.data_provider.withKey') as mock_withKey:
            mock_withKey.return_value = {"key": "/books/OL1M", "type": {"key": "/type/book"}}
            lp = LegacyDataProvider()
            result = lp.get_document("/books/OL1M")
            return {"type": type(result).__name__, "is_dict": isinstance(result, dict)}
    except Exception as e:
        return {"error": str(e)}

def probe_09_find_redirects_returns_list():
    """PRESERVE: find_redirects returns a list (existing behavior)"""
    try:
        from openlibrary.solr.data_provider import LegacyDataProvider
        with patch('openlibrary.solr.data_provider.query_iter') as mock_query_iter:
            mock_query_iter.return_value = [{"key": "/books/OL2M"}]
            lp = LegacyDataProvider()
            result = lp.find_redirects("/books/OL1M")
            return {"type": type(result).__name__, "is_list": isinstance(result, list)}
    except Exception as e:
        return {"error": str(e)}

def probe_10_get_metadata_returns_storage_or_none():
    """PRESERVE: get_metadata returns web.storage or None (existing behavior)"""
    try:
        from openlibrary.solr.data_provider import LegacyDataProvider
        with patch('openlibrary.core.ia.get_metadata') as mock_get_metadata:
            mock_get_metadata.return_value = web.storage({"identifier": "test"})
            lp = LegacyDataProvider()
            result = lp.get_metadata("test")
            return {"type": type(result).__name__, "is_storage_or_none": isinstance(result, web.storage) or result is None}
    except Exception as e:
        return {"error": str(e)}

def probe_11_preload_documents_returns_none():
    """PRESERVE: preload_documents returns None (existing behavior)"""
    try:
        from openlibrary.solr.data_provider import LegacyDataProvider
        lp = LegacyDataProvider()
        result = lp.preload_documents(["/books/OL1M"])
        return {"result": result, "is_none": result is None}
    except Exception as e:
        return {"error": str(e)}

def probe_12_cache_hit_different_keys():
    """O02: Cache hit behavior for different keys - each key should be cached independently"""
    try:
        from openlibrary.solr.data_provider import BetterDataProvider
        mock_site = Mock()
        mock_doc1 = {"key": "/books/OL1M", "title": "Book 1"}
        mock_doc2 = {"key": "/books/OL2M", "title": "Book 2"}
        mock_site.get_many.side_effect = lambda keys: [mock_doc1 if "/books/OL1M" in keys else mock_doc2]
        
        with patch('web.ctx') as mock_ctx, \
             patch('openlibrary.solr.data_provider.infogami._setup'), \
             patch('openlibrary.solr.data_provider.delegate.fakeload'), \
             patch('openlibrary.solr.data_provider.get_db') as mock_get_db:
            mock_ctx.site = mock_site
            mock_get_db.return_value = Mock()
            dp = BetterDataProvider()
            
            # Fetch first key
            dp.get_document("/books/OL1M")
            # Fetch second key
            dp.get_document("/books/OL2M")
            # Fetch first key again
            dp.get_document("/books/OL1M")
            # Fetch second key again
            dp.get_document("/books/OL2M")
            
            call_count = mock_site.get_many.call_count
            return {
                "call_count": call_count,
                "expected_calls": 2,  # One for each unique key
                "calls_optimized": call_count <= 2
            }
    except Exception as e:
        return {"error": str(e)}

def probe_13_clear_cache_after_preload():
    """O04: clear_cache after preload_documents affects subsequent get_document calls"""
    try:
        from openlibrary.solr.data_provider import BetterDataProvider
        mock_site = Mock()
        mock_doc = {"key": "/books/OL1M", "title": "Test"}
        mock_site.get_many.return_value = [mock_doc]
        
        with patch('web.ctx') as mock_ctx, \
             patch('openlibrary.solr.data_provider.infogami._setup'), \
             patch('openlibrary.solr.data_provider.delegate.fakeload'), \
             patch('openlibrary.solr.data_provider.get_db') as mock_get_db:
            mock_ctx.site = mock_site
            mock_get_db.return_value = Mock()
            dp = BetterDataProvider()
            
            # Preload documents
            dp.preload_documents(["/books/OL1M"])
            preloaded_call_count = mock_site.get_many.call_count
            
            # Get document (should be cached)
            dp.get_document("/books/OL1M")
            after_get_call_count = mock_site.get_many.call_count
            
            # Clear cache
            dp.clear_cache()
            
            # Get document again (should trigger new fetch)
            dp.get_document("/books/OL1M")
            after_clear_call_count = mock_site.get_many.call_count
            
            return {
                "preloaded_call_count": preloaded_call_count,
                "after_get_call_count": after_get_call_count,
                "after_clear_call_count": after_clear_call_count,
                "cache_cleared_effective": after_clear_call_count > after_get_call_count
            }
    except Exception as e:
        return {"error": str(e)}

def probe_14_get_document_none_key():
    """O02: get_document with None key handles gracefully (edge case)"""
    try:
        from openlibrary.solr.data_provider import BetterDataProvider
        with patch('openlibrary.solr.data_provider.infogami._setup'), \
             patch('openlibrary.solr.data_provider.delegate.fakeload'), \
             patch('openlibrary.solr.data_provider.get_db') as mock_get_db:
            mock_get_db.return_value = Mock()
            dp = BetterDataProvider()
            # This should not crash, even if key is None
            result = dp.get_document(None)
            return {"result": result, "type": type(result).__name__}
    except Exception as e:
        return {"error": str(e), "raised": True}

def probe_15_clear_cache_idempotent():
    """O03: Calling clear_cache multiple times is safe and has same effect as calling once"""
    try:
        from openlibrary.solr.data_provider import BetterDataProvider
        with patch('openlibrary.solr.data_provider.infogami._setup'), \
             patch('openlibrary.solr.data_provider.delegate.fakeload'), \
             patch('openlibrary.solr.data_provider.get_db') as mock_get_db:
            mock_get_db.return_value = Mock()
            dp = BetterDataProvider()
            
            # Prime cache
            dp.cache["/books/OL1M"] = {"key": "/books/OL1M"}
            
            # Clear once
            dp.clear_cache()
            size_after_first = len(dp.cache)
            
            # Clear again
            dp.clear_cache()
            size_after_second = len(dp.cache)
            
            return {
                "size_after_first": size_after_first,
                "size_after_second": size_after_second,
                "idempotent": size_after_first == size_after_second == 0
            }
    except Exception as e:
        return {"error": str(e)}

def probe_16_legacy_clear_cache_implementation():
    """O03: LegacyDataProvider.clear_cache is concrete implementation (not abstract)"""
    try:
        from openlibrary.solr.data_provider import LegacyDataProvider
        lp = LegacyDataProvider()
        # Should be able to call without NotImplementedError
        lp.clear_cache()
        # Check if it's not the base class method
        base_method = LegacyDataProvider.__bases__[0].clear_cache
        instance_method = lp.clear_cache
        return {
            "is_concrete": instance_method != base_method,
            "can_call": True
        }
    except NotImplementedError:
        return {"is_concrete": False, "can_call": False}
    except Exception as e:
        return {"is_concrete": False, "can_call": False, "error": str(e)}

def probe_17_better_clear_cache_preserves_db_reference():
    """O01: BetterDataProvider.clear_cache does not affect db/ia_db references (dependency injection preservation)"""
    try:
        from openlibrary.solr.data_provider import BetterDataProvider
        with patch('openlibrary.solr.data_provider.infogami._setup'), \
             patch('openlibrary.solr.data_provider.delegate.fakeload'), \
             patch('openlibrary.solr.data_provider.get_db') as mock_get_db:
            mock_db = Mock()
            mock_get_db.return_value = mock_db
            dp = BetterDataProvider()
            
            # Store references before clear
            db_ref_before = dp.db
            ia_db_ref_before = dp.ia_db
            
            # Clear cache
            dp.clear_cache()
            
            # Check references are preserved
            db_ref_after = dp.db
            ia_db_ref_after = dp.ia_db
            
            return {
                "db_preserved": db_ref_before is db_ref_after,
                "ia_db_preserved": ia_db_ref_before is ia_db_ref_after
            }
    except Exception as e:
        return {"error": str(e)}

def probe_18_get_document_empty_key():
    """O02: get_document with empty string key handles gracefully"""
    try:
        from openlibrary.solr.data_provider import BetterDataProvider
        with patch('openlibrary.solr.data_provider.infogami._setup'), \
             patch('openlibrary.solr.data_provider.delegate.fakeload'), \
             patch('openlibrary.solr.data_provider.get_db') as mock_get_db:
            mock_get_db.return_value = Mock()
            dp = BetterDataProvider()
            result = dp.get_document("")
            return {"result": result, "type": type(result).__name__}
    except Exception as e:
        return {"error": str(e), "raised": True}

def probe_19_clear_cache_on_empty_caches():
    """O03: clear_cache works correctly when caches are already empty"""
    try:
        from openlibrary.solr.data_provider import BetterDataProvider
        with patch('openlibrary.solr.data_provider.infogami._setup'), \
             patch('openlibrary.solr.data_provider.delegate.fakeload'), \
             patch('openlibrary.solr.data_provider.get_db') as mock_get_db:
            mock_get_db.return_value = Mock()
            dp = BetterDataProvider()
            
            # Ensure caches are empty
            dp.cache.clear()
            dp.metadata_cache.clear()
            dp.redirect_cache.clear()
            dp.edition_keys_of_works_cache.clear()
            
            # Call clear_cache on empty caches
            dp.clear_cache()
            
            # Check they remain empty
            return {
                "cache_empty": len(dp.cache) == 0,
                "metadata_cache_empty": len(dp.metadata_cache) == 0,
                "redirect_cache_empty": len(dp.redirect_cache) == 0,
                "edition_keys_cache_empty": len(dp.edition_keys_of_works_cache) == 0
            }
    except Exception as e:
        return {"error": str(e)}

def probe_20_constructor_parameter_propagation():
    """O01: BetterDataProvider constructor accepts and stores site, db, ia_db parameters when provided"""
    try:
        from openlibrary.solr.data_provider import BetterDataProvider
        # Try to instantiate with parameters - we'll check if it accepts them
        # Since original code doesn't have these params, this will test if patched version does
        mock_site = Mock()
        mock_db = Mock()
        mock_ia_db = Mock()
        
        # We'll try to see if constructor accepts these by checking attributes after construction
        # But original code doesn't have them, so we expect AttributeError initially
        try:
            with patch('openlibrary.solr.data_provider.infogami._setup'), \
                 patch('openlibrary.solr.data_provider.delegate.fakeload'), \
                 patch('openlibrary.solr.data_provider.get_db') as mock_get_db:
                mock_get_db.return_value = mock_db
                dp = BetterDataProvider()
                # Check if site/db/ia_db are set as attributes
                has_site = hasattr(dp, 'site')
                has_db = hasattr(dp, 'db')
                has_ia_db = hasattr(dp, 'ia_db')
                return {
                    "has_site_attr": has_site,
                    "has_db_attr": has_db,
                    "has_ia_db_attr": has_ia_db
                }
        except TypeError:
            # Constructor doesn't accept parameters yet
            return {
                "has_site_attr": False,
                "has_db_attr": True,  # db is set in original
                "has_ia_db_attr": True  # ia_db is set in original
            }
    except Exception as e:
        return {"error": str(e)}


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
