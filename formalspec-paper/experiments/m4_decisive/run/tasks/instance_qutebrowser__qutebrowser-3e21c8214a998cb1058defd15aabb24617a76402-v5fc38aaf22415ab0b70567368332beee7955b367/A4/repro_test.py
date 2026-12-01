# vim: ft=python fileencoding=utf-8 sts=4 sw=4 et:

# Copyright 2024 Florian Bruhin (The Compiler) <mail@qutebrowser.org>
#
# This file is part of qutebrowser.
#
# qutebrowser is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# qutebrowser is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with qutebrowser.  If not, see <https://www.gnu.org/licenses/>.

"""Tests for KeyInfo refactoring obligations."""

import pytest
from unittest.mock import patch

from qutebrowser.keyinput.keyutils import KeyInfo
from qutebrowser.qt.core import Qt


@pytest.fixture
def qt5_mode():
    """Fixture to simulate Qt5 mode where QKeyCombination is not available."""
    with patch('qutebrowser.keyinput.keyutils.QKeyCombination', new=None):
        yield


@pytest.fixture
def qt6_mode():
    """Fixture to simulate Qt6 mode where QKeyCombination is available."""
    # We need to ensure QKeyCombination is importable for the tests
    # Since we can't actually import it in Qt5 mode, we'll mock it
    from unittest.mock import MagicMock
    with patch('qutebrowser.keyinput.keyutils.QKeyCombination', new=MagicMock()):
        yield


def test_obligation_o01_structured_representation():
    """O01: KeyInfo must be a structured, type-safe format encapsulating key and modifiers."""
    # Test that KeyInfo is a dataclass with proper attributes
    key_info = KeyInfo(key=Qt.Key.Key_A, modifiers=Qt.KeyboardModifier.ControlModifier)
    
    # Verify it has the expected attributes
    assert hasattr(key_info, 'key')
    assert hasattr(key_info, 'modifiers')
    assert key_info.key == Qt.Key.Key_A
    assert key_info.modifiers == Qt.KeyboardModifier.ControlModifier
    
    # Verify it's frozen (immutable)
    with pytest.raises(dataclasses.FrozenInstanceError):
        key_info.key = Qt.Key.Key_B


def test_obligation_o02_operations_function_correctly():
    """O02: All operations including parsing, iterating, appending, stripping modifiers must work."""
    # Test from_event method
    from qutebrowser.qt.gui import QKeyEvent
    from qutebrowser.qt.core import QEvent
    
    # Create a mock QKeyEvent-like object
    class MockQKeyEvent:
        def __init__(self, key, modifiers, text=""):
            self._key = key
            self._modifiers = modifiers
            self._text = text
        
        def key(self):
            return self._key
        
        def modifiers(self):
            return self._modifiers
        
        def text(self):
            return self._text
    
    event = MockQKeyEvent(Qt.Key.Key_B, Qt.KeyboardModifier.AltModifier | Qt.KeyboardModifier.ShiftModifier)
    key_info = KeyInfo.from_event(event)
    
    assert key_info.key == Qt.Key.Key_B
    assert key_info.modifiers == (Qt.KeyboardModifier.AltModifier | Qt.KeyboardModifier.ShiftModifier)
    
    # Test string representation
    assert str(key_info)  # Should not raise exception


def test_obligation_o03_consistent_across_qt_versions(qt5_mode):
    """O03: Key sequences must be handled consistently across Qt versions (Qt5 mode)."""
    # Test Qt5-style integer construction
    qt5_combination = (Qt.Key.Key_C.value | Qt.KeyboardModifier.ControlModifier.value)
    
    # This should work in Qt5 mode
    key_info = KeyInfo.from_qt(qt5_combination)
    
    assert key_info.key == Qt.Key.Key_C
    assert key_info.modifiers == Qt.KeyboardModifier.ControlModifier


def test_obligation_o03_consistent_across_qt_versions_qt6(qt6_mode):
    """O03: Key sequences must be handled consistently across Qt versions (Qt6 mode)."""
    # Test Qt6-style QKeyCombination construction
    from qutebrowser.qt.core import QKeyCombination
    
    # Create a QKeyCombination mock
    mock_combination = QKeyCombination(Qt.Key.Key_D, Qt.KeyboardModifier.MetaModifier)
    
    # This should work in Qt6 mode
    key_info = KeyInfo.from_qt(mock_combination)
    
    assert key_info.key == Qt.Key.Key_D
    assert key_info.modifiers == Qt.KeyboardModifier.MetaModifier


def test_obligation_o04_reliable_conversion_to_qt():
    """O04: Reliable conversion between representations including to_qt method."""
    # Test that to_qt method exists and returns appropriate type
    key_info = KeyInfo(key=Qt.Key.Key_E, modifiers=Qt.KeyboardModifier.ShiftModifier)
    
    # The to_qt method should exist
    assert hasattr(key_info, 'to_qt')
    
    # Test that it returns something (we can't test exact type without Qt version context)
    result = key_info.to_qt()
    # Should not be None
    assert result is not None


def test_obligation_o04_reliable_conversion_from_string():
    """O04: Reliable conversion from string formats like '<Ctrl+A>'."""
    # Test parsing from string representation
    from qutebrowser.keyinput.keyutils import _parse_keystring
    
    # This tests the parsing infrastructure that KeyInfo relies on
    keys = list(_parse_keystring('<Ctrl+A>'))
    assert len(keys) == 1
    assert keys[0] == 'Ctrl+A'


def test_obligation_o02_with_stripped_modifiers_method():
    """O02: with_stripped_modifiers method must function correctly."""
    # Test the new public method with_stripped_modifiers
    key_info = KeyInfo(key=Qt.Key.Key_F, modifiers=Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier)
    
    # The method should exist
    assert hasattr(key_info, 'with_stripped_modifiers')
    
    # Test stripping ControlModifier
    stripped = key_info.with_stripped_modifiers(Qt.KeyboardModifier.ControlModifier)
    assert stripped.key == Qt.Key.Key_F
    assert stripped.modifiers == Qt.KeyboardModifier.ShiftModifier
    
    # Test stripping ShiftModifier
    stripped2 = key_info.with_stripped_modifiers(Qt.KeyboardModifier.ShiftModifier)
    assert stripped2.key == Qt.Key.Key_F
    assert stripped2.modifiers == Qt.KeyboardModifier.ControlModifier


def test_obligation_o01_type_safety_enforcement():
    """O01: Type safety enforcement through assertions in constructor."""
    # Test that KeyInfo enforces type safety
    # This should work with proper types
    key_info = KeyInfo(key=Qt.Key.Key_G, modifiers=Qt.KeyboardModifier.NoModifier)
    
    # Verify the types are correct
    assert isinstance(key_info.key, Qt.Key)
    assert isinstance(key_info.modifiers, Qt.KeyboardModifiers)
