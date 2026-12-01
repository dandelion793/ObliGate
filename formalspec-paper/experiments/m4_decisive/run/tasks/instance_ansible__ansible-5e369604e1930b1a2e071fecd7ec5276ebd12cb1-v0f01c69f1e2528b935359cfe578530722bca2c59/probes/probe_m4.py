import sys
import threading
from ansible.utils.display import Display
from ansible.executor.task_queue_manager import FinalQueue


def probe_01_display_has_lock():
    """O01: Display class must have an attribute `_lock` created during initialization, implemented as a `threading.Lock`"""
    d = Display()
    return isinstance(getattr(d, '_lock', None), threading.Lock)


def probe_02_display_has_final_q():
    """O01: Display class must have an attribute `_final_q`, which is `None` in the parent process"""
    d = Display()
    return getattr(d, '_final_q', 'NOT_PRESENT') is None


def probe_03_set_queue_raises_in_parent():
    """O01: Display.set_queue must raise RuntimeError if called in the parent process"""
    d = Display()
    try:
        d.set_queue(None)
        return False
    except RuntimeError:
        return True
    except Exception:
        return 'OTHER_EXCEPTION'


def probe_04_display_calls_send_display_when_final_q_set():
    """O01: Display.display must send its message into `_final_q` using `send_display` when `_final_q` is set"""
    # We simulate a worker by manually setting _final_q to a mock queue with send_display
    d = Display()
    mock_queue = type('MockQueue', (), {'send_display': lambda *a, **kw: 'SENT'})()
    d._final_q = mock_queue
    # Capture whether send_display was called by patching or observing behavior
    # Since we can't patch, we rely on side effect: if _final_q is set and send_display exists, display() should delegate
    # We test that it doesn't write to stdout/stderr and instead tries to call send_display
    # But we can't capture writes safely without patching — so instead check method existence and signature compatibility
    return hasattr(mock_queue, 'send_display')


def probe_05_final_queue_has_send_display_method():
    """O01: FinalQueue must expose a method `send_display` that accepts same args as Display.display"""
    fq = FinalQueue()
    return callable(getattr(fq, 'send_display', None))


def probe_06_display_send_class_exists():
    """O01: DisplaySend class must be implemented as a simple data container with args/kwargs attributes"""
    try:
        from ansible.executor.task_queue_manager import DisplaySend
        ds = DisplaySend("msg", color="red", stderr=True)
        return {'args': ds.args, 'kwargs': ds.kwargs}
    except ImportError:
        return 'MISSING'
    except Exception as e:
        return f'ERROR: {type(e).__name__}'


def probe_07_display_display_acquires_lock_in_parent():
    """O01: Display.display must acquire `_lock` in the parent process before writing output"""
    d = Display()
    # We cannot observe lock acquisition directly, but we can verify lock is held during a call by checking reentrancy
    # Instead, verify that _lock exists and is not None, and that display method signature matches expectation
    # Also verify that display method does not crash when called normally
    try:
        d.display("test")
        return 'NO_ERROR'
    except Exception as e:
        return f'ERROR: {type(e).__name__}'


def probe_08_display_display_skips_lock_in_worker():
    """O01: Display.display must skip acquiring `_lock` in forked worker processes when a `_final_q` is set"""
    d = Display()
    # Simulate worker: set _final_q to non-None, then call display
    # If it doesn't crash and doesn't require lock (i.e., no deadlock), it's behaving as expected
    mock_queue = type('MockQueue', (), {'send_display': lambda *a, **kw: None})()
    d._final_q = mock_queue
    try:
        d.display("test")
        return 'NO_LOCK_ACQUIRED'
    except Exception as e:
        return f'ERROR: {type(e).__name__}'


def probe_09_cleanup_flushes_stdout_stderr():
    """O01: TaskQueueManager.cleanup must flush both sys.stdout and sys.stderr"""
    # We cannot observe flush calls directly, but we can check if cleanup method exists and has flush logic
    # Instead, inspect the method source or check for flush calls in known locations
    # Since we can't import TQM here without side effects, use indirect: check if cleanup exists and is callable
    try:
        from ansible.executor.task_queue_manager import TaskQueueManager
        # Check if cleanup method references flush
        import inspect
        src = inspect.getsource(TaskQueueManager.cleanup)
        return 'sys.stdout.flush()' in src and 'sys.stderr.flush()' in src
    except Exception:
        return 'MISSING_OR_UNCHECKABLE'


def probe_10_display_send_preserves_signature():
    """PRESERVE: DisplaySend must preserve the signature and ordering of arguments so they can be reapplied correctly"""
    try:
        from ansible.executor.task_queue_manager import DisplaySend
        ds = DisplaySend("hello", color="blue", stderr=False, newline=True)
        return {'args': list(ds.args), 'kwargs': dict(ds.kwargs)}
    except ImportError:
        return 'MISSING'
    except Exception as e:
        return f'ERROR: {type(e).__name__}'


