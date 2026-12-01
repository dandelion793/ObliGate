import locale
import shlex
from unittest.mock import Mock, patch

# We'll simulate the GUIProcess class behavior by creating minimal test harnesses
# that exercise the _on_error method with different error conditions and platform states


def probe_01_failed_to_start_linux():
    """O02: FailedToStart error on Linux-like platform produces command-in-quotes message.
    O03 [A vs B vs C vs D vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs S vs T vs U vs V]: 
    Hint inclusion logic differs across patches (exact string match vs substring, case sensitivity, etc.)"""
    # Simulate _on_error call for FailedToStart on non-Windows with "No such file or directory"
    from qutebrowser.misc.guiprocess import GUIProcess
    from PyQt5.QtCore import QProcess
    
    # Create a mock process with errorString returning the expected detail
    mock_proc = Mock()
    mock_proc.errorString.return_value = "No such file or directory"
    
    # Create GUIProcess instance with mocked attributes
    proc = GUIProcess("testprocess")
    proc._proc = mock_proc
    proc.cmd = "nonexistent_cmd"
    
    # Mock utils.is_windows to be False
    with patch('qutebrowser.misc.guiprocess.utils.is_windows', False):
        # Capture message.error calls
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_error(QProcess.FailedToStart)
            if mock_error.called:
                return mock_error.call_args[0][0]
            return None


def probe_02_failed_to_start_windows():
    """O02: FailedToStart error on Windows produces command-in-quotes message without hint.
    O03 [A vs B vs C vs D vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs S vs T vs U vs V]: 
    Hint should not appear on Windows"""
    from qutebrowser.misc.guiprocess import GUIProcess
    from PyQt5.QtCore import QProcess
    
    mock_proc = Mock()
    mock_proc.errorString.return_value = "No such file or directory"
    
    proc = GUIProcess("testprocess")
    proc._proc = mock_proc
    proc.cmd = "nonexistent_cmd"
    
    # Mock utils.is_windows to be True
    with patch('qutebrowser.misc.guiprocess.utils.is_windows', True):
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_error(QProcess.FailedToStart)
            if mock_error.called:
                return mock_error.call_args[0][0]
            return None


def probe_03_failed_to_start_permission_denied():
    """O03: FailedToStart with "Permission denied" on non-Windows includes hint.
    O03 [A vs B vs C vs D vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs S vs T vs U vs V]: 
    Different patches use different matching strategies (exact vs substring)"""
    from qutebrowser.misc.guiprocess import GUIProcess
    from PyQt5.QtCore import QProcess
    
    mock_proc = Mock()
    mock_proc.errorString.return_value = "Permission denied"
    
    proc = GUIProcess("testprocess")
    proc._proc = mock_proc
    proc.cmd = "unexecutable_cmd"
    
    with patch('qutebrowser.misc.guiprocess.utils.is_windows', False):
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_error(QProcess.FailedToStart)
            if mock_error.called:
                return mock_error.call_args[0][0]
            return None


def probe_04_crashed_error():
    """O01: Crashed error produces command-in-quotes message.
    O01 [A vs C vs J vs Q vs U vs V]: Some patches handle Crashed differently (with/without detail, with/without cmd)"""
    from qutebrowser.misc.guiprocess import GUIProcess
    from PyQt5.QtCore import QProcess
    
    mock_proc = Mock()
    mock_proc.errorString.return_value = "Segmentation fault"
    
    proc = GUIProcess("testprocess")
    proc._proc = mock_proc
    proc.cmd = "crashing_cmd"
    
    # On non-Windows, Crashed is skipped in _on_error, but some patches still handle it
    with patch('qutebrowser.misc.guiprocess.utils.is_windows', False):
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_error(QProcess.Crashed)
            if mock_error.called:
                return mock_error.call_args[0][0]
            return None


