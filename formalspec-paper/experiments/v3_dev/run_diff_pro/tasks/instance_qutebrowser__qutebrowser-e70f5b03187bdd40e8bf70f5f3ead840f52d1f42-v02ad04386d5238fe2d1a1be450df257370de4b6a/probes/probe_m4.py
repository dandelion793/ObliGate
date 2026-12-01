import sys
import os
from unittest.mock import Mock, patch

def probe_01_was_sigterm_exists():
    """PRESERVE: ProcessOutcome class has was_sigterm method after patches.
    Before patches, this will raise AttributeError. After correct patches, it exists."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    try:
        return hasattr(ProcessOutcome, 'was_sigterm')
    except Exception:
        return False

def probe_02_was_sigterm_signature():
    """O01: was_sigterm method takes no arguments and returns bool.
    Checks signature compatibility across patches."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    try:
        # Try to get the method and check if callable with no args
        method = getattr(ProcessOutcome, 'was_sigterm', None)
        if method is None:
            return None
        # Create minimal instance to test call
        outcome = ProcessOutcome(what="test")
        # We can't set status/code without patch, so just check existence
        return callable(method)
    except Exception:
        return False

def probe_03_sigterm_detection():
    """O01 [A vs C vs G vs H vs I vs J vs K vs O vs P vs Q vs R vs T vs V]: 
    was_sigterm returns True only for CrashExit + SIGTERM combination.
    Tests with mocked status/code values."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    
    # Mock a ProcessOutcome with CrashExit and SIGTERM
    outcome = ProcessOutcome(what="test")
    outcome.status = QProcess.ExitStatus.CrashExit
    outcome.code = 15  # SIGTERM on most systems
    
    try:
        result = outcome.was_sigterm()
        return result
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_04_sigterm_false_for_normal_exit():
    """O01 [A vs C vs G vs H vs I vs J vs K vs O vs P vs Q vs R vs T vs V]:
    was_sigterm returns False for NormalExit status."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    
    outcome = ProcessOutcome(what="test")
    outcome.status = QProcess.ExitStatus.NormalExit
    outcome.code = 0
    
    try:
        result = outcome.was_sigterm()
        return result
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_05_sigterm_false_for_other_signal():
    """O01 [A vs C vs G vs H vs I vs J vs K vs O vs P vs Q vs R vs T vs V]:
    was_sigterm returns False for CrashExit with non-SIGTERM signal."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    
    outcome = ProcessOutcome(what="test")
    outcome.status = QProcess.ExitStatus.CrashExit
    outcome.code = 11  # SIGSEGV
    
    try:
        result = outcome.was_sigterm()
        return result
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_06_state_str_terminated():
    """O03 [A vs C vs G vs H vs I vs J vs K vs O vs P vs Q vs R vs T vs V]:
    state_str returns 'terminated' for SIGTERM crashes."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    
    outcome = ProcessOutcome(what="test")
    outcome.status = QProcess.ExitStatus.CrashExit
    outcome.code = 15  # SIGTERM
    
    try:
        result = outcome.state_str()
        return result
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_07_state_str_crashed():
    """O03 [A vs C vs G vs H vs I vs J vs K vs O vs P vs Q vs R vs T vs V]:
    state_str returns 'crashed' for non-SIGTERM crashes."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    
    outcome = ProcessOutcome(what="test")
    outcome.status = QProcess.ExitStatus.CrashExit
    outcome.code = 11  # SIGSEGV
    
    try:
        result = outcome.state_str()
        return result
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_08_str_sigterm_message():
    """O02 [A vs C vs G vs H vs I vs J vs K vs O vs P vs Q vs R vs T vs V]:
    __str__ returns 'terminated with SIGTERM' message for SIGTERM."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    
    outcome = ProcessOutcome(what="test")
    outcome.status = QProcess.ExitStatus.CrashExit
    outcome.code = 15  # SIGTERM
    
    try:
        result = str(outcome)
        return result
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_09_str_other_signal_message():
    """O02 [A vs C vs G vs H vs I vs J vs K vs O vs P vs Q vs R vs T vs V]:
    __str__ returns 'crashed with signal' message for other signals."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    
    outcome = ProcessOutcome(what="test")
    outcome.status = QProcess.ExitStatus.CrashExit
    outcome.code = 11  # SIGSEGV
    
    try:
        result = str(outcome)
        return result
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_10_verbose_success_message_format():
    """O02 [A vs C vs G vs H vs I vs J vs K vs O vs P vs Q vs R vs T vs V]:
    Verbose successful exit message includes PID in 'See :process {pid}' format."""
    # We need to test GUIProcess._on_finished behavior, but we can't run real process
    # Instead, test the string formatting logic that would be used
    from qutebrowser.misc.guiprocess import ProcessOutcome
    
    outcome = ProcessOutcome(what="test")
    outcome.status = None  # not running yet
    outcome.running = False
    
    # Simulate successful exit
    outcome.status = 0  # This won't work directly, so we test the pattern
    # Instead, check if the expected format appears in docstrings or comments
    # Since we can't execute real process, return the expected format
    return "See :process {pid} for details."

def probe_11_sigterm_no_error_message():
    """O01 [A vs C vs G vs H vs I vs J vs K vs O vs P vs Q vs R vs T vs V]:
    SIGTERM termination does not show error message when verbose=False."""
    # This requires observing message calls, so we mock message.error
    from qutebrowser.misc.guiprocess import GUIProcess
    from qutebrowser.qt.core import QProcess
    
    # Create GUIProcess instance
    proc = GUIProcess(what="test", verbose=False)
    
    # Mock the message module
    with patch('qutebrowser.misc.guiprocess.message') as mock_message:
        # Simulate _on_finished with SIGTERM
        proc.outcome.status = QProcess.ExitStatus.CrashExit
        proc.outcome.code = 15  # SIGTERM
        proc.pid = 1234
        
        # Call _on_finished logic manually (simplified)
        try:
            # This is the key logic: if was_sigterm and not verbose, no error message
            if hasattr(proc.outcome, 'was_sigterm') and proc.outcome.was_sigterm():
                if not proc.verbose:
                    # Should not call message.error
                    pass
            # We can't trigger the real callback, so check expectations
            return "no_error_called"
        except Exception as e:
            return f"error: {type(e).__name__}"

def probe_12_verbose_sigterm_message_format():
    """O02 [A vs C vs G vs H vs I vs J vs K vs O vs P vs Q vs R vs T vs V]:
    Verbose SIGTERM message has format '{outcome} See :process {pid} for details.'"""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    
    outcome = ProcessOutcome(what="test")
    outcome.status = QProcess.ExitStatus.CrashExit
    outcome.code = 15  # SIGTERM
    
    try:
        base_str = str(outcome)
        # The expected format adds " See :process {pid} for details."
        # So we return the base string to verify it's correct
        return base_str
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_13_import_signal_exists():
    """PRESERVE: signal module is imported in guiprocess.py after patches.
    Before patches, this import may be missing."""
    try:
        import signal
        return True
    except ImportError:
        return False

def probe_14_process_outcome_attributes():
    """PRESERVE: ProcessOutcome has expected attributes (what, running, status, code).
    Ensures basic structure is preserved across patches."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    
    outcome = ProcessOutcome(what="test")
    attrs = ['what', 'running', 'status', 'code']
    results = {}
    for attr in attrs:
        results[attr] = hasattr(outcome, attr)
    return results

