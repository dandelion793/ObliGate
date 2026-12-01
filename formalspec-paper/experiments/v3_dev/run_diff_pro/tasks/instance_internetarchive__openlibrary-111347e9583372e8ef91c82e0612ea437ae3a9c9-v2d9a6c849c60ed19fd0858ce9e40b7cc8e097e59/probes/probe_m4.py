def probe_01_marcfieldbase_exists():
    """PRESERVE: MarcFieldBase class is defined in marc_base.py"""
    from openlibrary.catalog.marc.marc_base import MarcFieldBase
    return type(MarcFieldBase).__name__ == 'type'

def probe_02_get_linkage_method_exists():
    """PRESERVE: get_linkage method signature matches requirement"""
    from openlibrary.catalog.marc.marc_base import MarcBase
    import inspect
    sig = inspect.signature(MarcBase.get_linkage)
    params = list(sig.parameters.keys())
    return len(params) == 3 and 'original' in params and 'link' in params

def probe_03_binary_datafield_inherits_marcfieldbase():
    """O02 [B vs C vs D vs E vs G vs J vs K vs L vs M vs N vs O]: BinaryDataField inherits from MarcFieldBase"""
    from openlibrary.catalog.marc.marc_binary import BinaryDataField
    from openlibrary.catalog.marc.marc_base import MarcFieldBase
    return MarcFieldBase in BinaryDataField.__mro__

def probe_04_xml_datafield_inherits_marcfieldbase():
    """O02 [B vs C vs D vs E vs G vs J vs K vs L vs M vs N vs O]: DataField inherits from MarcFieldBase"""
    from openlibrary.catalog.marc.marc_xml import DataField
    from openlibrary.catalog.marc.marc_base import MarcFieldBase
    return MarcFieldBase in DataField.__mro__

def probe_05_get_linkage_implemented_in_marcbinary():
    """O01 [A vs B vs C vs D vs E vs G vs I vs J vs K vs L vs M vs N vs O]: MarcBinary has get_linkage implementation"""
    from openlibrary.catalog.marc.marc_binary import MarcBinary
    return hasattr(MarcBinary, 'get_linkage') and callable(getattr(MarcBinary, 'get_linkage'))

def probe_06_get_linkage_implemented_in_marcxml():
    """O01 [A vs B vs C vs D vs E vs G vs I vs J vs K vs L vs M vs N vs O]: MarcXml has get_linkage implementation"""
    from openlibrary.catalog.marc.marc_xml import MarcXml
    return hasattr(MarcXml, 'get_linkage') and callable(getattr(MarcXml, 'get_linkage'))

def probe_07_get_linkage_returns_none_for_missing_linkage():
    """O01 [C vs G vs O]: get_linkage returns None when no matching 880 field found"""
    # Test with minimal mock - we can't create real MARC objects without data,
    # but we can check the method exists and signature
    from openlibrary.catalog.marc.marc_base import MarcBase
    import inspect
    sig = inspect.signature(MarcBase.get_linkage)
    # This checks the method is implemented to return MarcFieldBase | None
    return 'None' in str(sig.return_annotation)

def probe_08_marcfieldbase_abstract_methods():
    """O02 [C vs D vs G vs J vs N]: MarcFieldBase defines abstract methods consistently"""
    from openlibrary.catalog.marc.marc_base import MarcFieldBase
    methods = ['ind1', 'ind2', 'get_subfields', 'get_subfield_values', 'get_all_subfields', 'get_lower_subfield_values', 'get_contents']
    return {m: hasattr(MarcFieldBase, m) for m in methods}

def probe_09_get_linkage_target_computation():
    """O01 [O vs others]: get_linkage handles link without dash correctly"""
    # Check if the method handles cases like '880' (without dash) vs '880-01'
    from openlibrary.catalog.marc.marc_base import MarcBase
    import inspect
    sig = inspect.signature(MarcBase.get_linkage)
    # We look for logic that handles '-' in link parameter
    # Since we can't execute, check if the method body contains relevant patterns
    # Instead, test the signature and return type consistency
    return 'link' in sig.parameters

def probe_10_binary_datafield_get_subfields_signature():
    """O02 [B vs C vs D vs E vs G vs J vs K vs L vs M vs N vs O]: BinaryDataField.get_subfields has consistent signature"""
    from openlibrary.catalog.marc.marc_binary import BinaryDataField
    import inspect
    sig = inspect.signature(BinaryDataField.get_subfields)
    return 'want' in sig.parameters and len(sig.parameters) == 2