def probe_05_timedout_error():
    """O01: Timedout error produces command-in-quotes message.
    O01 [A vs C vs J vs Q vs U vs V]: Different formatting approaches across patches"""
    from qutebrowser.misc.guiprocess import GUIProcess
    from PyQt5.QtCore import QProcess
    
    mock_proc = Mock()
    mock_proc.errorString.return_value = "Operation timed out"
    
    proc = GUIProcess("testprocess")
    proc._proc = mock_proc
    proc.cmd = "slow_cmd"
    
    with patch('qutebrowser.misc.guiprocess.utils.is_windows', False):
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_error(QProcess.Timedout)
            if mock_error.called:
                return mock_error.call_args[0][0]
            return None


def probe_06_write_error():
    """O01: WriteError produces command-in-quotes message.
    O01 [A vs C vs J vs Q vs U vs V]: Formatting differences"""
    from qutebrowser.misc.guiprocess import GUIProcess
    from PyQt5.QtCore import QProcess
    
    mock_proc = Mock()
    mock_proc.errorString.return_value = "Broken pipe"
    
    proc = GUIProcess("testprocess")
    proc._proc = mock_proc
    proc.cmd = "writer_cmd"
    
    with patch('qutebrowser.misc.guiprocess.utils.is_windows', False):
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_error(QProcess.WriteError)
            if mock_error.called:
                return mock_error.call_args[0][0]
            return None


def probe_07_read_error():
    """O01: ReadError produces command-in-quotes message.
    O01 [A vs C vs J vs Q vs U vs V]: Formatting differences"""
    from qutebrowser.misc.guiprocess import GUIProcess
    from PyQt5.QtCore import QProcess
    
    mock_proc = Mock()
    mock_proc.errorString.return_value = "Connection reset"
    
    proc = GUIProcess("testprocess")
    proc._proc = mock_proc
    proc.cmd = "reader_cmd"
    
    with patch('qutebrowser.misc.guiprocess.utils.is_windows', False):
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_error(QProcess.ReadError)
            if mock_error.called:
                return mock_error.call_args[0][0]
            return None


def probe_08_unknown_error():
    """O01: Unknown error falls back to generic message.
    O01 [A vs B vs C vs D vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs S vs T vs U vs V]: 
    Different fallback strategies"""
    from qutebrowser.misc.guiprocess import GUIProcess
    from PyQt5.QtCore import QProcess
    
    # Use an invalid error code (not in the enum)
    mock_proc = Mock()
    mock_proc.errorString.return_value = "Unknown error"
    
    proc = GUIProcess("testprocess")
    proc._proc = mock_proc
    proc.cmd = "unknown_cmd"
    
    with patch('qutebrowser.misc.guiprocess.utils.is_windows', False):
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            # Simulate unknown error by passing something not in QProcess enum
            # Since we can't create arbitrary enum values, we'll use a mock
            proc._on_error(999)  # Not a real QProcess error
            if mock_error.called:
                return mock_error.call_args[0][0]
            return None


def probe_09_cmd_none():
    """PRESERVE: Behavior when cmd is None should not crash or produce malformed messages.
    O02 [A vs C vs J vs Q vs U vs V]: Some patches don't handle None cmd gracefully"""
    from qutebrowser.misc.guiprocess import GUIProcess
    from PyQt5.QtCore import QProcess
    
    mock_proc = Mock()
    mock_proc.errorString.return_value = "No such file or directory"
    
    proc = GUIProcess("testprocess")
    proc._proc = mock_proc
    proc.cmd = None
    
    with patch('qutebrowser.misc.guiprocess.utils.is_windows', False):
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_error(QProcess.FailedToStart)
            if mock_error.called:
                return mock_error.call_args[0][0]
            return None


def probe_10_empty_cmd():
    """PRESERVE: Behavior when cmd is empty string should be handled consistently.
    O02 [A vs C vs J vs Q vs U vs V]: Empty cmd handling varies"""
    from qutebrowser.misc.guiprocess import GUIProcess
    from PyQt5.QtCore import QProcess
    
    mock_proc = Mock()
    mock_proc.errorString.return_value = "No such file or directory"
    
    proc = GUIProcess("testprocess")
    proc._proc = mock_proc
    proc.cmd = ""
    
    with patch('qutebrowser.misc.guiprocess.utils.is_windows', False):
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_error(QProcess.FailedToStart)
            if mock_error.called:
                return mock_error.call_args[0][0]
            return None


