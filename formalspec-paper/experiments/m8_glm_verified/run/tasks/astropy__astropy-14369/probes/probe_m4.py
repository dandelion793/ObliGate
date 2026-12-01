"""
Behaviour probes for CDS unit parsing with multiple consecutive divisions.
Each probe observes; it never asserts.
"""


def probe_01_j_m_s_kpc2():
    """O01: Parse J/m/s/kpc2 with CDS format and observe unit decomposition."""
    from astropy.units import Unit
    u = Unit("J/m/s/kpc2", format="cds")
    return {
        "scale": u.scale,
        "bases_powers": sorted([(str(b), p) for b, p in zip(u.bases, u.powers)]),
    }


def probe_02_10plus3_j_m_s_kpc2():
    """O02: Parse 10+3J/m/s/kpc2 with CDS format and observe scale and unit decomposition."""
    from astropy.units import Unit
    u = Unit("10+3J/m/s/kpc2", format="cds")
    return {
        "scale": u.scale,
        "bases_powers": sorted([(str(b), p) for b, p in zip(u.bases, u.powers)]),
    }


def probe_03_10minus7_j_s_kpc2():
    """O03: Parse 10-7J/s/kpc2 with CDS format and observe scale and unit decomposition."""
    from astropy.units import Unit
    u = Unit("10-7J/s/kpc2", format="cds")
    return {
        "scale": u.scale,
        "bases_powers": sorted([(str(b), p) for b, p in zip(u.bases, u.powers)]),
    }


def probe_04_m_s_kpc2():
    """O04: Parse m/s/kpc2 with CDS format to test left-to-right associativity of /."""
    from astropy.units import Unit
    u = Unit("m/s/kpc2", format="cds")
    return {
        "scale": u.scale,
        "bases_powers": sorted([(str(b), p) for b, p in zip(u.bases, u.powers)]),
    }


def probe_05_j_m_s():
    """O01: Parse J/m/s with CDS format (three-part division without powers)."""
    from astropy.units import Unit
    u = Unit("J/m/s", format="cds")
    return {
        "scale": u.scale,
        "bases_powers": sorted([(str(b), p) for b, p in zip(u.bases, u.powers)]),
    }


def probe_06_erg_m_s():
    """O01: Parse erg/m/s with CDS format (another three-part division case)."""
    from astropy.units import Unit
    u = Unit("erg/m/s", format="cds")
    return {
        "scale": u.scale,
        "bases_powers": sorted([(str(b), p) for b, p in zip(u.bases, u.powers)]),
    }


def probe_07_km_s():
    """PRESERVE: Parse km/s with CDS format (simple single division, must remain unchanged)."""
    from astropy.units import Unit
    u = Unit("km/s", format="cds")
    return {
        "scale": u.scale,
        "bases_powers": sorted([(str(b), p) for b, p in zip(u.bases, u.powers)]),
    }


def probe_08_erg_s():
    """PRESERVE: Parse erg/s with CDS format (simple single division, must remain unchanged)."""
    from astropy.units import Unit
    u = Unit("erg/s", format="cds")
    return {
        "scale": u.scale,
        "bases_powers": sorted([(str(b), p) for b, p in zip(u.bases, u.powers)]),
    }


def probe_09_10plus3J_m():
    """PRESERVE: Parse 10+3J/m with CDS format (single division with scale, must remain unchanged)."""
    from astropy.units import Unit
    u = Unit("10+3J/m", format="cds")
    return {
        "scale": u.scale,
        "bases_powers": sorted([(str(b), p) for b, p in zip(u.bases, u.powers)]),
    }


def probe_10_J_dot_m():
    """PRESERVE: Parse J.m with CDS format (product of units, must remain unchanged)."""
    from astropy.units import Unit
    u = Unit("J.m", format="cds")
    return {
        "scale": u.scale,
        "bases_powers": sorted([(str(b), p) for b, p in zip(u.bases, u.powers)]),
    }


def probe_11_erg_m_minus2():
    """PRESERVE: Parse erg.m-2 with CDS format (product with negative power, must remain unchanged)."""
    from astropy.units import Unit
    u = Unit("erg.m-2", format="cds")
    return {
        "scale": u.scale,
        "bases_powers": sorted([(str(b), p) for b, p in zip(u.bases, u.powers)]),
    }


