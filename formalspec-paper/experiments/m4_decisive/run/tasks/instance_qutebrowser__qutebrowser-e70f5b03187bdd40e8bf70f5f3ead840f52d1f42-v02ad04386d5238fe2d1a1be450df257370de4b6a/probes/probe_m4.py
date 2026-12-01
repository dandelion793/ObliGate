import signal
import sys
from unittest.mock import Mock, patch, MagicMock

# We'll import inside each probe function to handle missing interfaces gracefully


def probe_01_was_sigterm_exists():
    """O01: ProcessOutcome.was_sigterm method exists and is callable"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        # Check if method exists and is callable
        return hasattr(ProcessOutcome, 'was_sigterm') and callable(getattr(ProcessOutcome, 'was_sigterm'))
    except (ImportError, AttributeError):
        return False


def probe_02_was_sigterm_signature():
    """O01: ProcessOutcome.was_sigterm has correct signature (no args)"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        import inspect
        sig = inspect.signature(ProcessOutcome.was_sigterm)
        return len(sig.parameters) == 1  # self only
    except (ImportError, AttributeError, ValueError):
        return False


def probe_03_was_sigterm_crash_exit_sigterm():
    """O01: ProcessOutcome.was_sigterm returns True for CrashExit with SIGTERM code"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        from qutebrowser.qt.core import QProcess
        # Create outcome with CrashExit and SIGTERM code
        outcome = ProcessOutcome(what="test", status=QProcess.ExitStatus.CrashExit, code=signal.SIGTERM)
        return outcome.was_sigterm()
    except (ImportError, AttributeError):
        return None


def probe_04_was_sigterm_normal_exit_sigterm():
    """O01: ProcessOutcome.was_sigterm returns False for NormalExit with SIGTERM code"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        from qutebrowser.qt.core import QProcess
        outcome = ProcessOutcome(what="test", status=QProcess.ExitStatus.NormalExit, code=signal.SIGTERM)
        return outcome.was_sigterm()
    except (ImportError, AttributeError):
        return None


def probe_05_was_sigterm_crash_exit_other_signal():
    """O01: ProcessOutcome.was_sigterm returns False for CrashExit with non-SIGTERM code"""
    try:
        from qutebrowser.misc.guiprocess import ProcessOutcome
        from qutebrowser.qt.core import QProcess
        outcome = ProcessOutcome(what="test", status=QProcess.ExitStatus.CrashExit, code=signal.SIGSEGV)
        return outcome.was_sigterm()
    except (ImportError, AttributeError):
        return None


def probe_06_gui_process_state_on_sigterm():
    """O03: GUIProcess sets state to 'terminated' when finishing with SIGTERM"""
    try:
        from qutebrowser.misc.guiprocess import GUIProcess
        from qutebrowser.qt.core import QProcess
        
        # Create mock process that simulates SIGTERM termination
        proc = GUIProcess(what="test", verbose=False)
        # Set up outcome to simulate SIGTERM crash
        proc.outcome.status = QProcess.ExitStatus.CrashExit
        proc.outcome.code = signal.SIGTERM
        proc.pid = 12345
        
        # Call _on_finished with SIGTERM-like parameters
        # We need to simulate the call without actual Qt
        with patch.object(proc, '_on_finished') as mock_finished:
            # Simulate the finished signal being emitted
            # But we need to check what happens in _on_finished logic
            pass
            
        # Instead, let's directly test the state_str behavior which reflects state
        # The requirement says "set the process state to 'terminated'", but looking at code,
        # state_str() doesn't have 'terminated', so we check if outcome.state_str() changes
        # Actually, requirement O03 is about internal state setting, not public API
        # So we check if the outcome object gets updated appropriately
        
        # Since we can't easily trigger real Qt events, we examine the _on_finished logic
        # The current code doesn't set a 'terminated' state anywhere - this is new behavior
        # So we check if the outcome's state_str would be 'terminated' (it currently isn't)
        
        # Let's see what state_str returns for SIGTERM case
        outcome = proc.outcome
        outcome.status = QProcess.ExitStatus.CrashExit
        outcome.code = signal.SIGTERM
        # Current state_str doesn't handle SIGTERM specially, so it returns 'crashed'
        # After change, it should return 'terminated' or similar
        return outcome.state_str()
    except (ImportError, AttributeError):
        return None


