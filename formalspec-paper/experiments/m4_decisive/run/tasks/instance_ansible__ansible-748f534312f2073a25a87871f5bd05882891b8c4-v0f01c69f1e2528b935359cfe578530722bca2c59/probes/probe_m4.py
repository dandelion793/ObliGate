import os
import sys
from unittest.mock import patch, MagicMock

def probe_01_pkg_mgr_key_always_present():
    """O01: The `collect` method of `PkgMgrFactCollector` must always return a dictionary that includes the key 'pkg_mgr'; when no valid manager can be inferred, the value must be 'unknown'."""
    from lib.ansible.module_utils.facts.system.pkg_mgr import PkgMgrFactCollector
    collector = PkgMgrFactCollector()
    collected_facts = {'ansible_distribution': 'Unknown', 'ansible_distribution_major_version': '1'}
    result = collector.collect(collected_facts=collected_facts)
    return {'has_pkg_mgr_key': 'pkg_mgr' in result, 'pkg_mgr_value': result.get('pkg_mgr')}

def probe_02_fedora_dnf_exists_realpath_dnf5():
    """O02: On Fedora systems (where 'ansible_distribution' equals 'Fedora') in which `/usr/bin/dnf` exists, the result of `os.path.realpath('/usr/bin/dnf')` determines the version: if it points to `/usr/bin/dnf5`, the 'pkg_mgr' value must be 'dnf5'; otherwise it must be 'dnf'."""
    from lib.ansible.module_utils.facts.system.pkg_mgr import PkgMgrFactCollector
    collector = PkgMgrFactCollector()
    collected_facts = {'ansible_distribution': 'Fedora', 'ansible_distribution_major_version': '39'}
    
    with patch('os.path.exists') as mock_exists, patch('os.path.realpath') as mock_realpath:
        mock_exists.return_value = True
        mock_realpath.return_value = '/usr/bin/dnf5'
        result = collector.collect(collected_facts=collected_facts)
    
    return {'pkg_mgr': result.get('pkg_mgr')}

def probe_03_fedora_dnf_exists_realpath_not_dnf5():
    """O03: If `/usr/bin/dnf` does not exist but `/usr/bin/microdnf` does, the same resolution criterion applies: if it resolves to `/usr/bin/dnf5`, the method must return 'dnf5'; in any other case, it must return 'dnf'."""
    from lib.ansible.module_utils.facts.system.pkg_mgr import PkgMgrFactCollector
    collector = PkgMgrFactCollector()
    collected_facts = {'ansible_distribution': 'Fedora', 'ansible_distribution_major_version': '38'}
    
    with patch('os.path.exists') as mock_exists, patch('os.path.realpath') as mock_realpath:
        mock_exists.side_effect = lambda path: path == '/usr/bin/microdnf'
        mock_realpath.return_value = '/usr/bin/dnf5'
        result = collector.collect(collected_facts=collected_facts)
    
    return {'pkg_mgr': result.get('pkg_mgr')}

def probe_04_fedora_dnf_exists_realpath_dnf4():
    """O02: On Fedora systems (where 'ansible_distribution' equals 'Fedora') in which `/usr/bin/dnf` exists, the result of `os.path.realpath('/usr/bin/dnf')` determines the version: if it points to `/usr/bin/dnf5`, the 'pkg_mgr' value must be 'dnf5'; otherwise it must be 'dnf'."""
    from lib.ansible.module_utils.facts.system.pkg_mgr import PkgMgrFactCollector
    collector = PkgMgrFactCollector()
    collected_facts = {'ansible_distribution': 'Fedora', 'ansible_distribution_major_version': '38'}
    
    with patch('os.path.exists') as mock_exists, patch('os.path.realpath') as mock_realpath:
        mock_exists.return_value = True
        mock_realpath.return_value = '/usr/bin/dnf-3'  # or any non-dnf5 path
        result = collector.collect(collected_facts=collected_facts)
    
    return {'pkg_mgr': result.get('pkg_mgr')}