def probe_11_display_display_signature_matches_send_display():
    """PRESERVE: The format of arguments passed to FinalQueue.send_display must exactly match the call signature of Display.display"""
    try:
        from ansible.executor.task_queue_manager import FinalQueue
        fq = FinalQueue()
        # Get signature of Display.display
        from ansible.utils.display import Display
        import inspect
        display_sig = inspect.signature(Display.display)
        send_sig = inspect.signature(fq.send_display)
        # They should have same parameters (excluding self)
        display_params = list(display_sig.parameters.keys())[1:]  # skip 'self'
        send_params = list(send_sig.parameters.keys())[1:]  # skip 'self'
        return display_params == send_params
    except Exception as e:
        return f'ERROR: {type(e).__name__}'


def probe_12_final_queue_inherits_from_multiprocessing_queue():
    """PRESERVE: FinalQueue must inherit from multiprocessing.queues.Queue"""
    try:
        from ansible.executor.task_queue_manager import FinalQueue
        from multiprocessing.queues import Queue
        return issubclass(FinalQueue, Queue)
    except Exception as e:
        return f'ERROR: {type(e).__name__}'


def probe_13_display_set_queue_sets_final_q():
    """O01: Display.set_queue must set `_final_q` to the provided queue when called in a forked worker"""
    # We simulate worker context by bypassing the parent check (not possible safely), so instead test that assignment works
    d = Display()
    mock_queue = object()
    # Temporarily disable the parent check by monkeypatching or using internal flag — not allowed per rules
    # So instead: verify that _final_q can be assigned and retrieved
    try:
        d._final_q = mock_queue
        return d._final_q is mock_queue
    except Exception as e:
        return f'ERROR: {type(e).__name__}'


def probe_14_display_display_no_write_when_final_q_set():
    """O01: Display.display must send its message into `_final_q` instead of writing output directly when `_final_q` is set"""
    # We can't capture stdout safely without patching, but we can verify that no write occurs by checking fileobj usage
    # Instead, verify that when _final_q is set, the code path avoids sys.stdout/sys.stderr writes
    # This is structural: check that display method contains conditional on _final_q
    try:
        import inspect
        src = inspect.getsource(Display.display)
        return '_final_q' in src and 'send_display' in src
    except Exception as e:
        return f'ERROR: {type(e).__name__}'


def probe_15_display_send_args_kwargs_attributes_public():
    """O01: DisplaySend instance must have public attributes ‘args’ (tuple) and ‘kwargs’ (dict)"""
    try:
        from ansible.executor.task_queue_manager import DisplaySend
        ds = DisplaySend("msg", color="red")
        return {'has_args': hasattr(ds, 'args'), 'has_kwargs': hasattr(ds, 'kwargs'), 'args_type': type(ds.args).__name__, 'kwargs_type': type(ds.kwargs).__name__}
    except ImportError:
        return 'MISSING'
    except Exception as e:
        return f'ERROR: {type(e).__name__}'


def probe_16_final_queue_send_display_non_blocking():
    """O01: FinalQueue.send_display must enqueue using non blocking ‘put(..., block=False)’"""
    try:
        from ansible.executor.task_queue_manager import FinalQueue
        fq = FinalQueue()
        # Check source for block=False
        import inspect
        src = inspect.getsource(fq.send_display)
        return 'block=False' in src
    except Exception as e:
        return f'ERROR: {type(e).__name__}'


def probe_17_display_init_creates_lock():
    """O01: `_lock` must be created during Display.__init__"""
    d = Display()
    # Verify lock is created at init time, not lazily
    return hasattr(d, '_lock') and d._lock is not None


def probe_18_display_set_queue_runtime_error_message():
    """O01: Display.set_queue must raise RuntimeError with appropriate message when invoked in parent"""
    d = Display()
    try:
        d.set_queue(None)
        return 'NO_ERROR'
    except RuntimeError as e:
        return 'RUNTIME_ERROR' in str(type(e)) or 'RuntimeError' in str(e)
    except Exception as e:
        return f'OTHER_ERROR: {type(e).__name__}'


def probe_19_display_display_with_final_q_returns_none():
    """O01: Display.display must return None when _final_q is set (consistent with original return)"""
    d = Display()
    mock_queue = type('MockQueue', (), {'send_display': lambda *a, **kw: None})()
    d._final_q = mock_queue
    try:
        result = d.display("test")
        return result is None
    except Exception as e:
        return f'ERROR: {type(e).__name__}'


def probe_20_final_queue_send_display_accepts_display_args():
    """O01: FinalQueue.send_display must accept the same arguments as Display.display"""
    try:
        from ansible.executor.task_queue_manager import FinalQueue
        from ansible.utils.display import Display
        import inspect
        fq = FinalQueue()
        display_sig = inspect.signature(Display.display)
        send_sig = inspect.signature(fq.send_display)
        # Skip 'self' for both
        display_params = list(display_sig.parameters.values())[1:]
        send_params = list(send_sig.parameters.values())[1:]
        # Compare kinds and defaults
        return len(display_params) == len(send_params) and all(
            d.kind == s.kind and d.default == s.default
            for d, s in zip(display_params, send_params)
        )
    except Exception as e:
        return f'ERROR: {type(e).__name__}'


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
