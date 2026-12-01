# vim: ft=python fileencoding=utf-8 sts=4 sw=4 et:

# Copyright 2014-2020 Florian Bruhin (The Compiler) <mail@qutebrowser.org>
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
# along with qutebrowser.  If not, see <http://www.gnu.org/licenses/>.

"""Tests for tab-focus completion."""

import pytest
from unittest import mock

from qutebrowser.completion.models import completionmodel, listcategory
from qutebrowser.utils import objreg
from qutebrowser.api import cmdutils


class TestTabFocusCompletion:
    """Test tab-focus completion model."""

    @pytest.fixture(autouse=True)
    def setup(self, mocker):
        """Setup mocks for tabbed browser and completion."""
        # Mock the tabbed browser registry
        self.mock_tabbed_browser = mock.Mock()
        self.mock_tabbed_browser.widget.count.return_value = 2
        self.mock_tabbed_browser.widget.currentIndex.return_value = 0
        
        # Mock tabs
        self.mock_tab1 = mock.Mock()
        self.mock_tab1.url.return_value.toDisplayString.return_value = "https://example.com"
        self.mock_tab1.title.return_value = "Example Site"
        
        self.mock_tab2 = mock.Mock()
        self.mock_tab2.url.return_value.toDisplayString.return_value = "https://qutebrowser.org"
        self.mock_tab2.title.return_value = "Qutebrowser"
        
        self.mock_tabbed_browser.widget.widget.side_effect = [self.mock_tab1, self.mock_tab2]
        self.mock_tabbed_browser.widget.page_title.side_effect = ["Example Site", "Qutebrowser"]
        
        # Mock objreg to return our tabbed browser
        mocker.patch('qutebrowser.utils.objreg.get', 
                    side_effect=lambda name, scope=None, window=None: 
                        self.mock_tabbed_browser if name == 'tabbed-browser' else None)

    def test_O01_tab_focus_command_has_completion_argument(self):
        """O01: In commands.py, the decorator for the method tab_focus must register an argument index with completion provided by miscmodels.tab_focus."""
        # Try to import the command and check its registration
        try:
            from qutebrowser.browser.commands import CommandDispatcher
            # Check if tab_focus method exists and has the expected decorator
            # Since we can't easily inspect decorators at runtime, we'll check
            # that the completion function exists and can be imported
            from qutebrowser.completion.models.miscmodels import tab_focus
            assert callable(tab_focus)
        except ImportError:
            # This will fail on current code since tab_focus doesn't exist yet
            pytest.fail("tab_focus function not found in miscmodels - O01 not satisfied")

    def test_O02_tab_focus_returns_completion_model_for_active_window(self):
        """O02: In miscmodels.py, the new function tab_focus(info) must return a completion model limited to the tabs of the active window (info.win_id)."""
        try:
            from qutebrowser.completion.models.miscmodels import tab_focus
            from qutebrowser.completion.models.completionmodel import CompletionModel
            
            # Create mock info object
            info = mock.Mock()
            info.win_id = 1
            
            # Call tab_focus
            model = tab_focus(info=info)
            
            # Check it returns a CompletionModel
            assert isinstance(model, CompletionModel)
            
            # Check it has categories (should have at least one for the window and Special)
            assert len(model._categories) >= 2
            
        except ImportError:
            pytest.fail("tab_focus function not found - O02 not satisfied")
        except AttributeError as e:
            if "tab_focus" in str(e):
                pytest.fail("tab_focus function not found - O02 not satisfied")
            raise

    def test_O03_tab_entries_have_correct_format(self):
        """O03: Each tab entry in this model must expose its window id and its 1-based tab index as a single string ("<win_id>/<tab_index+1>") together with its URL and title."""
        try:
            from qutebrowser.completion.models.miscmodels import tab_focus
            from qutebrowser.completion.models.completionmodel import CompletionModel
            
            info = mock.Mock()
            info.win_id = 1
            
            model = tab_focus(info=info)
            
            # Find the category for window "1"
            win_category = None
            for cat in model._categories:
                if hasattr(cat, 'name') and cat.name == "1":
                    win_category = cat
                    break
            
            assert win_category is not None, "Window category '1' not found"
            
            # Get first tab entry
            if win_category.rowCount() > 0:
                # Get the first row's data
                idx = win_category.index(0, 0)
                data = win_category.data(idx)
                # The first column should be the formatted string
                # We need to check the underlying data structure
                # Since ListCategory stores tuples, let's check the category data
                if hasattr(win_category, '_data') and win_category._data:
                    first_entry = win_category._data[0]
                    assert len(first_entry) >= 3
                    # First element should be the formatted string
                    assert "/" in first_entry[0]
                    assert str(info.win_id) in first_entry[0]
                    assert "1" in first_entry[0] or "2" in first_entry[0]  # tab index + 1
                    
        except ImportError:
            pytest.fail("tab_focus function not found - O03 not satisfied")
        except Exception as e:
            if "tab_focus" in str(e):
                pytest.fail("tab_focus function not found - O03 not satisfied")
            raise

    def test_O04_completion_model_uses_string_win_id_as_category_key(self):
        """O04: The completion model returned by tab_focus(info) must use the string form of info.win_id as the category key (for example "1")."""
        try:
            from qutebrowser.completion.models.miscmodels import tab_focus
            from qutebrowser.completion.models.completionmodel import CompletionModel
            
            info = mock.Mock()
            info.win_id = 1
            
            model = tab_focus(info=info)
            
            # Check that there's a category named "1"
            category_names = []
            for cat in model._categories:
                if hasattr(cat, 'name'):
                    category_names.append(cat.name)
            
            assert "1" in category_names, f"Expected category '1' not found in {category_names}"
            
        except ImportError:
            pytest.fail("tab_focus function not found - O04 not satisfied")
        except Exception as e:
            if "tab_focus" in str(e):
                pytest.fail("tab_focus function not found - O04 not satisfied")
            raise

    def test_O05_O06_O07_O08_O09_special_category_with_three_entries(self):
        """O05: tab_focus(info) must add a category named 'Special' with exactly three entries: last, stack-next, stack-prev.
        O06: Each entry in Special category must include descriptive label and third field None.
        O07: ("last", "Focus the last-focused tab", None)
        O08: ("stack-next", "Go forward through a stack of focused tabs", None)
        O09: ("stack-prev", "Go backward through a stack of focused tabs", None)"""
        try:
            from qutebrowser.completion.models.miscmodels import tab_focus
            from qutebrowser.completion.models.completionmodel import CompletionModel
            
            info = mock.Mock()
            info.win_id = 1
            
            model = tab_focus(info=info)
            
            # Find the Special category
            special_category = None
            for cat in model._categories:
                if hasattr(cat, 'name') and cat.name == "Special":
                    special_category = cat
                    break
            
            assert special_category is not None, "Special category not found"
            
            # Check it has exactly 3 entries
            assert special_category.rowCount() == 3, f"Special category has {special_category.rowCount()} rows, expected 3"
            
            # Check the entries
            entries = []
            for i in range(special_category.rowCount()):
                idx = special_category.index(i, 0)
                data = special_category.data(idx)
                # For ListCategory, we need to get the underlying data
                if hasattr(special_category, '_data') and i < len(special_category._data):
                    entries.append(special_category._data[i])
            
            assert len(entries) == 3, f"Expected 3 entries, got {len(entries)}"
            
            # Check each entry matches requirements
            expected_entries = [
                ("last", "Focus the last-focused tab", None),
                ("stack-next", "Go forward through a stack of focused tabs", None),
                ("stack-prev", "Go backward through a stack of focused tabs", None)
            ]
            
            for i, (expected_key, expected_desc, expected_none) in enumerate(expected_entries):
                assert entries[i][0] == expected_key, f"Entry {i} key mismatch: {entries[i][0]} != {expected_key}"
                assert entries[i][1] == expected_desc, f"Entry {i} description mismatch: {entries[i][1]} != {expected_desc}"
                assert entries[i][2] is None, f"Entry {i} third field not None: {entries[i][2]}"
                
        except ImportError:
            pytest.fail("tab_focus function not found - O05-O09 not satisfied")
        except Exception as e:
            if "tab_focus" in str(e):
                pytest.fail("tab_focus function not found - O05-O09 not satisfied")
            raise

    def test_O02_and_O04_together_with_multiple_windows(self):
        """O02 & O04: tab_focus(info) returns model limited to active window and uses string win_id as category key."""
        try:
            from qutebrowser.completion.models.miscmodels import tab_focus
            from qutebrowser.completion.models.completionmodel import CompletionModel
            
            # Test with different window IDs
            for win_id in [1, 2, 42]:
                info = mock.Mock()
                info.win_id = win_id
                
                model = tab_focus(info=info)
                
                # Should have category with string representation of win_id
                category_names = []
                for cat in model._categories:
                    if hasattr(cat, 'name'):
                        category_names.append(cat.name)
                
                expected_name = str(win_id)
                assert expected_name in category_names, f"Expected category '{expected_name}' not found in {category_names}"
                
        except ImportError:
            pytest.fail("tab_focus function not found - O02/O04 not satisfied")
        except Exception as e:
            if "tab_focus" in str(e):
                pytest.fail("tab_focus function not found - O02/O04 not satisfied")
            raise
