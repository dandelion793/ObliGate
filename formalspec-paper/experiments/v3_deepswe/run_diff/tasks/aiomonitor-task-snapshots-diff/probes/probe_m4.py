import asyncio
import sys
from io import StringIO
from unittest.mock import patch, MagicMock

# PRESERVE probes: existing behavior that must remain unchanged
def probe_01_preserve_format_running_task_list():
    """PRESERVE: format_running_task_list returns sequence of FormattedLiveTaskInfo with expected fields"""
    from aiomonitor.monitor import Monitor
    from aiomonitor.types import FormattedLiveTaskInfo
    # Create minimal monitor (no loop needed for this method's structure check)
    monitor = Monitor(asyncio.new_event_loop())
    # Call method - we only care about return type structure, not content
    result = monitor.format_running_task_list("", False)
    # Return shape: list of objects with these attrs
    if result:
        first = result[0]
        return {
            'has_taskid': hasattr(first, 'taskid'),
            'has_state': hasattr(first, 'state'),
            'has_name': hasattr(first, 'name'),
            'has_coro': hasattr(first, 'coro'),
            'has_created_location': hasattr(first, 'created_location'),
            'has_since': hasattr(first, 'since'),
        }
    return {'empty': True}

def probe_02_preserve_format_terminated_task_list():
    """PRESERVE: format_terminated_task_list returns sequence of FormattedTerminatedTaskInfo with expected fields"""
    from aiomonitor.monitor import Monitor
    from aiomonitor.types import FormattedTerminatedTaskInfo
    monitor = Monitor(asyncio.new_event_loop())
    result = monitor.format_terminated_task_list("", False)
    if result:
        first = result[0]
        return {
            'has_taskid': hasattr(first, 'taskid'),
            'has_name': hasattr(first, 'name'),
            'has_coro': hasattr(first, 'coro'),
            'has_started_since': hasattr(first, 'started_since'),
            'has_terminated_since': hasattr(first, 'terminated_since'),
        }
    return {'empty': True}

def probe_03_preserve_format_running_task_stack():
    """PRESERVE: format_running_task_stack raises MissingTask for invalid task ID"""
    from aiomonitor.monitor import Monitor
    from aiomonitor.exceptions import MissingTask
    monitor = Monitor(asyncio.new_event_loop())
    try:
        monitor.format_running_task_stack(-1)
        return {'raised': False}
    except MissingTask:
        return {'raised': True, 'type': 'MissingTask'}
    except Exception as e:
        return {'raised': True, 'type': type(e).__name__}

# Obligation probes for new snapshot functionality
def probe_04_capture_snapshot_returns_int():
    """O01: capture_snapshot returns int ID (auto-incrementing from 1)"""
    from aiomonitor.monitor import Monitor
    monitor = Monitor(asyncio.new_event_loop())
    # First call should return 1
    id1 = monitor.capture_snapshot()
    # Second call should return 2
    id2 = monitor.capture_snapshot()
    return {'first_id': id1, 'second_id': id2}

def probe_05_capture_snapshot_with_name():
    """O02: capture_snapshot accepts optional name parameter"""
    from aiomonitor.monitor import Monitor
    monitor = Monitor(asyncio.new_event_loop())
    id1 = monitor.capture_snapshot("test-name")
    id2 = monitor.capture_snapshot()
    return {'named_id': id1, 'unnamed_id': id2}

def probe_06_list_snapshots_returns_summaries():
    """O03: list_snapshots returns summaries with id, name, running_count, terminated_count"""
    from aiomonitor.monitor import Monitor
    monitor = Monitor(asyncio.new_event_loop())
    monitor.capture_snapshot("first")
    monitor.capture_snapshot()
    result = monitor.list_snapshots()
    # Return structure check
    if result:
        first = result[0]
        return {
            'has_id': hasattr(first, 'id'),
            'has_name': hasattr(first, 'name'),
            'has_running_count': hasattr(first, 'running_count'),
            'has_terminated_count': hasattr(first, 'terminated_count'),
        }
    return {'empty': True}

def probe_07_get_snapshot_raises_keyerror():
    """O04: get_snapshot raises KeyError for missing snapshot ID"""
    from aiomonitor.monitor import Monitor
    monitor = Monitor(asyncio.new_event_loop())
    try:
        monitor.get_snapshot(999)
        return {'raised': False}
    except KeyError:
        return {'raised': True, 'type': 'KeyError'}
    except Exception as e:
        return {'raised': True, 'type': type(e).__name__}

def probe_08_delete_snapshot_raises_keyerror():
    """O04: delete_snapshot raises KeyError for missing snapshot ID"""
    from aiomonitor.monitor import Monitor
    monitor = Monitor(asyncio.new_event_loop())
    try:
        monitor.delete_snapshot(999)
        return {'raised': False}
    except KeyError:
        return {'raised': True, 'type': 'KeyError'}
    except Exception as e:
        return {'raised': True, 'type': type(e).__name__}

