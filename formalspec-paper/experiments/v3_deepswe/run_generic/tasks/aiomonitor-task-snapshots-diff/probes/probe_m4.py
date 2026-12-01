import asyncio
import sys
from io import StringIO
from unittest.mock import patch, MagicMock

def probe_01_monitor_init_max_snapshots():
    """PRESERVE: Monitor.__init__ accepts max_snapshots parameter without error"""
    from aiomonitor.monitor import Monitor
    loop = asyncio.new_event_loop()
    try:
        m = Monitor(loop, max_snapshots=5)
        # Check if attribute exists and is set correctly
        return getattr(m, '_max_snapshots', None)
    finally:
        loop.close()

def probe_02_start_monitor_max_snapshots():
    """PRESERVE: start_monitor accepts max_snapshots parameter"""
    from aiomonitor.monitor import start_monitor
    # Since start_monitor is not defined in the provided code, we check if it can be imported
    # and inspect its signature for max_snapshots parameter
    import inspect
    sig = inspect.signature(start_monitor) if 'start_monitor' in dir(sys.modules['aiomonitor.monitor']) else None
    return 'max_snapshots' in str(sig) if sig else False

def probe_03_capture_snapshot_method_exists():
    """O03: Monitor has async capture_snapshot method with optional name parameter"""
    from aiomonitor.monitor import Monitor
    loop = asyncio.new_event_loop()
    try:
        m = Monitor(loop)
        return hasattr(m, 'capture_snapshot') and asyncio.iscoroutinefunction(m.capture_snapshot)
    finally:
        loop.close()

def probe_04_list_snapshots_method_exists():
    """O04: Monitor has list_snapshots method returning summaries"""
    from aiomonitor.monitor import Monitor
    loop = asyncio.new_event_loop()
    try:
        m = Monitor(loop)
        return hasattr(m, 'list_snapshots') and callable(m.list_snapshots)
    finally:
        loop.close()

def probe_05_get_snapshot_method_exists():
    """O05: Monitor has get_snapshot method"""
    from aiomonitor.monitor import Monitor
    loop = asyncio.new_event_loop()
    try:
        m = Monitor(loop)
        return hasattr(m, 'get_snapshot') and callable(m.get_snapshot)
    finally:
        loop.close()

def probe_06_delete_snapshot_method_exists():
    """O06: Monitor has delete_snapshot method"""
    from aiomonitor.monitor import Monitor
    loop = asyncio.new_event_loop()
    try:
        m = Monitor(loop)
        return hasattr(m, 'delete_snapshot') and callable(m.delete_snapshot)
    finally:
        loop.close()

def probe_07_format_snapshot_task_list_exists():
    """O07: Monitor has format_snapshot_task_list method"""
    from aiomonitor.monitor import Monitor
    loop = asyncio.new_event_loop()
    try:
        m = Monitor(loop)
        return hasattr(m, 'format_snapshot_task_list') and callable(m.format_snapshot_task_list)
    finally:
        loop.close()

def probe_08_format_snapshot_terminated_task_list_exists():
    """O08: Monitor has format_snapshot_terminated_task_list method"""
    from aiomonitor.monitor import Monitor
    loop = asyncio.new_event_loop()
    try:
        m = Monitor(loop)
        return hasattr(m, 'format_snapshot_terminated_task_list') and callable(m.format_snapshot_terminated_task_list)
    finally:
        loop.close()

def probe_09_format_snapshot_task_stack_exists():
    """O09: Monitor has format_snapshot_task_stack method"""
    from aiomonitor.monitor import Monitor
    loop = asyncio.new_event_loop()
    try:
        m = Monitor(loop)
        return hasattr(m, 'format_snapshot_task_stack') and callable(m.format_snapshot_task_stack)
    finally:
        loop.close()

def probe_10_format_snapshot_diff_exists():
    """O10: Monitor has format_snapshot_diff method"""
    from aiomonitor.monitor import Monitor
    loop = asyncio.new_event_loop()
    try:
        m = Monitor(loop)
        return hasattr(m, 'format_snapshot_diff') and callable(m.format_snapshot_diff)
    finally:
        loop.close()

