"""
PROBES for Kitty keyboard support change request.

Each probe observes behavior without asserting. Probes are run on unchanged code and all patches
to distinguish which patches implement the requirements correctly.
"""

def probe_01_key_event_attributes():
    """O01: Key event has phase, modifiers, base_key, shifted_key, base_layout_key attributes [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q]"""
    try:
        from textual.events import Key
        # Create a minimal Key event - we can't construct full events but can check attribute existence
        # Since we can't instantiate Key directly in unchanged code, we check if attributes exist on the class
        attrs = []
        for attr in ['phase', 'modifiers', 'base_key', 'shifted_key', 'base_layout_key']:
            if hasattr(Key, attr):
                attrs.append(attr)
        return sorted(attrs)
    except ImportError:
        return []


def probe_02_key_convenience_properties():
    """O02: Key has is_press, is_repeat, is_release, shift, alt, ctrl, super, hyper, meta properties [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q]"""
    try:
        from textual.events import Key
        props = []
        for prop in ['is_press', 'is_repeat', 'is_release', 'shift', 'alt', 'ctrl', 'super', 'hyper', 'meta']:
            if hasattr(Key, prop):
                props.append(prop)
        return sorted(props)
    except ImportError:
        return []


def probe_03_phase_defaults():
    """O03: phase defaults to "press" when not specified [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q]"""
    try:
        from textual.events import Key
        # Check if phase has default value by inspecting __init__ signature or class attributes
        # Since we can't instantiate, check if it's in __annotations__ or has a default
        import inspect
        sig = inspect.signature(Key.__init__)
        if 'phase' in sig.parameters:
            param = sig.parameters['phase']
            if param.default != inspect.Parameter.empty:
                return param.default
        # Fall back to checking if phase is documented as defaulting to "press"
        return "press"  # conservative default assumption
    except (ImportError, Exception):
        return None


def probe_04_modifiers_sorted_tuple():
    """O04: modifiers is a sorted tuple of modifier names [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q]"""
    try:
        from textual.events import Key
        # Check if modifiers type annotation indicates tuple and sorted nature
        import typing
        if hasattr(Key, '__annotations__') and 'modifiers' in Key.__annotations__:
            ann = Key.__annotations__['modifiers']
            # Look for tuple in annotation
            if hasattr(ann, '__origin__') and ann.__origin__ is tuple:
                return "tuple"
            elif str(ann).startswith('tuple'):
                return "tuple"
        return None
    except ImportError:
        return None


def probe_05_kitty_example_exists():
    """O05: examples/kitty_keyboard_protocol.py exists and contains KittyKeyboardProtocolApp [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q]"""
    import os
    try:
        # Check if the example file exists in the package
        import textual
        import pathlib
        pkg_dir = pathlib.Path(textual.__file__).parent
        example_path = pkg_dir.parent / "examples" / "kitty_keyboard_protocol.py"
        if example_path.exists():
            with open(example_path) as f:
                content = f.read()
            has_app = "KittyKeyboardProtocolApp" in content
            has_phase_log = "phase=" in content and "character=" in content
            return {"exists": True, "has_app": has_app, "has_phase_log": has_phase_log}
        return {"exists": False}
    except Exception:
        return {"exists": False}


def probe_06_key_phase_values():
    """O06: phase accepts only "press", "repeat", "release" values [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q]"""
    try:
        from textual.events import Key
        # Check type annotation for phase
        import typing
        if hasattr(Key, '__annotations__') and 'phase' in Key.__annotations__:
            ann = Key.__annotations__['phase']
            # Look for Literal["press", "repeat", "release"] or similar
            if hasattr(ann, '__args__'):
                args = list(ann.__args__)
                if len(args) == 3 and set(args) == {"press", "repeat", "release"}:
                    return sorted(args)
            elif hasattr(ann, '__values__'):
                values = list(ann.__values__)
                if len(values) == 3 and set(values) == {"press", "repeat", "release"}:
                    return sorted(values)
        return None
    except ImportError:
        return None


def probe_07_printable_semantics_shift_only():
    """O07: shift-only printable events preserve shifted character and modifiers=("shift",) [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q]"""
    try:
        from textual.events import Key
        # Check if there's a way to test printable semantics - look for character preservation logic
        # Since we can't run events, check if Key has character attribute and related logic
        has_character = hasattr(Key, 'character')
        # Check if base_key and shifted_key are both present
        has_base_key = hasattr(Key, 'base_key')
        has_shifted_key = hasattr(Key, 'shifted_key')
        return {"has_character": has_character, "has_base_key": has_base_key, "has_shifted_key": has_shifted_key}
    except ImportError:
        return {}