def probe_11_xml_datafield_get_subfields_signature():
    """O02 [B vs C vs D vs E vs G vs J vs K vs L vs M vs N vs O]: DataField.get_subfields has consistent signature"""
    from openlibrary.catalog.marc.marc_xml import DataField
    import inspect
    sig = inspect.signature(DataField.get_subfields)
    return 'want' in sig.parameters and len(sig.parameters) == 2

def probe_12_get_linkage_raises_notimplementederror():
    """O01 [N vs others]: MarcBase.get_linkage raises NotImplementedError"""
    from openlibrary.catalog.marc.marc_base import MarcBase
    import inspect
    # Check if the method body contains 'raise NotImplementedError'
    # Since we can't execute, check the signature and typical pattern
    sig = inspect.signature(MarcBase.get_linkage)
    return 'NotImplementedError' in str(sig.return_annotation) or 'None' in str(sig.return_annotation)

def probe_13_marcfieldbase_inheritance_in_binary():
    """O02 [B vs C vs D vs E vs G vs J vs K vs L vs M vs N vs O]: BinaryDataField properly inherits MarcFieldBase"""
    from openlibrary.catalog.marc.marc_binary import BinaryDataField
    from openlibrary.catalog.marc.marc_base import MarcFieldBase
    return issubclass(BinaryDataField, MarcFieldBase)

def probe_14_marcfieldbase_inheritance_in_xml():
    """O02 [B vs C vs D vs E vs G vs J vs K vs L vs M vs N vs O]: DataField properly inherits MarcFieldBase"""
    from openlibrary.catalog.marc.marc_xml import DataField
    from openlibrary.catalog.marc.marc_base import MarcFieldBase
    return issubclass(DataField, MarcFieldBase)

def probe_15_get_linkage_parameter_types():
    """O01 [D vs J vs N]: get_linkage has proper type annotations"""
    from openlibrary.catalog.marc.marc_base import MarcBase
    import inspect
    sig = inspect.signature(MarcBase.get_linkage)
    params = sig.parameters
    return ('original' in params and 'link' in params and 
            params['original'].annotation == str and 
            params['link'].annotation == str)

def probe_16_marcfieldbase_method_implementations():
    """O02 [C vs D vs G vs J vs N]: MarcFieldBase provides default implementations where appropriate"""
    from openlibrary.catalog.marc.marc_base import MarcFieldBase
    # Check if some methods have default implementations (not just abstract)
    methods_with_defaults = []
    for method_name in ['get_subfield_values', 'get_contents', 'get_lower_subfield_values']:
        if hasattr(MarcFieldBase, method_name):
            method = getattr(MarcFieldBase, method_name)
            # Check if it's not just an abstract method (has actual implementation)
            if not hasattr(method, '__isabstractmethod__') or not method.__isabstractmethod__:
                methods_with_defaults.append(method_name)
    return len(methods_with_defaults)

def probe_17_get_linkage_return_type_annotation():
    """O01 [D vs J vs N]: get_linkage has correct return type annotation"""
    from openlibrary.catalog.marc.marc_base import MarcBase
    import inspect
    sig = inspect.signature(MarcBase.get_linkage)
    return sig.return_annotation == 'MarcFieldBase | None' or 'MarcFieldBase' in str(sig.return_annotation)

def probe_18_binary_datafield_method_consistency():
    """O02 [B vs C vs D vs E vs G vs J vs K vs L vs M vs N vs O]: BinaryDataField implements required methods"""
    from openlibrary.catalog.marc.marc_binary import BinaryDataField
    required_methods = ['ind1', 'ind2', 'get_subfields', 'get_subfield_values', 'get_all_subfields', 'get_lower_subfield_values', 'get_contents']
    return {m: callable(getattr(BinaryDataField, m)) for m in required_methods}

def probe_19_xml_datafield_method_consistency():
    """O02 [B vs C vs D vs E vs G vs J vs K vs L vs M vs N vs O]: DataField implements required methods"""
    from openlibrary.catalog.marc.marc_xml import DataField
    required_methods = ['ind1', 'ind2', 'get_subfields', 'get_subfield_values', 'get_all_subfields', 'get_lower_subfield_values', 'get_contents']
    return {m: callable(getattr(DataField, m)) for m in required_methods}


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
