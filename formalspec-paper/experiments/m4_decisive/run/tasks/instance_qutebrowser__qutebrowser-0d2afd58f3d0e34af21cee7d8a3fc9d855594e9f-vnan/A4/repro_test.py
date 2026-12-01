# SPDX-FileCopyrightText: Florian Bruhin (The Compiler) <mail@qutebrowser.org>
#
# SPDX-License-Identifier: GPL-3.0-or-later

"""Tests for qutebrowser.utils.qtutils.qobj_repr()."""

import pytest
from qutebrowser.qt.core import QObject, QUrl
from qutebrowser.utils import qtutils


class MockQObject(QObject):
    """A mock QObject with configurable objectName and className."""

    def __init__(self, name="", class_name="MockQObject", **kwargs):
        super().__init__(**kwargs)
        self._name = name
        self._class_name = class_name

    def objectName(self):
        return self._name

    def metaObject(self):
        class MockMetaObject:
            def className(self):
                return self._class_name
        mock_meta = MockMetaObject()
        mock_meta._class_name = self._class_name
        return mock_meta


class MockQObjectNoMetaObject(QObject):
    """A QObject that doesn't have metaObject method."""

    def __init__(self, name="", **kwargs):
        super().__init__(**kwargs)
        self._name = name

    def objectName(self):
        return self._name

    def metaObject(self):
        raise AttributeError("metaObject")


class MockQObjectNoObjectName(QObject):
    """A QObject that doesn't have objectName method."""

    def __init__(self, class_name="MockQObjectNoObjectName", **kwargs):
        super().__init__(**kwargs)
        self._class_name = class_name

    def metaObject(self):
        class MockMetaObject:
            def className(self):
                return self._class_name
        mock_meta = MockMetaObject()
        mock_meta._class_name = self._class_name
        return mock_meta


class MockQObjectBrokenObjectName(QObject):
    """A QObject with broken objectName method."""

    def objectName(self):
        raise RuntimeError("objectName failed")

    def metaObject(self):
        class MockMetaObject:
            def className(self):
                return "MockQObjectBrokenObjectName"
        return MockMetaObject()


class CustomReprObject:
    """An object with custom __repr__ that is not a QObject."""

    def __init__(self, repr_str):
        self._repr_str = repr_str

    def __repr__(self):
        return self._repr_str


@pytest.fixture
def mock_qobject():
    """Fixture providing a basic mock QObject."""
    return MockQObject()


def test_qobj_repr_none():
    """O01: qobj_repr must return exactly repr(None) when obj is None."""
    # Import the function inside the test to avoid import errors if it doesn't exist yet
    from qutebrowser.utils.qtutils import qobj_repr
    assert qobj_repr(None) == repr(None)


def test_qobj_repr_non_qobject():
    """O01: qobj_repr must return exactly repr(obj) when obj is not a QObject."""
    from qutebrowser.utils.qtutils import qobj_repr
    regular_obj = object()
    assert qobj_repr(regular_obj) == repr(regular_obj)
    
    # Test with a custom repr object
    custom_obj = CustomReprObject("CustomObject()")
    assert qobj_repr(custom_obj) == "CustomObject()"


def test_qobj_repr_qobject_no_name_no_class():
    """O01: qobj_repr must handle QObject with no objectName and no className."""
    from qutebrowser.utils.qtutils import qobj_repr
    obj = MockQObject(name="", class_name="MockQObject")
    # Original repr should be like "<MockQObject object at 0x...>"
    original_repr = repr(obj)
    # Should return original repr unchanged since no name and we don't add className when memory-style pattern exists
    assert qobj_repr(obj) == original_repr


def test_qobj_repr_qobject_with_name():
    """O01: qobj_repr must append objectName='...' when objectName() returns non-empty string."""
    from qutebrowser.utils.qtutils import qobj_repr
    obj = MockQObject(name="test-name")
    original_repr = repr(obj)
    # Strip leading/trailing angle brackets and wrap in new ones with objectName
    if original_repr.startswith('<') and original_repr.endswith('>'):
        stripped = original_repr[1:-1]
        expected = f"<{stripped}, objectName='test-name'>"
    else:
        expected = f"<{original_repr}, objectName='test-name'>"
    assert qobj_repr(obj) == expected


def test_qobj_repr_qobject_with_class_name():
    """O01: qobj_repr must append className='...' when className is available and not in original repr."""
    from qutebrowser.utils.qtutils import qobj_repr
    # Create an object where the original repr doesn't contain the class name pattern
    obj = MockQObject(name="", class_name="CustomWidget")
    original_repr = repr(obj)
    # Check if original repr contains the memory-style pattern
    # If it does, className should not be added
    if ".<CustomWidget> object at 0x" in original_repr or ".<MockQObject> object at 0x" in original_repr:
        # className should not be added
        assert qobj_repr(obj) == original_repr
    else:
        # className should be added
        if original_repr.startswith('<') and original_repr.endswith('>'):
            stripped = original_repr[1:-1]
            expected = f"<{stripped}, className='CustomWidget'>"
        else:
            expected = f"<{original_repr}, className='CustomWidget'>"
        assert qobj_repr(obj) == expected


