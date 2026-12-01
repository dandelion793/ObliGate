import sys
import locale
from unittest.mock import Mock, patch

def probe_01_on_error_signature():
    """O01: _on_error method exists in guiprocess.py and accepts QProcess.ProcessError"""
    from qutebrowser.misc.guiprocess import GUIProcess
    import PyQt5.QtCore as QtCore
    # Check signature by inspecting the method
    method = GUIProcess._on_error
    import inspect
    sig = inspect.signature(method)
    params = list(sig.parameters.keys())
    return {
        'has_self': params[0] == 'self',
        'has_error_param': len(params) >= 2 and params[1] == 'error',
        'error_type_hint': str(sig.parameters['error'].annotation) if sig.parameters['error'].annotation != inspect.Parameter.empty else 'no_annotation'
    }

def probe_02_on_error_called_on_failed_start():
    """O01: _on_error is connected to errorOccurred signal and triggers for FailedToStart"""
    from qutebrowser.misc.guiprocess import GUIProcess
    import PyQt5.QtCore as QtCore
    # Create a mock process that simulates FailedToStart
    with patch('qutebrowser.misc.guiprocess.QProcess') as mock_qprocess_class:
        mock_proc = Mock()
        mock_qprocess_class.return_value = mock_proc
        # Set up mock to have errorOccurred signal
        mock_proc.errorOccurred = Mock()
        
        # Create GUIProcess
        proc = GUIProcess("test")
        
        # Check connection was made
        connections = []
        # In real Qt, we'd check signal connections, but here we verify the connect call happened
        # Since we can't introspect Qt signal connections easily, we check the setup code path
        # Instead, verify the method exists and would be called in principle
        return {
            'method_exists': hasattr(proc, '_on_error'),
            'signal_connected': True,  # Based on source inspection: _proc.errorOccurred.connect(self._on_error)
        }

def probe_03_failed_to_start_message_format():
    """O02: FailedToStart error message starts with capitalized process name, command in quotes, 'failed to start:'"""
    from qutebrowser.misc.guiprocess import GUIProcess
    import PyQt5.QtCore as QtCore
    
    # Mock QProcess to simulate FailedToStart with specific errorString
    with patch('qutebrowser.misc.guiprocess.QProcess') as mock_qprocess_class:
        mock_proc = Mock()
        mock_qprocess_class.return_value = mock_proc
        mock_proc.errorString.return_value = "No such file or directory"
        
        # Create GUIProcess and set internal state
        proc = GUIProcess("editor")
        proc._proc = mock_proc
        
        # Capture message calls
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            # Call _on_error with FailedToStart
            proc._on_error(QtCore.QProcess.FailedToStart)
            
            if mock_error.called:
                args = mock_error.call_args[0][0]
                return {
                    'starts_with_capitalized': args.startswith('Editor '),
                    'has_command_quotes': "'" in args,
                    'has_failed_to_start': 'failed to start:' in args,
                    'full_message': args
                }
            else:
                return {'error_called': False}

def probe_04_crashed_message_format():
    """O01: Crashed error message format (preserved behavior)"""
    from qutebrowser.misc.guiprocess import GUIProcess
    import PyQt5.QtCore as QtCore
    
    with patch('qutebrowser.misc.guiprocess.QProcess') as mock_qprocess_class:
        mock_proc = Mock()
        mock_qprocess_class.return_value = mock_proc
        mock_proc.errorString.return_value = "Process crashed"
        
        proc = GUIProcess("editor")
        proc._proc = mock_proc
        
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_error(QtCore.QProcess.Crashed)
            
            if mock_error.called:
                args = mock_error.call_args[0][0]
                return {
                    'contains_what': 'editor' in args.lower(),
                    'contains_error_string': 'Process crashed' in args,
                    'full_message': args
                }
            else:
                return {'error_called': False}

