def probe_01_has_add_permission_auto_created_view_only():
    """O01: has_add_permission in django/contrib/admin/options.py should return False when self.opts.auto_created is True and the user has only view permission (not change permission) for the related model"""
    from django.contrib.admin.options import BaseModelAdmin
    from unittest.mock import Mock
    
    # Create a mock model with auto_created=True
    mock_model = Mock()
    mock_model._meta.auto_created = True
    
    # Create a mock admin instance
    admin = BaseModelAdmin()
    admin.opts = mock_model
    
    # Create a mock request with view-only permissions
    request = Mock()
    request.user = Mock()
    
    # Mock user.has_perm to return True for view, False for change
    def mock_has_perm(perm):
        if 'view_' in perm:
            return True
        if 'change_' in perm:
            return False
        return False
    
    request.user.has_perm = mock_has_perm
    
    # Call has_add_permission - this should return False per O01
    try:
        result = admin.has_add_permission(request)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_02_has_change_permission_auto_created_view_only():
    """O02: has_change_permission in django/contrib/admin/options.py should return False when self.opts.auto_created is True and the user has only view permission (not change permission) for the related model"""
    from django.contrib.admin.options import BaseModelAdmin
    from unittest.mock import Mock
    
    # Create a mock model with auto_created=True
    mock_model = Mock()
    mock_model._meta.auto_created = True
    
    # Create a mock admin instance
    admin = BaseModelAdmin()
    admin.opts = mock_model
    
    # Create a mock request with view-only permissions
    request = Mock()
    request.user = Mock()
    
    # Mock user.has_perm to return True for view, False for change
    def mock_has_perm(perm):
        if 'view_' in perm:
            return True
        if 'change_' in perm:
            return False
        return False
    
    request.user.has_perm = mock_has_perm
    
    # Call has_change_permission - this should return False per O02
    try:
        result = admin.has_change_permission(request)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_03_has_delete_permission_auto_created_view_only():
    """O03: has_delete_permission in django/contrib/admin/options.py should return False when self.opts.auto_created is True and the user has only view permission (not change permission) for the related model"""
    from django.contrib.admin.options import BaseModelAdmin
    from unittest.mock import Mock
    
    # Create a mock model with auto_created=True
    mock_model = Mock()
    mock_model._meta.auto_created = True
    
    # Create a mock admin instance
    admin = BaseModelAdmin()
    admin.opts = mock_model
    
    # Create a mock request with view-only permissions
    request = Mock()
    request.user = Mock()
    
    # Mock user.has_perm to return True for view, False for change
    def mock_has_perm(perm):
        if 'view_' in perm:
            return True
        if 'change_' in perm:
            return False
        return False
    
    request.user.has_perm = mock_has_perm
    
    # Call has_delete_permission - this should return False per O03
    try:
        result = admin.has_delete_permission(request)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_04_has_view_permission_auto_created_view_or_change():
    """O04: has_view_permission in django/contrib/admin/options.py should continue to return True when self.opts.auto_created is True and the user has view or change permission for the related model, preserving existing behavior for users with change permission"""
    from django.contrib.admin.options import BaseModelAdmin
    from unittest.mock import Mock
    
    # Create a mock model with auto_created=True
    mock_model = Mock()
    mock_model._meta.auto_created = True
    
    # Create a mock admin instance
    admin = BaseModelAdmin()
    admin.opts = mock_model
    
    # Create a mock request with view permissions
    request = Mock()
    request.user = Mock()
    
    # Mock user.has_perm to return True for view
    def mock_has_perm(perm):
        if 'view_' in perm:
            return True
        return False
    
    request.user.has_perm = mock_has_perm
    
    # Call has_view_permission - this should return True per O04
    try:
        result = admin.has_view_permission(request)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_05_has_view_permission_auto_created_change_only():
    """O04: has_view_permission in django/contrib/admin/options.py should continue to return True when self.opts.auto_created is True and the user has change permission (but not view permission) for the related model"""
    from django.contrib.admin.options import BaseModelAdmin
    from unittest.mock import Mock
    
    # Create a mock model with auto_created=True
    mock_model = Mock()
    mock_model._meta.auto_created = True
    
    # Create a mock admin instance
    admin = BaseModelAdmin()
    admin.opts = mock_model
    
    # Create a mock request with change permissions only
    request = Mock()
    request.user = Mock()
    
    # Mock user.has_perm to return True for change, False for view
    def mock_has_perm(perm):
        if 'change_' in perm:
            return True
        if 'view_' in perm:
            return False
        return False
    
    request.user.has_perm = mock_has_perm
    
    # Call has_view_permission - this should return True per O04
    try:
        result = admin.has_view_permission(request)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_06_inline_admin_readonly_view_only():
    """O05: The inline admin for auto-created ManyToManyField models should be read-only (no add/change/delete functionality) when the user has only view permission for the related model"""
    from django.contrib.admin.helpers import InlineAdminFormSet
    from unittest.mock import Mock
    
    # Create mock inline with auto_created=True
    mock_inline = Mock()
    mock_inline.opts = Mock()
    mock_inline.opts.model = Mock()
    mock_inline.opts.model._meta.auto_created = True
    
    # Create mock formset
    mock_formset = Mock()
    
    # Create mock request with view-only permissions
    request = Mock()
    request.user = Mock()
    
    def mock_has_perm(perm):
        if 'view_' in perm:
            return True
        if 'change_' in perm:
            return False
        return False
    
    request.user.has_perm = mock_has_perm
    
    # Create InlineAdminFormSet with view-only permissions
    try:
        inline_formset = InlineAdminFormSet(
            inline=mock_inline,
            formset=mock_formset,
            fieldsets=[],
            prepopulated_fields={},
            readonly_fields=(),
            model_admin=mock_inline,
            has_add_permission=False,  # Should be False for view-only
            has_change_permission=False,  # Should be False for view-only
            has_delete_permission=False,  # Should be False for view-only
            has_view_permission=True
        )
        return {
            'has_add_permission': inline_formset.has_add_permission,
            'has_change_permission': inline_formset.has_change_permission,
            'has_delete_permission': inline_formset.has_delete_permission,
            'has_view_permission': inline_formset.has_view_permission
        }
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_07_inline_admin_editable_change_permission():
    """O06: The inline admin for auto-created ManyToManyField models should remain fully editable when the user has change permission for the related model"""
    from django.contrib.admin.helpers import InlineAdminFormSet
    from unittest.mock import Mock
    
    # Create mock inline with auto_created=True
    mock_inline = Mock()
    mock_inline.opts = Mock()
    mock_inline.opts.model = Mock()
    mock_inline.opts.model._meta.auto_created = True
    
    # Create mock formset
    mock_formset = Mock()
    
    # Create mock request with change permissions
    request = Mock()
    request.user = Mock()
    
    def mock_has_perm(perm):
        if 'change_' in perm:
            return True
        if 'view_' in perm:
            return True  # Also has view permission
        return False
    
    request.user.has_perm = mock_has_perm
    
    # Create InlineAdminFormSet with change permissions
    try:
        inline_formset = InlineAdminFormSet(
            inline=mock_inline,
            formset=mock_formset,
            fieldsets=[],
            prepopulated_fields={},
            readonly_fields=(),
            model_admin=mock_inline,
            has_add_permission=True,  # Should be True for change permission
            has_change_permission=True,  # Should be True for change permission
            has_delete_permission=True,  # Should be True for change permission
            has_view_permission=True
        )
        return {
            'has_add_permission': inline_formset.has_add_permission,
            'has_change_permission': inline_formset.has_change_permission,
            'has_delete_permission': inline_formset.has_delete_permission,
            'has_view_permission': inline_formset.has_view_permission
        }
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_08_non_auto_created_add_permission():
    """PRESERVE: Existing behavior for non-auto-created inlines must be preserved - has_add_permission should work normally"""
    from django.contrib.admin.options import BaseModelAdmin
    from unittest.mock import Mock
    
    # Create a mock model with auto_created=False
    mock_model = Mock()
    mock_model._meta.auto_created = False
    
    # Create a mock admin instance
    admin = BaseModelAdmin()
    admin.opts = mock_model
    
    # Create a mock request with change permissions
    request = Mock()
    request.user = Mock()
    
    def mock_has_perm(perm):
        if 'change_' in perm:
            return True
        if 'view_' in perm:
            return True
        return False
    
    request.user.has_perm = mock_has_perm
    
    # Call has_add_permission - should behave normally (not affected by auto_created logic)
    try:
        result = admin.has_add_permission(request)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_09_non_auto_created_change_permission():
    """PRESERVE: Existing behavior for non-auto-created inlines must be preserved - has_change_permission should work normally"""
    from django.contrib.admin.options import BaseModelAdmin
    from unittest.mock import Mock
    
    # Create a mock model with auto_created=False
    mock_model = Mock()
    mock_model._meta.auto_created = False
    
    # Create a mock admin instance
    admin = BaseModelAdmin()
    admin.opts = mock_model
    
    # Create a mock request with change permissions
    request = Mock()
    request.user = Mock()
    
    def mock_has_perm(perm):
        if 'change_' in perm:
            return True
        if 'view_' in perm:
            return True
        return False
    
    request.user.has_perm = mock_has_perm
    
    # Call has_change_permission - should behave normally (not affected by auto_created logic)
    try:
        result = admin.has_change_permission(request)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_10_non_auto_created_delete_permission():
    """PRESERVE: Existing behavior for non-auto-created inlines must be preserved - has_delete_permission should work normally"""
    from django.contrib.admin.options import BaseModelAdmin
    from unittest.mock import Mock
    
    # Create a mock model with auto_created=False
    mock_model = Mock()
    mock_model._meta.auto_created = False
    
    # Create a mock admin instance
    admin = BaseModelAdmin()
    admin.opts = mock_model
    
    # Create a mock request with change permissions
    request = Mock()
    request.user = Mock()
    
    def mock_has_perm(perm):
        if 'change_' in perm:
            return True
        if 'view_' in perm:
            return True
        return False
    
    request.user.has_perm = mock_has_perm
    
    # Call has_delete_permission - should behave normally (not affected by auto_created logic)
    try:
        result = admin.has_delete_permission(request)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_11_non_auto_created_view_permission():
    """PRESERVE: Existing behavior for non-auto-created inlines must be preserved - has_view_permission should work normally"""
    from django.contrib.admin.options import BaseModelAdmin
    from unittest.mock import Mock
    
    # Create a mock model with auto_created=False
    mock_model = Mock()
    mock_model._meta.auto_created = False
    
    # Create a mock admin instance
    admin = BaseModelAdmin()
    admin.opts = mock_model
    
    # Create a mock request with view permissions
    request = Mock()
    request.user = Mock()
    
    def mock_has_perm(perm):
        if 'view_' in perm:
            return True
        return False
    
    request.user.has_perm = mock_has_perm
    
    # Call has_view_permission - should behave normally (not affected by auto_created logic)
    try:
        result = admin.has_view_permission(request)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_12_auto_created_with_no_permissions():
    """Edge case: auto-created model with no view or change permissions should have all permissions False"""
    from django.contrib.admin.options import BaseModelAdmin
    from unittest.mock import Mock
    
    # Create a mock model with auto_created=True
    mock_model = Mock()
    mock_model._meta.auto_created = True
    
    # Create a mock admin instance
    admin = BaseModelAdmin()
    admin.opts = mock_model
    
    # Create a mock request with no permissions
    request = Mock()
    request.user = Mock()
    
    def mock_has_perm(perm):
        return False
    
    request.user.has_perm = mock_has_perm
    
    # Call all permission methods
    try:
        add_perm = admin.has_add_permission(request)
        change_perm = admin.has_change_permission(request)
        delete_perm = admin.has_delete_permission(request)
        view_perm = admin.has_view_permission(request)
        return {
            'has_add_permission': add_perm,
            'has_change_permission': change_perm,
            'has_delete_permission': delete_perm,
            'has_view_permission': view_perm
        }
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_13_auto_created_with_view_and_add_permissions():
    """Edge case: auto-created model with view permission but also add permission for related model"""
    from django.contrib.admin.options import BaseModelAdmin
    from unittest.mock import Mock
    
    # Create a mock model with auto_created=True
    mock_model = Mock()
    mock_model._meta.auto_created = True
    
    # Create a mock admin instance
    admin = BaseModelAdmin()
    admin.opts = mock_model
    
    # Create a mock request with view permission and add permission for related model
    request = Mock()
    request.user = Mock()
    
    def mock_has_perm(perm):
        # Simulate having view permission for this model, but add permission for related model
        if 'view_' in perm:
            return True
        if 'add_' in perm:
            return True
        return False
    
    request.user.has_perm = mock_has_perm
    
    # Call permission methods - add/change/delete should still be False for auto-created
    try:
        add_perm = admin.has_add_permission(request)
        change_perm = admin.has_change_permission(request)
        delete_perm = admin.has_delete_permission(request)
        view_perm = admin.has_view_permission(request)
        return {
            'has_add_permission': add_perm,
            'has_change_permission': change_perm,
            'has_delete_permission': delete_perm,
            'has_view_permission': view_perm
        }
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_14_inline_formset_with_auto_created_model():
    """O05/O06: InlineAdminFormSet behavior with auto-created model - check permissions initialization"""
    from django.contrib.admin.helpers import InlineAdminFormSet
    from unittest.mock import Mock
    
    # Create mock inline with auto_created=True
    mock_inline = Mock()
    mock_inline.opts = Mock()
    mock_inline.opts.model = Mock()
    mock_inline.opts.model._meta.auto_created = True
    
    # Create mock formset
    mock_formset = Mock()
    
    # Create mock request with view-only permissions
    request = Mock()
    request.user = Mock()
    
    def mock_has_perm(perm):
        if 'view_' in perm:
            return True
        if 'change_' in perm:
            return False
        return False
    
    request.user.has_perm = mock_has_perm
    
    # Test initialization of InlineAdminFormSet with auto-created model
    try:
        # This simulates how the admin system would initialize the formset
        # based on the permissions of the user for the related model
        inline_formset = InlineAdminFormSet(
            inline=mock_inline,
            formset=mock_formset,
            fieldsets=[],
            prepopulated_fields={},
            readonly_fields=(),
            model_admin=mock_inline,
            has_add_permission=False,
            has_change_permission=False,
            has_delete_permission=False,
            has_view_permission=True
        )
        return {
            'has_add_permission': inline_formset.has_add_permission,
            'has_change_permission': inline_formset.has_change_permission,
            'has_delete_permission': inline_formset.has_delete_permission,
            'has_view_permission': inline_formset.has_view_permission,
            'model_auto_created': mock_inline.opts.model._meta.auto_created
        }
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_15_base_model_admin_methods_exist():
    """PRESERVE: Verify that the base permission methods exist and are callable"""
    from django.contrib.admin.options import BaseModelAdmin
    from unittest.mock import Mock
    
    admin = BaseModelAdmin()
    
    # Check that the methods exist and can be called without error (even with minimal mocks)
    try:
        # Create minimal mocks for required attributes
        admin.opts = Mock()
        admin.opts.model = Mock()
        admin.opts.model._meta = Mock()
        admin.opts.model._meta.auto_created = False
        
        request = Mock()
        request.user = Mock()
        request.user.has_perm = lambda x: False
        
        # Test that methods exist and can be called
        methods = [
            'has_add_permission',
            'has_change_permission', 
            'has_delete_permission',
            'has_view_permission'
        ]
        
        results = {}
        for method_name in methods:
            method = getattr(admin, method_name, None)
            if method is not None and callable(method):
                try:
                    # Try calling with minimal args
                    result = method(request)
                    results[method_name] = type(result).__name__
                except Exception as e:
                    results[method_name] = f"ERROR: {type(e).__name__}"
            else:
                results[method_name] = "MISSING"
        
        return results
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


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