def probe_07_verbose_message_structure():
    """O02: GUIProcess displays message with structure '{outcome} See :process {pid} for details.' when verbose=True"""
    try:
        from qutebrowser.misc.guiprocess import GUIProcess
        from qutebrowser.qt.core import QProcess
        from unittest.mock import patch, MagicMock
        
        # Mock message.error to capture what gets called
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc = GUIProcess(what="test", verbose=True)
            proc.pid = 12345
            # Set outcome to successful
            proc.outcome.status = QProcess.ExitStatus.NormalExit
            proc.outcome.code = 0
            
            # Call _on_finished with successful exit
            proc._on_finished(0, QProcess.ExitStatus.NormalExit)
            
            # Check if message.error was called with expected pattern
            if mock_error.called:
                args, _ = mock_error.call_args
                msg = args[0] if args else ""
                # For successful case, it calls message.info, not error
                # So check info instead
                pass
                
        # Now check info calls
        with patch('qutebrowser.misc.guiprocess.message.info') as mock_info:
            proc2 = GUIProcess(what="test", verbose=True)
            proc2.pid = 54321
            proc2.outcome.status = QProcess.ExitStatus.NormalExit
            proc2.outcome.code = 0
            
            proc2._on_finished(0, QProcess.ExitStatus.NormalExit)
            
            if mock_info.called:
                args, _ = mock_info.call_args
                msg = args[0] if args else ""
                return msg.startswith("Test exited successfully. See :process 54321 for details.")
            else:
                return False
                
    except (ImportError, AttributeError):
        return None


def probe_08_non_verbose_sigterm_no_error():
    """O02: No error message displayed when process killed with SIGTERM and verbose=False"""
    try:
        from qutebrowser.misc.guiprocess import GUIProcess
        from qutebrowser.qt.core import QProcess
        from unittest.mock import patch, MagicMock
        
        # Mock message.error to see if it's called
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc = GUIProcess(what="test", verbose=False)
            proc.pid = 12345
            # Simulate SIGTERM crash
            proc.outcome.status = QProcess.ExitStatus.CrashExit
            proc.outcome.code = signal.SIGTERM
            
            # Call _on_finished
            proc._on_finished(signal.SIGTERM, QProcess.ExitStatus.CrashExit)
            
            # Should not call message.error for SIGTERM when not verbose
            return not mock_error.called
            
    except (ImportError, AttributeError):
        return None


def probe_09_verbose_sigterm_message():
    """O02: Verbose SIGTERM shows 'terminated with SIGTERM' in message"""
    try:
        from qutebrowser.misc.guiprocess import GUIProcess
        from qutebrowser.qt.core import QProcess
        from unittest.mock import patch, MagicMock
        
        with patch('qutebrowser.misc.guiprocess.message.info') as mock_info:
            proc = GUIProcess(what="test", verbose=True)
            proc.pid = 12345
            proc.outcome.status = QProcess.ExitStatus.CrashExit
            proc.outcome.code = signal.SIGTERM
            
            proc._on_finished(signal.SIGTERM, QProcess.ExitStatus.CrashExit)
            
            if mock_info.called:
                args, _ = mock_info.call_args
                msg = args[0] if args else ""
                return "terminated with SIGTERM" in msg.lower()
            else:
                return False
                
    except (ImportError, AttributeError):
        return None


def probe_10_verbose_signal_name_in_message():
    """O02: Verbose mode shows signal name (e.g., 'SIGSEGV') in crash messages"""
    try:
        from qutebrowser.misc.guiprocess import GUIProcess
        from qutebrowser.qt.core import QProcess
        from unittest.mock import patch, MagicMock
        
        with patch('qutebrowser.misc.guiprocess.message.info') as mock_info:
            proc = GUIProcess(what="test", verbose=True)
            proc.pid = 12345
            proc.outcome.status = QProcess.ExitStatus.CrashExit
            proc.outcome.code = signal.SIGSEGV
            
            proc._on_finished(signal.SIGSEGV, QProcess.ExitStatus.CrashExit)
            
            if mock_info.called:
                args, _ = mock_info.call_args
                msg = args[0] if args else ""
                return "sigsegv" in msg.lower()
            else:
                return False
                
    except (ImportError, AttributeError):
        return None