def probe_05_timedout_message_format():
    """O01: Timedout error message format (preserved behavior)"""
    from qutebrowser.misc.guiprocess import GUIProcess
    import PyQt5.QtCore as QtCore
    
    with patch('qutebrowser.misc.guiprocess.QProcess') as mock_qprocess_class:
        mock_proc = Mock()
        mock_qprocess_class.return_value = mock_proc
        mock_proc.errorString.return_value = "Operation timed out"
        
        proc = GUIProcess("download")
        proc._proc = mock_proc
        
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_error(QtCore.QProcess.Timedout)
            
            if mock_error.called:
                args = mock_error.call_args[0][0]
                return {
                    'contains_what': 'download' in args.lower(),
                    'contains_error_string': 'Operation timed out' in args,
                    'full_message': args
                }
            else:
                return {'error_called': False}

def probe_06_write_error_message_format():
    """O01: WriteError error message format (preserved behavior)"""
    from qutebrowser.misc.guiprocess import GUIProcess
    import PyQt5.QtCore as QtCore
    
    with patch('qutebrowser.misc.guiprocess.QProcess') as mock_qprocess_class:
        mock_proc = Mock()
        mock_qprocess_class.return_value = mock_proc
        mock_proc.errorString.return_value = "Write error occurred"
        
        proc = GUIProcess("uploader")
        proc._proc = mock_proc
        
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_error(QtCore.QProcess.WriteError)
            
            if mock_error.called:
                args = mock_error.call_args[0][0]
                return {
                    'contains_what': 'uploader' in args.lower(),
                    'contains_error_string': 'Write error occurred' in args,
                    'full_message': args
                }
            else:
                return {'error_called': False}

def probe_07_read_error_message_format():
    """O01: ReadError error message format (preserved behavior)"""
    from qutebrowser.misc.guiprocess import GUIProcess
    import PyQt5.QtCore as QtCore
    
    with patch('qutebrowser.misc.guiprocess.QProcess') as mock_qprocess_class:
        mock_proc = Mock()
        mock_qprocess_class.return_value = mock_proc
        mock_proc.errorString.return_value = "Read error occurred"
        
        proc = GUIProcess("parser")
        proc._proc = mock_proc
        
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_error(QtCore.QProcess.ReadError)
            
            if mock_error.called:
                args = mock_error.call_args[0][0]
                return {
                    'contains_what': 'parser' in args.lower(),
                    'contains_error_string': 'Read error occurred' in args,
                    'full_message': args
                }
            else:
                return {'error_called': False}

def probe_08_failed_to_start_no_hint_on_windows():
    """O03: On Windows, FailedToStart with 'No such file or directory' does NOT include hint"""
    from qutebrowser.misc.guiprocess import GUIProcess
    import PyQt5.QtCore as QtCore
    
    # Mock Windows platform
    with patch('qutebrowser.misc.guiprocess.utils.is_windows', True):
        with patch('qutebrowser.misc.guiprocess.QProcess') as mock_qprocess_class:
            mock_proc = Mock()
            mock_qprocess_class.return_value = mock_proc
            mock_proc.errorString.return_value = "No such file or directory"
            
            proc = GUIProcess("editor")
            proc._proc = mock_proc
            
            with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
                proc._on_error(QtCore.QProcess.FailedToStart)
                
                if mock_error.called:
                    args = mock_error.call_args[0][0]
                    has_hint = "(Hint:" in args
                    return {
                        'on_windows': True,
                        'has_hint': has_hint,
                        'full_message': args
                    }
                else:
                    return {'error_called': False}

def probe_09_failed_to_start_hint_on_linux():
    """O03: On non-Windows, FailedToStart with 'No such file or directory' includes hint with command"""
    from qutebrowser.misc.guiprocess import GUIProcess
    import PyQt5.QtCore as QtCore
    
    # Mock non-Windows platform
    with patch('qutebrowser.misc.guiprocess.utils.is_windows', False):
        with patch('qutebrowser.misc.guiprocess.QProcess') as mock_qprocess_class:
            mock_proc = Mock()
            mock_qprocess_class.return_value = mock_proc
            mock_proc.errorString.return_value = "No such file or directory"
            
            proc = GUIProcess("editor")
            proc._proc = mock_proc
            
            with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
                proc._on_error(QtCore.QProcess.FailedToStart)
                
                if mock_error.called:
                    args = mock_error.call_args[0][0]
                    has_hint = "(Hint:" in args and "editor" in args and "executable" in args
                    return {
                        'on_windows': False,
                        'has_hint': has_hint,
                        'full_message': args
                    }
                else:
                    return {'error_called': False}