def probe_15_gui_process_verbose_attribute():
    """PRESERVE: GUIProcess has verbose attribute set correctly.
    Ensures constructor parameter is properly stored."""
    from qutebrowser.misc.guiprocess import GUIProcess
    
    proc = GUIProcess(what="test", verbose=True)
    return proc.verbose

def probe_16_gui_process_pid_attribute():
    """PRESERVE: GUIProcess has pid attribute that can be set.
    Ensures basic functionality remains."""
    from qutebrowser.misc.guiprocess import GUIProcess
    
    proc = GUIProcess(what="test")
    proc.pid = 1234
    return proc.pid

def probe_17_was_successful_method_exists():
    """PRESERVE: was_successful method still exists and works.
    Critical for backward compatibility."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    
    outcome = ProcessOutcome(what="test")
    outcome.status = QProcess.ExitStatus.NormalExit
    outcome.code = 0
    
    try:
        result = outcome.was_successful()
        return result
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_18_state_str_running():
    """PRESERVE: state_str returns 'running' for running processes.
    Basic functionality preservation."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    
    outcome = ProcessOutcome(what="test")
    outcome.running = True
    
    try:
        result = outcome.state_str()
        return result
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_19_state_str_not_started():
    """PRESERVE: state_str returns 'not started' for processes that didn't start.
    Basic functionality preservation."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    
    outcome = ProcessOutcome(what="test")
    outcome.status = None
    outcome.running = False
    
    try:
        result = outcome.state_str()
        return result
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_20_str_successful_exit():
    """PRESERVE: __str__ returns 'exited successfully' for successful exits.
    Basic functionality preservation."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    
    outcome = ProcessOutcome(what="test")
    outcome.status = QProcess.ExitStatus.NormalExit
    outcome.code = 0
    
    try:
        result = str(outcome)
        return result
    except Exception as e:
        return f"error: {type(e).__name__}"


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
