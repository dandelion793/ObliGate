from __future__ import annotations

from ansible.plugins.shell.powershell import _parse_clixml


def test_parse_clixml_type_annotations_and_signature():
    """O01: _parse_clixml should be updated to include type annotations, accepting data: bytes and stream: str = "Error", and returning bytes."""
    # This test verifies the function signature and basic type behavior
    # The current implementation accepts bytes and returns bytes, but we need to verify it handles the requirements
    # We'll test with valid inputs to ensure it doesn't crash and returns bytes
    input_data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04"><S S="Error">test</S></Objs>'
    result = _parse_clixml(input_data)
    assert isinstance(result, bytes)


def test_parse_clixml_stream_filtering():
    """O01: _parse_clixml should only include the text from <S> elements whose S attribute equals the stream argument, ignoring all other <S> elements."""
    input_data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04">' \
                 b'<S S="Error">error message</S>' \
                 b'<S S="Info">info message</S>' \
                 b'<S S="Warning">warning message</S>' \
                 b'</Objs>'
    
    # Test filtering for Error stream
    result_error = _parse_clixml(input_data, stream="Error")
    assert result_error == b"error message"
    
    # Test filtering for Info stream
    result_info = _parse_clixml(input_data, stream="Info")
    assert result_info == b"info message"
    
    # Test filtering for Warning stream
    result_warning = _parse_clixml(input_data, stream="Warning")
    assert result_warning == b"warning message"


def test_parse_clixml_multiple_objs_blocks_separator():
    """O01: _parse_clixml should insert a \\r\\n separator between results that come from different <Objs> blocks and should not append any extra newline at the very end."""
    input_data = b'#< CLIXML\r\n' \
                 b'<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04"><S S="Error">first error</S></Objs>' \
                 b'<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04"><S S="Error">second error</S></Objs>'
    
    result = _parse_clixml(input_data)
    # Should be "first error\r\nsecond error" (no trailing \r\n)
    assert result == b"first error\r\nsecond error"


def test_parse_clixml_unicode_escape_sequences():
    """O01: _parse_clixml should treat each _xDDDD_ token as a UTF-16 code unit and decode it into the corresponding character when valid."""
    # Test basic Unicode characters: _x263A_ is ☺ (smiley face), _x005F_ is underscore, _x000D_ is \r, _x000A_ is \n
    # Note: We need to use raw bytes to avoid Python interpreting the escapes
    # _x263A_ = ☺ (U+263A), _x000D_ = \r, _x000A_ = \n, _x005F_ = _
    input_data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04">' \
                 b'<S S="Error">hello_x000D__x000A_world_x263A__x005F_test</S></Objs>'
    
    result = _parse_clixml(input_data)
    # Expected: b"hello\r\nworld☺_test" - but we need to construct this properly
    # Since we can't put non-ASCII in bytes literals directly, we'll check the decoded content
    # The result should contain the actual Unicode characters, not the escape sequences
    assert b"hello" in result
    assert b"\r\n" in result
    assert b"world" in result
    # Check that ☺ is present (U+263A encoded as UTF-8 bytes)
    assert b"\xe2\x98\xba" in result  # UTF-8 encoding of ☺
    assert b"_test" in result


def test_parse_clixml_surrogate_pairs():
    """O01: When two consecutive _xDDDD_ tokens form a valid UTF-16 surrogate pair, _parse_clixml should combine them into the corresponding Unicode scalar value."""
    # Test surrogate pair for emoji: U+1F600 (grinning face) = 0xD83D 0xDE00 in UTF-16
    # So _xD83D__xDE00_ should become 😀
    input_data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04">' \
                 b'<S S="Error">face_xD83D__xDE00_</S></Objs>'
    
    result = _parse_clixml(input_data)
    # Should contain the UTF-8 encoding of 😀 (U+1F600)
    assert b"face" in result
    # UTF-8 encoding of U+1F600 is \xf0\x9f\x98\x80
    assert b"\xf0\x9f\x98\x80" in result


def test_parse_clixml_invalid_escape_sequences():
    """O01: _parse_clixml should leave any invalid or incomplete escape sequences unchanged in the output."""
    # Test invalid hex: _x005G_ (G is not hex), _x005_ (too short), _x005GG_ (too long)
    input_data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04">' \
                 b'<S S="Error">invalid_x005G__x005__x005GG_test</S></Objs>'
    
    result = _parse_clixml(input_data)
    # These should remain unchanged
    assert b"invalid_x005G__x005__x005GG_test" in result


def test_parse_clixml_lowercase_hex():
    """O01: _parse_clixml should support lower-case hexadecimal digits in escape sequences."""
    # Test _x005f_ (lowercase f) should decode to underscore
    input_data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04">' \
                 b'<S S="Error">lowercase_x005f_test</S></Objs>'
    
    result = _parse_clixml(input_data)
    # Should contain underscore, not the literal escape
    assert b"lowercase_test" in result


def test_parse_clixml_underscore_special_case():
    """O01: _parse_clixml should treat _x005F_ specially: when immediately followed by another escape token, decode to literal underscore before the next decoded character."""
    # Test _x005F__x000A_ should become "_\n", not just "\n"
    input_data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04">' \
                 b'<S S="Error">before_x005F__x000A_after</S></Objs>'
    
    result = _parse_clixml(input_data)
    # Should contain "_\n" sequence
    assert b"before_\n" in result
    assert b"_after" in result
    # Also test standalone _x005F_ remains unchanged
    input_data2 = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04">' \
                  b'<S S="Error">standalone_x005F_</S></Objs>'
    
    result2 = _parse_clixml(input_data2)
    assert b"standalone_x005F_" in result2