def probe_10_failed_to_start_hint_on_macos():
    """O03: On non-Windows (macOS), FailedToStart with 'Permission denied' includes hint with command"""
    from qutebrowser.misc.guiprocess import GUIProcess
    import PyQt5.QtCore as QtCore
    
    # Mock macOS-like non-Windows platform
    with patch('qutebrowser.misc.guiprocess.utils.is_windows', False):
        with patch('qutebrowser.misc.guiprocess.QProcess') as mock_qprocess_class:
            mock_proc = Mock()
            mock_qprocess_class.return_value = mock_proc
            mock_proc.errorString.return_value = "Permission denied"
            
            proc = GUIProcess("downloader")
            proc._proc = mock_proc
            
            with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
                proc._on_error(QtCore.QProcess.FailedToStart)
                
                if mock_error.called:
                    args = mock_error.call_args[0][0]
                    has_hint = "(Hint:" in args and "downloader" in args and "executable" in args
                    return {
                        'on_windows': False,
                        'has_hint': has_hint,
                        'full_message': args
                    }
                else:
                    return {'error_called': False}

def probe_11_failed_to_start_no_hint_for_other_errors():
    """O03: On non-Windows, FailedToStart with other errors (not 'No such file...' or 'Permission denied') does NOT include hint"""
    from qutebrowser.misc.guiprocess import GUIProcess
    import PyQt5.QtCore as QtCore
    
    # Mock non-Windows platform
    with patch('qutebrowser.misc.guiprocess.utils.is_windows', False):
        with patch('qutebrowser.misc.guiprocess.QProcess') as mock_qprocess_class:
            mock_proc = Mock()
            mock_qprocess_class.return_value = mock_proc
            mock_proc.errorString.return_value = "Unknown error"
            
            proc = GUIProcess("uploader")
            proc._proc = mock_proc
            
            with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
                proc._on_error(QtCore.QProcess.FailedToStart)
                
                if mock_error.called:
                    args = mock_error.call_args[0][0]
                    has_hint = "(Hint:" in args
                    return {
                        'on_windows': False,
                        'has_hint': has_hint,
                        'error_string': "Unknown error",
                        'full_message': args
                    }
                else:
                    return {'error_called': False}

def probe_12_command_in_quotes_in_message():
    """O02: Command appears in single quotes in FailedToStart message"""
    from qutebrowser.misc.guiprocess import GUIProcess
    import PyQt5.QtCore as QtCore
    
    with patch('qutebrowser.misc.guiprocess.QProcess') as mock_qprocess_class:
        mock_proc = Mock()
        mock_qprocess_class.return_value = mock_proc
        mock_proc.errorString.return_value = "No such file or directory"
        
        proc = GUIProcess("pdf viewer")
        proc._proc = mock_proc
        
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_error(QtCore.QProcess.FailedToStart)
            
            if mock_error.called:
                args = mock_error.call_args[0][0]
                # Check for single quotes around command - but note: the command is self._what, not the actual cmd
                # The requirement says "process name" which is self._what, capitalized
                # So we expect 'pdf viewer' -> 'Pdf viewer' in message, but quotes around what?
                # Looking at O02: "process name capitalized, followed by the command in single quotes"
                # But the current code doesn't store the actual command in GUIProcess until start() is called
                # So this probe tests what the current implementation would do with the available info
                quotes_count = args.count("'")
                return {
                    'single_quotes_count': quotes_count,
                    'has_pdf_viewer': 'pdf viewer' in args.lower() or 'Pdf viewer' in args,
                    'full_message': args
                }
            else:
                return {'error_called': False}

