from __future__ import annotations

import pytest

from ansible.plugins.shell.powershell import _parse_clixml


def test_parse_clixml_type_annotations():
    """O01: _parse_clixml should be updated to include type annotations, accepting data: bytes and stream: str = "Error", and returning bytes."""
    # This test verifies the function signature and return type behavior
    # We'll check that it accepts bytes and returns bytes
    data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04"><S S="Error">test</S></Objs>'
    result = _parse_clixml(data)
    assert isinstance(result, bytes)
    
    # Test with explicit stream parameter
    result_with_stream = _parse_clixml(data, stream="Error")
    assert isinstance(result_with_stream, bytes)


def test_parse_clixml_stream_filtering():
    """O01: _parse_clixml should only include the text from <S> elements whose S attribute equals the stream argument, ignoring all other <S> elements."""
    data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04">' \
           b'<S S="Error">error message</S>' \
           b'<S S="Info">info message</S>' \
           b'<S S="Warning">warning message</S>' \
           b'</Objs>'
    
    # Should only get error message when stream="Error"
    result_error = _parse_clixml(data, stream="Error")
    assert result_error == b"error message"
    
    # Should only get info message when stream="Info"
    result_info = _parse_clixml(data, stream="Info")
    assert result_info == b"info message"
    
    # Should only get warning message when stream="Warning"
    result_warning = _parse_clixml(data, stream="Warning")
    assert result_warning == b"warning message"


def test_parse_clixml_multiple_objs_blocks_separator():
    """O01: _parse_clixml should insert a \\r\\n separator between results that come from different <Objs> blocks and should not append any extra newline at the very end."""
    data = b'#< CLIXML\r\n' \
           b'<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04"><S S="Error">first block</S></Objs>' \
           b'<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04"><S S="Error">second block</S></Objs>'
    
    result = _parse_clixml(data)
    # Should be "first block\r\nsecond block" (no trailing \r\n)
    assert result == b"first block\r\nsecond block"


def test_parse_clixml_unicode_escape_sequences():
    """O01: _parse_clixml should treat each _xDDDD_ token as a UTF-16 code unit and decode it into the corresponding character when valid."""
    # Test basic Unicode characters: _x263A_ (smiley face), _x000D_ (CR), _x000A_ (LF), _x005F_ (underscore)
    data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04">' \
           b'<S S="Error">smiley_x263A_ and newline_x000D__x000A_ and underscore_x005F_</S></Objs>'
    
    result = _parse_clixml(data)
    # Should decode _x263A_ to ☺, _x000D_ to \r, _x000A_ to \n, _x005F_ to _
    expected = b"smiley\xe2\x98\xba and newline\r\n and underscore_"
    assert result == expected


def test_parse_clixml_surrogate_pairs():
    """O01: When two consecutive _xDDDD_ tokens form a valid UTF-16 surrogate pair, _parse_clixml should combine them into the corresponding Unicode scalar value."""
    # Test surrogate pair for emoji: U+1F600 (grinning face) = D83D DE00 in UTF-16
    # _xD83D_ _xDE00_ should become \xf0\x9f\x98\x80 (UTF-8 encoding of U+1F600)
    data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04">' \
           b'<S S="Error">grinning face_xD83D__xDE00_</S></Objs>'
    
    result = _parse_clixml(data)
    # Should decode to grinning face emoji
    expected = b"grinning face\xf0\x9f\x98\x80"
    assert result == expected


def test_parse_clixml_invalid_escape_sequences():
    """O01: _parse_clixml should leave any invalid or incomplete escape sequences unchanged in the output."""
    # Test invalid hex: _x005G_, incomplete: _x005_, too short: _x005_
    data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04">' \
           b'<S S="Error">invalid_x005G_ incomplete_x005_ short_x005_</S></Objs>'
    
    result = _parse_clixml(data)
    # Should leave invalid sequences unchanged
    assert result == b"invalid_x005G_ incomplete_x005_ short_x005_"


def test_parse_clixml_lowercase_hex():
    """O01: _parse_clixml should support lower-case hexadecimal digits in escape sequences."""
    # Test lowercase hex: _x263a_ (smiley face), _x000d_ (CR), _x000a_ (LF)
    data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04">' \
           b'<S S="Error">smiley_x263a_ and crlf_x000d__x000a_</S></Objs>'
    
    result = _parse_clixml(data)
    # Should decode lowercase hex correctly
    expected = b"smiley\xe2\x98\xba and crlf\r\n"
    assert result == expected


def test_parse_clixml_underscore_special_case():
    """O01: _parse_clixml should treat _x005F_ specially: when immediately followed by another escape token, decode to literal underscore before next character; when standalone, remain unchanged."""
    # Test _x005F_ followed by _x000A_ should become "_\n" (underscore + newline)
    # Test standalone _x005F_ should remain "_x005F_"
    data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04">' \
           b'<S S="Error">underscore_then_newline_x005F__x000A_standalone_x005F_</S></Objs>'
    
    result = _parse_clixml(data)
    # Should decode _x005F__x000A_ to "_\n" but leave _x005F_ unchanged
    expected = b"underscore_then_newline_\nstandalone_x005F_"
    assert result == expected
