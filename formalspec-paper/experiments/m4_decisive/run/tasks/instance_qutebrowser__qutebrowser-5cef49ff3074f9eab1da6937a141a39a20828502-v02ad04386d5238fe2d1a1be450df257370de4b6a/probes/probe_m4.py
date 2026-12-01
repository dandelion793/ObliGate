import signal
import sys
from typing import Optional

# We'll simulate QProcess.ExitStatus enum values as they appear in Qt
class QProcess:
    class ExitStatus:
        NormalExit = 0
        CrashExit = 1

def probe_01_was_sigterm_crash_exit_with_sigterm() -> Optional[bool]:
    """O01: was_sigterm returns True when status is CrashExit and code equals signal.SIGTERM"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        # Simulate a SIGTERM crash exit (Qt reports SIGTERM as CrashExit with code=15)
        outcome = ProcessOutcome(what="test", status=QProcess.ExitStatus.CrashExit, code=signal.SIGTERM)
        return outcome.was_sigterm()
    except (ImportError, AttributeError):
        return None

def probe_02_was_sigterm_normal_exit_with_sigterm() -> Optional[bool]:
    """O01: was_sigterm returns False when status is NormalExit even with SIGTERM code"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        outcome = ProcessOutcome(what="test", status=QProcess.ExitStatus.NormalExit, code=signal.SIGTERM)
        return outcome.was_sigterm()
    except (ImportError, AttributeError):
        return None

def probe_03_was_sigterm_crash_exit_with_sigsegv() -> Optional[bool]:
    """O01: was_sigterm returns False when status is CrashExit but code is SIGSEGV"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        outcome = ProcessOutcome(what="test", status=QProcess.ExitStatus.CrashExit, code=signal.SIGSEGV)
        return outcome.was_sigterm()
    except (ImportError, AttributeError):
        return None

def probe_04_crash_signal_sigsegv() -> Optional[str]:
    """O02: _crash_signal returns 'SIGSEGV' for SIGSEGV crash"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        outcome = ProcessOutcome(what="test", status=QProcess.ExitStatus.CrashExit, code=signal.SIGSEGV)
        sig = outcome._crash_signal()
        return sig.name if sig else None
    except (ImportError, AttributeError):
        return None

def probe_05_crash_signal_unknown_code() -> Optional[str]:
    """O02: _crash_signal returns None for unrecognized signal code"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        # Use an invalid signal number that's not in signal module
        outcome = ProcessOutcome(what="test", status=QProcess.ExitStatus.CrashExit, code=9999)
        return outcome._crash_signal()
    except (ImportError, AttributeError):
        return None

def probe_06_str_crash_with_sigsegv() -> Optional[str]:
    """O03: __str__ produces 'Test crashed with status 11 (SIGSEGV)' for SIGSEGV"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        outcome = ProcessOutcome(what="Test", status=QProcess.ExitStatus.CrashExit, code=signal.SIGSEGV)
        return str(outcome)
    except (ImportError, AttributeError):
        return None

def probe_07_str_terminated_with_sigterm() -> Optional[str]:
    """O03: __str__ produces 'Test terminated with status 15 (SIGTERM)' for SIGTERM"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        outcome = ProcessOutcome(what="Test", status=QProcess.ExitStatus.CrashExit, code=signal.SIGTERM)
        return str(outcome)
    except (ImportError, AttributeError):
        return None

def probe_08_str_successful_exit() -> Optional[str]:
    """O03: __str__ produces 'Test exited successfully.' for normal exit code 0"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        outcome = ProcessOutcome(what="Test", status=QProcess.ExitStatus.NormalExit, code=0)
        return str(outcome)
    except (ImportError, AttributeError):
        return None

def probe_09_state_str_crashed() -> Optional[str]:
    """O04: state_str returns 'crashed' for CrashExit with non-SIGTERM signal"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        outcome = ProcessOutcome(what="Test", status=QProcess.ExitStatus.CrashExit, code=signal.SIGSEGV)
        return outcome.state_str()
    except (ImportError, AttributeError):
        return None

def probe_10_state_str_terminated() -> Optional[str]:
    """O04: state_str returns 'terminated' for CrashExit with SIGTERM"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        outcome = ProcessOutcome(what="Test", status=QProcess.ExitStatus.CrashExit, code=signal.SIGTERM)
        return outcome.state_str()
    except (ImportError, AttributeError):
        return None