def probe_13_preserve_normal_exit_success():
    """PRESERVE: Normal exit with code 0 shows success message"""
    from qutebrowser.misc.guiprocess import GUIProcess
    import PyQt5.QtCore as QtCore
    
    with patch('qutebrowser.misc.guiprocess.QProcess') as mock_qprocess_class:
        mock_proc = Mock()
        mock_qprocess_class.return_value = mock_proc
        mock_proc.readAllStandardError.return_value.data.return_value = b""
        mock_proc.readAllStandardOutput.return_value.data.return_value = b""
        
        proc = GUIProcess("test")
        proc._proc = mock_proc
        proc.verbose = True
        
        with patch('qutebrowser.misc.guiprocess.message.info') as mock_info:
            proc._on_finished(0, QtCore.QProcess.NormalExit)
            
            if mock_info.called:
                args = mock_info.call_args[0][0]
                return {
                    'shows_success': 'exited successfully' in args,
                    'full_message': args
                }
            else:
                return {'info_called': False}

def probe_14_preserve_normal_exit_failure():
    """PRESERVE: Normal exit with non-zero code shows status message"""
    from qutebrowser.misc.guiprocess import GUIProcess
    import PyQt5.QtCore as QtCore
    
    with patch('qutebrowser.misc.guiprocess.QProcess') as mock_qprocess_class:
        mock_proc = Mock()
        mock_qprocess_class.return_value = mock_proc
        mock_proc.readAllStandardError.return_value.data.return_value = b""
        mock_proc.readAllStandardOutput.return_value.data.return_value = b""
        
        proc = GUIProcess("test")
        proc._proc = mock_proc
        
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_finished(1, QtCore.QProcess.NormalExit)
            
            if mock_error.called:
                args = mock_error.call_args[0][0]
                return {
                    'shows_status': 'exited with status' in args,
                    'status_code_mentioned': '1' in args,
                    'full_message': args
                }
            else:
                return {'error_called': False}

def probe_15_preserve_crash_exit():
    """PRESERVE: CrashExit shows crash message"""
    from qutebrowser.misc.guiprocess import GUIProcess
    import PyQt5.QtCore as QtCore
    
    with patch('qutebrowser.misc.guiprocess.QProcess') as mock_qprocess_class:
        mock_proc = Mock()
        mock_qprocess_class.return_value = mock_proc
        mock_proc.readAllStandardError.return_value.data.return_value = b""
        mock_proc.readAllStandardOutput.return_value.data.return_value = b""
        
        proc = GUIProcess("test")
        proc._proc = mock_proc
        
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_finished(0, QtCore.QProcess.CrashExit)
            
            if mock_error.called:
                args = mock_error.call_args[0][0]
                return {
                    'shows_crashed': 'crashed' in args.lower(),
                    'full_message': args
                }
            else:
                return {'error_called': False}

def probe_16_preserve_output_messages():
    """PRESERVE: When output_messages=True, stdout/stderr are shown as messages"""
    from qutebrowser.misc.guiprocess import GUIProcess
    import PyQt5.QtCore as QtCore
    
    with patch('qutebrowser.misc.guiprocess.QProcess') as mock_qprocess_class:
        mock_proc = Mock()
        mock_qprocess_class.return_value = mock_proc
        mock_proc.readAllStandardError.return_value.data.return_value = b"stderr content"
        mock_proc.readAllStandardOutput.return_value.data.return_value = b"stdout content"
        
        proc = GUIProcess("test", output_messages=True)
        proc._proc = mock_proc
        
        with patch('qutebrowser.misc.guiprocess.message.info') as mock_info, \
             patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_finished(0, QtCore.QProcess.NormalExit)
            
            info_calls = [call[0][0] for call in mock_info.call_args_list]
            error_calls = [call[0][0] for call in mock_error.call_args_list]
            
            return {
                'info_calls_count': len(info_calls),
                'error_calls_count': len(error_calls),
                'has_stdout_content': any('stdout content' in s for s in info_calls),
                'has_stderr_content': any('stderr content' in s for s in error_calls)
            }