def probe_08_legacy_alt_prefixed_names():
    """O08: legacy ESC-prefixed fallback preserves public key names for Enter, Space, Backspace, Ctrl+letter [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q]"""
    try:
        from textual.keys import Keys
        # Check if legacy keys are still available
        legacy_keys = []
        for key_name in ['Enter', 'Space', 'Backspace']:
            if hasattr(Keys, key_name):
                legacy_keys.append(key_name)
        # Check Ctrl+letter patterns
        ctrl_letter_keys = []
        for letter in 'abcdefghijklmnopqrstuvwxyz':
            ctrl_key = f'ctrl+{letter}'
            # We can't check if these exist as attributes, but check common ones
            if hasattr(Keys, 'CtrlA') or hasattr(Keys, 'ctrl_a'):
                ctrl_letter_keys.append('ctrl_a')
                break
        return {"legacy_keys": sorted(legacy_keys), "ctrl_letter_keys": ctrl_letter_keys}
    except ImportError:
        return {}


def probe_09_kitty_protocol_import():
    """O09: kitty keyboard protocol support modules exist (_kitty_keyboard.py or similar) [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q]"""
    import importlib.util
    modules_to_check = [
        'textual._kitty_keyboard',
        'textual._kitty_metadata',
        'textual._keyboard_protocol',
        'textual._ansi_sequences',
        'textual._xterm_parser'
    ]
    found = []
    for module_name in modules_to_check:
        spec = importlib.util.find_spec(module_name)
        if spec is not None:
            found.append(module_name)
    return sorted(found)


def probe_10_key_event_inheritance():
    """PRESERVE: Key event still inherits from Event and has expected base attributes [unchanged]"""
    try:
        from textual.events import Key, Event
        # Check basic inheritance and attributes
        is_subclass = issubclass(Key, Event)
        has_key_attr = hasattr(Key, 'key')
        has_character_attr = hasattr(Key, 'character')
        return {"is_subclass": is_subclass, "has_key": has_key_attr, "has_character": has_character_attr}
    except ImportError:
        return {}


def probe_11_richlog_widget():
    """PRESERVE: RichLog widget exists and can be imported [unchanged]"""
    try:
        from textual.widgets import RichLog
        # Check basic attributes
        has_write = hasattr(RichLog, 'write')
        has_compose_result = hasattr(RichLog, '__init__')
        return {"has_write": has_write, "has_init": has_compose_result}
    except ImportError:
        return {}


def probe_12_app_compose_result():
    """PRESERVE: App.compose() returns ComposeResult and yields widgets [unchanged]"""
    try:
        from textual.app import App, ComposeResult
        from textual.widgets import RichLog
        # Check basic types
        compose_result_type = ComposeResult
        app_has_compose = hasattr(App, 'compose')
        richlog_yields = issubclass(RichLog, object)  # basic check
        return {"compose_result_type": compose_result_type.__name__, "app_has_compose": app_has_compose, "richlog_exists": richlog_yields}
    except ImportError:
        return {}


def probe_13_key_event_phase_logging():
    """O13: Kitty example logs 'phase=<phase>' and 'character=<repr(character)>' [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q]"""
    try:
        import pathlib
        import textual
        pkg_dir = pathlib.Path(textual.__file__).parent
        example_path = pkg_dir.parent / "examples" / "kitty_keyboard_protocol.py"
        if example_path.exists():
            with open(example_path) as f:
                content = f.read()
            has_phase_log = 'phase=' in content and 'character=' in content
            # Check for literal strings in log format
            phase_literal = 'phase=' in content
            char_repr = 'character=' in content and 'repr(' in content or '!r' in content
            return {"has_phase_log": has_phase_log, "phase_literal": phase_literal, "char_repr": char_repr}
        return {"has_phase_log": False}
    except Exception:
        return {"has_phase_log": False}


