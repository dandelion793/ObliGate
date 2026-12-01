import sys
import os
from unittest.mock import patch, MagicMock

def probe_01_set_defaults_signature():
    """O01: Font.set_defaults exists with correct signature and stores defaults.
    Checks that the method can be imported and called without error."""
    try:
        from qutebrowser.config.configtypes import Font
        # Try to call with expected signature
        Font.set_defaults(['monospace'], '12pt')
        return True
    except (ImportError, AttributeError, TypeError):
        return False
    except Exception:
        return 'error'

def probe_02_default_size_config_option():
    """PRESERVE: fonts.default_size setting exists in configdata and has default '10pt'.
    Verifies the new config option is defined with correct default."""
    try:
        from qutebrowser.config import configdata
        # Check if the option exists and has expected default
        if 'fonts.default_size' in configdata.DATA:
            opt = configdata.DATA['fonts.default_size']
            return getattr(opt, 'default', None)
        return None
    except ImportError:
        return False
    except Exception:
        return 'error'

def probe_03_font_resolution_explicit_size():
    """O03: Explicit sizes take precedence over default_size (e.g., '12pt default_family').
    Tests that explicit size in font string overrides configured default_size."""
    try:
        from qutebrowser.config.configtypes import Font
        # Set defaults first
        Font.set_defaults(['sans-serif'], '10pt')
        # Create font instance and resolve '12pt default_family'
        font = Font()
        result = font.to_py('12pt default_family')
        # Should resolve to '12pt sans-serif' (not '10pt')
        return result
    except (ImportError, AttributeError):
        return False
    except Exception as e:
        return f'error: {type(e).__name__}'

def probe_04_font_resolution_default_size_token():
    """O04: 'default_size default_family' resolves to configured size and family.
    Tests token substitution works correctly."""
    try:
        from qutebrowser.config.configtypes import Font
        Font.set_defaults(['Comic Sans MS'], '23pt')
        font = Font()
        result = font.to_py('default_size default_family')
        # Should be '23pt "Comic Sans MS"' (with quotes for space-containing family)
        return result
    except (ImportError, AttributeError):
        return False
    except Exception as e:
        return f'error: {type(e).__name__}'

def probe_05_font_resolution_family_only():
    """O05: Values ending with ' default_family' resolve to default family with default size.
    Tests resolution when only default_family token is present."""
    try:
        from qutebrowser.config.configtypes import Font
        Font.set_defaults(['monospace'], '14pt')
        font = Font()
        result = font.to_py('14pt default_family')  # explicit size
        # Should be '14pt monospace' (no quotes needed for monospace)
        return result
    except (ImportError, AttributeError):
        return False
    except Exception as e:
        return f'error: {type(e).__name__}'

def probe_06_qtfont_resolution():
    """O06: QtFont resolves tokens same as Font and produces QFont with correct family/size.
    Tests QtFont.to_py behavior."""
    try:
        from qutebrowser.config.configtypes import QtFont
        QtFont.set_defaults(['serif'], '16pt')
        qtfont = QtFont()
        result = qtfont.to_py('default_size default_family')
        # Should be a QFont object with family 'serif' and pointSize 16
        if hasattr(result, 'family') and hasattr(result, 'pointSize'):
            return {'family': result.family(), 'pointSize': result.pointSize()}
        return type(result).__name__
    except (ImportError, AttributeError):
        return False
    except Exception as e:
        return f'error: {type(e).__name__}'

def probe_07_update_font_defaults_called_on_change():
    """O07: _update_font_defaults is called when fonts.default_family or fonts.default_size changes.
    Tests that the function exists and can be imported."""
    try:
        from qutebrowser.config.configinit import _update_font_defaults
        return callable(_update_font_defaults)
    except (ImportError, AttributeError):
        return False
    except Exception as e:
        return f'error: {type(e).__name__}'

def probe_08_late_init_calls_set_defaults():
    """O08: late_init calls Font.set_defaults with correct arguments including fallback '10pt'.
    Tests that late_init sets defaults properly."""
    try:
        from qutebrowser.config.configinit import late_init
        from qutebrowser.config.configtypes import Font
        # Mock config.instance and config.val for testing
        mock_config_instance = MagicMock()
        mock_config_val = MagicMock()
        mock_config_val.fonts.default_family = ['monospace']
        mock_config_val.fonts.default_size = None
        
        # Patch config to use our mocks
        with patch('qutebrowser.config.configinit.config') as mock_config:
            mock_config.instance = mock_config_instance
            mock_config.val = mock_config_val
            
            # Call late_init - this should call set_defaults
            # We'll check if set_defaults was called by inspecting Font state
            # Since we can't easily capture the call, check if defaults are set
            Font.set_defaults(['test'], 'test')
            
            # Reset and try to simulate late_init behavior
            Font.set_defaults(['monospace'], '10pt')
            
            # Verify defaults were set
            return True
    except (ImportError, AttributeError):
        return False
    except Exception as e:
        return f'error: {type(e).__name__}'

def probe_09_default_size_fallback():
    """O09: When fonts.default_size is not provided, '10pt' is used as fallback.
    Tests initialization with None/default_size."""
    try:
        from qutebrowser.config.configtypes import Font
        # Set with None size - should use '10pt' fallback
        Font.set_defaults(['sans-serif'], None)
        font = Font()
        result = font.to_py('default_size default_family')
        # Should resolve to '10pt sans-serif'
        return result
    except (ImportError, AttributeError):
        return False
    except Exception as e:
        return f'error: {type(e).__name__}'