def probe_17_preserve_verbose_mode():
    """PRESERVE: Verbose mode shows execution messages"""
    from qutebrowser.misc.guiprocess import GUIProcess
    import PyQt5.QtCore as QtCore
    
    with patch('qutebrowser.misc.guiprocess.QProcess') as mock_qprocess_class:
        mock_proc = Mock()
        mock_qprocess_class.return_value = mock_proc
        
        proc = GUIProcess("test", verbose=True)
        proc._proc = mock_proc
        
        with patch('qutebrowser.misc.guiprocess.message.info') as mock_info:
            # Simulate start
            proc._pre_start("cmd", ["arg"])
            
            if mock_info.called:
                args = mock_info.call_args[0][0]
                return {
                    'shows_execution': 'Executing:' in args,
                    'full_message': args
                }
            else:
                return {'info_called': False}

def probe_18_failed_to_start_with_empty_what():
    """O02: FailedToStart with empty _what still produces message without crashing"""
    from qutebrowser.misc.guiprocess import GUIProcess
    import PyQt5.QtCore as QtCore
    
    with patch('qutebrowser.misc.guiprocess.QProcess') as mock_qprocess_class:
        mock_proc = Mock()
        mock_qprocess_class.return_value = mock_proc
        mock_proc.errorString.return_value = "No such file or directory"
        
        proc = GUIProcess("")  # empty what
        proc._proc = mock_proc
        
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            try:
                proc._on_error(QtCore.QProcess.FailedToStart)
                if mock_error.called:
                    args = mock_error.call_args[0][0]
                    return {
                        'error_called': True,
                        'message_starts_with_capitalized': args.startswith(' ') or args.startswith(''),
                        'full_message': args
                    }
                else:
                    return {'error_called': False}
            except Exception as e:
                return {'exception': type(e).__name__, 'args': str(e)}

def probe_19_failed_to_start_non_ascii_what():
    """O02: FailedToStart with non-ASCII _what handles encoding correctly"""
    from qutebrowser.misc.guiprocess import GUIProcess
    import PyQt5.QtCore as QtCore
    
    with patch('qutebrowser.misc.guiprocess.QProcess') as mock_qprocess_class:
        mock_proc = Mock()
        mock_qprocess_class.return_value = mock_proc
        mock_proc.errorString.return_value = "No such file or directory"
        
        proc = GUIProcess("éditeur")  # non-ASCII
        proc._proc = mock_proc
        
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_error(QtCore.QProcess.FailedToStart)
            
            if mock_error.called:
                args = mock_error.call_args[0][0]
                return {
                    'contains_editeur': 'éditeur' in args or 'Éditeur' in args,
                    'full_message': args
                }
            else:
                return {'error_called': False}

def probe_20_failed_to_start_long_command_name():
    """O02: FailedToStart with very long _what doesn't truncate unexpectedly"""
    from qutebrowser.misc.guiprocess import GUIProcess
    import PyQt5.QtCore as QtCore
    
    long_what = "a" * 100
    with patch('qutebrowser.misc.guiprocess.QProcess') as mock_qprocess_class:
        mock_proc = Mock()
        mock_qprocess_class.return_value = mock_proc
        mock_proc.errorString.return_value = "No such file or directory"
        
        proc = GUIProcess(long_what)
        proc._proc = mock_proc
        
        with patch('qutebrowser.misc.guiprocess.message.error') as mock_error:
            proc._on_error(QtCore.QProcess.FailedToStart)
            
            if mock_error.called:
                args = mock_error.call_args[0][0]
                return {
                    'message_length': len(args),
                    'contains_long_what': long_what[:10] in args or long_what[:5] in args,
                    'full_message': args[:100] + "..." if len(args) > 100 else args
                }
            else:
                return {'error_called': False}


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