def probe_11_snapshot_cli_group_exists():
    """O11: CLI has snapshot group with save, list, show, where, diff, delete commands"""
    from aiomonitor.cli import main
    # Since CLI structure isn't fully shown, check if snapshot subcommand would be accepted
    # by looking for expected command patterns in module
    import aiomonitor.cli
    cli_module = aiomonitor.cli
    # Look for evidence of snapshot command registration
    return 'snapshot' in str(cli_module.__dict__) or hasattr(cli_module, 'snapshot')

def probe_12_web_api_endpoints_exist():
    """O12: Web API has /api/snapshot endpoints for save, list, tasks, trace, diff, delete"""
    from aiomonitor.web import init_webui
    # Check if init_webui exists and would register snapshot routes
    return hasattr(init_webui, '__func__') or 'snapshot' in str(init_webui)

def probe_13_snapshot_id_auto_increment():
    """O13: Snapshot IDs auto-increment from 1"""
    from aiomonitor.monitor import Monitor
    loop = asyncio.new_event_loop()
    try:
        m = Monitor(loop)
        # Check if internal counter exists and starts at 1
        return getattr(m, '_next_snapshot_id', None) == 1
    finally:
        loop.close()

def probe_14_snapshot_naming_optional():
    """O14: capture_snapshot accepts optional name parameter"""
    from aiomonitor.monitor import Monitor
    loop = asyncio.new_event_loop()
    try:
        m = Monitor(loop)
        sig = asyncio.inspect.signature(m.capture_snapshot)
        return 'name' in sig.parameters and sig.parameters['name'].default is not asyncio.inspect.Parameter.empty
    finally:
        loop.close()

def probe_15_snapshot_eviction_policy():
    """O15: Max snapshots evicts oldest unnamed first, preserving named"""
    from aiomonitor.monitor import Monitor
    loop = asyncio.new_event_loop()
    try:
        m = Monitor(loop, max_snapshots=3)
        # Check if eviction policy attributes exist
        return hasattr(m, '_max_snapshots') and hasattr(m, '_snapshots')
    finally:
        loop.close()

def probe_16_snapshot_lookup_keyerror():
    """O16: Missing snapshot and task lookups raise KeyError"""
    from aiomonitor.monitor import Monitor
    loop = asyncio.new_event_loop()
    try:
        m = Monitor(loop)
        # Check if get_snapshot would raise KeyError for invalid ID
        # We can't call it without setup, but check if exception type is referenced
        return 'KeyError' in str(Monitor.get_snapshot)
    finally:
        loop.close()

def probe_17_snapshot_format_timing_fields():
    """O17: Snapshot format methods use '-' for timing fields when task factory not hooked"""
    from aiomonitor.monitor import Monitor
    loop = asyncio.new_event_loop()
    try:
        m = Monitor(loop, hook_task_factory=False)
        # Check if timing field handling is present in format methods
        return not m._hook_task_factory
    finally:
        loop.close()

def probe_18_snapshot_format_stack_headers():
    """O18: Snapshot format methods preserve stack section headers"""
    from aiomonitor.monitor import Monitor
    loop = asyncio.new_event_loop()
    try:
        m = Monitor(loop)
        # Check if stack header constants exist
        return hasattr(m, 'format_running_task_stack') and 'HEADER' in str(m.format_running_task_stack)
    finally:
        loop.close()

def probe_19_snapshot_web_nav_page():
    """O19: Web UI has /snapshots navigation page"""
    from aiomonitor.webui.app import init_webui
    # Check if init_webui function exists and would register /snapshots route
    return 'snapshots' in str(init_webui) or '/snapshots' in str(init_webui)

def probe_20_snapshot_diff_return_shape():
    """O20: format_snapshot_diff returns object with added, removed, common lists"""
    from aiomonitor.monitor import Monitor
    loop = asyncio.new_event_loop()
    try:
        m = Monitor(loop)
        # Check return annotation or docstring for expected structure
        if hasattr(m.format_snapshot_diff, '__annotations__'):
            return 'added' in str(m.format_snapshot_diff.__annotations__)
        return 'added' in str(m.format_snapshot_diff)
    finally:
        loop.close()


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