def probe_11_case_capitalization():
    """O02: Process name is capitalized correctly.
    O02 [A vs B vs C vs D vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs S vs T vs U vs V]: 
    Capitalization of process name varies"""
    from qutebrowser.misc.guiprocess import GUIProcess
    from PyQt5.QtCore import QProcess
    
    mock_proc = Mock()
    mock_proc.errorString.return_value = "No such file or directory"
    
    proc = GUIProcess("testprocess")  # lowercase
    proc._proc = mock_proc
    proc.cmd = "cmd"
    
    with patch('qutebrowser.misc.guiprocess.utils.is_windows', False):
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_error(QProcess.FailedToStart)
            if mock_error.called:
                return mock_error.call_args[0][0]
            return None


def probe_12_hint_substring_matching():
    """O03: Hint appears when error detail contains substring, not just exact match.
    O03 [B vs D vs K vs O vs S vs U vs V]: Some patches use 'in' operator, others use exact match"""
    from qutebrowser.misc.guiprocess import GUIProcess
    from PyQt5.QtCore import QProcess
    
    mock_proc = Mock()
    # This has extra text around the key phrase
    mock_proc.errorString.return_value = "execvp: No such file or directory (errno 2)"
    
    proc = GUIProcess("testprocess")
    proc._proc = mock_proc
    proc.cmd = "cmd"
    
    with patch('qutebrowser.misc.guiprocess.utils.is_windows', False):
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_error(QProcess.FailedToStart)
            if mock_error.called:
                return mock_error.call_args[0][0]
            return None


def probe_13_crashed_on_windows():
    """O01: Crashed error on Windows should be handled (not skipped).
    O01 [A vs C vs J vs Q vs U vs V]: Windows Crashed handling differs"""
    from qutebrowser.misc.guiprocess import GUIProcess
    from PyQt5.QtCore import QProcess
    
    mock_proc = Mock()
    mock_proc.errorString.return_value = "Access violation"
    
    proc = GUIProcess("testprocess")
    proc._proc = mock_proc
    proc.cmd = "crashy_cmd"
    
    with patch('qutebrowser.misc.guiprocess.utils.is_windows', True):
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_error(QProcess.Crashed)
            if mock_error.called:
                return mock_error.call_args[0][0]
            return None


def probe_14_multiple_error_phrases():
    """O01: All five error types are handled distinctly.
    O01 [A vs B vs C vs D vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs S vs T vs U vs V]: 
    Coverage of all error types"""
    from qutebrowser.misc.guiprocess import GUIProcess
    from PyQt5.QtCore import QProcess
    
    # Test each error type and collect results
    results = {}
    
    for error_type, name in [
        (QProcess.FailedToStart, "FailedToStart"),
        (QProcess.Crashed, "Crashed"),
        (QProcess.Timedout, "Timedout"),
        (QProcess.WriteError, "WriteError"),
        (QProcess.ReadError, "ReadError")
    ]:
        mock_proc = Mock()
        mock_proc.errorString.return_value = f"{name} detail"
        
        proc = GUIProcess("testprocess")
        proc._proc = mock_proc
        proc.cmd = "test_cmd"
        
        with patch('qutebrowser.misc.guiprocess.utils.is_windows', False):
            with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
                try:
                    proc._on_error(error_type)
                    if mock_error.called:
                        results[name] = mock_error.call_args[0][0]
                    else:
                        results[name] = None
                except Exception as e:
                    results[name] = f"ERROR: {type(e).__name__}"
    
    return results


def probe_15_hint_formatting():
    """O03: Hint uses correct command quoting and formatting.
    O03 [A vs C vs J vs Q vs U vs V]: Command quoting in hint varies"""
    from qutebrowser.misc.guiprocess import GUIProcess
    from PyQt5.QtCore import QProcess
    
    mock_proc = Mock()
    mock_proc.errorString.return_value = "No such file or directory"
    
    proc = GUIProcess("testprocess")
    proc._proc = mock_proc
    proc.cmd = "cmd with spaces"
    
    with patch('qutebrowser.misc.guiprocess.utils.is_windows', False):
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_error(QProcess.FailedToStart)
            if mock_error.called:
                return mock_error.call_args[0][0]
            return None