def test_qobj_repr_qobject_with_both_name_and_class():
    """O01: qobj_repr must append both objectName and className with objectName first."""
    from qutebrowser.utils.qtutils import qobj_repr
    obj = MockQObject(name="test-name", class_name="CustomWidget")
    original_repr = repr(obj)
    
    # Check if original repr contains memory-style pattern
    has_memory_pattern = (".<CustomWidget> object at 0x" in original_repr or 
                         ".<MockQObject> object at 0x" in original_repr)
    
    if has_memory_pattern:
        # Only objectName should be added
        if original_repr.startswith('<') and original_repr.endswith('>'):
            stripped = original_repr[1:-1]
            expected = f"<{stripped}, objectName='test-name'>"
        else:
            expected = f"<{original_repr}, objectName='test-name'>"
        assert qobj_repr(obj) == expected
    else:
        # Both should be added, objectName first
        if original_repr.startswith('<') and original_repr.endswith('>'):
            stripped = original_repr[1:-1]
            expected = f"<{stripped}, objectName='test-name', className='CustomWidget'>"
        else:
            expected = f"<{original_repr}, objectName='test-name', className='CustomWidget'>"
        assert qobj_repr(obj) == expected


def test_qobj_repr_qobject_custom_repr_no_brackets():
    """O01: qobj_repr must handle QObject with custom __repr__ not enclosed in angle brackets."""
    from qutebrowser.utils.qtutils import qobj_repr
    
    class CustomReprQObject(QObject):
        def __repr__(self):
            return "CustomQObject(id=123)"
    
    obj = CustomReprQObject()
    # Should use custom repr and add identifiers
    original_repr = repr(obj)
    assert original_repr == "CustomQObject(id=123)"
    
    # Since it's not in angle brackets, we wrap it and add objectName if present
    obj.setObjectName("custom-name")
    result = qobj_repr(obj)
    # Should be "<CustomQObject(id=123), objectName='custom-name'>"
    assert result == "<CustomQObject(id=123), objectName='custom-name'>"


def test_qobj_repr_qobject_safe_access():
    """O01: qobj_repr must return exactly repr(obj) and not raise exceptions when accessing objectName or metaObject fails."""
    from qutebrowser.utils.qtutils import qobj_repr
    
    # Test with broken objectName
    obj_broken_name = MockQObjectBrokenObjectName()
    assert qobj_repr(obj_broken_name) == repr(obj_broken_name)
    
    # Test with broken metaObject
    obj_broken_meta = MockQObjectNoMetaObject()
    assert qobj_repr(obj_broken_meta) == repr(obj_broken_meta)
    
    # Test with missing objectName method
    obj_no_name = MockQObjectNoObjectName()
    assert qobj_repr(obj_no_name) == repr(obj_no_name)


def test_qobj_repr_qobject_empty_name():
    """O01: qobj_repr must not append objectName when objectName() returns empty string."""
    from qutebrowser.utils.qtutils import qobj_repr
    obj = MockQObject(name="")
    original_repr = repr(obj)
    assert qobj_repr(obj) == original_repr


def test_qobj_repr_qobject_whitespace_name():
    """O01: qobj_repr must not append objectName when objectName() returns only whitespace."""
    from qutebrowser.utils.qtutils import qobj_repr
    obj = MockQObject(name="   ")
    original_repr = repr(obj)
    assert qobj_repr(obj) == original_repr


def test_qobj_repr_qobject_strip_single_brackets():
    """O01: qobj_repr must strip a single pair of leading/trailing angle brackets from original representation."""
    from qutebrowser.utils.qtutils import qobj_repr
    
    class BracketTestQObject(QObject):
        def __repr__(self):
            return "<MyCustomQObject object at 0x12345678>"
    
    obj = BracketTestQObject()
    obj.setObjectName("test")
    result = qobj_repr(obj)
    # Should strip the outer brackets and add objectName, then wrap in new brackets
    # Original: "<MyCustomQObject object at 0x12345678>"
    # Stripped: "MyCustomQObject object at 0x12345678"
    # Expected: "<MyCustomQObject object at 0x12345678, objectName='test'>"
    assert result == "<MyCustomQObject object at 0x12345678, objectName='test'>"


def test_qobj_repr_qobject_no_brackets_original():
    """O01: qobj_repr must handle original repr without brackets and still wrap in angle brackets."""
    from qutebrowser.utils.qtutils import qobj_repr
    
    class NoBracketsQObject(QObject):
        def __repr__(self):
            return "NoBracketsQObject(123)"
    
    obj = NoBracketsQObject()
    obj.setObjectName("test")
    result = qobj_repr(obj)
    # Should wrap in angle brackets and add objectName
    assert result == "<NoBracketsQObject(123), objectName='test'>"