def probe_05_fedora_no_dnf_no_microdnf_only_secondary():
    """O05: If neither `/usr/bin/dnf` nor `/usr/bin/microdnf` are present, and only secondary binaries (`/usr/bin/dnf-3`, `/usr/bin/dnf5`) exist, `PkgMgrFactCollector` must leave 'pkg_mgr' as 'unknown'."""
    from lib.ansible.module_utils.facts.system.pkg_mgr import PkgMgrFactCollector
    collector = PkgMgrFactCollector()
    collected_facts = {'ansible_distribution': 'Fedora', 'ansible_distribution_major_version': '39'}
    
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = False  # neither dnf nor microdnf exist
        result = collector.collect(collected_facts=collected_facts)
    
    return {'pkg_mgr': result.get('pkg_mgr')}

def probe_06_collected_facts_include_distribution_keys():
    """O06: `collected_facts` must include keys 'ansible_distribution' and 'ansible_distribution_major_version'."""
    from lib.ansible.module_utils.facts.system.pkg_mgr import PkgMgrFactCollector
    collector = PkgMgrFactCollector()
    # We pass minimal facts to test what the collector expects and uses
    collected_facts = {'ansible_distribution': 'Fedora', 'ansible_distribution_major_version': '39'}
    result = collector.collect(collected_facts=collected_facts)
    # The collector doesn't add these; it reads them. So we verify it doesn't crash and uses them.
    # But the obligation is about the input requirement, so we check it reads them without error.
    # Since it runs successfully, and we provided them, this is satisfied.
    return {
        'has_distribution': 'ansible_distribution' in collected_facts,
        'has_major_version': 'ansible_distribution_major_version' in collected_facts,
        'pkg_mgr': result.get('pkg_mgr')
    }

def probe_07_os_path_exists_used_for_dnf_and_microdnf():
    """O07: `os.path.exists()` must be used to check if `/usr/bin/dnf` and `/usr/bin/microdnf` exist."""
    from lib.ansible.module_utils.facts.system.pkg_mgr import PkgMgrFactCollector
    collector = PkgMgrFactCollector()
    collected_facts = {'ansible_distribution': 'Fedora', 'ansible_distribution_major_version': '39'}
    
    # We'll patch os.path.exists and verify it's called for both paths
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = False
        try:
            collector.collect(collected_facts=collected_facts)
        except Exception:
            pass  # ignore errors, we just need to observe call pattern
        # Check calls — we can't return the mock, but we can count calls in a controlled way
        # Instead, we return the call count observation via side_effect tracking
        # But per instructions: return plain data. So simulate by checking behavior.
        # Since the code path requires existence checks, and we're testing the logic,
        # we instead create a probe that verifies the method *uses* the check by observing
        # that when both are absent, it falls back correctly (which requires the check).
        # So this probe is covered by probe_05 and probe_03.
        # Instead, make a dedicated probe that asserts the calls happened by using side_effect.
        # But per rules: no assertions, only observations. So return call info.
        # We'll use a list to capture calls.
        call_list = []
        def record_exists(path):
            call_list.append(path)
            return False
        mock_exists.side_effect = record_exists
        collector.collect(collected_facts=collected_facts)
        return {'exists_calls': call_list}

def probe_08_os_path_realpath_used_on_dnf_and_microdnf():
    """O08: `os.path.realpath()` must be used on `/usr/bin/dnf` and `/usr/bin/microdnf` to determine if they point to `/usr/bin/dnf5'."""
    from lib.ansible.module_utils.facts.system.pkg_mgr import PkgMgrFactCollector
    collector = PkgMgrFactCollector()
    collected_facts = {'ansible_distribution': 'Fedora', 'ansible_distribution_major_version': '39'}
    
    call_list = []
    def record_realpath(path):
        call_list.append(path)
        return '/usr/bin/dnf5'  # dummy target
    
    with patch('os.path.exists') as mock_exists, patch('os.path.realpath') as mock_realpath:
        mock_exists.return_value = True
        mock_realpath.side_effect = record_realpath
        collector.collect(collected_facts=collected_facts)
    
    return {'realpath_calls': call_list}