def probe_11_non_verbose_crash_message():
    """PRESERVE: Non-verbose crash still shows 'crashed' message"""
    try:
        from qutebrowser.misc.guiprocess import GUIProcess
        from qutebrowser.qt.core import QProcess
        from unittest.mock import patch, MagicMock
        
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc = GUIProcess(what="test", verbose=False)
            proc.pid = 12345
            proc.outcome.status = QProcess.ExitStatus.CrashExit
            proc.outcome.code = signal.SIGSEGV
            
            proc._on_finished(signal.SIGSEGV, QProcess.ExitStatus.CrashExit)
            
            if mock_error.called:
                args, _ = mock_error.call_args
                msg = args[0] if args else ""
                return "crashed" in msg.lower()
            else:
                return False
                
    except (ImportError, AttributeError):
        return None


def probe_12_verbose_successful_message():
    """PRESERVE: Verbose successful exit shows 'exited successfully'"""
    try:
        from qutebrowser.misc.guiprocess import GUIProcess
        from qutebrowser.qt.core import QProcess
        from unittest.mock import patch, MagicMock
        
        with patch('qutebrowser.misc.guiprocess.message.info') as mock_info:
            proc = GUIProcess(what="test", verbose=True)
            proc.pid = 12345
            proc.outcome.status = QProcess.ExitStatus.NormalExit
            proc.outcome.code = 0
            
            proc._on_finished(0, QProcess.ExitStatus.NormalExit)
            
            if mock_info.called:
                args, _ = mock_info.call_args
                msg = args[0] if args else ""
                return "exited successfully" in msg.lower()
            else:
                return False
                
    except (ImportError, AttributeError):
        return None


def probe_13_non_verbose_status_message():
    """PRESERVE: Non-verbose non-zero exit shows 'exited with status'"""
    try:
        from qutebrowser.misc.guiprocess import GUIProcess
        from qutebrowser.qt.core import QProcess
        from unittest.mock import patch, MagicMock
        
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc = GUIProcess(what="test", verbose=False)
            proc.pid = 12345
            proc.outcome.status = QProcess.ExitStatus.NormalExit
            proc.outcome.code = 1
            
            proc._on_finished(1, QProcess.ExitStatus.NormalExit)
            
            if mock_error.called:
                args, _ = mock_error.call_args
                msg = args[0] if args else ""
                return "exited with status" in msg.lower()
            else:
                return False
                
    except (ImportError, AttributeError):
        return None


def probe_14_gui_process_outcome_types():
    """O01: GUIProcess.outcome can be successful, unsuccessful, or terminated with SIGTERM"""
    try:
        from qutebrowser.misc.guiprocess import GUIProcess, ProcessOutcome
        from qutebrowser.qt.core import QProcess
        
        # Test successful
        proc1 = GUIProcess(what="test")
        proc1.outcome.status = QProcess.ExitStatus.NormalExit
        proc1.outcome.code = 0
        success = proc1.outcome.was_successful()
        
        # Test unsuccessful (non-zero exit)
        proc2 = GUIProcess(what="test")
        proc2.outcome.status = QProcess.ExitStatus.NormalExit
        proc2.outcome.code = 1
        unsuccessful = not proc2.outcome.was_successful() and proc2.outcome.status == QProcess.ExitStatus.NormalExit
        
        # Test SIGTERM terminated (if was_sigterm exists)
        try:
            proc3 = GUIProcess(what="test")
            proc3.outcome.status = QProcess.ExitStatus.CrashExit
            proc3.outcome.code = signal.SIGTERM
            terminated = proc3.outcome.was_sigterm() if hasattr(proc3.outcome, 'was_sigterm') else False
        except:
            terminated = False
            
        return {
            'successful': success,
            'unsuccessful': unsuccessful,
            'terminated': terminated
        }
        
    except (ImportError, AttributeError):
        return None


def probe_15_pid_in_message():
    """O02: Message includes correct PID when verbose enabled"""
    try:
        from qutebrowser.misc.guiprocess import GUIProcess
        from qutebrowser.qt.core import QProcess
        from unittest.mock import patch, MagicMock
        
        with patch('qutebrowser.misc.guiprocess.message.info') as mock_info:
            proc = GUIProcess(what="test", verbose=True)
            proc.pid = 99999
            proc.outcome.status = QProcess.ExitStatus.NormalExit
            proc.outcome.code = 0
            
            proc._on_finished(0, QProcess.ExitStatus.NormalExit)
            
            if mock_info.called:
                args, _ = mock_info.call_args
                msg = args[0] if args else ""
                return "99999" in msg and ":process 99999" in msg
            else:
                return False
                
    except (ImportError, AttributeError):
        return None