def probe_16_original_message_preserved():
    """PRESERVE: Original error detail string is preserved in output.
    O02 [A vs B vs C vs D vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs S vs T vs U vs V]: 
    Some patches might modify or truncate the detail"""
    from qutebrowser.misc.guiprocess import GUIProcess
    from PyQt5.QtCore import QProcess
    
    # Long error detail to test preservation
    long_detail = "execvp: No such file or directory: /path/to/nonexistent/command/that/is/very/long"
    
    mock_proc = Mock()
    mock_proc.errorString.return_value = long_detail
    
    proc = GUIProcess("testprocess")
    proc._proc = mock_proc
    proc.cmd = "long_cmd"
    
    with patch('qutebrowser.misc.guiprocess.utils.is_windows', False):
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_error(QProcess.FailedToStart)
            if mock_error.called:
                return mock_error.call_args[0][0]
            return None


def probe_17_error_string_called_once():
    """PRESERVE: _proc.errorString() is called exactly once per _on_error call.
    O02 [T]: Patch T calls errorString multiple times unnecessarily"""
    from qutebrowser.misc.guiprocess import GUIProcess
    from PyQt5.QtCore import QProcess
    
    mock_proc = Mock()
    mock_proc.errorString.return_value = "No such file or directory"
    
    proc = GUIProcess("testprocess")
    proc._proc = mock_proc
    proc.cmd = "cmd"
    
    with patch('qutebrowser.misc.guiprocess.utils.is_windows', False):
        with patch('qutebrowser.misc.guiprocess.message.error'):
            proc._on_error(QProcess.FailedToStart)
            return mock_proc.errorString.call_count


def probe_18_crashed_skipped_non_windows():
    """PRESERVE: Crashed error is skipped on non-Windows platforms as per original behavior.
    O01 [A vs C vs J vs Q vs U vs V]: Some patches break the skip logic"""
    from qutebrowser.misc.guiprocess import GUIProcess
    from PyQt5.QtCore import QProcess
    
    mock_proc = Mock()
    mock_proc.errorString.return_value = "Segmentation fault"
    
    proc = GUIProcess("testprocess")
    proc._proc = mock_proc
    proc.cmd = "crashy_cmd"
    
    # This should NOT call message.error due to the skip logic
    with patch('qutebrowser.misc.guiprocess.utils.is_windows', False):
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_error(QProcess.Crashed)
            return mock_error.called


def probe_19_command_quoting():
    """O02: Command is properly quoted in single quotes.
    O02 [I vs S]: Some patches use shlex.quote, others use simple quotes"""
    from qutebrowser.misc.guiprocess import GUIProcess
    from PyQt5.QtCore import QProcess
    
    mock_proc = Mock()
    mock_proc.errorString.return_value = "No such file or directory"
    
    proc = GUIProcess("testprocess")
    proc._proc = mock_proc
    proc.cmd = "cmd with spaces"
    
    with patch('qutebrowser.misc.guiprocess.utils.is_windows', False):
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_error(QProcess.FailedToStart)
            if mock_error.called:
                return mock_error.call_args[0][0]
            return None


def probe_20_fallback_message_format():
    """O01: Fallback for unrecognized error codes uses appropriate format.
    O01 [B vs D vs K vs O vs S vs U vs V]: Different fallback strategies"""
    from qutebrowser.misc.guiprocess import GUIProcess
    from PyQt5.QtCore import QProcess
    
    mock_proc = Mock()
    mock_proc.errorString.return_value = "Unknown error occurred"
    
    proc = GUIProcess("testprocess")
    proc._proc = mock_proc
    proc.cmd = "cmd"
    
    # Use an error code not in the standard set
    with patch('qutebrowser.misc.guiprocess.utils.is_windows', False):
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            # Simulate unknown error
            proc._on_error(-1)
            if mock_error.called:
                return mock_error.call_args[0][0]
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
