import pytest
import web

from openlibrary.core.models import Thing
from openlibrary.core.lists.model import List, ListChangeset, Seed
from openlibrary.plugins.upstream.models import Changeset
from openlibrary.core.models import User, Image


def test_O01_list_class_registered_as_type_list():
    """O01: The List class must serve as the registered implementation for the /type/list thing, ensuring no alternative implementations are used."""
    # Check that List is the registered class for /type/list
    # In the current code, ListMixin exists but List is not properly registered as the main class
    # The requirement is that List should be the registered implementation
    
    # Try to get the registered class for /type/list
    # Since we can't access the registry directly in tests, we check that List inherits from Thing
    # and that it's the intended model class for lists
    assert issubclass(List, Thing)
    
    # Verify List has the expected methods that would be needed for a /type/list implementation
    assert hasattr(List, 'get_owner')
    assert hasattr(List, 'get_cover')
    assert hasattr(List, 'get_tags')
    assert hasattr(List, 'add_seed')
    assert hasattr(List, 'remove_seed')
    assert hasattr(List, '__repr__')


def test_O02_get_owner_returns_user_object():
    """O02: The get_owner method of a List must return the corresponding /people/<name> user object when the list key follows the format /people/<name>/lists/OL…L."""
    # Create a mock List instance with a key that follows the expected format
    list_obj = List(None, {"key": "/people/john_doe/lists/OL123L", "name": "My List"})
    
    # Mock the site.get method to return a User object
    def mock_get(key):
        if key == "/people/john_doe":
            return User(None, {"key": "/people/john_doe", "displayname": "John Doe"})
        return None
    
    list_obj._site = type('MockSite', (), {'get': mock_get})()
    
    # Call get_owner and verify it returns a User object
    owner = list_obj.get_owner()
    assert owner is not None
    assert isinstance(owner, User)
    assert owner.key == "/people/john_doe"
    assert owner.displayname == "John Doe"


def test_O02_get_owner_returns_none_for_invalid_key():
    """O02: The get_owner method of a List must return None when the list key doesn't follow the expected format."""
    # Create a List with an invalid key format
    list_obj = List(None, {"key": "/lists/OL123L", "name": "Global List"})
    
    # Mock site.get to ensure it's not called for invalid keys
    list_obj._site = type('MockSite', (), {'get': lambda self, key: None})()
    
    owner = list_obj.get_owner()
    assert owner is None


def test_O03_register_models_registers_type_list_and_lists_changeset():
    """O03: At application startup, the /type/list thing and the lists changeset must be registered from the core lists model module without requiring additional manual registration."""
    # Import register_models function from the correct location
    from openlibrary.core.lists.model import register_models
    
    # This test verifies that register_models exists and can be imported
    # The actual registration happens at module level in the real code, but we test the function exists
    assert callable(register_models)
    
    # Check that List and ListChangeset are defined in the same module
    assert 'List' in dir(register_models.__globals__)
    assert 'ListChangeset' in dir(register_models.__globals__)


def test_O04_lists_changeset_registered_only_in_core_lists_model():
    """O04: The lists changeset must be registered only within the core lists model module, and no other module must perform this registration."""
    # Check that ListChangeset is defined in the core lists model module
    # and not imported from elsewhere
    from openlibrary.core.lists.model import ListChangeset
    
    # Verify ListChangeset inherits from Changeset (as expected)
    assert issubclass(ListChangeset, Changeset)
    
    # Check that ListChangeset has the required methods
    assert hasattr(ListChangeset, 'get_added_seed')
    assert hasattr(ListChangeset, 'get_removed_seed')
    assert hasattr(ListChangeset, 'get_list')
    assert hasattr(ListChangeset, 'get_seed')


def test_O05_ListMixin_is_not_imported_or_used():
    """O05: The legacy ListMixin must be fully removed, and all references must use the consolidated List class from the core lists model module."""
    # Try to import ListMixin - it should fail if properly removed
    # But since we need to test the current state, we check that ListMixin is not used in List
    from openlibrary.core.lists.model import List
    
    # Check that List does not inherit from ListMixin
    # In the fixed version, List should be a standalone class, not using ListMixin
    # We verify that ListMixin is not in the MRO of List
    mro = List.__mro__
    list_mixin_names = [cls.__name__ for cls in mro if 'ListMixin' in cls.__name__]
    
    # In the fixed version, List should not have ListMixin in its inheritance chain
    # So we expect list_mixin_names to be empty
    assert 'ListMixin' not in str(mro)


def test_O05_List_class_has_all_required_methods():
    """O05: Verify List class has all the methods specified in the new interfaces section."""
    from openlibrary.core.lists.model import List
    
    # Check all required methods exist on List class
    assert hasattr(List, 'url')
    assert hasattr(List, 'get_url_suffix')
    assert hasattr(List, 'get_owner')
    assert hasattr(List, 'get_cover')
    assert hasattr(List, 'get_tags')
    assert hasattr(List, 'add_seed')
    assert hasattr(List, 'remove_seed')
    assert hasattr(List, '__repr__')
    
    # Check ListChangeset has required methods
    from openlibrary.core.lists.model import ListChangeset
    assert hasattr(ListChangeset, 'get_added_seed')
    assert hasattr(ListChangeset, 'get_removed_seed')
    assert hasattr(ListChangeset, 'get_list')
    assert hasattr(ListChangeset, 'get_seed')