def probe_09_format_snapshot_task_list_returns_objects():
    """O05: format_snapshot_task_list returns objects with same attribute shapes as format_running_task_list"""
    from aiomonitor.monitor import Monitor
    from aiomonitor.types import FormattedLiveTaskInfo
    monitor = Monitor(asyncio.new_event_loop())
    sid = monitor.capture_snapshot()
    try:
        result = monitor.format_snapshot_task_list(sid)
        if result:
            first = result[0]
            return {
                'has_taskid': hasattr(first, 'taskid'),
                'has_state': hasattr(first, 'state'),
                'has_name': hasattr(first, 'name'),
                'has_coro': hasattr(first, 'coro'),
                'has_created_location': hasattr(first, 'created_location'),
                'has_since': hasattr(first, 'since'),
            }
        return {'empty': True}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_10_format_snapshot_terminated_task_list_returns_objects():
    """O05: format_snapshot_terminated_task_list returns objects with same attribute shapes as format_terminated_task_list"""
    from aiomonitor.monitor import Monitor
    from aiomonitor.types import FormattedTerminatedTaskInfo
    monitor = Monitor(asyncio.new_event_loop())
    sid = monitor.capture_snapshot()
    try:
        result = monitor.format_snapshot_terminated_task_list(sid)
        if result:
            first = result[0]
            return {
                'has_taskid': hasattr(first, 'taskid'),
                'has_name': hasattr(first, 'name'),
                'has_coro': hasattr(first, 'coro'),
                'has_started_since': hasattr(first, 'started_since'),
                'has_terminated_since': hasattr(first, 'terminated_since'),
            }
        return {'empty': True}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_11_format_snapshot_task_stack_returns_objects():
    """O05: format_snapshot_task_stack returns objects with same attribute shapes as format_running_task_stack"""
    from aiomonitor.monitor import Monitor
    from aiomonitor.types import FormattedStackItem
    monitor = Monitor(asyncio.new_event_loop())
    sid = monitor.capture_snapshot()
    # Need a valid task ID - use the monitor's own tasks
    try:
        # Get first running task ID
        tasks = asyncio.all_tasks(loop=monitor._monitored_loop)
        if tasks:
            task_id = str(id(next(iter(tasks))))
            result = monitor.format_snapshot_task_stack(sid, task_id)
            if result:
                first = result[0]
                return {
                    'has_type': hasattr(first, 'type'),
                    'has_content': hasattr(first, 'content'),
                }
            return {'empty': True}
        return {'no_tasks': True}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_12_format_snapshot_diff_returns_object():
    """O06: format_snapshot_diff returns object with added, removed, common lists of task items"""
    from aiomonitor.monitor import Monitor
    monitor = Monitor(asyncio.new_event_loop())
    sid1 = monitor.capture_snapshot()
    sid2 = monitor.capture_snapshot()
    try:
        result = monitor.format_snapshot_diff(sid1, sid2)
        return {
            'has_added': hasattr(result, 'added'),
            'has_removed': hasattr(result, 'removed'),
            'has_common': hasattr(result, 'common'),
        }
    except Exception as e:
        return {'error': type(e).__name__}

def probe_13_max_snapshots_eviction_behavior():
    """O07: max_snapshots parameter controls eviction, unnamed snapshots evicted first [A vs B vs C vs I vs K vs P vs T vs U]"""
    from aiomonitor.monitor import Monitor
    # Test with max_snapshots=2
    monitor = Monitor(asyncio.new_event_loop(), max_snapshots=2)
    sid1 = monitor.capture_snapshot()  # unnamed
    sid2 = monitor.capture_snapshot("named")  # named
    sid3 = monitor.capture_snapshot()  # unnamed - should evict sid1
    # Check what exists
    snapshots = monitor.list_snapshots()
    snapshot_ids = [s.id for s in snapshots]
    named_exists = any(s.name == "named" for s in snapshots)
    return {
        'snapshot_ids': sorted(snapshot_ids),
        'named_exists': named_exists,
        'count': len(snapshots),
        'max_snapshots': monitor._max_snapshots,
    }

def probe_14_snapshot_cli_group_exists():
    """O08: snapshot CLI group is available using existing command dispatch [D vs J vs P vs V]"""
    from aiomonitor.monitor import Monitor
    monitor = Monitor(asyncio.new_event_loop())
    # Check if snapshot command is available in help or commands
    # We'll check if the monitor has a snapshot-related method or attribute
    # Since CLI is built on command dispatch, look for command registration pattern
    # In practice, this would be tested via CLI invocation, but we observe internal state
    methods = [m for m in dir(monitor) if m.startswith('do_snapshot') or m.startswith('snapshot_')]
    return {'snapshot_methods_found': len(methods), 'methods': methods}