def probe_12_cds_reader_units():
    """O07: CDS reader should produce correct composite units for columns with multiple / separators."""
    from astropy.io import ascii
    content = "\n".join([
        "Title:",
        "Authors:",
        "Table:",
        "================================================================================",
        "Byte-by-byte Description of file: tab.txt",
        "--------------------------------------------------------------------------------",
        "   Bytes Format Units          		Label      Explanations",
        "--------------------------------------------------------------------------------",
        "   1- 10 A10    ---            		ID         ID",
        "  12- 21 F10.5  10+3J/m/s/kpc2    	SBCONT     Cont surface brightness",
        "  23- 32 F10.5  10-7J/s/kpc2 		SBLINE     Line surface brightness",
        "--------------------------------------------------------------------------------",
        "ID0001      70.99200   38.51040",
    ])
    dat = ascii.read(content, format="cds")
    sbcont_unit = dat["SBCONT"].unit
    sbline_unit = dat["SBLINE"].unit
    return {
        "SBCONT": {
            "scale": sbcont_unit.scale,
            "bases_powers": sorted(
                [(str(b), p) for b, p in zip(sbcont_unit.bases, sbcont_unit.powers)]
            ),
        },
        "SBLINE": {
            "scale": sbline_unit.scale,
            "bases_powers": sorted(
                [(str(b), p) for b, p in zip(sbline_unit.bases, sbline_unit.powers)]
            ),
        },
    }


def probe_13_inverse_s():
    """O01: Parse /s with CDS format (division-only prefix, inverse unit)."""
    from astropy.units import Unit
    u = Unit("/s", format="cds")
    return {
        "scale": u.scale,
        "bases_powers": sorted([(str(b), p) for b, p in zip(u.bases, u.powers)]),
    }


def probe_14_j_m_s_kpc2_str():
    """O01: String representation of J/m/s/kpc2 parsed from CDS format."""
    from astropy.units import Unit
    u = Unit("J/m/s/kpc2", format="cds")
    return str(u)


def probe_15_10minus7_j_s_kpc2_str():
    """O03: String representation of 10-7J/s/kpc2 parsed from CDS format."""
    from astropy.units import Unit
    u = Unit("10-7J/s/kpc2", format="cds")
    return str(u)


def probe_16_cds_reader_data():
    """O07: CDS reader data values should be read correctly regardless of unit parsing fix."""
    from astropy.io import ascii
    content = "\n".join([
        "Title:",
        "Authors:",
        "Table:",
        "================================================================================",
        "Byte-by-byte Description of file: tab.txt",
        "--------------------------------------------------------------------------------",
        "   Bytes Format Units          		Label      Explanations",
        "--------------------------------------------------------------------------------",
        "   1- 10 A10    ---            		ID         ID",
        "  12- 21 F10.5  10+3J/m/s/kpc2    	SBCONT     Cont surface brightness",
        "  23- 32 F10.5  10-7J/s/kpc2 		SBLINE     Line surface brightness",
        "--------------------------------------------------------------------------------",
        "ID0001      70.99200   38.51040",
        "ID0002      13.05120   28.19240",
    ])
    dat = ascii.read(content, format="cds")
    return {
        "SBCONT_row0": float(dat["SBCONT"][0]),
        "SBLINE_row0": float(dat["SBLINE"][0]),
        "SBCONT_row1": float(dat["SBCONT"][1]),
        "SBLINE_row1": float(dat["SBLINE"][1]),
    }


def probe_17_cds_reader_simple_units():
    """PRESERVE: CDS reader with simple km/s unit should remain unchanged."""
    from astropy.io import ascii
    content = "\n".join([
        "Title:",
        "Authors:",
        "Table:",
        "================================================================================",
        "Byte-by-byte Description of file: tab.txt",
        "--------------------------------------------------------------------------------",
        "   Bytes Format Units          		Label      Explanations",
        "--------------------------------------------------------------------------------",
        "   1- 10 A10    ---            		ID         ID",
        "  12- 21 F10.5  km/s    		VEL        Velocity",
        "--------------------------------------------------------------------------------",
        "ID0001      70.99200",
    ])
    dat = ascii.read(content, format="cds")
    vel_unit = dat["VEL"].unit
    return {
        "scale": vel_unit.scale,
        "bases_powers": sorted(
            [(str(b), p) for b, p in zip(vel_unit.bases, vel_unit.powers)]
        ),
    }


def probe_18_j_m_s_kpc2_dimensionality():
    """O01: Check the SI dimensionality of J/m/s/kpc2 parsed from CDS format."""
    from astropy.units import Unit
    u = Unit("J/m/s/kpc2", format="cds")
    si = u.si
    return {
        "scale": si.scale,
        "bases_powers": sorted([(str(b), p) for b, p in zip(si.bases, si.powers)]),
    }


def probe_19_10minus7_j_s_kpc2_dimensionality():
    """O03: Check the SI dimensionality of 10-7J/s/kpc2 parsed from CDS format."""
    from astropy.units import Unit
    u = Unit("10-7J/s/kpc2", format="cds")
    si = u.si
    return {
        "scale": si.scale,
        "bases_powers": sorted([(str(b), p) for b, p in zip(si.bases, si.powers)]),
    }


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
