import pytest
import logging
from unittest.mock import patch, MagicMock

# Import the modules that contain the definitions we need
from openlibrary.plugins.importapi.code import ia_importapi
from openlibrary.plugins.upstream.utils import LanguageNoMatchError, LanguageMultipleMatchError


class TestObligateM4:
    """Tests for the language and page count extraction enhancement for IA imports."""

    def test_O01_language_no_match_error_class_exists(self):
        """O01: LanguageNoMatchError class is implemented."""
        assert LanguageNoMatchError is not None
        assert issubclass(LanguageNoMatchError, Exception)

    def test_O01_language_multiple_match_error_class_exists(self):
        """O01: LanguageMultipleMatchError class is implemented."""
        assert LanguageMultipleMatchError is not None
        assert issubclass(LanguageMultipleMatchError, Exception)

    def test_O01_get_abbrev_from_full_lang_name_raises_no_match(self):
        """O01: get_abbrev_from_full_lang_name raises LanguageNoMatchError for unknown language."""
        # Import inside test to avoid import errors if module doesn't exist yet
        from openlibrary.plugins.upstream.utils import get_abbrev_from_full_lang_name
        
        with pytest.raises(LanguageNoMatchError) as exc_info:
            get_abbrev_from_full_lang_name("Klingon")
        assert "Klingon" in str(exc_info.value)

    def test_O01_get_abbrev_from_full_lang_name_raises_multiple_match(self):
        """O01: get_abbrev_from_full_lang_name raises LanguageMultipleMatchError for ambiguous language."""
        # Import inside test to avoid import errors if module doesn't exist yet
        from openlibrary.plugins.upstream.utils import get_abbrev_from_full_lang_name
        
        # This should trigger multiple matches (e.g., "French" matches both 'fre' and 'fra')
        with pytest.raises(LanguageMultipleMatchError) as exc_info:
            get_abbrev_from_full_lang_name("French")
        assert "French" in str(exc_info.value)

    def test_O01_get_abbrev_from_full_lang_name_normalizes_input(self):
        """O01: get_abbrev_from_full_lang_name normalizes language names (strip accents, lowercase, trim)."""
        # Import inside test to avoid import errors if module doesn't exist yet
        from openlibrary.plugins.upstream.utils import get_abbrev_from_full_lang_name
        
        # Test with accented characters and mixed case
        result = get_abbrev_from_full_lang_name("  Français  ")
        assert result == "fre" or result == "fra"  # Either French code is acceptable

    def test_O01_get_ia_record_handles_full_language_names(self):
        """O01: get_ia_record uses get_abbrev_from_full_lang_name to handle full language names."""
        # Import inside test to avoid import errors if module doesn't exist yet
        from openlibrary.plugins.upstream.utils import get_abbrev_from_full_lang_name
        
        # Mock the function to verify it's called
        with patch('openlibrary.plugins.upstream.utils.get_abbrev_from_full_lang_name') as mock_func:
            mock_func.return_value = "eng"
            
            # Create metadata with full language name
            metadata = {
                'title': 'Test Book',
                'creator': 'Author Name',
                'language': 'English',
                'identifier': 'test-book'
            }
            
            # Call get_ia_record
            result = ia_importapi.get_ia_record(metadata)
            
            # Verify the function was called with the right arguments
            mock_func.assert_called_once_with('English')
            assert 'languages' in result
            assert result['languages'] == ['eng']

    def test_O01_get_ia_record_logs_warning_on_language_errors(self):
        """O01: get_ia_record logs warning when get_abbrev_from_full_lang_name raises exceptions."""
        # Import inside test to avoid import errors if module doesn't exist yet
        from openlibrary.plugins.upstream.utils import get_abbrev_from_full_lang_name
        
        # Mock the function to raise an exception
        with patch('openlibrary.plugins.upstream.utils.get_abbrev_from_full_lang_name') as mock_func:
            mock_func.side_effect = LanguageNoMatchError("Unknown")
            
            # Capture log output
            with self.assertLogs('openlibrary.importapi', level='WARNING') as cm:
                metadata = {
                    'title': 'Test Book',
                    'creator': 'Author Name',
                    'language': 'UnknownLanguage',
                    'identifier': 'test-book-123'
                }
                
                # Call get_ia_record - should not crash, but log warning
                result = ia_importapi.get_ia_record(metadata)
                
                # Verify warning was logged with correct format and content
                assert len(cm.output) == 1
                assert 'WARNING' in cm.output[0]
                assert 'openlibrary/importapi/code.py' in cm.output[0]
                assert 'UnknownLanguage' in cm.output[0]
                assert 'test-book-123' in cm.output[0]
                # Language should not be set in result when error occurs
                assert 'languages' not in result or result['languages'] == []

    def test_O01_get_ia_record_handles_imagecount_for_page_count(self):
        """O01: get_ia_record computes number_of_pages from imagecount correctly."""
        # Create metadata with imagecount
        metadata = {
            'title': 'Test Book',
            'creator': 'Author Name',
            'imagecount': '9',  # 9 - 4 = 5 pages
            'identifier': 'test-book'
        }
        
        # Call get_ia_record
        result = ia_importapi.get_ia_record(metadata)
        
        # Verify number_of_pages is computed correctly
        assert 'number_of_pages' in result
        assert result['number_of_pages'] == 5
        
        # Test edge case: imagecount=3 should result in 3 (not negative)
        metadata2 = {
            'title': 'Short Book',
            'creator': 'Author Name',
            'imagecount': '3',
            'identifier': 'short-book'
        }
        result2 = ia_importapi.get_ia_record(metadata2)
        assert result2['number_of_pages'] == 3
        
        # Test edge case: imagecount=4 should result in 4 (not 0)
        metadata3 = {
            'title': 'Very Short Book',
            'creator': 'Author Name',
            'imagecount': '4',
            'identifier': 'very-short-book'
        }
        result3 = ia_importapi.get_ia_record(metadata3)
        assert result3['number_of_pages'] == 4

    def test_O01_get_ia_record_returns_required_keys(self):
        """O01: get_ia_record returns dictionary with required keys."""
        metadata = {
            'title': 'Test Book',
            'creator': 'Author Name',
            'publisher': 'Test Publisher',
            'date': '2020',
            'description': 'A test book',
            'isbn': '1234567890',
            'subject': ['Test Subject'],
            'language': 'English',
            'imagecount': '10',
            'identifier': 'test-book'
        }
        
        result = ia_importapi.get_ia_record(metadata)
        
        # Check all required keys are present
        required_keys = ['title', 'authors', 'publisher', 'publish_date', 'description', 
                        'isbn', 'languages', 'subjects', 'number_of_pages']
        for key in required_keys:
            assert key in result, f"Missing required key: {key}"
        
        # Verify values are correct
        assert result['title'] == 'Test Book'
        assert result['authors'] == [{'name': 'Author Name'}]
        assert result['publisher'] == 'Test Publisher'
        assert result['publish_date'] == '2020'
        assert result['description'] == 'A test book'
        assert result['isbn'] == '1234567890'
        assert result['subjects'] == ['Test Subject']
        assert result['number_of_pages'] == 6  # 10 - 4 = 6

    def test_O01_get_ia_record_handles_three_char_language_codes(self):
        """O01: get_ia_record works consistently for both full language names and three-character codes."""
        # Test with 3-char code
        metadata_code = {
            'title': 'Test Book',
            'creator': 'Author Name',
            'language': 'eng',
            'identifier': 'test-book-code'
        }
        result_code = ia_importapi.get_ia_record(metadata_code)
        assert 'languages' in result_code
        assert result_code['languages'] == ['eng']
        
        # Test with full name
        metadata_full = {
            'title': 'Test Book',
            'creator': 'Author Name',
            'language': 'English',
            'identifier': 'test-book-full'
        }
        result_full = ia_importapi.get_ia_record(metadata_full)
        assert 'languages' in result_full
        assert result_full['languages'] == ['eng'] or result_full['languages'] == ['fra']  # Should be consistent

    def test_O01_get_languages_returns_dict_mapping(self):
        """O01: get_languages function returns dictionary mapping language keys to language objects."""
        # Import inside test to avoid import errors if module doesn't exist yet
        from openlibrary.plugins.upstream.utils import get_languages
        
        languages_dict = get_languages()
        assert isinstance(languages_dict, dict)
        # Should have some languages
        assert len(languages_dict) > 0
        # Keys should be language codes
        for key in list(languages_dict.keys())[:3]:  # Check first few
            assert isinstance(key, str)
            assert len(key) == 3  # ISO 639-2/B codes are 3 chars

    def test_O01_autocomplete_languages_returns_iterator_with_attributes(self):
        """O01: autocomplete_languages returns iterator of language objects with key, code, and name attributes."""
        # Import inside test to avoid import errors if module doesn't exist yet
        from openlibrary.plugins.upstream.utils import autocomplete_languages
        
        languages_iter = autocomplete_languages()
        # Get first language object
        lang_obj = next(languages_iter, None)
        if lang_obj is not None:
            # Should have key, code, and name attributes
            assert hasattr(lang_obj, 'key')
            assert hasattr(lang_obj, 'code')
            assert hasattr(lang_obj, 'name')
            # Attributes should be strings
            assert isinstance(lang_obj.key, str)
            assert isinstance(lang_obj.code, str)
            assert isinstance(lang_obj.name, str)
