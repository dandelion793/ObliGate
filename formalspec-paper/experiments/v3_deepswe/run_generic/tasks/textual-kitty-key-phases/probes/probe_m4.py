def probe_01_keys_phase_field():
    """O01: Keys public API exposes 'phase' field with values 'press', 'repeat', 'release', defaulting to 'press'"""
    try:
        from textual.events import Keys
        # Construct minimal Keys instance (if possible) or inspect class structure
        # Since Keys may be a dataclass or class, check if phase exists and its default
        import inspect
        sig = inspect.signature(Keys.__init__)
        phase_default = sig.parameters.get('phase', None)
        if phase_default and phase_default.default != inspect.Parameter.empty:
            return {'has_phase_param': True, 'phase_default': phase_default.default}
        # Fallback: check class attributes or __annotations__
        annotations = getattr(Keys, '__annotations__', {})
        if 'phase' in annotations:
            return {'has_phase_annotation': True, 'phase_type': str(annotations['phase'])}
        return {'phase_attr_exists': hasattr(Keys, 'phase')}
    except ImportError:
        return {'import_error': 'textual.events'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_02_keys_modifiers_field():
    """O01: Keys public API exposes 'modifiers' field as sorted tuple"""
    try:
        from textual.events import Keys
        import inspect
        sig = inspect.signature(Keys.__init__)
        modifiers_param = sig.parameters.get('modifiers', None)
        if modifiers_param and modifiers_param.default != inspect.Parameter.empty:
            return {'modifiers_default': modifiers_param.default}
        # Check annotation
        annotations = getattr(Keys, '__annotations__', {})
        if 'modifiers' in annotations:
            return {'modifiers_annotation': str(annotations['modifiers'])}
        return {'modifiers_attr_exists': hasattr(Keys, 'modifiers')}
    except ImportError:
        return {'import_error': 'textual.events'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_03_keys_base_key_field():
    """O01: Keys public API exposes 'base_key' field"""
    try:
        from textual.events import Keys
        import inspect
        sig = inspect.signature(Keys.__init__)
        has_base_key = 'base_key' in sig.parameters
        annotations = getattr(Keys, '__annotations__', {})
        has_base_key_ann = 'base_key' in annotations
        return {'has_base_key_param': has_base_key, 'has_base_key_annotation': has_base_key_ann}
    except ImportError:
        return {'import_error': 'textual.events'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_04_keys_shifted_key_field():
    """O01: Keys public API exposes 'shifted_key' field"""
    try:
        from textual.events import Keys
        import inspect
        sig = inspect.signature(Keys.__init__)
        has_shifted_key = 'shifted_key' in sig.parameters
        annotations = getattr(Keys, '__annotations__', {})
        has_shifted_key_ann = 'shifted_key' in annotations
        return {'has_shifted_key_param': has_shifted_key, 'has_shifted_key_annotation': has_shifted_key_ann}
    except ImportError:
        return {'import_error': 'textual.events'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_05_keys_base_layout_key_field():
    """O01: Keys public API exposes 'base_layout_key' field"""
    try:
        from textual.events import Keys
        import inspect
        sig = inspect.signature(Keys.__init__)
        has_base_layout_key = 'base_layout_key' in sig.parameters
        annotations = getattr(Keys, '__annotations__', {})
        has_base_layout_key_ann = 'base_layout_key' in annotations
        return {'has_base_layout_key_param': has_base_layout_key, 'has_base_layout_key_annotation': has_base_layout_key_ann}
    except ImportError:
        return {'import_error': 'textual.events'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_06_keys_is_press_property():
    """O01: Keys exposes convenience property 'is_press'"""
    try:
        from textual.events import Keys
        # Check if property exists on class (not instance, to avoid instantiation issues)
        is_press_exists = hasattr(Keys, 'is_press')
        if is_press_exists:
            # Try to get docstring or type hint to confirm it's a bool property
            prop = getattr(Keys, 'is_press')
            return {'is_press_exists': True, 'is_property': isinstance(prop, property)}
        return {'is_press_exists': False}
    except ImportError:
        return {'import_error': 'textual.events'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_07_keys_is_repeat_property():
    """O01: Keys exposes convenience property 'is_repeat'"""
    try:
        from textual.events import Keys
        is_repeat_exists = hasattr(Keys, 'is_repeat')
        if is_repeat_exists:
            prop = getattr(Keys, 'is_repeat')
            return {'is_repeat_exists': True, 'is_property': isinstance(prop, property)}
        return {'is_repeat_exists': False}
    except ImportError:
        return {'import_error': 'textual.events'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_08_keys_is_release_property():
    """O01: Keys exposes convenience property 'is_release'"""
    try:
        from textual.events import Keys
        is_release_exists = hasattr(Keys, 'is_release')
        if is_release_exists:
            prop = getattr(Keys, 'is_release')
            return {'is_release_exists': True, 'is_property': isinstance(prop, property)}
        return {'is_release_exists': False}
    except ImportError:
        return {'import_error': 'textual.events'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_09_keys_modifier_properties():
    """O01: Keys exposes modifier convenience properties: shift, alt, ctrl, super, hyper, meta"""
    try:
        from textual.events import Keys
        modifiers = ['shift', 'alt', 'ctrl', 'super', 'hyper', 'meta']
        results = {}
        for mod in modifiers:
            exists = hasattr(Keys, mod)
            if exists:
                prop = getattr(Keys, mod)
                results[mod] = {'exists': True, 'is_property': isinstance(prop, property)}
            else:
                results[mod] = {'exists': False}
        return results
    except ImportError:
        return {'import_error': 'textual.events'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_10_kitty_keyboard_module_exists():
    """PRESERVE: textual._kitty_keyboard module exists and is importable"""
    try:
        import textual._kitty_keyboard
        return {'module_importable': True, 'has_KittyKeyboardProtocol': hasattr(textual._kitty_keyboard, 'KittyKeyboardProtocol')}
    except ImportError:
        return {'module_importable': False}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_11_rich_log_widget_exists():
    """PRESERVE: textual.widgets.rich_log.RichLog exists and is importable"""
    try:
        from textual.widgets.rich_log import RichLog
        return {'rich_log_exists': True, 'rich_log_type': type(RichLog).__name__}
    except ImportError:
        return {'rich_log_exists': False}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_12_kitty_keyboard_example_file():
    """PRESERVE: examples/kitty_keyboard_protocol.py exists and contains KittyKeyboardProtocolApp"""
    import os
    example_path = os.path.join('examples', 'kitty_keyboard_protocol.py')
    if not os.path.exists(example_path):
        return {'file_exists': False}
    try:
        with open(example_path, 'r') as f:
            content = f.read()
        has_app_class = 'class KittyKeyboardProtocolApp' in content
        has_log_lines = 'phase=' in content and 'character=' in content
        return {'file_exists': True, 'has_app_class': has_app_class, 'has_log_lines': has_log_lines}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_13_keys_printable_shift_semantics():
    """O02: shift-only printable Kitty events preserve shifted character and metadata: character='A', modifiers=('shift',), base_key='a'"""
    try:
        from textual.events import Keys
        # Attempt to construct or inspect a shift-only printable key event
        # Since concrete construction may require internal types, check for expected behavior patterns
        # Look for presence of character vs base_key separation logic
        import inspect
        sig = inspect.signature(Keys.__init__)
        params = list(sig.parameters.keys())
        return {'init_params': params}
    except ImportError:
        return {'import_error': 'textual.events'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_14_keys_legacy_fallback_names():
    """O03: Legacy ESC-prefixed fallback preserves public key names for Enter, Space, Backspace, Ctrl+letter"""
    try:
        from textual.events import Keys
        # Check if legacy key names like 'enter', 'space', 'backspace', 'ctrl+a' are recognized
        # Look for constants or mappings in Keys or related modules
        keys_attrs = [attr for attr in dir(Keys) if not attr.startswith('_')]
        legacy_candidates = ['enter', 'space', 'backspace', 'ctrl_a', 'ctrl+a']
        found = [cand for cand in legacy_candidates if cand in keys_attrs or cand.upper() in keys_attrs]
        return {'legacy_names_found': found}
    except ImportError:
        return {'import_error': 'textual.events'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_15_keys_character_none_for_non_shift_mods():
    """O02: Non-shift modified printable shortcuts keep names like 'alt+shift+a' with character=None"""
    try:
        from textual.events import Keys
        # Check if Keys supports character=None for multi-modifier combos
        import inspect
        sig = inspect.signature(Keys.__init__)
        char_param = sig.parameters.get('character', None)
        if char_param:
            return {'character_param_exists': True, 'character_default': char_param.default}
        return {'character_param_missing': True}
    except ImportError:
        return {'import_error': 'textual.events'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_16_keys_textual_names_for_aliases():
    """O02: Alternate metadata uses Textual names like shifted_key='plus' and alias ctrl+plus"""
    try:
        from textual.events import Keys
        # Check for presence of 'plus' as a known key name or alias mapping
        # Look for constants or class attributes containing 'plus'
        keys_dict = {k: v for k, v in vars(Keys).items() if not k.startswith('_') and isinstance(v, str)}
        plus_in_keys = any('plus' in v.lower() for v in keys_dict.values())
        return {'plus_in_keys_constants': plus_in_keys, 'keys_constants': list(keys_dict.keys())}
    except ImportError:
        return {'import_error': 'textual.events'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_17_keys_metadata_agreement_legacy():
    """O03: Legacy events populate new metadata agreeing with public key name, e.g. alt+ctrl+a → modifiers=('alt','ctrl'), base_key='a'"""
    try:
        from textual.events import Keys
        # Check if Keys supports consistent modifier ordering and base_key extraction
        # Look for methods or properties that decompose key strings
        methods = [m for m in dir(Keys) if not m.startswith('_') and callable(getattr(Keys, m))]
        decompose_methods = [m for m in methods if 'parse' in m.lower() or 'split' in m.lower() or 'from' in m.lower()]
        return {'decompose_methods': decompose_methods}
    except ImportError:
        return {'import_error': 'textual.events'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_18_keys_sorted_modifiers():
    """O01: modifiers field is a sorted tuple"""
    try:
        from textual.events import Keys
        # Check if modifiers is documented or annotated as tuple
        import inspect
        annotations = getattr(Keys, '__annotations__', {})
        modifiers_ann = annotations.get('modifiers', None)
        if modifiers_ann:
            ann_str = str(modifiers_ann)
            return {'modifiers_annotation_str': ann_str, 'is_tuple_hint': 'tuple' in ann_str.lower()}
        return {'no_modifiers_annotation': True}
    except ImportError:
        return {'import_error': 'textual.events'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_19_keys_phase_values_enumeration():
    """O01: phase field accepts only 'press', 'repeat', 'release'"""
    try:
        from textual.events import Keys
        # Check for enum or literal annotation
        import inspect
        annotations = getattr(Keys, '__annotations__', {})
        phase_ann = annotations.get('phase', None)
        if phase_ann:
            ann_str = str(phase_ann)
            return {'phase_annotation': ann_str, 'has_press_literal': 'press' in ann_str}
        return {'no_phase_annotation': True}
    except ImportError:
        return {'import_error': 'textual.events'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_20_kitty_keyboard_app_entrypoint():
    """PRESERVE: examples/kitty_keyboard_protocol.py has guarded entrypoint (if __name__ == '__main__')"""
    import os
    example_path = os.path.join('examples', 'kitty_keyboard_protocol.py')
    if not os.path.exists(example_path):
        return {'file_exists': False}
    try:
        with open(example_path, 'r') as f:
            content = f.read()
        has_guarded_entry = 'if __name__ == \'__main__\':' in content or 'if __name__ == "__main__":' in content
        return {'has_guarded_entry': has_guarded_entry}
    except Exception as e:
        return {'error': type(e).__name__}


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