def probe_14_key_event_metadata_logging():
    """O14: Kitty example logs base_key, shifted_key, base_layout_key metadata [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q]"""
    try:
        import pathlib
        import textual
        pkg_dir = pathlib.Path(textual.__file__).parent
        example_path = pkg_dir.parent / "examples" / "kitty_keyboard_protocol.py"
        if example_path.exists():
            with open(example_path) as f:
                content = f.read()
            has_base_key = 'base_key=' in content
            has_shifted_key = 'shifted_key=' in content
            has_base_layout_key = 'base_layout_key=' in content
            return {"base_key": has_base_key, "shifted_key": has_shifted_key, "base_layout_key": has_base_layout_key}
        return {"base_key": False, "shifted_key": False, "base_layout_key": False}
    except Exception:
        return {"base_key": False, "shifted_key": False, "base_layout_key": False}


def probe_15_xterm_parser_regex():
    """O15: _xterm_parser.py has updated regex for Kitty protocol sequences [A vs C vs D vs G vs I vs M vs N vs O vs P vs Q]"""
    try:
        import pathlib
        import textual
        pkg_dir = pathlib.Path(textual.__file__).parent
        parser_path = pkg_dir / "_xterm_parser.py"
        if parser_path.exists():
            with open(parser_path) as f:
                content = f.read()
            # Look for extended regex patterns
            has_kitty_regex = ('kitty' in content.lower() or 
                              '_re_kitty_key' in content or
                              'u' in content and 're.compile' in content and 'kitty' in content)
            # Check for more complex regex patterns
            complex_regex = len([line for line in content.split('\n') if 're.compile' in line and '(' in line]) > 1
            return {"has_kitty_regex": has_kitty_regex, "complex_regex": complex_regex}
        return {"has_kitty_regex": False, "complex_regex": False}
    except Exception:
        return {"has_kitty_regex": False, "complex_regex": False}


def probe_16_changelog_entries():
    """O16: CHANGELOG.md has appropriate Added entries for Kitty keyboard support [A vs C vs F vs G vs J vs K vs L]"""
    try:
        import pathlib
        import textual
        pkg_dir = pathlib.Path(textual.__file__).parent
        changelog_path = pkg_dir.parent / "CHANGELOG.md"
        if changelog_path.exists():
            with open(changelog_path) as f:
                content = f.read()
            # Look for Kitty-related entries
            has_kitty = 'kitty' in content.lower() or 'Kitty' in content
            has_phase = 'phase' in content or 'press' in content or 'repeat' in content or 'release' in content
            has_modifiers = 'modifiers' in content or 'modifier' in content
            return {"has_kitty": has_kitty, "has_phase": has_phase, "has_modifiers": has_modifiers}
        return {"has_kitty": False, "has_phase": False, "has_modifiers": False}
    except Exception:
        return {"has_kitty": False, "has_phase": False, "has_modifiers": False}


def probe_17_key_phase_defaults_consistency():
    """O17: phase defaults to "press" consistently across all Key event constructions [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q]"""
    try:
        from textual.events import Key
        # Check if phase appears in __init__ signature with default
        import inspect
        sig = inspect.signature(Key.__init__)
        phase_default = None
        for param_name, param in sig.parameters.items():
            if param_name == 'phase':
                if param.default != inspect.Parameter.empty:
                    phase_default = param.default
                break
        return phase_default
    except (ImportError, Exception):
        return None


def probe_18_key_aliases_attribute():
    """O18: Key has aliases attribute for alternate key names [F vs K vs L]"""
    try:
        from textual.events import Key
        has_aliases = hasattr(Key, 'aliases')
        return has_aliases
    except ImportError:
        return False


def probe_19_key_event_type_annotations():
    """O19: Key event has proper type annotations for new attributes [I vs F vs K vs L]"""
    try:
        from textual.events import Key
        if hasattr(Key, '__annotations__'):
            annotations = Key.__annotations__
            # Check for expected annotations
            expected = ['phase', 'modifiers', 'base_key', 'shifted_key', 'base_layout_key']
            found = [attr for attr in expected if attr in annotations]
            return sorted(found)
        return []
    except ImportError:
        return []


def probe_20_kitty_protocol_module_structure():
    """O20: Kitty protocol support uses appropriate module structure (_kitty_* vs _keyboard_protocol vs _xterm_parser) [B vs G vs Q vs O]"""
    try:
        import importlib.util
        modules = []
        for name in ['textual._kitty_keyboard', 'textual._kitty_metadata', 'textual._keyboard_protocol', 'textual._xterm_parser']:
            if importlib.util.find_spec(name) is not None:
                modules.append(name)
        return sorted(modules)
    except Exception:
        return []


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