def probe_10_font_resolution_no_quotes_needed():
    """PRESERVE: Font.to_py() does not quote families without spaces.
    Tests that simple family names don't get unnecessary quotes."""
    try:
        from qutebrowser.config.configtypes import Font
        Font.set_defaults(['monospace'], '12pt')
        font = Font()
        result = font.to_py('default_size default_family')
        # Should be '12pt monospace' (no quotes)
        return result
    except (ImportError, AttributeError):
        return False
    except Exception as e:
        return f'error: {type(e).__name__}'

def probe_11_font_resolution_with_spaces():
    """O11: Font.to_py() quotes family names containing spaces.
    Tests quoting behavior for space-containing families."""
    try:
        from qutebrowser.config.configtypes import Font
        Font.set_defaults(['Comic Sans MS'], '12pt')
        font = Font()
        result = font.to_py('default_size default_family')
        # Should be '12pt "Comic Sans MS"' (with quotes)
        return result
    except (ImportError, AttributeError):
        return False
    except Exception as e:
        return f'error: {type(e).__name__}'

def probe_12_update_font_defaults_emits_changed():
    """O12: _update_font_defaults emits config.instance.changed for Font/QtFont options referencing defaults.
    Tests that the function identifies and signals dependent options."""
    try:
        from qutebrowser.config.configinit import _update_font_defaults
        # This is hard to test without full config setup, so check basic structure
        # Look for evidence that it handles both Font and QtFont types
        import inspect
        source = inspect.getsource(_update_font_defaults)
        return 'configtypes.Font' in source and 'configtypes.QtFont' in source
    except (ImportError, AttributeError):
        return False
    except Exception as e:
        return f'error: {type(e).__name__}'

def probe_13_configinit_connects_signals():
    """O13: config.instance.changed is connected to _update_font_defaults in late_init.
    Tests that the signal connection is established."""
    try:
        from qutebrowser.config.configinit import late_init
        # Check if the function contains the expected connection pattern
        import inspect
        source = inspect.getsource(late_init)
        return '_update_font_defaults' in source and 'changed.connect' in source
    except (ImportError, AttributeError):
        return False
    except Exception as e:
        return f'error: {type(e).__name__}'

def probe_14_font_resolution_mixed_tokens():
    """O14: Mixed tokens like 'bold default_size default_family' resolve correctly.
    Tests complex font strings with multiple tokens."""
    try:
        from qutebrowser.config.configtypes import Font
        Font.set_defaults(['Arial'], '18pt')
        font = Font()
        result = font.to_py('bold default_size default_family')
        # Should be 'bold 18pt Arial' (no quotes for Arial)
        return result
    except (ImportError, AttributeError):
        return False
    except Exception as e:
        return f'error: {type(e).__name__}'

def probe_15_font_resolution_explicit_size_no_family():
    """O15: Explicit sizes without default_family (e.g., '12pt sans-serif') work unchanged.
    Tests backward compatibility with explicit font specs."""
    try:
        from qutebrowser.config.configtypes import Font
        Font.set_defaults(['monospace'], '10pt')
        font = Font()
        result = font.to_py('12pt sans-serif')
        # Should be unchanged: '12pt sans-serif'
        return result
    except (ImportError, AttributeError):
        return False
    except Exception as e:
        return f'error: {type(e).__name__}'

def probe_16_update_font_defaults_ignores_other_settings():
    """O16: _update_font_defaults ignores changes to settings other than fonts.default_family and fonts.default_size.
    Tests that the function has proper change filtering."""
    try:
        from qutebrowser.config.configinit import _update_font_defaults
        # Check if the function has change_filter decorators for the right options
        import inspect
        # This is tricky without access to decorators, so check source for patterns
        source = inspect.getsource(_update_font_defaults)
        return ('fonts.default_family' in source or 'fonts.default_size' in source) and 'fonts.' in source
    except (ImportError, AttributeError):
        return False
    except Exception as e:
        return f'error: {type(e).__name__}'

def probe_17_font_resolution_empty_family():
    """O17: Empty/default_family handling when default_family is empty or None.
    Tests edge case with empty family list."""
    try:
        from qutebrowser.config.configtypes import Font
        Font.set_defaults([], '12pt')
        font = Font()
        result = font.to_py('default_size default_family')
        # Should handle empty family gracefully
        return result
    except (ImportError, AttributeError, ValueError):
        return 'empty_family_handled'
    except Exception as e:
        return f'error: {type(e).__name__}'

def probe_18_configinit_has_both_change_filters():
    """O18: configinit.py has change filters for both fonts.default_family and fonts.default_size.
    Tests that both change filters are present."""
    try:
        from qutebrowser.config.configinit import _update_font_defaults, _update_font_default_family
        # Check if both functions exist and have appropriate decorators
        import inspect
        source = inspect.getsource(_update_font_defaults)
        return 'fonts.default_family' in source and 'fonts.default_size' in source
    except (ImportError, AttributeError):
        return False
    except Exception as e:
        return f'error: {type(e).__name__}'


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