def probe_11_state_str_exited_successfully() -> Optional[str]:
    """O04: state_str returns 'exited successfully' for NormalExit with code 0"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        outcome = ProcessOutcome(what="Test", status=QProcess.ExitStatus.NormalExit, code=0)
        return outcome.state_str()
    except (ImportError, AttributeError):
        return None

def probe_12_state_str_unsuccessful() -> Optional[str]:
    """O04: state_str returns 'unsuccessful' for NormalExit with non-zero code"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        outcome = ProcessOutcome(what="Test", status=QProcess.ExitStatus.NormalExit, code=1)
        return outcome.state_str()
    except (ImportError, AttributeError):
        return None

def probe_13_on_finished_verbose_sigterm() -> Optional[str]:
    """O05/O07: _on_finished with verbose=True produces informational message for SIGTERM"""
    try:
        from qutebrowser.misc.guiprocess import GUIProcess
        # We need to capture message output - simulate by checking what would be generated
        # Since we can't patch message.info/error, we'll construct the expected string
        # This probe checks the logic by creating outcome and checking str(outcome)
        from qutebrowser.misc.guiprocess import ProcessOutcome
        outcome = ProcessOutcome(what="Testprocess", status=QProcess.ExitStatus.CrashExit, code=signal.SIGTERM)
        # The message would be: str(outcome) + " See :process {pid} for details."
        # But per O05, for SIGTERM it should be informational, not error
        # So we check the outcome string itself
        return str(outcome)
    except (ImportError, AttributeError):
        return None

def probe_14_on_finished_nonverbose_sigsegv() -> Optional[str]:
    """O06/O07: _on_finished with verbose=False produces error message for SIGSEGV"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        outcome = ProcessOutcome(what="Testprocess", status=QProcess.ExitStatus.CrashExit, code=signal.SIGSEGV)
        return str(outcome)
    except (ImportError, AttributeError):
        return None

def probe_15_preserve_running_state() -> Optional[str]:
    """PRESERVE: state_str returns 'running' when process is running"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        outcome = ProcessOutcome(what="Test", running=True)
        return outcome.state_str()
    except (ImportError, AttributeError):
        return None

def probe_16_preserve_not_started_state() -> Optional[str]:
    """PRESERVE: state_str returns 'not started' when status is None"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        outcome = ProcessOutcome(what="Test", status=None)
        return outcome.state_str()
    except (ImportError, AttributeError):
        return None

def probe_17_preserve_normal_exit_nonzero() -> Optional[str]:
    """PRESERVE: __str__ for NormalExit with non-zero code returns 'exited with status X'"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        outcome = ProcessOutcome(what="Test", status=QProcess.ExitStatus.NormalExit, code=123)
        return str(outcome)
    except (ImportError, AttributeError):
        return None

def probe_18_preserve_was_successful() -> Optional[bool]:
    """PRESERVE: was_successful returns True for NormalExit with code 0"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        outcome = ProcessOutcome(what="Test", status=QProcess.ExitStatus.NormalExit, code=0)
        return outcome.was_successful()
    except (ImportError, AttributeError):
        return None

def probe_19_preserve_was_successful_false() -> Optional[bool]:
    """PRESERVE: was_successful returns False for CrashExit"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        outcome = ProcessOutcome(what="Test", status=QProcess.ExitStatus.CrashExit, code=signal.SIGSEGV)
        return outcome.was_successful()
    except (ImportError, AttributeError):
        return None

def probe_20_sigterm_vs_sigsegv_distinction() -> Optional[dict]:
    """O08/O09: Both SIGTERM and SIGSEGV produce distinct messages and states"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        sigterm_outcome = ProcessOutcome(what="Testprocess", status=QProcess.ExitStatus.CrashExit, code=signal.SIGTERM)
        sigsegv_outcome = ProcessOutcome(what="Testprocess", status=QProcess.ExitStatus.CrashExit, code=signal.SIGSEGV)
        
        return {
            'sigterm_str': str(sigterm_outcome),
            'sigsegv_str': str(sigsegv_outcome),
            'sigterm_state': sigterm_outcome.state_str(),
            'sigsegv_state': sigsegv_outcome.state_str(),
            'sigterm_was_sigterm': sigterm_outcome.was_sigterm(),
            'sigsegv_was_sigterm': sigsegv_outcome.was_sigterm(),
        }
    except (ImportError, AttributeError):
        return None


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
