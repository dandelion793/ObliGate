def probe_01_was_sigterm_crash_exit_sigterm():
    """O01: was_sigterm returns True for CrashExit with SIGTERM code.
    O01 [A vs C vs E vs F vs G vs I vs J vs K vs M vs N vs O vs P vs Q vs S vs U vs V]: Different patches implement was_sigterm with varying assertion patterns and signal handling."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    import signal
    outcome = ProcessOutcome(what="test")
    outcome.status = QProcess.ExitStatus.CrashExit
    outcome.code = signal.SIGTERM
    try:
        return outcome.was_sigterm()
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_02_was_sigterm_normal_exit():
    """O01: was_sigterm returns False for NormalExit status.
    O01 [A vs C vs E vs F vs G vs I vs J vs K vs M vs N vs O vs P vs Q vs S vs U vs V]: Some patches may not handle non-CrashExit cases correctly."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    outcome = ProcessOutcome(what="test")
    outcome.status = QProcess.ExitStatus.NormalExit
    outcome.code = 15
    try:
        return outcome.was_sigterm()
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_03_was_sigterm_none_code():
    """O01: was_sigterm raises AssertionError when code is None (per requirement).
    O01 [A vs E vs F vs G vs I vs J vs K vs O vs U]: Patches with assertions will fail, others may return False or raise different errors."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    import signal
    outcome = ProcessOutcome(what="test")
    outcome.status = QProcess.ExitStatus.CrashExit
    outcome.code = None
    try:
        return outcome.was_sigterm()
    except AssertionError:
        return "ASSERTION_ERROR"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_04_crash_signal_segvs():
    """O02: _crash_signal returns signal.SIGSEGV for SIGSEGV crash.
    O02 [A vs C vs E vs G vs I vs J vs K vs O vs P vs Q vs S vs U vs V]: Different return types (str vs int vs signal.Signals) and signal mapping approaches."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    import signal
    outcome = ProcessOutcome(what="test")
    outcome.status = QProcess.ExitStatus.CrashExit
    outcome.code = signal.SIGSEGV
    try:
        result = outcome._crash_signal()
        # Normalize different return types for comparison
        if hasattr(result, 'name'):
            return result.name
        elif isinstance(result, str):
            return result
        elif isinstance(result, int):
            try:
                return signal.Signals(result).name
            except (ValueError, AttributeError):
                return f"INT_{result}"
        else:
            return str(type(result))
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_05_crash_signal_unknown():
    """O02: _crash_signal returns None for unknown signal codes.
    O02 [A vs C vs E vs G vs I vs J vs K vs O vs P vs Q vs S vs U vs V]: Different patches handle unknown signals differently."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    outcome = ProcessOutcome(what="test")
    outcome.status = QProcess.ExitStatus.CrashExit
    outcome.code = 999  # Not a real signal
    try:
        result = outcome._crash_signal()
        return result is None
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_06_str_crash_sigsegv():
    """O03: __str__ produces 'crashed with status X (SIGSEGV)' for SIGSEGV.
    O03 [A vs C vs E vs G vs I vs J vs K vs O vs P vs Q vs S vs U vs V]: Different patches generate different string formats."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    import signal
    outcome = ProcessOutcome(what="Testprocess")
    outcome.status = QProcess.ExitStatus.CrashExit
    outcome.code = signal.SIGSEGV
    try:
        s = str(outcome)
        # Check for key patterns
        has_crashed = "crashed" in s.lower()
        has_status = "status 11" in s or "status {}".format(signal.SIGSEGV) in s
        has_sigsegv = "SIGSEGV" in s
        return {"string": s, "has_crashed": has_crashed, "has_status": has_status, "has_sigsegv": has_sigsegv}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_07_str_sigterm():
    """O03: __str__ produces 'terminated with status X (SIGTERM)' for SIGTERM.
    O03 [A vs C vs E vs G vs I vs J vs K vs O vs P vs Q vs S vs U vs V]: Different patches handle SIGTERM formatting differently."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    import signal
    outcome = ProcessOutcome(what="Testprocess")
    outcome.status = QProcess.ExitStatus.CrashExit
    outcome.code = signal.SIGTERM
    try:
        s = str(outcome)
        has_terminated = "terminated" in s.lower()
        has_status = "status 15" in s or "status {}".format(signal.SIGTERM) in s
        has_sigterm = "SIGTERM" in s
        return {"string": s, "has_terminated": has_terminated, "has_status": has_status, "has_sigterm": has_sigterm}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_08_state_str_sigterm():
    """O04: state_str returns 'terminated' for SIGTERM crashes.
    O04 [U vs others]: Only patch U explicitly adds the was_sigterm() check in state_str."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    import signal
    outcome = ProcessOutcome(what="test")
    outcome.status = QProcess.ExitStatus.CrashExit
    outcome.code = signal.SIGTERM
    try:
        return outcome.state_str()
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_09_state_str_segvs():
    """O04: state_str returns 'crashed' for SIGSEGV crashes.
    O04 [A vs C vs E vs G vs I vs J vs K vs O vs P vs Q vs S vs U vs V]: Most patches preserve 'crashed' for non-SIGTERM crashes."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    import signal
    outcome = ProcessOutcome(what="test")
    outcome.status = QProcess.ExitStatus.CrashExit
    outcome.code = signal.SIGSEGV
    try:
        return outcome.state_str()
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_10_on_finished_verbose_sigterm():
    """O05/O07: _on_finished with verbose=True shows SIGTERM message.
    O05/O07 [A vs C vs E vs G vs I vs J vs K vs O vs P vs Q vs S vs U vs V]: Different patches implement verbosity logic differently."""
    from qutebrowser.misc.guiprocess import GUIProcess
    from qutebrowser.qt.core import QProcess
    import signal
    
    # Create a mock GUIProcess without starting actual process
    proc = GUIProcess(what="test", verbose=True)
    proc.outcome = proc.outcome  # Ensure outcome exists
    proc.outcome.status = QProcess.ExitStatus.CrashExit
    proc.outcome.code = signal.SIGTERM
    proc.pid = 1234
    
    # Capture message output by monkey patching message.info/error
    messages = []
    def mock_info(msg, **kwargs):
        messages.append(("info", msg))
    def mock_error(msg, **kwargs):
        messages.append(("error", msg))
    
    # Replace message functions temporarily
    import qutebrowser.utils.message as message_module
    original_info = message_module.info
    original_error = message_module.error
    message_module.info = mock_info
    message_module.error = mock_error
    
    try:
        # Call _on_finished with SIGTERM
        proc._on_finished(signal.SIGTERM, QProcess.ExitStatus.CrashExit)
        return messages
    except Exception as e:
        return f"ERROR: {type(e).__name__}"
    finally:
        # Restore
        message_module.info = original_info
        message_module.error = original_error

def probe_11_on_finished_nonverbose_sigterm():
    """O05/O07: _on_finished with verbose=False suppresses SIGTERM message.
    O05/O07 [A vs C vs E vs G vs I vs J vs K vs O vs P vs Q vs S vs U vs V]: Different patches implement verbosity logic differently."""
    from qutebrowser.misc.guiprocess import GUIProcess
    from qutebrowser.qt.core import QProcess
    import signal
    
    proc = GUIProcess(what="test", verbose=False)
    proc.outcome = proc.outcome
    proc.outcome.status = QProcess.ExitStatus.CrashExit
    proc.outcome.code = signal.SIGTERM
    proc.pid = 1234
    
    messages = []
    def mock_info(msg, **kwargs):
        messages.append(("info", msg))
    def mock_error(msg, **kwargs):
        messages.append(("error", msg))
    
    import qutebrowser.utils.message as message_module
    original_info = message_module.info
    original_error = message_module.error
    message_module.info = mock_info
    message_module.error = mock_error
    
    try:
        proc._on_finished(signal.SIGTERM, QProcess.ExitStatus.CrashExit)
        return messages
    except Exception as e:
        return f"ERROR: {type(e).__name__}"
    finally:
        message_module.info = original_info
        message_module.error = original_error

def probe_12_on_finished_segvs():
    """O06: _on_finished shows error message for SIGSEGV crashes.
    O06 [A vs C vs E vs G vs I vs J vs K vs O vs P vs Q vs S vs U vs V]: All patches should show error for crashes."""
    from qutebrowser.misc.guiprocess import GUIProcess
    from qutebrowser.qt.core import QProcess
    import signal
    
    proc = GUIProcess(what="test", verbose=True)
    proc.outcome = proc.outcome
    proc.outcome.status = QProcess.ExitStatus.CrashExit
    proc.outcome.code = signal.SIGSEGV
    proc.pid = 1234
    
    messages = []
    def mock_info(msg, **kwargs):
        messages.append(("info", msg))
    def mock_error(msg, **kwargs):
        messages.append(("error", msg))
    
    import qutebrowser.utils.message as message_module
    original_info = message_module.info
    original_error = message_module.error
    message_module.info = mock_info
    message_module.error = mock_error
    
    try:
        proc._on_finished(signal.SIGSEGV, QProcess.ExitStatus.CrashExit)
        return messages
    except Exception as e:
        return f"ERROR: {type(e).__name__}"
    finally:
        message_module.info = original_info
        message_module.error = original_error

def probe_13_preserve_successful_exit():
    """PRESERVE: Successful exit still produces 'exited successfully' message.
    PRESERVE [all]: This behavior should be unchanged across all patches."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    outcome = ProcessOutcome(what="test")
    outcome.status = QProcess.ExitStatus.NormalExit
    outcome.code = 0
    try:
        return str(outcome)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_14_preserve_normal_exit_code():
    """PRESERVE: Normal exit with non-zero code produces 'exited with status X'.
    PRESERVE [all]: This behavior should be unchanged across all patches."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    outcome = ProcessOutcome(what="test")
    outcome.status = QProcess.ExitStatus.NormalExit
    outcome.code = 1
    try:
        return str(outcome)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_15_preserve_not_started():
    """PRESERVE: Process not started returns 'not started' state_str.
    PRESERVE [all]: This behavior should be unchanged across all patches."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    outcome = ProcessOutcome(what="test")
    outcome.status = None
    try:
        return outcome.state_str()
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_16_preserve_running():
    """PRESERVE: Running process returns 'running' state_str.
    PRESERVE [all]: This behavior should be unchanged across all patches."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    outcome = ProcessOutcome(what="test", running=True)
    try:
        return outcome.state_str()
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_17_was_sigterm_no_assertions():
    """O01: was_sigterm behavior when assertions are disabled or absent.
    O01 [C vs M vs N vs R vs T]: Some patches omit assertions, others include them."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    import signal
    outcome = ProcessOutcome(what="test")
    outcome.status = QProcess.ExitStatus.CrashExit
    outcome.code = signal.SIGTERM
    try:
        # Try to call was_sigterm without setting status/code first to test assertion behavior
        outcome.status = None
        outcome.code = None
        return outcome.was_sigterm()
    except AssertionError:
        return "ASSERTION_RAISED"
    except Exception as e:
        return f"OTHER_ERROR: {type(e).__name__}"

def probe_18_crash_signal_return_type():
    """O02: _crash_signal return type consistency.
    O02 [A vs J vs K vs U]: Different patches return str, int, signal.Signals, or None."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    import signal
    outcome = ProcessOutcome(what="test")
    outcome.status = QProcess.ExitStatus.CrashExit
    outcome.code = signal.SIGSEGV
    try:
        result = outcome._crash_signal()
        return {"type": type(result).__name__, "value": str(result)}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_19_str_normal_exit():
    """O03: __str__ for normal exit remains unchanged.
    O03 [all]: Should still produce 'exited with status X' for NormalExit."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    outcome = ProcessOutcome(what="test")
    outcome.status = QProcess.ExitStatus.NormalExit
    outcome.code = 42
    try:
        return str(outcome)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_20_state_str_successful():
    """O04: state_str for successful exit remains 'successful' or 'exited successfully'.
    O04 [D vs N]: Some patches change 'successful' to 'exited successfully' in sorting."""
    from qutebrowser.misc.guiprocess import ProcessOutcome
    from qutebrowser.qt.core import QProcess
    outcome = ProcessOutcome(what="test")
    outcome.status = QProcess.ExitStatus.NormalExit
    outcome.code = 0
    try:
        return outcome.state_str()
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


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