def probe_15_web_api_endpoints_exist():
    """O09: Web API JSON endpoints exist at /api/snapshot/ [various patches add web routes]"""
    from aiomonitor.monitor import Monitor
    monitor = Monitor(asyncio.new_event_loop())
    # Check if monitor has web route registration capability
    # Look for web-related attributes or methods
    attrs = [attr for attr in dir(monitor) if 'web' in attr.lower() or 'api' in attr.lower()]
    return {'web_related_attrs': len(attrs), 'attrs': attrs}

def probe_16_snapshot_diff_by_task_object_id():
    """O10: diff reports added, removed, common task items by task object ID [A vs B vs C vs E vs I vs K vs U]"""
    from aiomonitor.monitor import Monitor
    monitor = Monitor(asyncio.new_event_loop())
    sid1 = monitor.capture_snapshot()
    # Create a new task to ensure difference
    async def dummy_task():
        await asyncio.sleep(0.01)
    task = asyncio.create_task(dummy_task())
    try:
        sid2 = monitor.capture_snapshot()
        result = monitor.format_snapshot_diff(sid1, sid2)
        # Check structure
        return {
            'has_added': hasattr(result, 'added'),
            'has_removed': hasattr(result, 'removed'),
            'has_common': hasattr(result, 'common'),
            'added_count': len(result.added) if hasattr(result, 'added') else 0,
            'removed_count': len(result.removed) if hasattr(result, 'removed') else 0,
        }
    except Exception as e:
        return {'error': type(e).__name__}
    finally:
        task.cancel()
        try:
            asyncio.get_event_loop().run_until_complete(task)
        except:
            pass

def probe_17_snapshot_timing_fields_preserved():
    """O11: timing fields use '-' only when task factory not hooked, otherwise preserve real timing [A vs B vs C vs E vs I vs K vs U]"""
    from aiomonitor.monitor import Monitor
    monitor = Monitor(asyncio.new_event_loop(), hook_task_factory=False)
    sid = monitor.capture_snapshot()
    try:
        # Get task list and check timing fields
        tasks = monitor.format_snapshot_task_list(sid)
        if tasks:
            first = tasks[0]
            # Check if since field is '-' or a formatted timedelta string
            return {
                'since_value': getattr(first, 'since', 'MISSING'),
                'hook_task_factory': monitor._hook_task_factory,
            }
        return {'no_tasks': True}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_18_snapshot_stack_section_headers_preserved():
    """O12: stack section headers preserved in snapshot format methods [D vs F vs G vs H vs L vs M vs Q vs R vs S vs T vs U vs V]"""
    from aiomonitor.monitor import Monitor
    from aiomonitor.types import FormattedStackItem, FormatItemTypes
    monitor = Monitor(asyncio.new_event_loop())
    sid = monitor.capture_snapshot()
    # Need a task to get stack - create one
    async def dummy():
        await asyncio.sleep(0.01)
    task = asyncio.create_task(dummy())
    try:
        # Get task ID
        task_id = str(id(task))
        # Try to get stack - may fail if no stack info, but we want header presence
        try:
            stack = monitor.format_snapshot_task_stack(sid, task_id)
            if stack:
                headers = [item for item in stack if hasattr(item, 'type') and item.type == FormatItemTypes.HEADER]
                return {
                    'header_count': len(headers),
                    'first_header_content': headers[0].content if headers else None,
                }
        except:
            pass
        return {'stack_unavailable': True}
    finally:
        task.cancel()
        try:
            asyncio.get_event_loop().run_until_complete(task)
        except:
            pass

def probe_19_snapshot_naming_preserves_from_eviction():
    """O13: named snapshots are preserved during eviction while unnamed are evicted [A vs B vs C vs I vs K vs P vs T vs U]"""
    from aiomonitor.monitor import Monitor
    monitor = Monitor(asyncio.new_event_loop(), max_snapshots=3)
    # Create sequence: unnamed, named, unnamed, named, unnamed
    s1 = monitor.capture_snapshot()           # unnamed
    s2 = monitor.capture_snapshot("keep1")    # named
    s3 = monitor.capture_snapshot()           # unnamed
    s4 = monitor.capture_snapshot("keep2")    # named
    s5 = monitor.capture_snapshot()           # unnamed - should evict s1 or s3
    
    snapshots = monitor.list_snapshots()
    snapshot_dict = {s.id: s.name for s in snapshots}
    
    return {
        'snapshot_ids': sorted(snapshot_dict.keys()),
        'names': snapshot_dict,
        'keep1_exists': "keep1" in snapshot_dict.values(),
        'keep2_exists': "keep2" in snapshot_dict.values(),
        'total': len(snapshots),
    }

def probe_20_snapshot_cli_error_feedback():
    """O14: CLI error feedback on invalid IDs [D vs J vs P vs V]"""
    from aiomonitor.monitor import Monitor
    monitor = Monitor(asyncio.new_event_loop())
    # Check if monitor has CLI command handling that would provide error feedback
    # Look for error handling patterns in command methods
    methods = [m for m in dir(monitor) if 'snapshot' in m.lower() and ('save' in m.lower() or 'delete' in m.lower())]
    return {'snapshot_command_methods': len(methods), 'methods': methods}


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