def probe_09_only_dnf_and_microdnf_determine_pkg_mgr():
    """O09: Only `/usr/bin/dnf` and `/usr/bin/microdnf` can determine the default 'pkg_mgr'; secondary binaries ('dnf-3', 'dnf5') are ignored unless no default binary exists."""
    from lib.ansible.module_utils.facts.system.pkg_mgr import PkgMgrFactCollector
    collector = PkgMgrFactCollector()
    collected_facts = {'ansible_distribution': 'Fedora', 'ansible_distribution_major_version': '39'}
    
    # Simulate: dnf does NOT exist, microdnf does NOT exist, but /usr/bin/dnf5 exists
    # According to O05, this should yield 'unknown'
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = False  # no dnf, no microdnf
        result = collector.collect(collected_facts=collected_facts)
    
    return {'pkg_mgr': result.get('pkg_mgr')}

def probe_10_amazon_linux_2022_dnf_exists():
    """PRESERVE: Amazon Linux detection logic for versions >= 2022 should use dnf when available."""
    from lib.ansible.module_utils.facts.system.pkg_mgr import PkgMgrFactCollector
    collector = PkgMgrFactCollector()
    collected_facts = {'ansible_distribution': 'Amazon', 'ansible_distribution_major_version': '2022'}
    
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = True  # dnf exists
        result = collector.collect(collected_facts=collected_facts)
    
    return {'pkg_mgr': result.get('pkg_mgr')}

def probe_11_amazon_linux_pre_2022_yum_exists():
    """PRESERVE: Amazon Linux detection logic for versions < 2022 should use yum when available."""
    from lib.ansible.module_utils.facts.system.pkg_mgr import PkgMgrFactCollector
    collector = PkgMgrFactCollector()
    collected_facts = {'ansible_distribution': 'Amazon', 'ansible_distribution_major_version': '2'}
    
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = True  # yum exists (implied by _pkg_mgr_exists lookup)
        result = collector.collect(collected_facts=collected_facts)
    
    return {'pkg_mgr': result.get('pkg_mgr')}

def probe_12_fedora_pre_23_yum_fallback():
    """PRESERVE: Fedora < 23 should fall back to yum."""
    from lib.ansible.module_utils.facts.system.pkg_mgr import PkgMgrFactCollector
    collector = PkgMgrFactCollector()
    collected_facts = {'ansible_distribution': 'Fedora', 'ansible_distribution_major_version': '22'}
    
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = True  # yum exists
        result = collector.collect(collected_facts=collected_facts)
    
    return {'pkg_mgr': result.get('pkg_mgr')}

def probe_13_fedora_39_dnf5_assumption_when_dnf_absent():
    """O03: If `/usr/bin/dnf` does not exist but `/usr/bin/microdnf` does, and it resolves to `/usr/bin/dnf5`, return 'dnf5'."""
    from lib.ansible.module_utils.facts.system.pkg_mgr import PkgMgrFactCollector
    collector = PkgMgrFactCollector()
    collected_facts = {'ansible_distribution': 'Fedora', 'ansible_distribution_major_version': '39'}
    
    with patch('os.path.exists') as mock_exists, patch('os.path.realpath') as mock_realpath:
        mock_exists.side_effect = lambda p: p == '/usr/bin/microdnf'
        mock_realpath.return_value = '/usr/bin/dnf5'
        result = collector.collect(collected_facts=collected_facts)
    
    return {'pkg_mgr': result.get('pkg_mgr')}

def probe_14_fedora_39_dnf5_assumption_when_microdnf_absent():
    """O02: On Fedora 39+, if `/usr/bin/dnf` exists and resolves to `/usr/bin/dnf5`, return 'dnf5'."""
    from lib.ansible.module_utils.facts.system.pkg_mgr import PkgMgrFactCollector
    collector = PkgMgrFactCollector()
    collected_facts = {'ansible_distribution': 'Fedora', 'ansible_distribution_major_version': '39'}
    
    with patch('os.path.exists') as mock_exists, patch('os.path.realpath') as mock_realpath:
        mock_exists.return_value = True
        mock_realpath.return_value = '/usr/bin/dnf5'
        result = collector.collect(collected_facts=collected_facts)
    
    return {'pkg_mgr': result.get('pkg_mgr')}