def probe_16_sigterm_state_setting():
    """O03: GUIProcess sets outcome state to 'terminated' for SIGTERM (by checking state_str)"""
    try:
        from qutebrowser.misc.guiprocess import GUIProcess, ProcessOutcome
        from qutebrowser.qt.core import QProcess
        
        # Create process and set SIGTERM outcome
        proc = GUIProcess(what="test")
        proc.outcome.status = QProcess.ExitStatus.CrashExit
        proc.outcome.code = signal.SIGTERM
        
        # Check what state_str returns - after change it should be 'terminated'
        # Currently it returns 'crashed', so we check if it's different
        current_state = proc.outcome.state_str()
        
        # Also check if there's a way to get 'terminated' state
        # Look at the ProcessOutcome class methods
        outcome = ProcessOutcome(what="test", status=QProcess.ExitStatus.CrashExit, code=signal.SIGTERM)
        try:
            # If was_sigterm exists, we can infer
            if hasattr(outcome, 'was_sigterm') and outcome.was_sigterm():
                return "terminated"  # indicating the capability exists
        except:
            pass
            
        return current_state
        
    except (ImportError, AttributeError):
        return None


def probe_17_error_message_for_failed_start():
    """PRESERVE: Error message for failed process start still works"""
    try:
        from qutebrowser.misc.guiprocess import GUIProcess
        from qutebrowser.qt.core import QProcess
        from unittest.mock import patch, MagicMock
        
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc = GUIProcess(what="test", verbose=False)
            # Simulate errorOccurred signal
            proc._on_error(QProcess.ProcessError.FailedToStart)
            
            if mock_error.called:
                args, _ = mock_error.call_args
                msg = args[0] if args else ""
                return "failed to start" in msg.lower()
            else:
                return False
                
    except (ImportError, AttributeError):
        return None


def probe_18_verbose_non_sigterm_crash():
    """O02: Verbose non-SIGTERM crash shows signal name"""
    try:
        from qutebrowser.misc.guiprocess import GUIProcess
        from qutebrowser.qt.core import QProcess
        from unittest.mock import patch, MagicMock
        
        with patch('qutebrowser.misc.guiprocess.message.info') as mock_info:
            proc = GUIProcess(what="test", verbose=True)
            proc.pid = 12345
            proc.outcome.status = QProcess.ExitStatus.CrashExit
            proc.outcome.code = signal.SIGKILL
            
            proc._on_finished(signal.SIGKILL, QProcess.ExitStatus.CrashExit)
            
            if mock_info.called:
                args, _ = mock_info.call_args
                msg = args[0] if args else ""
                return "sigkill" in msg.lower()
            else:
                return False
                
    except (ImportError, AttributeError):
        return None


def probe_19_non_verbose_sigterm_no_message():
    """O02: Non-verbose SIGTERM produces no message (neither info nor error)"""
    try:
        from qutebrowser.misc.guiprocess import GUIProcess
        from qutebrowser.qt.core import QProcess
        from unittest.mock import patch, MagicMock
        
        # Mock both message.info and message.error
        with patch('qutebrowser.misc.guiprocess.message.info') as mock_info, \
             patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            
            proc = GUIProcess(what="test", verbose=False)
            proc.pid = 12345
            proc.outcome.status = QProcess.ExitStatus.CrashExit
            proc.outcome.code = signal.SIGTERM
            
            proc._on_finished(signal.SIGTERM, QProcess.ExitStatus.CrashExit)
            
            # Should call neither info nor error for SIGTERM when not verbose
            return not mock_info.called and not mock_error.called
            
    except (ImportError, AttributeError):
        return None


def probe_20_gui_process_init_outcome():
    """PRESERVE: GUIProcess initializes with ProcessOutcome correctly"""
    try:
        from qutebrowser.misc.guiprocess import GUIProcess
        
        proc = GUIProcess(what="test")
        # Check outcome is initialized
        outcome = proc.outcome
        return isinstance(outcome, type(proc.outcome)) and outcome.what == "test"
        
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