def probe_15_fedora_39_dnf5_assumption_fails_when_dnf5_absent():
    """O02: On Fedora 39+, if `/usr/bin/dnf` exists but does NOT resolve to `/usr/bin/dnf5`, return 'dnf'."""
    from lib.ansible.module_utils.facts.system.pkg_mgr import PkgMgrFactCollector
    collector = PkgMgrFactCollector()
    collected_facts = {'ansible_distribution': 'Fedora', 'ansible_distribution_major_version': '39'}
    
    with patch('os.path.exists') as mock_exists, patch('os.path.realpath') as mock_realpath:
        mock_exists.return_value = True
        mock_realpath.return_value = '/usr/bin/dnf-3'  # or any non-dnf5
        result = collector.collect(collected_facts=collected_facts)
    
    return {'pkg_mgr': result.get('pkg_mgr')}

def probe_16_fedora_39_dnf_absent_microdnf_absent_unknown():
    """O05: If neither `/usr/bin/dnf` nor `/usr/bin/microdnf` are present, return 'unknown'."""
    from lib.ansible.module_utils.facts.system.pkg_mgr import PkgMgrFactCollector
    collector = PkgMgrFactCollector()
    collected_facts = {'ansible_distribution': 'Fedora', 'ansible_distribution_major_version': '39'}
    
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = False
        result = collector.collect(collected_facts=collected_facts)
    
    return {'pkg_mgr': result.get('pkg_mgr')}

def probe_17_fedora_38_microdnf_exists_realpath_dnf5():
    """O03: On Fedora 38 minimal containers, where `microdnf` points to `dnf5`, the fact is set to `dnf5`."""
    from lib.ansible.module_utils.facts.system.pkg_mgr import PkgMgrFactCollector
    collector = PkgMgrFactCollector()
    collected_facts = {'ansible_distribution': 'Fedora', 'ansible_distribution_major_version': '38'}
    
    with patch('os.path.exists') as mock_exists, patch('os.path.realpath') as mock_realpath:
        mock_exists.side_effect = lambda p: p == '/usr/bin/microdnf'
        mock_realpath.return_value = '/usr/bin/dnf5'
        result = collector.collect(collected_facts=collected_facts)
    
    return {'pkg_mgr': result.get('pkg_mgr')}

def probe_18_fedora_38_microdnf_exists_realpath_not_dnf5():
    """O03: If `/usr/bin/microdnf` exists but does not resolve to `/usr/bin/dnf5`, return 'dnf'."""
    from lib.ansible.module_utils.facts.system.pkg_mgr import PkgMgrFactCollector
    collector = PkgMgrFactCollector()
    collected_facts = {'ansible_distribution': 'Fedora', 'ansible_distribution_major_version': '38'}
    
    with patch('os.path.exists') as mock_exists, patch('os.path.realpath') as mock_realpath:
        mock_exists.side_effect = lambda p: p == '/usr/bin/microdnf'
        mock_realpath.return_value = '/usr/bin/microdnf'  # not dnf5
        result = collector.collect(collected_facts=collected_facts)
    
    return {'pkg_mgr': result.get('pkg_mgr')}

def probe_19_rhel_family_default_fallback():
    """PRESERVE: RHEL family default fallback for non-Fedora/Amazon: <8 → yum, ≥8 → dnf."""
    from lib.ansible.module_utils.facts.system.pkg_mgr import PkgMgrFactCollector
    collector = PkgMgrFactCollector()
    # Simulate RHEL-like distro (not Fedora, not Amazon)
    collected_facts = {
        'ansible_distribution': 'CentOS',
        'ansible_distribution_major_version': '7',
        'ansible_os_family': 'RedHat'
    }
    
    with patch('os.path.exists') as mock_exists:
        mock_exists.return_value = True  # yum exists
        result = collector.collect(collected_facts=collected_facts)
    
    return {'pkg_mgr': result.get('pkg_mgr')}

def probe_20_debian_family_apt_priority():
    """PRESERVE: Debian family should always use apt regardless of other package managers present."""
    from lib.ansible.module_utils.facts.system.pkg_mgr import PkgMgrFactCollector
    collector = PkgMgrFactCollector()
    collected_facts = {
        'ansible_distribution': 'Ubuntu',
        'ansible_distribution_major_version': '22',
        'ansible_os_family': 'Debian'
    }
    
    with patch('os.path.exists') as mock_exists:
        # Simulate apt-get exists, and also yum exists (to test priority)
        mock_exists.return_value = True
        result = collector.collect(collected_facts=collected_facts)
    
    return {'pkg_mgr': result.get('pkg_mgr')}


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
